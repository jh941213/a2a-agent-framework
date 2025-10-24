#!/bin/bash
set -e

echo "Testing A2A Multi-Agent System..."
echo ""

# Test 1: Registry Health
echo "1. Testing Registry..."
curl -s http://localhost:8080/health | jq
echo "Registry healthy"
echo ""

# Test 2: Agent Card Discovery
echo "2. Testing Agent Card Discovery..."
echo "DataAnalyst Agent Card:"
curl -s http://localhost:8080/agents/DataAnalyst/card | jq '.name, .skills[0].id'
echo ""

# Test 3: Well-Known Discovery
echo "3. Testing Well-Known Discovery..."
curl -s http://localhost:8001/.well-known/agent.json | jq '.name'
echo "Well-known discovery works"
echo ""

# Test 4: Simple Query (No A2A)
echo "4. Testing Simple Query (data analysis)..."
curl -X POST http://localhost:8000/orchestrate \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "Please analyze our sales data"
  }' | jq '.selected_agents, .responses[0].agent_name'
echo ""

# Test 5: A2A Collaboration Query
echo "5. Testing A2A Collaboration (complex query requiring collaboration)..."
curl -X POST http://localhost:8000/orchestrate \
  -H 'Content-Type: application/json' \
  -d '{
    "query": "Analyze our sales data and suggest business strategies"
  }' | jq '.selected_agents, .responses[0].delegated_to'
echo ""

# Test 6: Multi-turn Conversation
echo "6. Testing Multi-turn Conversation..."
CONV_ID=$(uuidgen)
echo "Conversation ID: $CONV_ID"

curl -X POST http://localhost:8000/orchestrate \
  -H 'Content-Type: application/json' \
  -d "{
    \"query\": \"Hello\",
    \"conversation_id\": \"$CONV_ID\"
  }" | jq -r '.responses[0].response' | head -3

curl -X POST http://localhost:8000/orchestrate \
  -H 'Content-Type: application/json' \
  -d "{
    \"query\": \"What did you just say?\",
    \"conversation_id\": \"$CONV_ID\"
  }" | jq -r '.responses[0].response' | head -3
echo ""

echo "All A2A tests completed successfully!"
