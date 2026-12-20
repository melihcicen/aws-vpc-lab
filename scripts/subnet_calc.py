#!/usr/bin/env python3
"""
Helper to preview AWS VPC subnet layouts and usable host counts.
AWS reserves 5 IPs per subnet (.0 network, .1 router, .2 DNS, .3 future, .255 broadcast).
"""

import argparse
import ipaddress
import sys


AWS_RESERVED_HOSTS = 5
# AWS only accepts VPC and subnet blocks between /16 and /28
AWS_LARGEST_PREFIX = 16
AWS_SMALLEST_PREFIX = 28


def check_aws_prefix(prefix):
    if not AWS_LARGEST_PREFIX <= prefix <= AWS_SMALLEST_PREFIX:
        raise ValueError(f"/{prefix} is outside the AWS limit of /{AWS_LARGEST_PREFIX} to /{AWS_SMALLEST_PREFIX}")


def next_free_subnet(base_cidr, used_cidrs, subnet_prefix=24):
    """Return the first block inside base_cidr that overlaps nothing in used_cidrs, or None."""
    check_aws_prefix(subnet_prefix)
    used = [ipaddress.ip_network(c, strict=False) for c in used_cidrs]
    for block in ipaddress.ip_network(base_cidr, strict=True).subnets(new_prefix=subnet_prefix):
        if not any(block.overlaps(u) for u in used):
            return str(block)
    return None


def build_vpc_layout(base_cidr, az_count=2, subnet_prefix=24):
    vpc = ipaddress.ip_network(base_cidr, strict=True)
    check_aws_prefix(vpc.prefixlen)
    check_aws_prefix(subnet_prefix)
    if subnet_prefix <= vpc.prefixlen:
        raise ValueError(f"subnet prefix /{subnet_prefix} must be smaller than VPC /{vpc.prefixlen}")

    all_blocks = list(vpc.subnets(new_prefix=subnet_prefix))
    needed = az_count * 2 + 12
    if len(all_blocks) < needed:
        raise ValueError("VPC block too small for requested public + private offsets")

    tiers = []
    for i in range(az_count):
        pub = all_blocks[i + 1]
        priv = all_blocks[i + 11]
        tiers.append(("public", i + 1, pub))
        tiers.append(("private", i + 1, priv))

    rows = []
    for tier, az_idx, net in tiers:
        usable = max(0, net.num_addresses - AWS_RESERVED_HOSTS)
        first_usable = net.network_address + 4
        last_usable = net.broadcast_address - 1
        rows.append(
            {
                "tier": tier,
                "az_index": az_idx,
                "cidr": str(net),
                "router_ip": str(net.network_address + 1),
                "dns_ip": str(net.network_address + 2),
                "usable_hosts": usable,
                "usable_range": f"{first_usable} - {last_usable}" if usable > 0 else "none",
            }
        )
    return rows


def check_overlaps(cidrs):
    nets = [ipaddress.ip_network(c.strip(), strict=False) for c in cidrs]
    overlaps = []
    for i in range(len(nets)):
        for j in range(i + 1, len(nets)):
            if nets[i].overlaps(nets[j]):
                overlaps.append((str(nets[i]), str(nets[j])))
    return overlaps


def main():
    parser = argparse.ArgumentParser(description="Preview AWS VPC subnet splits and reserved IPs.")
    parser.add_argument("--vpc", default="10.20.0.0/16", help="base VPC CIDR (default: 10.20.0.0/16)")
    parser.add_argument("--azs", type=int, default=2, help="number of AZs (default: 2)")
    parser.add_argument("--prefix", type=int, default=24, help="subnet prefix length (default: 24)")
    parser.add_argument("--check-overlap", nargs="+", help="optional list of CIDRs to check for overlap")
    parser.add_argument("--next-free", nargs="*", metavar="USED", help="print the first free subnet given CIDRs in use")
    args = parser.parse_args()

    if args.next_free is not None:
        block = next_free_subnet(args.vpc, args.next_free, args.prefix)
        print(block or f"no free /{args.prefix} left in {args.vpc}")
        sys.exit(0 if block else 1)

    if args.check_overlap:
        hits = check_overlaps(args.check_overlap)
        if hits:
            for a, b in hits:
                print(f"overlap: {a} <-> {b}")
            sys.exit(1)
        print("no overlaps found.")
        return

    rows = build_vpc_layout(args.vpc, az_count=args.azs, subnet_prefix=args.prefix)
    print(f"VPC: {args.vpc} ({args.azs} AZs, /{args.prefix} subnets, AWS 5-IP reservation applied)\n")
    print(f"{'TIER':8s} {'AZ':4s} {'CIDR':18s} {'ROUTER':14s} {'USABLE':7s} {'HOST RANGE'}")
    print("-" * 78)
    for r in rows:
        print(
            f"{r['tier']:8s} az{r['az_index']:<2d} {r['cidr']:18s} "
            f"{r['router_ip']:14s} {r['usable_hosts']:<7d} {r['usable_range']}"
        )


if __name__ == "__main__":
    main()
