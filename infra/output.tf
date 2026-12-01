output "app_url" {
  value = "http://${aws_instance.demo.public_ip}"
}