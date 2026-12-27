import json
import unittest
from unittest.mock import patch
from types import SimpleNamespace
import monitor

class ServiceTests(unittest.TestCase):
    def test_unavailable_off_linux(self):
        with patch("monitor.platform.system", return_value="Windows"):
            self.assertFalse(monitor.services()["available"])
    def test_inventory(self):
        units = [{"unit":"example.service","description":"Example","active":"active","sub":"running"}]
        files = [{"unit_file":"example.service","state":"enabled"}]
        with patch("monitor.platform.system", return_value="Linux"), \
             patch("monitor.shutil.which", return_value="/usr/bin/systemctl"), \
             patch("monitor._services_cache", None), \
             patch("monitor.subprocess.run", side_effect=[
                 SimpleNamespace(stdout=json.dumps(units)), SimpleNamespace(stdout=json.dumps(files))]):
            result = monitor.services()
            self.assertEqual(result["services"][0]["startup"], "enabled")
