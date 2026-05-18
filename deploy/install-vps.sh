#!/bin/bash
# VPS one-time setup script
set -e

echo "=== Installing Python dependencies ==="
pip3 install aiohttp beautifulsoup4 2>/dev/null || pip install aiohttp beautifulsoup4

echo "=== Creating project directory ==="
mkdir -p /opt/listing-monitor/data

echo "=== Installing systemd service ==="
cp deploy/listing-monitor.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable listing-monitor

echo "=== DONE ==="
echo "Place .env in /opt/listing-monitor/.env then: systemctl start listing-monitor"
