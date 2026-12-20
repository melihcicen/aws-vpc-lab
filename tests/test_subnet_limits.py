import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from subnet_calc import build_vpc_layout, next_free_subnet


class SubnetLimitTest(unittest.TestCase):
    def test_rejects_prefixes_aws_will_not_create(self):
        with self.assertRaises(ValueError):
            build_vpc_layout("10.0.0.0/8")
        with self.assertRaises(ValueError):
            build_vpc_layout("10.20.0.0/16", subnet_prefix=29)

    def test_next_free_skips_larger_block_in_use(self):
        self.assertEqual(next_free_subnet("10.20.0.0/16", ["10.20.0.0/23"]), "10.20.2.0/24")

    def test_next_free_returns_none_when_full(self):
        self.assertIsNone(next_free_subnet("10.20.0.0/24", ["10.20.0.0/24"], subnet_prefix=26))


if __name__ == "__main__":
    unittest.main()
