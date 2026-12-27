import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import host_info
import interfaces
import logs

class DiscoveryTests(unittest.TestCase):
    def test_tailscale_selected_fields(self):
        raw = {"BackendState":"Running","Self":{"TailscaleIPs":["100.1.2.3"],"DNSName":"host.example.","PrivateKey":"hidden"}}
        with patch("host_info.shutil.which", return_value="tailscale"), patch("host_info.command", return_value=json.dumps(raw)):
            value = host_info.tailscale_status()
        self.assertEqual(value["dns_name"], "host.example")
        self.assertNotIn("PrivateKey", str(value))
    def test_boot_titles_only(self):
        with tempfile.TemporaryDirectory() as folder:
            p=Path(folder)/"grub.cfg"
            p.write_text("menuentry 'Ubuntu' --class gnu-linux {\n linux /vmlinuz secret-option\n}\nmenuentry 'Kali Linux' {\n}\n")
            with patch("host_info.platform.system", return_value="Linux"):
                value=host_info.boot_entries([p])
            self.assertEqual(value["entries"], ["Ubuntu","Kali Linux"])
            self.assertNotIn("secret-option", str(value))
    def test_links(self):
        self.assertTrue(interfaces.valid_url("https://example.test"))
        self.assertFalse(interfaces.valid_url("javascript:alert(1)"))
        self.assertFalse(interfaces.valid_url("https://user:pass@example.test"))
    def test_unknown_log_source(self):
        with patch("logs.docker_containers", return_value={"available":True,"containers":[]}):
            with self.assertRaises(LookupError):
                logs.application_logs("container", "missing")
