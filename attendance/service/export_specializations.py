"""Emit a server-only Arma addon config from approved training assignments."""
import argparse
import json
from pathlib import Path
import re
import sqlite3

from clan_training import PILOTS, SPECIALIZATIONS


def export(db, guild):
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
    return (
        'class CfgPatches { class TAE_SpecializationAssignments { '
        'requiredAddons[] = {"TAEObjects"}; units[] = {}; weapons[] = {}; }; };\n'
        "class CfgTAESpecializations {\n"
        "    assignments[] = {\n" + data + "\n    };\n"
        "    certifications[] = {\n" + ",\n".join(certifications) + "\n    };\n};\n"
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--guild-id", type=int, required=True)
    args = parser.parse_args()
    with sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True) as db:
        print(export(db, args.guild_id), end="")
