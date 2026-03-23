#!/bin/bash
set -e

#───────────────────────────────────────────────────────────────
# EC2 Instance Setup Script
# This script runs ON the EC2 instance to install Docker,
# pull images, and start the application.
#───────────────────────────────────────────────────────────────

echo "Setting up PneumoScan AI on EC2..."

# Install Docker
echo "[1/5] Installing Docker..."
sudo yum update -y
sudo yum install -y docker
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker ec2-user

# Install Docker Compose
echo "[2/5] Installing Docker Compose..."
COMPOSE_VERSION="v2.23.0"
sudo curl -L "https://github.com/docker/compose/releases/download/${COMPOSE_VERSION}/docker-compose-$(uname -s)-$(uname -m)" \
    -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Create app directory
echo "[3/5] Creating application directory..."
sudo mkdir -p /app
sudo chown ec2-user:ec2-user /app
cd /app

# Login to ECR and pull images
echo "[4/5] Pulling Docker images from ECR..."
aws ecr get-login-password --region "$REGION" | \
    sudo docker login --username AWS --password-stdin "$ECR_URI"

sudo docker pull "$ECR_URI/${APP_NAME}-backend:latest"
sudo docker pull "$ECR_URI/${APP_NAME}-frontend:latest"

# Create docker-compose file
echo "[5/5] Starting application..."
cat > /app/docker-compose.yml << COMPOSE_EOF
version: '3.8'

services:
  backend:
    image: ${ECR_URI}/${APP_NAME}-backend:latest
    ports:
      - "8000:8000"
    environment:
      - MODEL_PATH=/app/models/pneumonia_resnet50_final.h5
      - ENV=production
      - ALLOWED_ORIGINS=*
    restart: always

  frontend:
    image: ${ECR_URI}/${APP_NAME}-frontend:latest
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: always
COMPOSE_EOF

sudo docker-compose up -d

# Enable on reboot
sudo bash -c 'cat > /etc/systemd/system/pneumoscan.service << SERVICE_EOF
[Unit]
Description=PneumoScan AI
After=docker.service
Requires=docker.service

[Service]
WorkingDirectory=/app
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
Restart=always
User=root

[Install]
WantedBy=multi-user.target
SERVICE_EOF'

sudo systemctl daemon-reload
sudo systemctl enable pneumoscan.service

echo "EC2 setup complete! Application is running."
