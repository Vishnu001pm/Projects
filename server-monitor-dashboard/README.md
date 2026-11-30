Server Monitor Dashboard

A containerized Django web application that monitors live server metrics, including CPU usage, memory usage, disk utilization, and system uptime. Django handles the web application, while MySQL provides database storage.

The complete application stack is deployed using Docker Compose.

Project directory: ~/devops-projects/server-monitor-dashboard

Technology Stack

* Python 3.12
* Django
* MySQL
* Gunicorn
* Docker
* Docker Compose

Architecture

Service	Image	Port	Purpose
django	Built from local Dockerfile	8000	Web application and dashboard
mysql-service	mysql:latest	3306	Database

Both services communicate through a Docker network named server-monitor, automatically managed by Docker Compose.

Host System Access

The Django container uses read-only bind mounts to access host system information:

Host Path	Container Path	Purpose
/proc	/host/proc	CPU and memory statistics
/	/host/root	Host filesystem and disk statistics

Both mounts use read-only (:ro) permissions.


Prerequisites

* Linux server or AWS EC2 instance
* Docker Engine
* Docker Compose plugin

Verify the installations:

docker --version
docker compose version

Configuration

1. Environment Variables

Create a .env file in the project root, alongside docker-compose.yml.

Docker Compose automatically reads the .env file and substitutes the variables referenced in the Compose configuration.

Do not commit .env to GitHub.

2. Dockerfile

The Dockerfile builds the Django application image.


3. Docker Compose

The Compose file defines the Django and MySQL 

Docker Compose automatically creates the application network and builds the Django image from the local Dockerfile.


Deployment

Build the Django image and start both services with one command:

docker compose up -d --build

Check container status:

docker ps

View Django logs:

docker logs django

View MySQL logs:

docker logs mysql-service

Access the dashboard:

http://<EC2-PUBLIC-IP>:8000

Ensure inbound TCP port 8000 is allowed in the EC2 security group.

Docker Compose Commands

Command	Description
docker compose up -d	Create and start containers in the background
docker compose up -d --build	Build images and start containers
docker compose down	Stop and remove containers and network
docker compose stop	Stop containers without removing them
docker compose start	Start stopped containers
docker compose restart	Restart services
docker compose build	Build service images
docker compose build --no-cache	Build images without using cache
docker compose ps	Display service status
docker compose logs django	Display Django logs
docker compose logs mysql-service	Display MySQL logs
docker compose config	Validate and display resolved configuration
docker compose pull	Pull service images

Important Notes

* Create the .env file before starting the application.
* Keep .env excluded from Git using .gitignore.
* DB_HOST must match the MySQL service name: mysql-service.
* Docker Compose automatically manages the application network.
* Database migrations run automatically during Django container startup.
* Host filesystem bind mounts are read-only.
* No persistent MySQL volume is configured. Removing the MySQL container with docker compose down also removes its database contents.
* The application can be recreated using docker compose up -d --build.

Learning Outcomes

This project demonstrates practical experience with:

* Building custom Docker images.
* Deploying multi-container applications.
* Docker Compose service orchestration.
* Container networking and service discovery.
* Environment variable management.
* Container startup scripting.
* Gunicorn application serving.
* Host system monitoring using read-only bind mounts.
