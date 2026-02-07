#!/bin/bash
set -e

echo "Building base image..."

# Build lightweight base only
docker build \
  --build-arg HOST_UID=${HOST_UID:-1000} \
  --build-arg HOST_GID=${HOST_GID:-1000} \
  -t restaurant-base-lightweight:latest \
  -f docker/base/lightweight.Dockerfile .

echo "CustomBase image built successfully!"