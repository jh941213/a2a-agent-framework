#!/bin/bash
set -e

echo "Starting Multi-Agent System..."

# Check .env file
if [ ! -f .env ]; then
    echo "Error: .env file not found!"
    exit 1
fi

# Build images
echo "Building Docker images..."
docker-compose build

# Start services
echo "Starting services..."
docker-compose up -d

# Wait for services
echo "Waiting for services to be healthy..."
sleep 15

# Check health
echo "Checking service health..."
docker-compose ps

echo ""
echo "Multi-Agent System started successfully!"
echo ""
echo "Service URLs:"
echo "  - Orchestrator:     http://localhost:8000"
echo "  - Data Analyst:     http://localhost:8001"
echo "  - Business Advisor: http://localhost:8002"
echo "  - Technical Expert: http://localhost:8003"
echo "  - Registry:         http://localhost:8080"
echo "  - Redis:            redis://localhost:6379"
echo ""
echo "API Documentation:"
echo "  - http://localhost:8000/docs"
