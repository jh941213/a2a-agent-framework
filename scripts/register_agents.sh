#!/bin/bash

set -e

REGISTRY_URL="http://localhost:8080"

echo "Registering agents to registry..."
echo ""

# Data Analyst registration
echo "Registering Data Analyst..."
curl -X POST "$REGISTRY_URL/agents/DataAnalyst/card" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "DataAnalyst",
    "description": "Data analysis, statistics, and insights specialist",
    "url": "http://data-analyst:8001",
    "skills": [
      {
        "id": "data-analysis",
        "name": "Data Analysis",
        "description": "Data analysis and insights",
        "tags": ["analytics", "statistics", "insights"]
      }
    ],
    "version": "1.0.0"
  }'
echo ""

# Business Advisor registration
echo "Registering Business Advisor..."
curl -X POST "$REGISTRY_URL/agents/BusinessAdvisor/card" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "BusinessAdvisor",
    "description": "Business strategy and market analysis specialist",
    "url": "http://business-advisor:8002",
    "skills": [
      {
        "id": "business-strategy",
        "name": "Business Strategy",
        "description": "Business strategy and direction",
        "tags": ["strategy", "planning", "growth"]
      }
    ],
    "version": "1.0.0"
  }'
echo ""

# Technical Expert registration
echo "Registering Technical Expert..."
curl -X POST "$REGISTRY_URL/agents/TechnicalExpert/card" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "TechnicalExpert",
    "description": "Technical architecture and system design specialist",
    "url": "http://technical-expert:8003",
    "skills": [
      {
        "id": "technical-architecture",
        "name": "Technical Architecture",
        "description": "System architecture and design",
        "tags": ["architecture", "design", "system"]
      }
    ],
    "version": "1.0.0"
  }'
echo ""

echo "All agents registered successfully!"
echo ""

# List registered agents
echo "Registered agents:"
curl -s "$REGISTRY_URL/agents" | python3 -m json.tool
echo ""
