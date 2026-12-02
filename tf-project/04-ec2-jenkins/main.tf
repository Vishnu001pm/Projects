resource "aws_instance" "jenkins_vm" {

  ami             = "ami-0c7632fb77f35db43"
  instance_type   = "t3.small"
  key_name        = "Visco"
  security_groups = ["TCP3"]

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
  }

  user_data = file("install_jenkins.sh")

  tags = {
    name = "jenkins-server"
  }

}
