variable "lab_domain_name" {
  description = "Private search domain attached to VPC DHCP options"
  type        = string
  default     = "netlab.internal"
}

resource "aws_vpc_dhcp_options" "this" {
  domain_name         = var.lab_domain_name
  domain_name_servers = ["AmazonProvidedDNS"]

  tags = {
    Name = "${var.name_prefix}-dhcp"
  }
}

resource "aws_vpc_dhcp_options_association" "this" {
  vpc_id          = aws_vpc.this.id
  dhcp_options_id = aws_vpc_dhcp_options.this.id
}
