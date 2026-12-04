"""Emit a server-only Arma addon config from approved training assignments."""
import argparse
import json
from pathlib import Path
import re
import sqlite3

from clan_training import PILOTS, SPECIALIZATIONS


def export(db, guild, wearables=None):
    rows = db.execute("""
        SELECT m.steam_id, t.primaries, t.certified FROM members m
        JOIN training_records t ON t.member=m.discord_id
        WHERE m.active=1 AND t.guild=? ORDER BY m.steam_id
    """, (str(guild),))
    entries = []
    certifications = []
    for uid, raw, trained_raw in rows:
        if not re.fullmatch(r"\d{17}", uid, re.ASCII):
            continue
        keys = set(json.loads(raw))
        trained = set(json.loads(trained_raw)) & SPECIALIZATIONS.keys()
        if trained & PILOTS:
            trained.difference_update(PILOTS)
            trained.add("pilot")
        trained.discard("rifleman")
        if trained:
            quoted = ",".join(f'"{key}"' for key in sorted(trained))
            certifications.append(f'        {{"{uid}",{{{quoted}}}}}')
        if not keys <= SPECIALIZATIONS.keys():
            continue
        if keys & PILOTS:
            keys = {"pilot"}
        else:
            keys.discard("rifleman")
            if sum(SPECIALIZATIONS[key][1] for key in keys) > 9:
                continue
        if keys:
            quoted = ",".join(f'"{key}"' for key in sorted(keys))
            entries.append(f'        {{"{uid}",{{{quoted}}}}}')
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
    if not isinstance(wearables, dict):
        raise ValueError("Join wearables must be a JSON object keyed by SteamID64.")
    wearable_rows = []
    for uid, pieces in sorted(wearables.items()):
        if not re.fullmatch(r"[0-9]{17}", uid) or not isinstance(pieces, list) or len(pieces) != 3 or not all(
            isinstance(piece, str) and re.fullmatch(r"[A-Za-z0-9_]*", piece) for piece in pieces
        ) or not any(pieces):
            raise ValueError("Invalid join wearable entry; expected a SteamID64 and three uniform, vest, helmet classnames.")
        wearable_rows.append("        {" + ",".join(json.dumps(value) for value in [uid, *pieces]) + "}")
    return config + ("class CfgTAEJoinWearables {\n    assignments[] = {\n" +
                     ",\n".join(wearable_rows) + "\n    };\n};\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--guild-id", type=int, required=True)
    parser.add_argument("--wearables", type=Path, help="Private mapping JSON; defaults to join_wearables.json beside the database if present.")
    args = parser.parse_args()
    wearable_path = args.wearables or args.db.with_name("join_wearables.json")
    wearables = json.loads(wearable_path.read_text(encoding="utf-8-sig")) if args.wearables or wearable_path.exists() else None
    if wearables is None and (args.wearables or wearable_path.exists()):
        raise ValueError("Join wearable mapping must be a JSON object, not null.")
    with sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True) as db:
        print(export(db, args.guild_id, wearables), end="")
