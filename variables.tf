variable "aws_region" {
  description = "AWS region for the VPC lab"
  type        = string
  default     = "us-east-2"
}

variable "name_prefix" {
  description = "Resource name prefix"
  type        = string
  default     = "netlab"
}

variable "environment" {
  description = "Tag value for environment"
  type        = string
  default     = "lab"
}

variable "vpc_cidr" {
  description = "Base IPv4 CIDR block (/16 recommended so /24 subnets stay readable)"
  type        = string
  default     = "10.20.0.0/16"
}

variable "az_count" {
  description = "Number of availability zones to span"
  type        = number
  default     = 2

  validation {
    condition     = var.az_count >= 2 && var.az_count <= 3
    error_message = "az_count must be 2 or 3."
  }
}

variable "enable_nat_gateway" {
  description = "Provision a single NAT gateway in AZ-1 for private subnet egress. Off by default to avoid hourly charges when idle."
  type        = bool
  default     = false
}

variable "admin_ssh_cidr" {
  description = "CIDR allowed to reach bastion SSH (set to your /32 public IP when testing)"
  type        = string
  default     = "198.51.100.10/32"
}

variable "flow_log_retention_days" {
  description = "CloudWatch Logs retention window for VPC flow logs"
  type        = number
  default     = 7
}
