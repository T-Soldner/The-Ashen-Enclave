"""One-time, interactive Clan Kell founding transfer. Never run by the bot."""
import asyncio
from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
import time

import background_worker
import backup_database
import clan_tracker
import clan_training as policy
import personnel_sheets as sheets
from personnel_ui import discord_roles
from personnel_workflow import Workflow
from promotions import GUILD_ID, is_protected
from reserve_preview import RESERVE_ROLE
from sheets_sync import Google


ADMIN = "248567812203872257"  # Edonn, approving administrator; executed by the service account.
KELL = policy.CLANS["kell"]
FOUNDERS = {
    "[MM] Trimm Kell": policy.LEADER,
    "[MM] Samantha Kell": policy.SECOND,
    "[MA] Kai": None,
    "[MR] John Burger": None,
    "[FD] Dorus": None,
    "[FD] Hawkwood": None,
}
TITLES = {policy.LEADER: "Clan Leader", policy.SECOND: "Second in Command", None: "Member"}
REASON = "Clan Kell founding roster approved by Edonn; executed from the server console"


class ExistingDatabase:
    """Workflow callbacks need independent connections, not bot startup migrations."""
    def __init__(self, path):
        self.uri = path.as_uri() + "?mode=rw"

    def run(self, callback):
        with closing(sqlite3.connect(self.uri, uri=True, timeout=30)) as db:
            return callback(db)


def founding_members(db, roster):
    links = db.execute("""SELECT b.expected_name,m.discord_id FROM sheet_bindings b
        JOIN members m ON m.steam_id=b.steam_id WHERE m.active=1""").fetchall()
    if any(KELL["role"] in m["roles"] for m in roster) or len(FOUNDERS) > KELL["limit"]:
        raise ValueError("Kell must be empty with room for all six. Check for a prior or partial launch.")
    result = {}
    for name in FOUNDERS:
        ids = [str(uid) for label, uid in links if label == name]
        matches = [m for m in roster if m["name"] == name]
        if len(matches) != 1 or ids != [matches[0]["id"]] or ids[0] in result:
            raise ValueError(f"{name}: expected one matching active link and unique Discord display name.")
        member = matches[0]
        held = member["roles"]
        forbidden = policy.CLAN_ROLES | {policy.LEADER, policy.SECOND, RESERVE_ROLE}
        if (member["bot"] or is_protected(ids[0], name, held) or held & forbidden
                or not {policy.HOUSE, policy.FREELANCER} <= held):
            raise ValueError(f"{name}: not an eligible House Karr Freelancer.")
        result[ids[0]] = dict(member, roles=held.copy())
    pending = db.execute("""SELECT member,clan FROM clan_requests WHERE guild=?
        AND status IN ('pending','applying','uncertain') UNION ALL
        SELECT member,target FROM clan_transfers WHERE guild=? AND state!='complete'""",
        (str(GUILD_ID), str(GUILD_ID))).fetchall()
    if any(uid in result or target == "kell" for uid, target in pending):
        raise ValueError("Resolve open applications or unfinished transfers involving Kell or its founders first.")
    return result


def projected(member, officers=True):
    roles = (member["roles"] - {policy.FREELANCER}) | {KELL["role"]}
    office = FOUNDERS[member["name"]]
    if officers and office:
        roles.add(office)
    return dict(member, roles=roles)


def sheet_plan(db, google, roster):
    roster_plan, training, _archive = sheets.prepare(db, google, GUILD_ID, roster)
    plans = [roster_plan, training]
    sheets.validate_receipts(db, plans)
    before, after = roster_plan["before"], roster_plan["after"]
    seats = [f"{row},8" for row in range(12,20)]
    freelancers = [f"{row},14" for row in range(4,45)]
    if (any(before[key] for key in seats)
            or [after[key] for key in seats] != [*FOUNDERS, "", ""]
            or any(before[key] != after[key] for key in before.keys() - set(seats + freelancers))
            or sorted(before[key] for key in freelancers if before[key]) !=
               sorted([*FOUNDERS, *(after[key] for key in freelancers if after[key])])):
        raise ValueError("Unit Roster changes extend beyond the six expected Freelancer moves.")
    expected = [[row[0], "Kell", *row[2:]] if row[0] in FOUNDERS and row[1] == "Freelancers" else row
                for row in training["before"]]
    if sorted(expected) != sorted(training["after"]):
        raise ValueError("Unrelated changes on the Specialization Tracker. Reconcile it before launch.")

    # Include only the six Operations Tracker helper cells in the same Google batch.
    _, groups = clan_tracker.read_groups(google)
    for name in FOUNDERS:
        indices = [i for i, row in enumerate(groups) if row[:1] == [name]]
        if len(indices) != 1 or groups[indices[0]] != [name, "Freelancers"]:
            raise ValueError(f"{name}: Operations Tracker does not show a unique Freelancer.")
        index = indices[0]
        groups[index][1] = "Clan Kell"
        roster_plan["requests"].append({"updateCells": {
            "start": {"sheetId": clan_tracker.GROUP_ID, "rowIndex": index, "columnIndex": 1},
            "rows": [{"values": [{"userEnteredValue": {"stringValue": "Clan Kell"}}]}],
            "fields": "userEnteredValue"}})
    return plans, groups


async def preview(db, google, roles):
    if not (await roles.actor(ADMIN))[0]:
        raise ValueError("Edonn must still be a Discord administrator.")
    roster = await roles.roster()
    selected = founding_members(db, roster)
    for uid, member in selected.items():
        await roles.preflight(uid, member["roles"] ^ projected(member)["roles"])
    updated = [projected(m) if m["id"] in selected else m for m in roster]
    return selected, sheet_plan(db, google, updated)


async def apply_roles(workflow, selected):
    roles = workflow.transport
    for uid, member in selected.items():
        if await roles.member(uid) != member:
            raise ValueError(f"{member['name']}: account or roles changed since preview.")
        await workflow.transfer(ADMIN, uid, "kell", REASON)
        print("Transferred:", member["name"])
    # No officer grants until every member's exact transfer has been verified.
    for uid, member in selected.items():
        if await roles.member(uid) != projected(member, officers=False):
            raise ValueError(f"{member['name']}: unexpected roles after transfer.")
    for uid, member in selected.items():
        office = FOUNDERS[member["name"]]
        if not office:
            continue
        await roles.preflight(uid, {office})
        if not (await roles.actor(ADMIN))[0] or await roles.member(uid) != projected(member, officers=False):
            raise ValueError("Administrator or officer roles changed; review Discord.")
        await roles.apply(uid, {"add": [office], "remove": []})
        if await roles.member(uid) != projected(member):
            raise ValueError(f"Could not verify {member['name']}'s officer role.")

        def record(db):
            with db:
                policy.audit(db, ADMIN, uid, "kell-officer", json.dumps({"role": office, "reason": REASON}))
        await workflow.db(record)
        print(TITLES[office] + ":", member["name"])


async def launch(root, google, roles):
    path = root / "data/attendance.sqlite3"
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as db:
        selected, expected = await preview(db, google, roles)
        print(f"\nPREVIEW: The Ashen Enclave | Clan Kell | {len(selected)}/{KELL['limit']} | Net 370")
        for uid, member in selected.items():
            name = member["name"]
            print(f"  {name} ({uid}): Freelancer -> Clan Kell, {TITLES[FOUNDERS[name]]}")
        count = sum(row[1] == "Kell" for row in expected[0][1]["after"][1:])
        print(f"Unit Roster H12:H17; 6 Operations Tracker groups; {count} existing specialization records.")
        print("No rank, attendance or certification changes. Database backup before transfer.")
        started = time.monotonic()
        if await asyncio.to_thread(input, "Type ACTIVATE KELL to confirm as Edonn, or Enter to cancel: ") != "ACTIVATE KELL":
            print("Cancelled. Nothing changed.")
            return
        if time.monotonic() - started > 300 or await preview(db, google, roles) != (selected, expected):
            raise ValueError("Preview expired or changed. No transfers submitted; preview again.")

    print("Verified backup:", backup_database.backup(root, keep=sys.maxsize))
    store = ExistingDatabase(path)
    try:
        await apply_roles(Workflow(store, roles, GUILD_ID, enabled=True), selected)
        roster = await roles.roster()
        actual = {m["id"]: m for m in roster if KELL["role"] in m["roles"]}
        if actual != {uid: projected(member) for uid, member in selected.items()}:
            raise ValueError("Final Discord membership or officer verification failed.")
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)) as db:
            plans, groups = sheet_plan(db, google, roster)
            if (plans, groups) != expected:
                raise ValueError("Sheet preview changed during transfer. ORBAT not written.")
            sheets.apply(db, google, plans)
            if clan_tracker.read_groups(google)[1] != groups:
                raise ValueError("Operations Tracker helper read-back differs.")
    except BaseException:
        print("STOP: Changes may be partial. Check Discord roles and Sheet receipts before any retry.")
        raise
    print("PASS: All six Kell members, both officer roles and ORBAT updates verified.")


async def main():
    import discord
    import msvcrt

    service = Path(__file__).resolve().parent
    root = service.parent
    if service.name.lower() != "service" or not sys.stdin.isatty() or len(sys.argv) != 1:
        raise ValueError("Run interactively from the installed service on the attendance server.")
    config = json.loads((root / "secrets/background.json").read_text(encoding="utf-8-sig"))
    args = config["bot_args"]
    required = {"--enable-clan-training", "--enable-roster-scan", "--enable-sheet-writes"}
    if (Path(config["root"]).resolve() != root or not required.issubset(args)
            or args[args.index("--guild-id") + 1] != str(GUILD_ID)
            or Path(args[args.index("--db") + 1]).resolve() != root / "data/attendance.sqlite3"):
        raise ValueError("Expected the configured TAE server with clan training and Sheet writes enabled.")
    credentials = args[args.index("--sheets-credentials") + 1]
    with (root / "logs/bot.lock").open("r+b") as lock:
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            raise ValueError("Stop the background bot before running the launch command.") from None
        async with discord.Client(intents=discord.Intents(guilds=True, members=True)) as client:
            await client.login(background_worker.load_token(config["token_file"]))
            guild = await client.fetch_guild(GUILD_ID)
            channel = await guild.fetch_channel(KELL["channel"])
            bot = await guild.fetch_member(client.user.id)
            perms = channel.permissions_for(bot)
            role = guild.get_role(KELL["role"])
            if (not role or not channel.permissions_for(role).view_channel
                    or channel.permissions_for(guild.default_role).view_channel
                    or not (perms.view_channel and perms.send_messages and perms.embed_links and perms.read_message_history)):
                raise ValueError("Review Kell barracks access for HV-0C, Clan Kell and @everyone.")
            with Google(credentials, writable=True) as google:
                await launch(root, google, discord_roles(discord, client, lambda: guild))


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except ValueError as error:
        sys.exit(f"Stopped: {error}")
    except (Exception, KeyboardInterrupt) as error:
        sys.exit(f"Stopped: {type(error).__name__}. Check the service account, network and last verified step.")
