import sqlite3
import json
from pathlib import Path
import tempfile
from unittest.mock import patch
import unittest

from export_specializations import export, publish_snapshot


class ExportTests(unittest.TestCase):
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
            with patch("export_specializations.os.replace",side_effect=PermissionError):
                with self.assertRaises(PermissionError):
                    publish_snapshot(dbfile,42,directory)
            self.assertEqual(out.read_bytes(),original)
            self.assertTrue(publish_snapshot(dbfile,42,directory))
