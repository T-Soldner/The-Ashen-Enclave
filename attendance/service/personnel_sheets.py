"""Guarded Unit Roster cells and a separate managed qualification tab."""
import json
import datetime as dt
import hashlib
import re
from urllib.parse import quote

import clan_training as policy
import promotions
from sheets_read_test import BASE, SPREADSHEET_ID, get_json
from attendance import UTC

ROSTER_ID = 1601819345
GROUND_COLUMNS = {"acklay": 2, "rook": 5, "kell": 8}
TRAINING_ID = 1483591831
TRAINING_TITLE = "Specialization Tracker"
TRAINING_ARCHIVE_ID = 1483591832
TRAINING_ARCHIVE_TITLE = "Archived Specializations"
WC, RM = 1477486340080799938, 1477486340080799946
LEGACY_SPECS = [key for key in policy.SPECIALIZATIONS if key != "tech"]
TRACKER_SPECS = {key: value[:2] for key, value in policy.SPECIALIZATIONS.items()
                 if key not in policy.PILOTS and key != "rifleman"}
TRACKER_SPECS["pilot"] = ("Pilot", policy.SPECIALIZATIONS["dropship"][1])
SPECS = list(TRACKER_SPECS)
LEGACY_HEADERS = ["Member","Group","Primary points"] + [policy.SPECIALIZATIONS[key][0] for key in LEGACY_SPECS] + ["Last trainer","Updated UTC"]
HEADERS = ["Member","Group","Primary points"] + [name for name, _ in TRACKER_SPECS.values()] + ["Last trainer","Updated UTC"]
SPEC_END = 3 + len(SPECS)
EQUIPMENT_INDEX = HEADERS.index("Tech")
OLD_HEADERS = HEADERS[:EQUIPMENT_INDEX] + ["Standard Equipment"] + HEADERS[EQUIPMENT_INDEX:]
PRE_TECH_HEADERS = [name for name in OLD_HEADERS if name != "Tech"]
GUIDE_TITLE = "Specialization Guide"
GUIDE_ROWS = 7
EQUIPMENT = {
    "phoenix": "JT-12, JT-13 and MS-EJT4 jetpacks. No missiles. Add Communications for LR variants.",
    "lancer": "Z-4, Z-6 and Z-12 jetpacks with HE, AT and AA rockets.",
    "marksman": "DW-32S, T-21, T-21B, A310, BR-77 and MK Blaster.",
    "at_aa": "HH-12 launcher with AT and AA rockets, plus the PLX-1 launcher.",
    "suas": "Seeker, DSH-1 probe and MSE-6 (standard, GMC, Spyro). UAV terminal and battery. MSE detonation and RC40 HE also require Demolitions.",
    "grenadier": "A280, DP-23, E-11, E-10 and DC-15S underbarrel launchers, MPL-57, Bowcaster and EE-2.",
    "cqc": "DP-23, Scattergun, EE-4, DC-23, SX-21 and T-14 Blaster Repeater.",
    "demo": "Detpacks, AT mines, breaching charges, clacker, defusal kit, wirecutters and fortify tool. Engineer permissions and Fusion Cutter.",
    "communications": "Long-range radio backpacks. Combine with Rising Phoenix to use LR jetpacks.",
    "csw": "82 mm mortar (HE, smoke, flare), E-Web, JD-19 Womprat (gun, tripod and battery), autonomous AA and AT turrets.",
    "heavy": "DLT-19, FWMB-10, RT-97C, M-41, Z-6, DC-15LE, HPB-14 and JD-70 Rancor. The Rancor requires an MS-EJT4.",
    "sniper": "DLT-19X, 773 Firepuncher, IQA-11a, Galaar-90 and 90a, DC-15X, NT-242, LW-7, Westar Sniper and Amban Phase-Pulse Rifle.",
    "tech": "Buckler Shield, 20 m sonar, guided and unguided wrist rockets, dart launcher with Super and Stim darts. Engineer permissions and Fusion Cutter.",
    "medic": "Medical permissions, Medisensor and AED.",
    "pilot": "Dropship or starfighter pilot permissions, engineer permissions and Fusion Cutter.",
}


def guide_cells():
    """Coordinates are zero-based. Only write merged anchors, preserving row groups."""
    yield 0, 0, GUIDE_TITLE
    yield 0, 1, "10 points maximum   |   Standard equipment is free   |   Yellow: primary   |   Green: certified"
    for index, (key, description) in enumerate(EQUIPMENT.items()):
        name, cost = TRACKER_SPECS[key]
        row, col = 1 + 2 * (index // 5), 1 + 4 * (index % 5)
        yield row, col, f"{name}  |  {cost} pts"
        yield row + 1, col, description


def tracker_headers():
    return HEADERS[:3] + [f"{name}\n{cost} pts" for name, cost in TRACKER_SPECS.values()] + HEADERS[SPEC_END:]


def tracker_records(values):
    # Receipts compare member records, not presentation labels or point changes.
    data = values[GUIDE_ROWS:]
    if not data or not data[0]:
        raise ValueError("Missing tracker header below specialization guide.")
    header = [re.sub(r"\n\d+ pts$", "", str(v)) for v in data[0]]
    if header != HEADERS:
        raise ValueError("Unexpected tracker header below specialization guide.")
    return [header, *data[1:]]


def tracker_specs(keys):
    return policy.training_editor_keys(keys)


def digest(plans):
    return hashlib.sha256(json.dumps(plans,sort_keys=True).encode("utf-8")).hexdigest()


def reconcile_roles(db, guild, members, actor, stamp, reserve=False, protected=()):
    """Stage role changes in the caller's transaction for preview or confirmation."""
    from reserve_preview import RESERVE_ROLE
    report = {}
    guild = str(guild)
    ranks = {rank["role"] for rank in promotions.RANKS}
    for member in members:
        uid, name, roles = str(member["id"]), member["name"], set(member["roles"])
        if member["bot"]:
            continue
        if RESERVE_ROLE in roles:
            if not reserve or not db.execute("SELECT 1 FROM members WHERE discord_id=? AND active=1", (uid,)).fetchone():
                continue
            rank = roles & ranks
            if len(rank) != 1 or promotions.is_protected(uid, name, roles, protected_role_ids=protected):
                report[uid] = {"name":name,"held":"Protected or missing/conflicting rank"}
                continue
            saved = next(iter(rank))
            db.execute("UPDATE members SET active=0 WHERE discord_id=?", (uid,))
            db.execute("INSERT INTO reserve_members(discord_id,rank_role) VALUES (?,?)", (uid,saved))
            report[uid] = {"name":name,"reserve_rank":saved}
        elif policy.HOUSE in roles:
            record = policy.training_record(db,guild,uid)
            primary = {key for key,spec in policy.SPECIALIZATIONS.items() if spec[2] in roles}
            old = set(record["primaries"]) if record else set()
            if policy.primary_role_ids(old) == roles & policy.PRIMARY_ROLES:
                db.execute("UPDATE training_jobs SET state='complete' WHERE guild=? AND member=? AND state='manual-roles'", (guild,uid))
                continue
            job = db.execute("SELECT state FROM training_jobs WHERE guild=? AND member=? AND state!='complete'", (guild,uid)).fetchone()
            if job:
                reason = "Manual primary role sync required" if job[0] == "manual-roles" else "Unfinished training job"
                report[uid] = {"name":name,"held":reason}
                continue
            if "dropship" in primary and old & policy.PILOTS:
                primary = (primary - {"dropship"}) | (old & policy.PILOTS)
            primary |= old & {"rifleman"}
            certified = primary | (set(record["certified"]) if record else set())
            try:
                policy.validate_training(certified, primary, allow_pilot=True)
            except ValueError as error:
                report[uid] = {"name":name,"held":str(error)}
                continue
            revision = record["revision"] if record else 0
            db.execute("INSERT OR REPLACE INTO training_records VALUES (?,?,?,?,?,?,?,?)",
                       (guild,uid,name,json.dumps(sorted(certified)),json.dumps(sorted(primary)),revision+1,str(actor),stamp))
            db.execute("UPDATE legacy_training_imports SET role_state='reconciled' WHERE guild=? AND member=?", (guild,uid))
            report[uid] = {"name":name,"before":sorted(old),"primaries":sorted(primary),"revision":revision}
        else:
            continue
        policy.audit(db,actor,uid,"discord-role-sync",json.dumps(report[uid]))
    return report


def role_sync(db, google, guild, members, actor, confirm, reserve=False, protected=()):
    import sqlite3
    from contextlib import closing

    key = (str(guild),str(actor))
    previous = db.execute("SELECT utc FROM personnel_sheet_previews WHERE guild=? AND actor=?", key).fetchone()
    stamp = previous[0] if confirm and previous else policy.now()
    # Project the exact post-sync cells without holding a live write lock over Google reads.
    with closing(sqlite3.connect(":memory:")) as copy:
        db.backup(copy)
        report = reconcile_roles(copy,guild,members,actor,stamp,reserve,protected)
        plans = prepare(copy,google,guild,members)
    snapshot = [*plans, {"discord_roles":report}]
    if not confirm:
        remember_preview(db,guild,actor,snapshot,stamp)
        return plans,report
    require_preview(db,guild,actor,snapshot)

    def commit_roles():
        db.execute("BEGIN IMMEDIATE")
        if reconcile_roles(db,guild,members,actor,stamp,reserve,protected) != report:
            raise ValueError("Discord reconciliation changed. Preview again.")

    result = apply(db,google,plans,True,reconcile=commit_roles)
    held = sum("held" in row for row in report.values())
    return f"{result} Discord role corrections: {len(report)-held}; held for review: {held}."


def remember_preview(db,guild,actor,plans,stamp=None):
    with db:
        db.execute("INSERT OR REPLACE INTO personnel_sheet_previews VALUES (?,?,?,?)",(str(guild),str(actor),digest(plans),stamp or policy.now()))


def require_preview(db,guild,actor,plans):
    row = db.execute("SELECT digest,utc FROM personnel_sheet_previews WHERE guild=? AND actor=?",(str(guild),str(actor))).fetchone()
    if not row or row[0] != digest(plans) or dt.datetime.now(UTC)-dt.datetime.fromisoformat(row[1]) > dt.timedelta(minutes=15):
        raise ValueError("Run roster-sync without confirmation first and inspect its preview. Preview must be yours, unchanged and less than 15 minutes old.")


def read(google,cell_range):
    return get_json(google.session,BASE+SPREADSHEET_ID+"/values/"+quote(cell_range,safe=""),
                    {"valueRenderOption":"FORMULA"}).get("values",[])


def training_range(title, width=len(HEADERS), offset=0):
    return "'" + title.replace("'","''") + "'!A1:" + chr(64 + width) + str(1000 + offset)


def cell(values,row,col):
    return values[row-1][col-1] if len(values) >= row and len(values[row-1]) >= col else ""


def group(roles, clans=None):
    clans = policy.CLANS if clans is None else clans
    matches = [key for key,clan in clans.items() if clan["role"] in roles]
    if len(matches) > 1:
        raise ValueError("A member has multiple clan roles. Reconcile Discord roles before roster writes.")
    return matches[0] if matches else "freelancers"


RANK_ORDER = ("RM", "WC", *(rank["prefix"] for rank in reversed(promotions.RANKS)))


def member_order(name, identifier, roles=None, *, clan=False):
    name = name.strip()
    character = re.sub(r"^(?:\[[^]]+\]\s*)+", "", name).strip().casefold()
    leadership, rank = 2, len(RANK_ORDER)
    if roles is not None:
        prefix = re.match(r"^\[([^]]+)\]", name)
        prefix = prefix[1].upper() if prefix else ""
        if prefix not in promotions.PROTECTED_PREFIXES:
            prefix = next((item["prefix"] for item in reversed(promotions.RANKS)
                           if item["role"] in roles), prefix)
        if prefix in RANK_ORDER:
            rank = RANK_ORDER.index(prefix)
        if clan:
            leadership = 0 if policy.LEADER in roles else 1 if policy.SECOND in roles else 2
    return leadership, rank, character, str(identifier)


def roster_layout_ready():
    return {"acklay", "rook", "shyyyo"} <= policy.CLANS.keys() <= (GROUND_COLUMNS.keys() | {"shyyyo"})


def roster_cells(members,values):
    from reserve_preview import RESERVE_ROLE

    if not roster_layout_ready():
        raise ValueError("A new clan needs an explicit roster-section mapping before Sheet writes; no members will be omitted.")
    columns = {key: col for key,col in GROUND_COLUMNS.items() if key in policy.CLANS}
    headers = {(10,col):"Clan " + policy.CLANS[key]["name"] for key,col in columns.items()}
    headers.update({(34,2):"Flight Lead",(36,2):"Shyyyo Flight",(2,14):"Freelancers"})
    if any(cell(values,r,c) != value for (r,c),value in headers.items()):
        raise ValueError("Unit Roster layout changed. Header/section mappings need review; no cells changed.")
    if len({str(member["id"]) for member in members}) != len(members):
        raise ValueError("Duplicate Discord identities in roster snapshot.")
    members = [member for member in members if RESERVE_ROLE not in member["roles"]]
    slots = {key:[(r,col) for r in range(12,20)] for key,col in columns.items()}
    slots["freelancers"] = [(r,14) for r in range(4,45)]
    managed = [position for positions in slots.values() for position in positions]
    managed += [(35,2)] + [(r,2) for r in range(38,41)]
    normalize = lambda name: re.sub(r"^\[[^]]+\]\s*","",str(name)).strip().casefold()
    old_names = {normalize(cell(values,r,c)) for r,c in managed if cell(values,r,c)}
    for member in members:
        if not member["bot"] and policy.HOUSE not in member["roles"] and normalize(member["name"]) in old_names:
            raise ValueError(f"{member['name']} is still in Discord but lacks House Karr. Reconcile their roles; missing House Karr alone is not a departure.")
    for clan in policy.CLANS.values():
        if sum(clan["role"] in member["roles"] for member in members) > clan["limit"]:
            raise ValueError(f"{clan['name']} exceeds its capacity. Roster was not truncated or overwritten.")
    buckets = {key:[] for key in [*policy.CLANS,"freelancers"]}
    leadership = {}
    for member in members:
        if member["bot"] or policy.HOUSE not in member["roles"]:
            continue
        destination = group(member["roles"])
        leader = "wc" if WC in member["roles"] else "rm" if RM in member["roles"] else None
        if leader:
            if leader in leadership:
                raise ValueError("Multiple members hold a protected leadership role; review before roster writes.")
            leadership[leader] = member["name"]
        else:
            if destination == 'freelancers':
                ranks = [rank for rank in promotions.RANKS if rank['role'] in member['roles']]
                if len(ranks) > 1:
                    raise ValueError('Freelancer has conflicting rank roles; reconcile Discord before writing the roster.')
                member = dict(member, rank_order=-ranks[0]['ops'] if ranks else 1)
                if ranks:
                    character = re.sub(r'^\s*\[[^\]]+\]\s*', '', member['name']).strip()
                    member['name'] = f"[{ranks[0]['prefix']}] {character}"
            buckets[destination].append(member)
    for key, entries in buckets.items():
        if key == 'freelancers':
            entries.sort(key=lambda entry:(entry['rank_order'],normalize(entry['name']),str(entry['id'])))
        else:
            entries.sort(key=lambda entry:member_order(entry["name"],entry["id"],entry["roles"],clan=True))
    flight = buckets["shyyyo"]
    flight_leaders = [entry for entry in flight if policy.LEADER in entry["roles"]]
    if len(flight_leaders) > 1:
        raise ValueError("Flight Lead cell requires one Shyyyo leader; reconcile duplicate leaders.")
    flight_others = [entry for entry in flight if entry not in flight_leaders]
    if len(flight_others) > 3:
        raise ValueError("Shyyyo has three member rows plus its Flight Lead row. Assign the leader or approve a layout expansion before writing.")
    desired = {}
    for key,positions in slots.items():
        entries = buckets[key]
        if len(entries) > len(positions):
            raise ValueError(f"{key} needs more roster cells; no names were dropped.")
        desired.update({position:entries[i]["name"] if i < len(entries) else "" for i,position in enumerate(positions)})
    desired[(35,2)] = flight_leaders[0]["name"] if flight_leaders else ""
    desired.update({(r,2):flight_others[i]["name"] if i < len(flight_others) else "" for i,r in enumerate(range(38,41))})
    # Preserve the existing leadership labels if the complete roster has no replacement.
    desired[(7,7)] = leadership.get("wc",cell(values,7,7))
    desired[(9,7)] = leadership.get("rm",cell(values,9,7))
    return desired


def roster_plan(google,members):
    values = read(google,"'Unit Roster'!A1:Q47")
    desired = roster_cells(members,values)
    before = {f"{r},{c}":cell(values,r,c) for r,c in desired}
    after = {f"{r},{c}":value for (r,c),value in desired.items()}
    if any(isinstance(value,str) and value.startswith("=") for value in before.values()):
        raise ValueError("A managed roster cell contains a formula; staff must review it before adoption.")
    requests = [{"updateCells":{"start":{"sheetId":ROSTER_ID,"rowIndex":r-1,"columnIndex":c-1},
                "rows":[{"values":[{"userEnteredValue":{"stringValue":value}}]}],"fields":"userEnteredValue"}}
                for (r,c),value in desired.items() if value != cell(values,r,c)]
    return {"kind":"roster","before":before,"after":after,"requests":requests,"legacy_header_cell":cell(values,37,2)}


def tracker_timestamp(value):
    if not isinstance(value, str) or "T" not in value:
        return value
    try:
        stamp = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return value
    if stamp.tzinfo is not None:
        stamp = stamp.astimezone(dt.timezone.utc).replace(tzinfo=None)
    return stamp.isoformat(timespec="seconds")


def training_plan(db,google,guild,members,tab_exists,tab_title=TRAINING_TITLE,*,archived=False):
    from reserve_preview import RESERVE_ROLE

    by_id = {str(member["id"]):member for member in members}
    reservists = {uid for uid, member in by_id.items() if RESERVE_ROLE in member["roles"]}
    clans = policy.CLANS
    clan_order = ["acklay", "rook", *(key for key in clans if key not in {"acklay","rook","shyyyo"}),
                  "shyyyo", "freelancers"]
    sheet_id = TRAINING_ARCHIVE_ID if archived else TRAINING_ID
    kind = "training-archive" if archived else "training"
    rows = [HEADERS]
    formats = []
    records = db.execute("SELECT member,name,certified,primaries,trainer,updated,revision FROM training_records WHERE guild=?",(str(guild),)).fetchall()
    records = [record for record in records if (record[0] not in by_id or record[0] in reservists) == archived]
    def sort_key(record):
        member = by_id.get(record[0])
        name = member["name"] if member else record[1]
        clan = None if archived else group(member["roles"], clans)
        bucket = 1 if record[0] in reservists else 0 if archived else clan_order.index(clan)
        return (bucket, *member_order(name,record[0],None if archived else member["roles"],clan=clan in clans))
    records.sort(key=sort_key)
    legacy = {member:state for member,state in db.execute("SELECT member,role_state FROM legacy_training_imports WHERE guild=?",(str(guild),))}
    for identifier,name,certs,primaries,trainer,updated,revision in records:
        certs,primaries = tracker_specs(set(json.loads(certs))),tracker_specs(set(json.loads(primaries)))
        member = by_id.get(identifier)
        if identifier in reservists:
            label = "Reserve"
        elif member:
            clan = group(member["roles"], clans)
            label = clans[clan]["name"] if clan in clans else "Freelancers"
        else:
            label = "Not in Discord"
        trainer_name = by_id[trainer]["name"] if trainer in by_id else "Former/unavailable trainer"
        if identifier in legacy and revision == 1:
            trainer_name = "Legacy import; original trainer unknown"
        rows.append([member["name"] if member else name,label,sum(TRACKER_SPECS[key][1] for key in primaries)] +
                    ["X" if key in certs else "" for key in SPECS] + [trainer_name,tracker_timestamp(updated)])
        formats.append(["primary" if key in primaries else "certified" if key in certs else "" for key in SPECS])
    if len(rows) > 1000:
        raise ValueError("Training tracker exceeds its safe capacity.")
    before = read(google,training_range(tab_title)) if tab_exists else []
    offset = 0
    if not archived and before and before[0][:1] == [GUIDE_TITLE]:
        offset = GUIDE_ROWS
        if len(before) >= 1000:
            before = read(google, training_range(tab_title, offset=offset))
        before = tracker_records(before)
    if before and before[0][-1:] == ["Last trainer"]:
        # Include the timestamp column when reading the previous 21-column layout.
        before = read(google,training_range(tab_title, len(OLD_HEADERS)))
    existing_headers = [{"SUAS": "Droidsmith", "Rifleman": "Standard Equipment"}.get(name, name) for name in before[0]] if before else []
    if tab_exists and existing_headers not in (HEADERS, OLD_HEADERS, LEGACY_HEADERS, PRE_TECH_HEADERS):
        raise ValueError("Managed specialization tracker headers differ; no legacy or unknown tab will be overwritten.")
    requests = [] if tab_exists else [{"addSheet":{"properties":{"sheetId":sheet_id,"title":tab_title,
        "gridProperties":{"rowCount":1000,"columnCount":len(HEADERS),"frozenRowCount":1,"frozenColumnCount":1,"hideGridlines":True}}}}]
    if offset:
        for row, col, text in guide_cells():
            requests.append({"updateCells": {
                "start": {"sheetId": sheet_id, "rowIndex": row, "columnIndex": col},
                "rows": [{"values": [{"userEnteredValue": {"stringValue": text}}]}],
                "fields": "userEnteredValue"}})
    native_rows = []
    for index,row in enumerate(rows):
        if offset and index == 0:
            row = tracker_headers()
        cells = []
        for col,value in enumerate(row):
            fmt = {"textFormat":{"fontFamily":"Arial","fontSize":10},"verticalAlignment":"MIDDLE","wrapStrategy":"WRAP"}
            if index == 0:
                fmt.update(backgroundColor={"red":.26,"green":.26,"blue":.26},textFormat={"fontFamily":"Arial","fontSize":10,"bold":True,"foregroundColor":{"red":1,"green":1,"blue":1}},wrapStrategy="WRAP")
            elif 3 <= col < SPEC_END:
                fmt["horizontalAlignment"] = "CENTER"
                mark = formats[index-1][col-3]
                if mark:
                    fmt["textFormat"]["bold"] = True
                    fmt["backgroundColor"] = {"red":1,"green":.9,"blue":.3} if mark == "primary" else {"red":.72,"green":.9,"blue":.68}
            item = {"userEnteredValue":{"numberValue":value} if isinstance(value,int) else {"stringValue":value},"userEnteredFormat":fmt}
            if offset:
                line = {"style":"SOLID", "color":{"red":98/255,"green":84/255,"blue":57/255}}
                fmt["borders"] = dict.fromkeys(("top","bottom","left","right"), line)
                if not index:
                    fmt["backgroundColor"] = dict.fromkeys(("red","green","blue"), 7/255)
                    fmt["textFormat"]["foregroundColor"] = {"red":243/255,"green":197/255,"blue":77/255}
                    fmt["horizontalAlignment"] = "CENTER"
                else:
                    highlighted = "backgroundColor" in fmt or (col == 2 and value > 10)
                    fmt["textFormat"]["foregroundColor"] = (
                        dict.fromkeys(("red","green","blue"), 16/255) if highlighted else
                        {"red":245/255,"green":243/255,"blue":237/255})
                    fmt.setdefault("backgroundColor", dict.fromkeys(("red","green","blue"), (37 if index % 2 else 48)/255))
                    if col == 2:
                        fmt["horizontalAlignment"] = "CENTER"
            if index and col == 2 and value > 10:
                item["note"] = "Historical primary marks exceed 10 points. Preserved for review; not granted to Discord by import."
                item["userEnteredFormat"]["backgroundColor"] = {"red":1,"green":.65,"blue":.65}
            if 3 <= col < SPEC_END:
                item["note"] = "Primary (yellow)" if index and formats[index-1][col-3] == "primary" else "Certified (green)" if index and formats[index-1][col-3] else f"Primary cost: {TRACKER_SPECS[SPECS[col-3]][1]}"
            cells.append(item)
        native_rows.append({"values":cells})
    requests += [{"updateCells":{"range":{"sheetId":sheet_id,"startRowIndex":offset,"endRowIndex":1000+offset,"startColumnIndex":0,"endColumnIndex":max(len(HEADERS),len(existing_headers))},
                   "rows":native_rows,"fields":"userEnteredValue,userEnteredFormat,note"}}]
    if not tab_exists or before[0] != HEADERS:
        for begin,end,width in [(0,1,240),(1,2,120),(2,3,90),(3,SPEC_END,125),(SPEC_END,len(HEADERS),230)]:
            requests.append({"updateDimensionProperties":{"range":{"sheetId":sheet_id,"dimension":"COLUMNS","startIndex":begin,"endIndex":end},"properties":{"pixelSize":width},"fields":"pixelSize"}})
        requests.append({"updateDimensionProperties":{"range":{"sheetId":sheet_id,"dimension":"ROWS","startIndex":0,"endIndex":1},"properties":{"pixelSize":52},"fields":"pixelSize"}})
    if len(rows) > 1:
        requests.append({"updateDimensionProperties":{"range":{"sheetId":sheet_id,"dimension":"ROWS","startIndex":1+offset,"endIndex":len(rows)+offset},"properties":{"pixelSize":36},"fields":"pixelSize"}})
    return {"kind":kind,"before":before,"after":rows,"requests":requests,"tab_title":tab_title,"guide_rows":offset}


def prepare(db,google,guild,members):
    metadata = get_json(google.session,BASE+SPREADSHEET_ID,{"fields":"sheets(properties(sheetId,title,gridProperties),merges)"})
    tabs = {sheet["properties"]["sheetId"]:sheet["properties"] for sheet in metadata["sheets"]}
    roster = tabs.get(ROSTER_ID)
    if not roster or roster["title"] != "Unit Roster" or roster["gridProperties"]["rowCount"] < 47:
        raise ValueError("Unit Roster identity/layout needs review.")
    training = tabs.get(TRAINING_ID)
    if not training and any(tab["title"] == TRAINING_TITLE for tab in tabs.values()):
        raise ValueError("Specialization Tracker exists under an unexpected ID; it will not be adopted or overwritten.")
    archive = tabs.get(TRAINING_ARCHIVE_ID)
    if not archive and any(tab["title"] == TRAINING_ARCHIVE_TITLE for tab in tabs.values()):
        raise ValueError("Archived Specializations exists under an unexpected ID; it will not be overwritten.")
    plans = []
    if roster_layout_ready():
        plans.append(roster_plan(google,members))
    roster_request = plans[0] if plans else {"after":{}}
    merges = next(sheet.get("merges",[]) for sheet in metadata["sheets"] if sheet["properties"]["sheetId"] == ROSTER_ID)
    roster_request["legacy_header_merged"] = any(merge.get("startRowIndex",0) == 35 and merge.get("endRowIndex",0) >= 37 and
        merge.get("startColumnIndex",0) == 1 and merge.get("endColumnIndex",0) >= 2 for merge in merges)
    for coordinate in roster_request["after"]:
        row,col = (int(value)-1 for value in coordinate.split(","))
        for merge in merges:
            if merge.get("startRowIndex",0) <= row < merge["endRowIndex"] and merge.get("startColumnIndex",0) <= col < merge["endColumnIndex"]:
                if (row,col) != (merge.get("startRowIndex",0),merge.get("startColumnIndex",0)):
                    raise ValueError(f"Roster target {coordinate} is inside a merged heading/non-anchor cell. Review layout; no write performed.")
    return [*plans,
            training_plan(db,google,guild,members,bool(training),training["title"] if training else TRAINING_TITLE),
            training_plan(db,google,guild,members,bool(archive),archive["title"] if archive else TRAINING_ARCHIVE_TITLE,archived=True)]


def legacy_header_recovery(plan,previous):
    old = previous["after"]
    return (plan["kind"] == "roster" and plan.get("legacy_header_merged") is True and
            plan.get("legacy_header_cell") == "" and bool(old.get("37,2")) and
            "37,2" not in plan["before"] and plan["before"] == {key:value for key,value in old.items() if key != "37,2"})


def equipment_column_removed(plan, previous):
    old = previous["after"]
    if plan["kind"] != "training" or not old or old[0] != OLD_HEADERS:
        return False
    return plan["before"] == [row[:EQUIPMENT_INDEX] + row[EQUIPMENT_INDEX+1:] for row in old]


def validate_receipts(db,plans,initialize=False,*,reconcile=None):
    for plan in plans:
        old = db.execute("SELECT state,payload FROM personnel_sheet_state WHERE kind=?",(plan["kind"],)).fetchone()
        if not old and not initialize:
            raise ValueError("Roster/training Sheet writes need first-run preview and explicit roster-sync confirmation.")
        if old:
            previous = json.loads(old[1])
            # Accept the one-time display migration only if every other cell matches.
            if plan["kind"] == "training" and old[0] == "complete" and previous["after"]:
                prior = previous["after"]
                shortened = [prior[0]] + [row[:-1] + [tracker_timestamp(row[-1])] for row in prior[1:]]
                if plan["before"] == shortened:
                    previous["after"] = shortened
            if plan["kind"] == "roster" and old[0] == "complete" and "kell" in policy.CLANS:
                # A pre-Kell receipt omitted H12:H19. Only adopt the eight empty seats.
                seats = {f"{row},{GROUND_COLUMNS['kell']}":"" for row in range(12,20)}
                if not seats.keys() & previous["after"].keys() and plan["before"] == {**previous["after"], **seats}:
                    previous["after"] = {**previous["after"], **seats}
            recovery = legacy_header_recovery(plan,previous)
            if recovery and not initialize:
                raise ValueError("Shyyyo header correction requires a fresh roster-sync preview and explicit confirmation.")
            if old[0] != "complete" and plan["before"] != previous["after"] and not recovery:
                raise ValueError("Earlier Sheet result is uncertain; inspect its receipt before retrying.")
            reviewed = reconcile is not None and initialize and plan["kind"] in {"roster","training"}
            if (old[0] == "complete" and plan["before"] != previous["after"] and not recovery
                    and not reviewed and not equipment_column_removed(plan,previous)):
                raise ValueError("Managed Sheet cells were manually changed; reconcile before overwriting.")


def apply(db,google,plans,initialize=False,*,reconcile=None):
    if not google.writable:
        raise ValueError("Sheet writes disabled.")
    validate_receipts(db,plans,initialize,reconcile=reconcile)
    # Both plans are validated before either one is written.
    requests = [request for plan in plans for request in plan["requests"]]
    # Google rejects an empty batchUpdate; the freshly read cells already verify this no-op.
    if not requests and all(plan['before'] == plan['after'] for plan in plans):
        with db:
            if reconcile:
                reconcile()
            for plan in plans:
                db.execute("INSERT OR REPLACE INTO personnel_sheet_state VALUES (?,'complete',?)",
                    (plan['kind'], json.dumps(plan)))
        return 'Unit Roster already current; no Google write needed.'
    with db:
        if reconcile:
            reconcile()
        for plan in plans:
            db.execute("INSERT OR REPLACE INTO personnel_sheet_state VALUES (?,'sending',?)",(plan["kind"],json.dumps(plan)))
    try:
        response = google.session.post(BASE+SPREADSHEET_ID+":batchUpdate",json={"requests":requests},timeout=30,allow_redirects=False)
        if response.status_code != 200:
            raise ValueError("Personnel Sheet write failed; inspect receipts before retrying.")
        for plan in plans:
            if plan["kind"] == "roster":
                values = read(google,"'Unit Roster'!A1:Q47")
                actual = {key:cell(values,*map(int,key.split(","))) for key in plan["after"]}
            else:
                actual = read(google,training_range(plan.get("tab_title",TRAINING_TITLE), offset=plan.get("guide_rows",0)))
                if plan.get("guide_rows"):
                    if any(cell(actual,r+1,c+1) != text for r,c,text in guide_cells()) or actual[GUIDE_ROWS] != tracker_headers():
                        raise ValueError("Specialization guide read-back differs.")
                    actual = tracker_records(actual)
            if actual != plan["after"]:
                if plan["kind"] == "roster":
                    changed = [key for key,value in plan["after"].items() if actual.get(key) != value]
                    raise ValueError(f"Unit Roster read-back differs at row,column {', '.join(changed[:5])}. Inspect receipts before retrying.")
                raise ValueError("Specialization tracker read-back differs. Inspect receipts before retrying.")
    except BaseException:
        with db:
            db.execute("UPDATE personnel_sheet_state SET state='uncertain' WHERE state='sending'")
        raise
    with db:
        for plan in plans:
            db.execute("UPDATE personnel_sheet_state SET state='complete' WHERE kind=?",(plan["kind"],))
    if not any(plan["kind"] == "roster" for plan in plans):
        return "Specialization tracker and archive verified. Unit Roster left untouched pending clan layout mapping."
    return "Personnel Sheet sync verified. Attendance backend, legacy Specializations and radio frequencies untouched."
