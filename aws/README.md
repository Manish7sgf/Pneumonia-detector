# AWS Deployment Guide — PneumoScan AI

## Prerequisites

- **AWS account** with free tier eligibility
- **AWS CLI** installed and configured (`aws configure`)
- **Docker** installed locally
- Trained model file `pneumonia_resnet50_final.h5` (optional — app runs in mock mode without it)

## Deployment Steps

### 0. Pre-deployment checks (recommended)
```bash
# Backend syntax check
python -m py_compile backend/app/main.py backend/app/model.py backend/app/utils.py

# Frontend production build
cd frontend && npm run build && cd ..

# Optional: model benchmark before deploy
python comprehensive_validation.py
```

### 1. Prepare your model
```bash
# Train your model in Google Colab, download the .h5 file
# Place it in the models directory:
cp pneumonia_resnet50_final.h5 backend/models/
```

### 2. Deploy to AWS
```bash
chmod +x aws/deploy.sh
./aws/deploy.sh
```

The deployment script now automatically:
- resolves the latest Amazon Linux 2 AMI for your selected region
- creates/uses an EC2 IAM role + instance profile
- grants ECR read access so the instance can pull container images

### 3. Wait 5–10 minutes
The script will:
- Create ECR repositories
- Build and push Docker images
- Launch an EC2 t2.micro instance
- Install Docker on the instance
- Pull and start containers

### 4. Access the application
```
http://<EC2-PUBLIC-IP>        # Frontend
http://<EC2-PUBLIC-IP>:8000   # API
```

## Free Tier Usage

| Service | Free Tier Limit | Notes |
|---------|----------------|-------|
| EC2 t2.micro | 750 hrs/month | ~31 days continuous |
| ECR | 500MB storage | Enough for both images |
| Data transfer | 1GB/month outbound | Monitor usage |

## Cost Warning

> **Always stop your EC2 instance when not in use:**
> ```bash
> aws ec2 stop-instances --instance-ids <INSTANCE-ID>
> ```
> Running 24/7 beyond free tier will incur charges.

## Updating the Model

1. Replace `backend/models/pneumonia_resnet50_final.h5`
2. Re-run `./aws/deploy.sh` — it will rebuild and redeploy

## SSH Access

```bash
ssh -i ~/.ssh/pneumonia-detector-key.pem ec2-user@<PUBLIC-IP>
```

## Troubleshooting

```bash
# Check running containers
ssh -i ~/.ssh/pneumonia-detector-key.pem ec2-user@<PUBLIC-IP> "sudo docker ps"

# View logs
ssh -i ~/.ssh/pneumonia-detector-key.pem ec2-user@<PUBLIC-IP> "cd /app && sudo docker-compose logs"
```

If deployment fails while pulling images, verify the instance profile is attached:

```bash
aws ec2 describe-instances --instance-ids <INSTANCE-ID> --query "Reservations[0].Instances[0].IamInstanceProfile"
```
