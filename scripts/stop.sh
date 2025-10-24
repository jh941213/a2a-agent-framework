#!/bin/bash

echo "Stopping Multi-Agent System..."
echo ""

docker-compose down

echo ""
echo "All containers stopped successfully."
echo ""
echo "To remove volumes as well: docker-compose down -v"
echo ""
