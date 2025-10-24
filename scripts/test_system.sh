#!/bin/bash

echo "Testing Multi-Agent System"
echo ""

ORCHESTRATOR_URL="http://localhost:8000"

# Test queries
queries=(
    "How to build a data analysis platform?"
    "What strategy can increase our company revenue?"
    "How to implement a recommendation system in Python?"
)

for i in "${!queries[@]}"; do
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "Test $((i+1)): ${queries[$i]}"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""

    response=$(curl -s -X POST "$ORCHESTRATOR_URL/orchestrate" \
      -H "Content-Type: application/json" \
      -d "{\"query\": \"${queries[$i]}\"}")

    echo "$response" | python3 -m json.tool
    echo ""
    echo ""

    sleep 2
done

echo "Tests completed successfully!"
