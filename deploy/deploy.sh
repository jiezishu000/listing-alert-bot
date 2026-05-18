#!/bin/bash
# Deploy to VPS via rsync
set -e

VPS_HOST="root@208.87.201.210"
VPS_PORT="57751"
VPS_PATH="/opt/listing-monitor"

echo "=== Syncing to VPS ==="
rsync -avz --delete -e "ssh -p $VPS_PORT -o StrictHostKeyChecking=no" \
  --exclude '__pycache__' \
  --exclude 'venv' \
  --exclude '.env' \
  --exclude 'data/' \
  ./ "$VPS_HOST:$VPS_PATH/"

echo "=== Restarting service ==="
ssh -p "$VPS_PORT" "$VPS_HOST" "systemctl restart listing-monitor"

echo "=== DONE ==="
