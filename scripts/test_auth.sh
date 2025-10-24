#!/bin/bash
set -e

echo "Testing OAuth2 Authentication and RBAC System"
echo ""

API_GATEWAY="http://localhost:8100"
TOOL_GATEWAY="http://localhost:8200"

echo "1. Login as admin"
ADMIN_TOKEN=$(curl -s -X POST "$API_GATEWAY/auth/login" \
  -H 'Content-Type: application/json' \
  -d '{"username": "admin", "password": "admin123"}' | jq -r '.access_token')

echo "Admin token: ${ADMIN_TOKEN:0:20}..."
echo ""

echo "2. Get admin user info"
curl -s -X GET "$API_GATEWAY/auth/me" \
  -H "Authorization: Bearer $ADMIN_TOKEN" | jq
echo ""

echo "3. List tools available to admin"
curl -s -X GET "$TOOL_GATEWAY/tools" \
  -H "Authorization: Bearer $ADMIN_TOKEN" | jq
echo ""

echo "4. Execute tool as admin (get_current_time)"
curl -s -X POST "$TOOL_GATEWAY/tools/execute" \
  -H "Authorization: Bearer $ADMIN_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"tool_name": "get_current_time", "parameters": {"timezone": "Asia/Seoul"}}' | jq
echo ""

echo "5. Login as basic user"
USER_TOKEN=$(curl -s -X POST "$API_GATEWAY/auth/login" \
  -H 'Content-Type: application/json' \
  -d '{"username": "user", "password": "user123"}' | jq -r '.access_token')

echo "User token: ${USER_TOKEN:0:20}..."
echo ""

echo "6. List tools available to basic user"
curl -s -X GET "$TOOL_GATEWAY/tools" \
  -H "Authorization: Bearer $USER_TOKEN" | jq
echo ""

echo "7. Execute allowed tool as basic user (get_current_time)"
curl -s -X POST "$TOOL_GATEWAY/tools/execute" \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"tool_name": "get_current_time", "parameters": {"timezone": "UTC"}}' | jq
echo ""

echo "8. Try to execute forbidden tool as basic user (deploy_service) - should fail"
curl -s -X POST "$TOOL_GATEWAY/tools/execute" \
  -H "Authorization: Bearer $USER_TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"tool_name": "deploy_service", "parameters": {}}' | jq
echo ""

echo "9. Login as researcher"
RESEARCHER_TOKEN=$(curl -s -X POST "$API_GATEWAY/auth/login" \
  -H 'Content-Type: application/json' \
  -d '{"username": "researcher", "password": "researcher123"}' | jq -r '.access_token')

echo "10. List tools available to researcher"
curl -s -X GET "$TOOL_GATEWAY/tools" \
  -H "Authorization: Bearer $RESEARCHER_TOKEN" | jq
echo ""

echo "All authentication and RBAC tests completed!"
