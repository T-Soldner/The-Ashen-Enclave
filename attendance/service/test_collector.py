import tempfile
import unittest
from pathlib import Path
from collector import connect, ingest, parse

UID = "76561198000000001"
LINE = f'12:00:00 "TAE_ATTENDANCE_V1|session-a|1|2026,10,31,18,0,0,0|PRESENCE|{UID}|END"\n'


class CollectorTests(unittest.TestCase):
    def test_identity_preserves_vr_exclusion_across_polls(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "test.rpt"
            db = connect(Path(root) / "attendance.sqlite3")
            try:
                path.write_text("Mission file: Ashen Enclave Training Simulation\nMission world: VR\n"
                                f'"TAE_IDENTITY_V1|{UID}|69,100|END"\n' + LINE)
                self.assertEqual(ingest(db,path), 0)
                self.assertEqual(db.execute("SELECT * FROM observed_players").fetchone()[1], "Ed")
                with path.open("a") as stream:
                    stream.write(LINE.replace("|1|","|2|"))
                self.assertEqual(ingest(db,path), 0)
            finally:
                db.close()

    def test_training_excluded_across_polls_upgrade_and_mission_change(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "server.rpt"
            db = connect(Path(root) / "attendance.sqlite3")
            self.addCleanup(db.close)
            header = ("18:29:28 Starting mission:\n"
                      "18:29:28  Mission file: Ashen%20Enclave%20Training%20Simulation (__CUR_MP)\n"
                      "18:29:28  Mission world: VR\n"
                      "18:29:28  Mission directory: mpmissions\\__CUR_MP.VR\\\n")
            path.write_bytes(header.encode())
            self.assertEqual(ingest(db, path), 0)
            for seq in range(1, 4):
                if seq == 2:
                    db.execute("DELETE FROM rpt_missions")
                    db.commit()
                with path.open("ab") as out:
                    out.write(LINE.replace("|1|",f"|{seq}|").encode())
                self.assertEqual(ingest(db, path), 0)
            with path.open("ab") as out:
                out.write(header.replace("Simulation","Simulation%20II").encode())
                out.write(LINE.replace("session-a","session-b").encode())
            self.assertEqual(ingest(db, path), 1)
            self.assertEqual(db.execute("SELECT session FROM events").fetchall(), [("session-b",)])
            db.close()

    def test_decoded_training_name_is_vr_only(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "server.rpt"
            db = connect(Path(root) / "attendance.sqlite3")
            try:
                header = "Mission file: Ashen Enclave Training Simulation\nMission world: VR\n"
                path.write_bytes((header + LINE + header.replace("VR","Altis") +
                                  LINE.replace("session-a","session-b")).encode())
                self.assertEqual(ingest(db,path), 1)
                self.assertEqual(db.execute("SELECT session FROM events").fetchall(), [("session-b",)])
            finally:
                db.close()

    def test_identity_and_timestamp(self):
        event = parse(LINE)
        self.assertIn(UID, event[4])
        self.assertEqual(event[2], "2026-10-31T18:00:00+00:00")

    def test_ignore_and_reject(self):
        self.assertIsNone(parse("normal RPT line"))
        self.assertIsNone(parse('12:00:00 Player TAE_ATTENDANCE_V1|bad connected'))
        self.assertIsNone(parse('12:00:00 "Chat: TAE_ATTENDANCE_V1|bad"'))
        with self.assertRaises(ValueError):
            parse(LINE.replace(UID, "HC123"))

    def test_resume_partial_duplicate_and_truncation(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "server.rpt"
            db = connect(Path(root) / "attendance.sqlite3")
            try:
                path.write_bytes(LINE.encode())
                self.assertEqual(ingest(db, path), 1)
                self.assertEqual(ingest(db, path), 0)
                second = LINE.replace("|1|", "|2|")
                with path.open("ab") as stream:
                    stream.write(second[:-1].encode())
                self.assertEqual(ingest(db, path), 0)
                with path.open("ab") as stream:
                    stream.write(b"\n")
                self.assertEqual(ingest(db, path), 1)
                path.write_bytes(LINE.encode())
                self.assertEqual(ingest(db, path), 0)
                self.assertEqual(db.execute("SELECT count(*) FROM events").fetchone()[0], 2)
            finally:
                db.close()

    def test_malformed_is_preserved_without_stopping_import(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "server.rpt"
            path.write_bytes((LINE + LINE.replace("|1|", "|2|").replace(UID, "bad") + LINE.replace("|1|", "|3|")).encode())
            db = connect(Path(root) / "attendance.sqlite3")
            try:
                self.assertEqual(ingest(db, path), 2)
                self.assertEqual(db.execute("SELECT count(*) FROM rejected_events").fetchone()[0], 1)
                self.assertEqual(ingest(db, path), 0)
                self.assertEqual(db.execute("SELECT count(*) FROM events").fetchone()[0], 2)
            finally:
                db.close()


if __name__ == "__main__":
    unittest.main()
