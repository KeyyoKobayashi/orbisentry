import tempfile
import time
import unittest
from pathlib import Path
from history import HistoryStore, Thresholds

class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = HistoryStore(Path(self.tmp.name) / "history.sqlite3")
        self.store.initialize()
    def tearDown(self):
        self.tmp.cleanup()
    def sample(self, cpu, offset=0, temp=None):
        return {"timestamp":time.time()+offset, "cpu":{"percent":cpu,"temperature":temp},
                "memory":{"percent":40}, "disks":[{"percent":50}]}
    def test_threshold_persistence(self):
        self.store.set_thresholds(Thresholds(cpu=70))
        self.assertEqual(self.store.thresholds().cpu, 70)
    def test_transitions_only(self):
        self.store.record(self.sample(90,-30))
        self.store.record(self.sample(91,-20))
        self.store.record(self.sample(30,-10))
        events = self.store.events()
        self.assertEqual(len(events), 2)
        self.assertFalse(events[0].active)
        self.assertTrue(events[1].active)
        self.assertEqual(len(self.store.history(3600)), 3)
    def test_missing_sensor_no_alert(self):
        self.store.record(self.sample(10, temp=None))
        self.assertEqual(self.store.events(), [])
        self.assertIsNone(self.store.history(3600)[0].temperature)
    def test_retention(self):
        self.store.record(self.sample(10, -8*86400))
        self.store.record(self.sample(10))
        self.assertEqual(len(self.store.history(168*3600)), 1)
