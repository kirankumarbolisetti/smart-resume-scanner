#!/usr/bin/env bash
# Exit on error
set -o errexit

echo "1. Building React Frontend..."
npm --prefix frontend install
npm --prefix frontend run build

echo "2. Installing Python Backend Dependencies..."
pip install -r backend/requirements.txt

echo "Build Completed Successfully!"
