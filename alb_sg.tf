variable "enable_alb_sg" {
  description = "Provision an HTTPS-only security group for public Application Load Balancers"
  type        = bool
  default     = false
}

resource "aws_security_group" "alb_https" {
  count       = var.enable_alb_sg ? 1 : 0
  name        = "${var.name_prefix}-alb-https-sg"
  description = "Allow inbound TLS only from the internet"
  vpc_id      = aws_vpc.this.id

  ingress {
    description = "HTTPS from internet"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    description     = "Forward HTTP traffic to private app tier"
    from_port       = 8080
    to_port         = 8080
    protocol        = "tcp"
    security_groups = [aws_security_group.app_private.id]
  }

  tags = {
    Name = "${var.name_prefix}-alb-https-sg"
  }
}
