#!/bin/bash

# Restaurant Reservation System Startup Script

set -e

echo "🍽️  Starting Restaurant Reservation System..."

# Check if .env file exists
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration before running again."
    exit 1
fi

# Check Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Use Makefile to build and start services
echo "🐳 Building and starting Docker containers..."
make build-app
make up

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 10

# Run database migrations
echo "🗄️  Running database migrations..."
docker compose exec api alembic upgrade head

# Initialize restaurant tables
echo "🍽️  Initializing restaurant tables..."
docker compose exec api python -m scripts.init_tables

# Check if all services are healthy
echo "🔍 Checking service health..."
sleep 5

# Check API health
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ API is healthy"
else
    echo "❌ API health check failed"
    docker compose logs api
    exit 1
fi

echo ""
echo "🎉 Restaurant Reservation System is ready!"
echo ""
echo "📖 API Documentation: http://localhost:8000/docs"
echo "📊 Grafana Dashboard: http://localhost:3000 (admin/admin)"
echo "🔍 Prometheus: http://localhost:9090"
echo "📝 Vector Logs: http://localhost:8686"
echo ""
echo "🛑 To stop: docker compose down"
echo "🧹 To clean: docker compose down -v"
