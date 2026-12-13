resource "aws_key_pair" "demo" {
  key_name   = "zuitr-demo"
  public_key = file(pathexpand(var.public_key_path))
}

resource "aws_security_group" "demo" {
  name = "zuitr-demo"

  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.my_ip]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }
}

data "aws_ssm_parameter" "ubuntu" {
  name = "/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}

locals {
  # With a token, put it into the clone address; without one, clone as-is.
  clone_url = var.github_token == "" ? var.repo_url : replace(
    var.repo_url, "https://", "https://x-access-token:${var.github_token}@"
  )
}

resource "aws_instance" "demo" {
  ami                    = data.aws_ssm_parameter.ubuntu.value
  instance_type          = "t3.micro"
  key_name               = aws_key_pair.demo.key_name
  vpc_security_group_ids = [aws_security_group.demo.id]

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
  }

  user_data = <<-EOF
    #!/bin/bash
    set -eu

    # swap for React build so it doesn't run out of memory
    fallocate -l 2G /swapfile
    chmod 600 /swapfile
    mkswap /swapfile
    swapon /swapfile

    # debian update and install docker
    apt-get update
    apt-get install -y docker.io docker-compose-v2 docker-buildx git

    git clone --depth 1 --branch ${var.repo_branch} ${local.clone_url} /opt/app
    # Don't leave the token sitting in the server's git config.
    git -C /opt/app remote set-url origin ${var.repo_url}

    cd /opt/app
    echo "DB_PASSWORD=${var.db_password}" > .env
    chmod 600 .env
    docker compose up -d --build

EOF

  user_data_replace_on_change = true

  lifecycle {
    ignore_changes = [ami]

  }

  tags = { Name = "zuitr-demo" }

}