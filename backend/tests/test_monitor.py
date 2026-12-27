import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import monitor

class ReleaseTests(unittest.TestCase):
    def release(self, text):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "os-release"
            p.write_text(text, encoding="utf-8")
            return monitor.read_release(p)
    def test_ubuntu(self):
        self.assertEqual(self.release('ID=ubuntu\nNAME="Ubuntu"\n')["NAME"], "Ubuntu")
    def test_kali(self):
        self.assertEqual(self.release('ID=kali\nPRETTY_NAME="Kali GNU/Linux Rolling"')["ID"], "kali")
    def test_unknown_and_invalid(self):
        self.assertEqual(self.release("ID=example\nBROKEN='"), {"ID": "example"})
    def test_missing(self):
        self.assertEqual(monitor.read_release(Path("missing-os-release-file")), {})
    def test_kernel_separate(self):
        data = monitor.os_identity()
        self.assertIn("kernel", data)
        self.assertIn("id", data)
    def test_no_docker(self):
        with patch("monitor.shutil.which", return_value=None):
            self.assertFalse(monitor.docker_containers()["available"])

if __name__ == "__main__":
    unittest.main()
