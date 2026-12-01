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
    set -eux
    # swap, so the React build doesn't run out of memory
    fallocate -l 2G /swapfile
    chmod 600 /swapfile
    mkswap /swapfile
    swapon /swapfile

    apt-get update
    apt-get install -y docker.io docker-compose-v2 docker-buildx git

    git clone ${var.repo_url} /opt/app
    cd /opt/app
    echo "DB_PASSWORD=${var.db_password}" > .env
    docker compose up -d --build
  EOF

  user_data_replace_on_change = true

  lifecycle {
    ignore_changes = [ami] # don't rebuild when Ubuntu publishes a new image
  }

  tags = { Name = "zuitr-demo" }
}

data "aws_ssm_parameter" "ubuntu" {
  name = "/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id"
}
