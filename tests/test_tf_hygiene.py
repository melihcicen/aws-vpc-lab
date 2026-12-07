import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class TerraformHygieneTests(unittest.TestCase):
    def test_no_wildcard_admin_ports_in_tf(self):
        tf_files = sorted(ROOT.glob("*.tf"))
        self.assertTrue(tf_files)
        for path in tf_files:
            text = path.read_text(encoding="utf-8")
            blocks = re.findall(r"ingress\s*\{[^}]+\}", text, flags=re.S)
            for block in blocks:
                has_admin = re.search(r"from_port\s*=\s*(22|3389)\b", block)
                has_wildcard = "0.0.0.0/0" in block or "::/0" in block
                self.assertFalse(has_admin and has_wildcard, f"wildcard admin ingress in {path.name}")

    def test_public_subnets_disable_auto_public_ip(self):
        main_tf = (ROOT / "main.tf").read_text(encoding="utf-8")
        self.assertIn("map_public_ip_on_launch = false", main_tf)


if __name__ == "__main__":
    unittest.main()
