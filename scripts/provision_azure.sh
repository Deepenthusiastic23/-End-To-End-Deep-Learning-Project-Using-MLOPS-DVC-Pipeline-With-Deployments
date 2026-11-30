#!/usr/bin/env bash
# One-time Azure setup: resource group, ACR, App Service plan, Web App for Containers.
set -euo pipefail
RG=${RG:-imgclf-rg}
LOC=${LOC:-centralindia}
ACR=${1:?usage: provision_azure.sh <unique-acr-name> <unique-webapp-name>}
APP=${2:?usage: provision_azure.sh <unique-acr-name> <unique-webapp-name>}

az group create -n "$RG" -l "$LOC"
az acr create -g "$RG" -n "$ACR" --sku Basic --admin-enabled true
az appservice plan create -g "$RG" -n imgclf-plan --is-linux --sku B2
az webapp create -g "$RG" -p imgclf-plan -n "$APP" \
  --deployment-container-image-name "${ACR}.azurecr.io/imgclf:latest"
az webapp config appsettings set -g "$RG" -n "$APP" --settings WEBSITES_PORT=8080
az webapp config set -g "$RG" -n "$APP" --generic-configurations '{"healthCheckPath": "/health"}'

# Let the web app pull from ACR
az webapp config container set -g "$RG" -n "$APP" \
  --container-registry-url "https://${ACR}.azurecr.io" \
  --container-registry-user "$(az acr credential show -n "$ACR" --query username -o tsv)" \
  --container-registry-password "$(az acr credential show -n "$ACR" --query 'passwords[0].value' -o tsv)"

echo "GitHub secrets to set:"
echo "  ACR_LOGIN_SERVER=${ACR}.azurecr.io"
echo "  ACR_USERNAME=$(az acr credential show -n "$ACR" --query username -o tsv)"
echo "  ACR_PASSWORD=<az acr credential show -n $ACR --query 'passwords[0].value' -o tsv>"
echo "  AZURE_WEBAPP_NAME=${APP}"
echo "  AZURE_WEBAPP_PUBLISH_PROFILE=<az webapp deployment list-publishing-profiles -g $RG -n $APP --xml>"
