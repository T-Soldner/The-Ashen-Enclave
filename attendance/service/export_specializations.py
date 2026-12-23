"""Emit a server-only Arma addon config from approved training assignments."""
import argparse
import os
import sys
import tempfile
from contextlib import closing
import json
from pathlib import Path
import re
import sqlite3

from clan_training import CLANS, PILOTS, SPECIALIZATIONS, FREELANCER


def gear_roles(roles):
    from promotions import RANKS, PROTECTED_ROLE_IDS
    from reserve_preview import RESERVE_ROLE
    ranks = [r["prefix"].lower() for r in RANKS if r["role"] in roles]
    if RESERVE_ROLE in roles:
        return "fd", ""
    rank = "mv" if roles & PROTECTED_ROLE_IDS else ranks[0] if len(ranks) == 1 else "fd"
    # Old cache entries also used fd for unknown ranks. Only a fresh, explicit
    # Foundling role may authorize replacing the player's complete loadout.
    if rank == "fd" and ranks == ["fd"]:
        rank = "confirmed_fd"
    clans = [key for key, clan in CLANS.items() if clan["role"] in roles]
    return rank, clans[0] if len(clans) == 1 and FREELANCER not in roles else ""


def cache_gear_roles(database, guild, members):
    # The standalone mod updater reads the last Discord snapshot without a bot token.
    with closing(sqlite3.connect(database.resolve().as_uri()+"?mode=rw",uri=True)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS gear_roles (
            guild TEXT, member TEXT, rank TEXT, clan TEXT, PRIMARY KEY(guild,member))""")
        guild = str(guild)
        current = {m:(r,c) for m,r,c in db.execute(
            "SELECT member,rank,clan FROM gear_roles WHERE guild=?", (guild,))}
        if current != members:
            db.execute("DELETE FROM gear_roles WHERE guild=?", (guild,))
            db.executemany("INSERT INTO gear_roles VALUES (?,?,?,?)",
                           [(guild,member,*access) for member,access in members.items()])


def normalized(raw):
    keys = json.loads(raw)
    if not isinstance(keys, list) or not all(isinstance(k,str) for k in keys):
        raise ValueError("Invalid certification record.")
    keys = set(keys) - {"rifleman"}
    return (keys - PILOTS) | ({"pilot"} if keys & PILOTS else set())


def personnel(db, guild, wearables=None):
    wearables = {} if wearables is None else wearables
    if not isinstance(wearables, dict):
        raise ValueError("Join wearables must be a JSON object keyed by SteamID64.")
    for uid, pieces in wearables.items():
        if not re.fullmatch(r"[0-9]{17}", uid) or not isinstance(pieces, list) or len(pieces) != 3 or not all(
            isinstance(piece, str) and re.fullmatch(r"[A-Za-z0-9_]*", piece) for piece in pieces
        ) or not any(pieces):
            raise ValueError("Invalid join wearable entry; expected a SteamID64 and three classnames.")
    costs = {key:spec[1] for key,spec in SPECIALIZATIONS.items() if key not in PILOTS}
    costs["pilot"] = SPECIALIZATIONS["dropship"][1]
    rows = db.execute("""
        SELECT m.steam_id, t.primaries, t.certified FROM members m
        LEFT JOIN training_records t ON t.member=m.discord_id AND t.guild=?
        WHERE m.active=1 AND m.discord_id IS NOT NULL ORDER BY m.steam_id
    """, (str(guild),))
    result = []
    for uid, raw, trained_raw in rows:
        if not isinstance(uid,str) or not re.fullmatch(r"[0-9]{17}", uid):
            continue
        trained = normalized(trained_raw) & costs.keys() if trained_raw is not None else set()
        primary = normalized(raw) if raw is not None else set()
        if not primary <= trained or sum(costs[key] for key in primary) > 10:
            print(f"Invalid primary selection for Steam ID ending {uid[-4:]}; using Standard Equipment.",file=sys.stderr)
            primary = set()
        result.append([uid, sorted(primary), sorted(trained), wearables.get(uid,[])])
    return result


def export(db, guild, wearables=None):
    """Legacy generated PBO, using the same policy as the live reader."""
    entries, certifications, wearable_rows = [], [], []
    for uid, primary, trained, pieces in personnel(db,guild,wearables):
        for keys, target in ((primary,entries),(trained,certifications)):
            if keys:
                quoted = ",".join(json.dumps(k) for k in keys)
                target.append(f'        {{"{uid}",{{{quoted}}}}}')
        if pieces:
            wearable_rows.append("        {" + ",".join(json.dumps(v) for v in [uid,*pieces]) + "}")
    data = ",\n".join(entries)
    config = (
        'class CfgPatches { class TAE_SpecializationAssignments { '
        'requiredAddons[] = {"TAEObjects"}; units[] = {}; weapons[] = {}; }; };\n'
        "class CfgTAESpecializations {\n"
        "    assignments[] = {\n" + data + "\n    };\n"
        "    certifications[] = {\n" + ",\n".join(certifications) + "\n    };\n};\n"
    )
    if wearables is None:
        return config
    return config + ("class CfgTAEJoinWearables {\n    assignments[] = {\n" +
                     ",\n".join(wearable_rows) + "\n    };\n};\n")


def read_wearables(path):
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data,dict):
        raise ValueError("Invalid join wearables object.")
    return data


def snapshot_files(directory):
    files = {}
    for path in directory.glob("personnel*.txt"):
        match = re.fullmatch(r"personnel(?:-([1-9][0-9]*))?\.txt", path.name)
        if match and path.is_file() and not path.is_symlink():
            files[int(match[1] or 0)] = path
    return files


def prune_snapshots(directory, files, generation):
    # Empty checkpoints let SQF locate the newest block after a mission restart.
    # Publish them before deleting any links in the old consecutive sequence.
    for block in range(64, generation + 1, 64):
        marker = directory / f"tae-block-{block}.txt"
        if not marker.exists():
            marker.touch(exist_ok=False)
    for number in sorted(files, reverse=True)[2:]:
        try:
            files[number].unlink(missing_ok=True)
        except PermissionError:
            # Arma can retain handles until shutdown. Retry even on idle polls.
            continue


def publish_snapshot(database, guild, directory):
    """Publish complete, immutable snapshots; Arma can hold old files open."""
    files = snapshot_files(directory)
    generation = max(files, default=0)
    current = files.get(generation, directory / "personnel.txt")
    mapping = database.with_name("join_wearables.json")
    wearables = read_wearables(mapping) if mapping.exists() else None
    with closing(sqlite3.connect(database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        db.execute("BEGIN")
        rows = personnel(db,guild,wearables)
        if db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='gear_roles'").fetchone():
            access = {uid:(["fd",clan,True] if rank == "confirmed_fd" else [rank,clan])
                      for uid,rank,clan in db.execute("""
                SELECT m.steam_id,g.rank,g.clan FROM members m
                JOIN gear_roles g ON g.member=m.discord_id WHERE g.guild=? AND m.active=1
            """,(str(guild),))}
            for row in rows:
                row.append(access.get(row[0],["fd",""]))
    payload = json.dumps(["TAE1",len(rows),rows,"END"],separators=(",",":")).encode("ascii")
    directory.mkdir(parents=True,exist_ok=True)
    if files and current.read_bytes() == payload:
        prune_snapshots(directory, files, generation)
        return False
    if files:
        generation += 1
    destination = directory / f"personnel-{generation}.txt" if files else current
    with tempfile.NamedTemporaryFile(dir=directory,delete=False) as out:
        temp = Path(out.name)
        try:
            out.write(payload)
            out.flush()
            os.fsync(out.fileno())
        except BaseException:
            out.close()
            temp.unlink(missing_ok=True)
            raise
    try:
        # Never replace a concurrent publisher's generation.
        if os.name == "nt":
            os.rename(temp, destination)
        else:
            os.link(temp, destination)
    finally:
        temp.unlink(missing_ok=True)
    files[generation] = destination
    prune_snapshots(directory, files, generation)
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--guild-id", type=int, required=True)
    parser.add_argument("--wearables", type=Path, help="Private mapping JSON; defaults to join_wearables.json beside the database if present.")
    parser.add_argument("--personnel-dir",type=Path,help="Write the live personnel snapshot instead of config.cpp.")
    args = parser.parse_args()
    if args.personnel_dir:
        if args.wearables:
            parser.error("Use join_wearables.json beside the database for live snapshots.")
        publish_snapshot(args.db,args.guild_id,args.personnel_dir)
        raise SystemExit(0)
    wearable_path = args.wearables or args.db.with_name("join_wearables.json")
    wearables = read_wearables(wearable_path) if args.wearables or wearable_path.exists() else None
    if wearables is None and (args.wearables or wearable_path.exists()):
        raise ValueError("Join wearable mapping must be a JSON object, not null.")
    with sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True) as db:
        print(export(db, args.guild_id, wearables), end="")
