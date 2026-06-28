#!/bin/bash
set -e

echo "Starting Memory Service..."

# Build and start services
docker compose up -d

echo "Waiting for services to start..."
sleep 5

# Check if services are running
docker compose ps

echo ""
echo "Memory Service is running!"
echo "  - API: http://localhost:8002/api"
echo "  - Health: http://localhost:8002/health"
echo ""
echo "To stop: docker compose down"
echo "To view logs: docker compose logs -f"
