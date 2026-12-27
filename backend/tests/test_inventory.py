import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch
import inventory

class InventoryTests(unittest.TestCase):
    def test_health(self):
        self.assertEqual(inventory.health({"state":"running","status":"Up (unhealthy)"}), "unhealthy")
        self.assertEqual(inventory.health({"state":"running","status":"Up (healthy)"}), "healthy")
        self.assertEqual(inventory.health({"state":"running","status":"Up"}), "not reported")
        self.assertEqual(inventory.health({"state":"exited","status":"Exited"}), "not running")
    def test_registered_and_discovered(self):
        reg = inventory.Registration(id="test", name="Test", projects=["example"])
        items = [{"id":"1","name":"one","project":"example","state":"running","status":"Up (healthy)"},
                 {"id":"2","name":"two","project":None,"state":"exited","status":"Exited"}]
        with patch("inventory.services", return_value={"available":False,"services":[]}), \
             patch("inventory.processes", return_value=[]), \
             patch("inventory.registrations", return_value=([reg], None)), \
             patch("inventory.docker_containers", return_value={"available":True,"reason":None,"containers":items}):
            result = inventory.application_inventory()["applications"]
        self.assertEqual(len(result), 2)
        self.assertTrue(result[0]["registered"])
        self.assertEqual(result[0]["containers"][0]["health"], "healthy")
        self.assertFalse(result[1]["registered"])
    def test_missing_docker(self):
        with patch("inventory.shutil.which", return_value=None), patch("inventory._cache", None):
            self.assertFalse(inventory.docker_resources()["available"])
    def test_resource_rows(self):
        def run(args, **kwargs):
            return SimpleNamespace(stdout=json.dumps({"Name":"example","ID":"123","Driver":"bridge"}))
        with patch("inventory.shutil.which", return_value="docker"), patch("inventory._cache", None), \
             patch("inventory.subprocess.run", side_effect=run):
            result = inventory.docker_resources()
        self.assertTrue(result["resources"]["networks"]["available"])
        self.assertEqual(result["resources"]["networks"]["rows"][0]["Name"], "example")
