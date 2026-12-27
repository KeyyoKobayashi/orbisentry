import tempfile
import unittest
from pathlib import Path
from history import HistoryStore

class ContainerEventTests(unittest.TestCase):
    def test_transitions_and_unavailable(self):
        with tempfile.TemporaryDirectory() as directory:
            store = HistoryStore(Path(directory) / "test.sqlite3")
            store.initialize()
            def snapshot(state, status):
                return {"available":True,"containers":[{"id":"abc","name":"example","state":state,"status":status}]}
            store.record_containers(snapshot("running", "Up (healthy)"), 1)
            store.record_containers({"available":False,"containers":[]}, 2)
            self.assertEqual(store.events(), [])
            store.record_containers(snapshot("exited", "Exited"), 3)
            store.record_containers(snapshot("running", "Up (unhealthy)"), 4)
            store.record_containers(snapshot("running", "Up (healthy)"), 5)
            self.assertEqual(len(store.events()), 4)
            self.assertFalse(store.events()[0].active)
