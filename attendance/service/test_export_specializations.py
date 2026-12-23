import sqlite3
import os
import json
from pathlib import Path
import tempfile
from unittest.mock import patch
import unittest

from export_specializations import export, publish_snapshot, gear_roles, cache_gear_roles


class ExportTests(unittest.TestCase):
    def test_discord_gear_access(self):
        from clan_training import CLANS, FREELANCER
        from promotions import RANKS, PROTECTED_ROLE_IDS
        from reserve_preview import RESERVE_ROLE
        roles = {RANKS[2]["role"], CLANS["acklay"]["role"]}
        self.assertEqual(gear_roles(roles), ("ma","acklay"))
        self.assertEqual(gear_roles(roles | {FREELANCER}), ("ma",""))
        self.assertEqual(gear_roles(roles | {CLANS["rook"]["role"]}), ("ma",""))
        self.assertEqual(gear_roles(roles | {RESERVE_ROLE}), ("fd",""))
        self.assertEqual(gear_roles(roles | {RANKS[1]["role"]})[0], "fd")
        self.assertEqual(gear_roles(PROTECTED_ROLE_IDS), ("mv",""))
        self.assertEqual(gear_roles(set()), ("fd",""))
        foundling = {RANKS[0]["role"], FREELANCER}
        self.assertEqual(gear_roles(foundling), ("confirmed_fd",""))
        self.assertEqual(gear_roles(foundling | {RESERVE_ROLE}), ("fd",""))
        self.assertEqual(gear_roles(foundling | {RANKS[1]["role"]}), ("fd",""))

    def test_exports_only_active_approved_primary_assignments(self):
        with sqlite3.connect(":memory:") as db:
            db.executescript("""
                CREATE TABLE members (steam_id TEXT, discord_id TEXT, active INTEGER);
                CREATE TABLE training_records (guild TEXT, member TEXT, primaries TEXT, certified TEXT);
                INSERT INTO members VALUES ('76561198000000001','1',1),
                    ('76561198000000002','2',1), ('76561198000000003','3',0),
                    ('76561198000000004','4',1);
                INSERT INTO training_records VALUES
                    ('42','1','["phoenix","marksman","communications","rifleman"]','["phoenix","marksman","communications","rifleman","sniper"]'),
                    ('42','2','["dropship","starfighter"]','["dropship","starfighter","communications"]'),
                    ('42','3','["medic"]','["medic"]'), ('43','4','["medic"]','["medic"]');
            """)
            result = export(db, 42)
            combined = export(db, 42, {"76561198000000001": ["", "", "tae_shogun_helmet"]})
            self.assertIn(result, combined)
            self.assertIn('{"76561198000000001","","","tae_shogun_helmet"}', combined)
            with self.assertRaises(ValueError):
                export(db, 42, {"76561198000000001": ["", "", 'bad"class']})
        self.assertIn('{"76561198000000001",{"communications","marksman","phoenix"}}', result)
        self.assertIn('{"76561198000000002",{"pilot"}}', result)
        self.assertIn('{"76561198000000001",{"communications","marksman","phoenix","sniper"}}', result)
        self.assertIn('{"76561198000000002",{"communications","pilot"}}', result)
        for value in ("rifleman", "76561198000000003", "76561198000000004", '"medic"'):
            self.assertNotIn(value, result)

    def test_server_snapshot(self):
        with tempfile.TemporaryDirectory() as root:
            directory = Path(root)
            dbfile = directory/"members.sqlite3"
            db = sqlite3.connect(dbfile)
            db.executescript("""
                CREATE TABLE members(steam_id,discord_id,active);
                CREATE TABLE training_records(guild,member,primaries,certified);
                INSERT INTO members VALUES ('76561198000000001','1',1),('76561198000000002','2',0),
                    ('76561198000000003','3',1),('76561198000000004','4',1);
                INSERT INTO training_records VALUES ('42','1','["dropship"]','["medic"]'),
                    ('42','4','["starfighter","medic"]','["medic","dropship"]');
            """)
            db.close()
            mapping = directory/"join_wearables.json"
            mapping.write_text(json.dumps({f"7656119800000000{i}":["","","helmet"] for i in (2,3)}))
            out = directory/"personnel.txt"
            self.assertTrue(publish_snapshot(dbfile,42,directory))
            original = out.read_bytes()
            self.assertEqual(json.loads(original),["TAE1",3,[
                ["76561198000000001",[],["medic"],[]],
                ["76561198000000003",[],[],["","","helmet"]],
                ["76561198000000004",[],["medic","pilot"],[]]],"END"])
            self.assertFalse(publish_snapshot(dbfile,42,directory))
            mapping.write_text("not JSON")
            with self.assertRaises(ValueError):
                publish_snapshot(dbfile,42,directory)
            mapping.write_text("{}")
            first = directory/"personnel-1.txt"
            with patch("export_specializations.os." + ("rename" if os.name == "nt" else "link"), side_effect=PermissionError):
                with self.assertRaises(PermissionError):
                    publish_snapshot(dbfile,42,directory)
            self.assertFalse(first.exists())
            with out.open("rb") as reader:
                self.assertTrue(publish_snapshot(dbfile,42,directory))
                self.assertEqual(reader.read(),original)
                self.assertEqual(json.loads(first.read_bytes())[2][1][3], [])
                self.assertFalse(publish_snapshot(dbfile,42,directory))
            cache_gear_roles(dbfile,42,{"1":("ma","rook")})
            self.assertTrue(publish_snapshot(dbfile,42,directory))
            self.assertEqual([row[4] for row in json.loads((directory/"personnel-2.txt").read_bytes())[2]],
                             [["ma","rook"],["fd",""],["fd",""]])
            cache_gear_roles(dbfile,42,{})
            self.assertTrue(publish_snapshot(dbfile,42,directory))
            self.assertEqual(json.loads((directory/"personnel-3.txt").read_bytes())[2][0][4], ["fd",""])
            self.assertFalse(first.exists())
            self.assertFalse(out.exists())
            unrelated = directory/"personnel-backup.txt"
            unrelated.write_text("keep")
            old = directory/"personnel-2.txt"
            with patch.object(Path,"unlink",autospec=True,side_effect=PermissionError):
                from export_specializations import prune_snapshots, snapshot_files
                out.write_bytes(original)
                prune_snapshots(directory,snapshot_files(directory),3)
            self.assertTrue(out.exists())
            self.assertFalse(publish_snapshot(dbfile,42,directory))
            self.assertFalse(out.exists())
            self.assertTrue(old.exists())
            (directory/"personnel-3.txt").rename(directory/"personnel-129.txt")
            cache_gear_roles(dbfile,42,{"1":("mv","rook")})
            self.assertTrue(publish_snapshot(dbfile,42,directory))
            self.assertEqual(set(snapshot_files(directory)), {129,130})
            for block in (64,128):
                self.assertEqual((directory/f"tae-block-{block}.txt").read_bytes(), b"")
            self.assertEqual(unrelated.read_text(),"keep")
            cache_gear_roles(dbfile,42,{"1":("confirmed_fd",""), "3":("fd","")})
            self.assertTrue(publish_snapshot(dbfile,42,directory))
            latest = snapshot_files(directory)[131]
            self.assertEqual([row[4] for row in json.loads(latest.read_bytes())[2]],
                             [["fd","",True],["fd",""],["fd",""]])
