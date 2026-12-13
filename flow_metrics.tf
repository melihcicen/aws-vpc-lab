resource "aws_cloudwatch_log_metric_filter" "rejected_admin_ports" {
  name           = "${var.name_prefix}-rejected-ssh-rdp"
  pattern        = "[version, account, eni, source, destination, srcport, dstport=22 || dstport=3389, protocol, packets, bytes, windowstart, windowend, action=REJECT, flowlogstatus]"
  log_group_name = aws_cloudwatch_log_group.flow_logs.name

  metric_transformation {
    name      = "RejectedAdminPortCount"
    namespace = "NetLab/VPC"
    value     = "1"
  }
}
