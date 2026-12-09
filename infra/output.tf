output "app_url" {
  value = "http://${aws_instance.demo.public_ip}"
}

output "ssh" {
  value = "ssh ubuntu@${aws_instance.demo.public_ip}"
}