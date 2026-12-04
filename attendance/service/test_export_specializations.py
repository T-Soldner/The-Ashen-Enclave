import sqlite3
import unittest

from export_specializations import export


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
                    ('42','2','["dropship","starfighter","communications"]','["dropship","starfighter","communications"]'),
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
