#!/usr/bin/env bash
# Deploy Cars Dealership to IBM Cloud Code Engine.
# Required environment variables: IBMCLOUD_API_KEY, SN_ICR_NAMESPACE, CE_PROJECT.
set -euo pipefail

: "${IBMCLOUD_API_KEY:?Set IBMCLOUD_API_KEY}"
: "${SN_ICR_NAMESPACE:?Set SN_ICR_NAMESPACE}"
: "${CE_PROJECT:?Set CE_PROJECT}"

REGISTRY="us.icr.io/${SN_ICR_NAMESPACE}"

ibmcloud login --apikey "${IBMCLOUD_API_KEY}" -r us-south -g default
ibmcloud cr login
ibmcloud ce project select --name "${CE_PROJECT}"

ibmcloud ce application create --name dealership-api \
  --image "${REGISTRY}/dealership-api:latest" \
  --registry-secret icr-secret --port 3030 \
  --build-context-dir server/database \
  --build-source https://github.com/haikalrafifas/coursera-ibm-fullstack-capstone.git \
  --env MONGODB_URI="mongodb://mongo_db:27017/" || \
ibmcloud ce application update --name dealership-api --image "${REGISTRY}/dealership-api:latest"

ibmcloud ce application create --name sentiment-analyzer \
  --image "${REGISTRY}/sentiment-analyzer:latest" \
  --registry-secret icr-secret --port 5050 \
  --build-context-dir deploy \
  --build-source https://github.com/haikalrafifas/coursera-ibm-fullstack-capstone.git || \
ibmcloud ce application update --name sentiment-analyzer --image "${REGISTRY}/sentiment-analyzer:latest"

API_URL="$(ibmcloud ce application get --name dealership-api --output json | python -c 'import json,sys; print(json.load(sys.stdin)["status"]["url"])')"
SENTIMENT_URL="$(ibmcloud ce application get --name sentiment-analyzer --output json | python -c 'import json,sys; print(json.load(sys.stdin)["status"]["url"])')"

ibmcloud ce application create --name cars-dealership \
  --image "${REGISTRY}/cars-dealership:latest" \
  --registry-secret icr-secret --port 8000 \
  --build-context-dir . \
  --build-source https://github.com/haikalrafifas/coursera-ibm-fullstack-capstone.git \
  --env "backend_url=${API_URL}" \
  --env "sentiment_analyzer_url=${SENTIMENT_URL}/" \
  --env "DJANGO_DEBUG=False" \
  --env "DJANGO_ALLOWED_HOSTS=*" || \
ibmcloud ce application update --name cars-dealership --image "${REGISTRY}/cars-dealership:latest"

ibmcloud ce application get --name cars-dealership --output url
