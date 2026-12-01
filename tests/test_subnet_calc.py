import unittest
from scripts.subnet_calc import build_vpc_layout, check_overlaps


class SubnetCalcTests(unittest.TestCase):
    def test_aws_reserved_host_math_on_slash_24(self):
        rows = build_vpc_layout("10.20.0.0/16", az_count=2, subnet_prefix=24)
        self.assertEqual(len(rows), 4)
        pub1 = rows[0]
        self.assertEqual(pub1["cidr"], "10.20.1.0/24")
        self.assertEqual(pub1["router_ip"], "10.20.1.1")
        self.assertEqual(pub1["dns_ip"], "10.20.1.2")
        # 256 - 5 AWS reserved addresses = 251 usable IPs (.4 through .254)
        self.assertEqual(pub1["usable_hosts"], 251)
        self.assertEqual(pub1["usable_range"], "10.20.1.4 - 10.20.1.254")

    def test_private_tier_offset_matches_terraform_cidrsubnet(self):
        rows = build_vpc_layout("10.20.0.0/16", az_count=2, subnet_prefix=24)
        priv_cidrs = [r["cidr"] for r in rows if r["tier"] == "private"]
        self.assertEqual(priv_cidrs, ["10.20.11.0/24", "10.20.12.0/24"])

    def test_overlap_detection(self):
        self.assertEqual(check_overlaps(["10.20.1.0/24", "10.20.2.0/24"]), [])
        hits = check_overlaps(["10.20.0.0/20", "10.20.11.0/24"])
        self.assertEqual(len(hits), 1)


if __name__ == "__main__":
    unittest.main()
