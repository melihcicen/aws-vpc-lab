# aws-vpc-lab

Reusable 2-AZ AWS VPC baseline in Terraform (`us-east-2` default) plus a small Python script for checking subnet splits and AWS reserved IPs before applying.

Put this together for SAA-C03 / networking lab work so I stop rebuilding VPC route tables, security groups, and CloudWatch flow logs by hand in the console every time I test something.

## Layout

Default `10.20.0.0/16` split (`cidrsubnet` offsets match `scripts/subnet_calc.py`):

| Tier | AZ | CIDR | Router | Usable IPs |
| --- | --- | --- | --- | --- |
| public | az1 | `10.20.1.0/24` | `10.20.1.1` | `251` (`10.20.1.4 - .254`) |
| public | az2 | `10.20.2.0/24` | `10.20.2.1` | `251` (`10.20.2.4 - .254`) |
| private | az1 | `10.20.11.0/24` | `10.20.11.1` | `251` (`10.20.11.4 - .254`) |
| private | az2 | `10.20.12.0/24` | `10.20.12.1` | `251` (`10.20.12.4 - .254`) |

- `map_public_ip_on_launch` is `false` even on public subnets so instances only get public IPs when explicitly attached.
- Bastion SG restricts `tcp/22` to `var.admin_ssh_cidr` (defaults to RFC 5737 documentation IP `198.51.100.10/32` until overridden). Private tier SG only accepts `tcp/22` from the bastion SG.
- VPC Flow Logs write to CloudWatch Logs (`/aws/vpc/netlab-flow-logs`) with a 7-day retention window so old lab logs do not pile up forever.

## Cost note

`enable_nat_gateway` defaults to `false`. Leaving a managed NAT Gateway running idle costs ~$32/month before data processing, which makes no sense when just testing VPC routing or security groups. Flip `-var="enable_nat_gateway=true"` only when private instances actually need outbound internet, and run `terraform destroy` after the lab session.

## Usage

Preview the subnet table locally:

```bash
python3 scripts/subnet_calc.py --vpc 10.20.0.0/16 --azs 2
python3 -m unittest discover -s tests -v
```

Plan / apply with Terraform:

```bash
terraform init
terraform plan -var="admin_ssh_cidr=$(curl -s https://checkip.amazonaws.com)/32"
```
