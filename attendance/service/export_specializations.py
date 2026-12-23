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

from clan_training import PILOTS, SPECIALIZATIONS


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
    costs["pilot"] = 9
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
        if not primary <= trained or sum(costs[key] for key in primary) > 9:
            print(f"Invalid primary selection for Steam ID ending {uid[-4:]}; using Rifleman.",file=sys.stderr)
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


def publish_snapshot(database, guild, directory):
    """Write data, never executable SQF. Replace only complete changed snapshots."""
    destination = directory / "personnel.txt"
    mapping = database.with_name("join_wearables.json")
    wearables = read_wearables(mapping) if mapping.exists() else None
    with closing(sqlite3.connect(database.resolve().as_uri()+"?mode=ro",uri=True)) as db:
        rows = personnel(db,guild,wearables)
    payload = json.dumps(["TAE1",len(rows),rows,"END"],separators=(",",":")).encode("ascii")
    directory.mkdir(parents=True,exist_ok=True)
    if destination.exists() and destination.read_bytes() == payload:
        return False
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
        os.replace(temp,destination)
    finally:
        temp.unlink(missing_ok=True)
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
