#!/bin/bash
set -e

#───────────────────────────────────────────────────────────────
# PneumoScan AI — AWS EC2 Deployment Script
#───────────────────────────────────────────────────────────────

APP_NAME="pneumonia-detector"
REGION="${AWS_REGION:-us-east-1}"
KEY_NAME="${APP_NAME}-key"
SG_NAME="${APP_NAME}-sg"
ROLE_NAME="${APP_NAME}-ec2-role"
INSTANCE_PROFILE_NAME="${APP_NAME}-ec2-profile"
INSTANCE_TYPE="t2.micro"

echo "╔══════════════════════════════════════════════════════╗"
echo "║       PneumoScan AI — AWS Deployment Script         ║"
echo "╚══════════════════════════════════════════════════════╝"
echo ""

# ── Step 1: Check AWS CLI ─────────────────────────────────────
echo "[1/8] Checking AWS CLI configuration..."
if ! command -v aws &> /dev/null; then
    echo "ERROR: AWS CLI is not installed. Install it first:"
    echo "  https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html"
    exit 1
fi

aws sts get-caller-identity > /dev/null 2>&1 || {
    echo "ERROR: AWS CLI is not configured. Run 'aws configure' first."
    exit 1
}

ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
echo "  AWS Account: $ACCOUNT_ID"
echo "  Region: $REGION"

if ! command -v docker &> /dev/null; then
    echo "ERROR: Docker is not installed locally. Install Docker Desktop/Engine first."
    exit 1
fi

echo "  Resolving latest Amazon Linux 2 AMI for region..."
AMI_ID=$(aws ssm get-parameter \
    --name "/aws/service/ami-amazon-linux-latest/amzn2-ami-hvm-x86_64-gp2" \
    --region "$REGION" \
    --query 'Parameter.Value' \
    --output text)

if [ -z "$AMI_ID" ] || [ "$AMI_ID" = "None" ]; then
    echo "ERROR: Could not resolve AMI ID for region $REGION"
    exit 1
fi
echo "  Using AMI: $AMI_ID"

# ── Step 2: Create ECR Repositories ──────────────────────────
echo ""
echo "[2/8] Creating ECR repositories..."
for repo in "${APP_NAME}-backend" "${APP_NAME}-frontend"; do
    if aws ecr describe-repositories --repository-names "$repo" --region "$REGION" > /dev/null 2>&1; then
        echo "  Repository '$repo' already exists."
    else
        aws ecr create-repository --repository-name "$repo" --region "$REGION" > /dev/null
        echo "  Created repository '$repo'."
    fi
done

ECR_URI="$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com"

# ── Step 3: Build and Push Docker Images ─────────────────────
echo ""
echo "[3/8] Building and pushing Docker images..."
aws ecr get-login-password --region "$REGION" | docker login --username AWS --password-stdin "$ECR_URI"

echo "  Building backend..."
docker build -t "${APP_NAME}-backend" ./backend
docker tag "${APP_NAME}-backend:latest" "$ECR_URI/${APP_NAME}-backend:latest"
docker push "$ECR_URI/${APP_NAME}-backend:latest"

echo "  Building frontend..."
docker build -t "${APP_NAME}-frontend" --target production ./frontend
docker tag "${APP_NAME}-frontend:latest" "$ECR_URI/${APP_NAME}-frontend:latest"
docker push "$ECR_URI/${APP_NAME}-frontend:latest"

# ── Step 4: Create Key Pair ──────────────────────────────────
echo ""
echo "[4/8] Setting up EC2 key pair..."
KEY_FILE="$HOME/.ssh/${KEY_NAME}.pem"
if [ -f "$KEY_FILE" ]; then
    echo "  Key pair file already exists at $KEY_FILE"
else
    aws ec2 delete-key-pair --key-name "$KEY_NAME" --region "$REGION" 2>/dev/null || true
    aws ec2 create-key-pair \
        --key-name "$KEY_NAME" \
        --region "$REGION" \
        --query 'KeyMaterial' \
        --output text > "$KEY_FILE"
    chmod 400 "$KEY_FILE"
    echo "  Key pair saved to $KEY_FILE"
fi

# ── Step 5: Create Security Group ────────────────────────────
echo ""
echo "[5/8] Configuring security group..."
VPC_ID=$(aws ec2 describe-vpcs --filters "Name=isDefault,Values=true" --region "$REGION" --query 'Vpcs[0].VpcId' --output text)

SG_ID=$(aws ec2 describe-security-groups \
    --filters "Name=group-name,Values=$SG_NAME" \
    --region "$REGION" \
    --query 'SecurityGroups[0].GroupId' \
    --output text 2>/dev/null) || SG_ID="None"

if [ "$SG_ID" = "None" ] || [ -z "$SG_ID" ]; then
    SG_ID=$(aws ec2 create-security-group \
        --group-name "$SG_NAME" \
        --description "Security group for PneumoScan AI" \
        --vpc-id "$VPC_ID" \
        --region "$REGION" \
        --query 'GroupId' \
        --output text)
    echo "  Created security group: $SG_ID"

    for PORT in 22 80 443 8000 3000; do
        aws ec2 authorize-security-group-ingress \
            --group-id "$SG_ID" \
            --protocol tcp \
            --port "$PORT" \
            --cidr 0.0.0.0/0 \
            --region "$REGION" > /dev/null 2>&1 || true
    done
    echo "  Opened ports: 22, 80, 443, 8000, 3000"
else
    echo "  Security group already exists: $SG_ID"
fi

# ── Step 6: Launch EC2 Instance ──────────────────────────────
echo ""
echo "[6/8] Launching EC2 instance..."

# Ensure EC2 role/profile exists so instance can pull from ECR.
ROLE_EXISTS=$(aws iam get-role --role-name "$ROLE_NAME" --query 'Role.RoleName' --output text 2>/dev/null || true)
if [ -z "$ROLE_EXISTS" ]; then
    echo "  Creating IAM role: $ROLE_NAME"
    TRUST_FILE=$(mktemp)
    cat > "$TRUST_FILE" << 'JSON'
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Principal": {"Service": "ec2.amazonaws.com"},
      "Action": "sts:AssumeRole"
    }
  ]
}
JSON
    aws iam create-role --role-name "$ROLE_NAME" --assume-role-policy-document "file://$TRUST_FILE" > /dev/null
    rm -f "$TRUST_FILE"
fi

aws iam attach-role-policy \
    --role-name "$ROLE_NAME" \
    --policy-arn arn:aws:iam::aws:policy/AmazonEC2ContainerRegistryReadOnly > /dev/null 2>&1 || true
aws iam attach-role-policy \
    --role-name "$ROLE_NAME" \
    --policy-arn arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore > /dev/null 2>&1 || true

PROFILE_EXISTS=$(aws iam get-instance-profile --instance-profile-name "$INSTANCE_PROFILE_NAME" --query 'InstanceProfile.InstanceProfileName' --output text 2>/dev/null || true)
if [ -z "$PROFILE_EXISTS" ]; then
    echo "  Creating instance profile: $INSTANCE_PROFILE_NAME"
    aws iam create-instance-profile --instance-profile-name "$INSTANCE_PROFILE_NAME" > /dev/null
    # IAM is eventually consistent; short wait helps first-time setup.
    sleep 10
fi

PROFILE_ROLE_BOUND=$(aws iam get-instance-profile \
    --instance-profile-name "$INSTANCE_PROFILE_NAME" \
    --query "InstanceProfile.Roles[?RoleName=='$ROLE_NAME'].RoleName" \
    --output text 2>/dev/null || true)

if [ -z "$PROFILE_ROLE_BOUND" ]; then
    aws iam add-role-to-instance-profile \
        --instance-profile-name "$INSTANCE_PROFILE_NAME" \
        --role-name "$ROLE_NAME" > /dev/null 2>&1 || true
    sleep 10
fi

INSTANCE_ID=$(aws ec2 run-instances \
    --image-id "$AMI_ID" \
    --instance-type "$INSTANCE_TYPE" \
    --key-name "$KEY_NAME" \
    --security-group-ids "$SG_ID" \
    --iam-instance-profile Name="$INSTANCE_PROFILE_NAME" \
    --region "$REGION" \
    --tag-specifications "ResourceType=instance,Tags=[{Key=Name,Value=$APP_NAME}]" \
    --query 'Instances[0].InstanceId' \
    --output text)
echo "  Instance ID: $INSTANCE_ID"

# ── Step 7: Wait for Instance ────────────────────────────────
echo ""
echo "[7/8] Waiting for instance to be running..."
aws ec2 wait instance-running --instance-ids "$INSTANCE_ID" --region "$REGION"
PUBLIC_IP=$(aws ec2 describe-instances \
    --instance-ids "$INSTANCE_ID" \
    --region "$REGION" \
    --query 'Reservations[0].Instances[0].PublicIpAddress' \
    --output text)
echo "  Public IP: $PUBLIC_IP"
echo "  Waiting 60s for SSH to become available..."
sleep 60

# ── Step 8: Setup on EC2 ────────────────────────────────────
echo ""
echo "[8/8] Setting up application on EC2..."
scp -i "$KEY_FILE" -o StrictHostKeyChecking=no \
    ./aws/ec2-setup.sh "ec2-user@$PUBLIC_IP:/tmp/ec2-setup.sh"

ssh -i "$KEY_FILE" -o StrictHostKeyChecking=no "ec2-user@$PUBLIC_IP" \
    "chmod +x /tmp/ec2-setup.sh && \
     ECR_URI=$ECR_URI APP_NAME=$APP_NAME REGION=$REGION \
     bash /tmp/ec2-setup.sh"

# ── Done ─────────────────────────────────────────────────────
echo ""
echo "╔══════════════════════════════════════════════════════╗"
echo "║            Deployment Complete!                     ║"
echo "╠══════════════════════════════════════════════════════╣"
echo "║  Instance ID : $INSTANCE_ID"
echo "║  Public IP   : $PUBLIC_IP"
echo "║  App URL     : http://$PUBLIC_IP"
echo "║  API URL     : http://$PUBLIC_IP:8000"
echo "╠══════════════════════════════════════════════════════╣"
echo "║  SSH: ssh -i $KEY_FILE ec2-user@$PUBLIC_IP"
echo "║  Stop: aws ec2 stop-instances --instance-ids $INSTANCE_ID"
echo "╚══════════════════════════════════════════════════════╝"
