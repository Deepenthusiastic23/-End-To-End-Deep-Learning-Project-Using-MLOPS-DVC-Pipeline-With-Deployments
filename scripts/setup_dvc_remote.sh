#!/usr/bin/env bash
# One-time: initialise git + DVC and point DVC at an S3 bucket (or Azure Blob).
set -euo pipefail
BUCKET=${1:?usage: setup_dvc_remote.sh <s3-bucket-name>}
git init -q 2>/dev/null || true
dvc init -q 2>/dev/null || true
dvc remote add -d -f storage "s3://${BUCKET}/dvc-store"
# Azure alternative:
# dvc remote add -d -f storage azure://<container>/dvc-store
# dvc remote modify --local storage connection_string "<AZURE_STORAGE_CONNECTION_STRING>"
echo "DVC remote configured. Run: dvc repro && dvc push"
