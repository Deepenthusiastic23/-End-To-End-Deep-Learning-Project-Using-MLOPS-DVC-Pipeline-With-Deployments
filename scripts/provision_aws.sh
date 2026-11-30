#!/usr/bin/env bash
# One-time AWS setup: S3 bucket (DVC), ECR repo, App Runner service with auto-deploy.
set -euo pipefail
REGION=${AWS_REGION:-ap-south-1}
BUCKET=${1:?usage: provision_aws.sh <unique-bucket-name>}
ACCOUNT=$(aws sts get-caller-identity --query Account --output text)

aws s3 mb "s3://${BUCKET}" --region "$REGION"
aws ecr create-repository --repository-name imgclf --region "$REGION"

# IAM role that lets App Runner pull from ECR
aws iam create-role --role-name AppRunnerECRAccess \
  --assume-role-policy-document '{"Version":"2012-10-17","Statement":[{"Effect":"Allow","Principal":{"Service":"build.apprunner.amazonaws.com"},"Action":"sts:AssumeRole"}]}'
aws iam attach-role-policy --role-name AppRunnerECRAccess \
  --policy-arn arn:aws:iam::aws:policy/service-role/AWSAppRunnerServicePolicyForECRAccess

echo "Push the first image (run CD workflow once), then create the service:"
cat <<MSG
aws apprunner create-service --region $REGION --service-name imgclf \\
  --source-configuration '{
    "ImageRepository": {
      "ImageIdentifier": "${ACCOUNT}.dkr.ecr.${REGION}.amazonaws.com/imgclf:latest",
      "ImageRepositoryType": "ECR",
      "ImageConfiguration": {"Port": "8080"}
    },
    "AutoDeploymentsEnabled": true,
    "AuthenticationConfiguration": {"AccessRoleArn": "arn:aws:iam::${ACCOUNT}:role/AppRunnerECRAccess"}
  }' \\
  --instance-configuration '{"Cpu":"1 vCPU","Memory":"2 GB"}' \\
  --health-check-configuration '{"Protocol":"HTTP","Path":"/health"}'
MSG
