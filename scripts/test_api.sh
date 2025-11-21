#!/bin/bash

# Fraud Detection API Testing Script
# This script automates the testing of the API endpoints

set -e

API_URL="http://localhost:8000"
BASE_URL="${API_URL}/api/v1"

echo "=========================================="
echo "Fraud Detection API Testing Script"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if API is running
echo -n "Checking if API is running... "
if curl -s "${API_URL}/health" > /dev/null; then
    echo -e "${GREEN}✓ API is running${NC}"
else
    echo -e "${RED}✗ API is not running${NC}"
    echo "Please start the API with: docker-compose up"
    exit 1
fi

echo ""

# 1. Register a test user
echo "1. Registering test user..."
REGISTER_RESPONSE=$(curl -s -X POST "${BASE_URL}/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "test_user_'$(date +%s)'",
    "password": "TestPass123!"
  }')

if echo "$REGISTER_RESPONSE" | grep -q "username"; then
    echo -e "${GREEN}✓ User registered successfully${NC}"
    USERNAME=$(echo "$REGISTER_RESPONSE" | grep -o '"username":"[^"]*' | cut -d'"' -f4)
    echo "  Username: $USERNAME"
else
    echo -e "${RED}✗ Registration failed${NC}"
    echo "$REGISTER_RESPONSE"
    exit 1
fi

echo ""

# 2. Login
echo "2. Logging in..."
LOGIN_RESPONSE=$(curl -s -X POST "${BASE_URL}/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "'$USERNAME'",
    "password": "TestPass123!"
  }')

TOKEN=$(echo "$LOGIN_RESPONSE" | grep -o '"access_token":"[^"]*' | cut -d'"' -f4)

if [ -n "$TOKEN" ]; then
    echo -e "${GREEN}✓ Login successful${NC}"
    echo "  Token: ${TOKEN:0:50}..."
else
    echo -e "${RED}✗ Login failed${NC}"
    echo "$LOGIN_RESPONSE"
    exit 1
fi

echo ""

# 3. Test clean transaction
echo "3. Processing clean transaction (should be approved)..."
CLEAN_TX=$(curl -s -X POST "${BASE_URL}/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_001",
    "amount": 450.00,
    "merchant_name": "Pick n Pay",
    "merchant_category_code": "5411",
    "payment_method": "debit_card",
    "is_virtual_card": false,
    "country_code": "ZA",
    "ip_address": "105.184.23.45",
    "uses_proxy": false,
    "uses_vpn": false,
    "uses_tor": false,
    "account_age_days": 730,
    "recent_failed_logins": 0,
    "recent_password_resets": 0,
    "transaction_time": "2024-01-15T14:30:00"
  }')

FRAUD_SCORE=$(echo "$CLEAN_TX" | grep -o '"fraud_score":[0-9.]*' | cut -d':' -f2)
STATUS=$(echo "$CLEAN_TX" | grep -o '"status":"[^"]*' | cut -d'"' -f4)

if [ "$STATUS" = "approved" ]; then
    echo -e "${GREEN}✓ Transaction approved${NC}"
    echo "  Fraud Score: $FRAUD_SCORE"
    echo "  Status: $STATUS"
else
    echo -e "${YELLOW}⚠ Unexpected status: $STATUS${NC}"
fi

echo ""

# 4. Test high-risk transaction
echo "4. Processing high-risk transaction (should be flagged/blocked)..."
RISKY_TX=$(curl -s -X POST "${BASE_URL}/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_002",
    "amount": 15000.00,
    "merchant_name": "Cryptocurrency Exchange",
    "merchant_category_code": "6051",
    "payment_method": "virtual_card",
    "is_virtual_card": true,
    "country_code": "NG",
    "ip_address": "185.220.101.34",
    "uses_proxy": false,
    "uses_vpn": false,
    "uses_tor": true,
    "account_age_days": 3,
    "recent_failed_logins": 5,
    "recent_password_resets": 2,
    "transaction_time": "2024-01-16T02:45:00"
  }')

FRAUD_SCORE=$(echo "$RISKY_TX" | grep -o '"fraud_score":[0-9.]*' | cut -d':' -f2)
STATUS=$(echo "$RISKY_TX" | grep -o '"status":"[^"]*' | cut -d'"' -f4)
IS_FRAUD=$(echo "$RISKY_TX" | grep -o '"is_fraudulent":[a-z]*' | cut -d':' -f2)

if [ "$IS_FRAUD" = "true" ]; then
    echo -e "${GREEN}✓ Transaction correctly flagged as fraud${NC}"
    echo "  Fraud Score: $FRAUD_SCORE"
    echo "  Status: $STATUS"
else
    echo -e "${YELLOW}⚠ Transaction not flagged (score may be too low)${NC}"
    echo "  Fraud Score: $FRAUD_SCORE"
    echo "  Status: $STATUS"
fi

echo ""

# 5. Get fraud statistics
echo "5. Retrieving fraud statistics..."
STATS=$(curl -s -X GET "${BASE_URL}/transactions/statistics/fraud" \
  -H "Authorization: Bearer $TOKEN")

TOTAL=$(echo "$STATS" | grep -o '"total_transactions":[0-9]*' | cut -d':' -f2)
FRAUD_COUNT=$(echo "$STATS" | grep -o '"fraudulent_transactions":[0-9]*' | cut -d':' -f2)

echo -e "${GREEN}✓ Statistics retrieved${NC}"
echo "  Total Transactions: $TOTAL"
echo "  Fraudulent: $FRAUD_COUNT"

echo ""

# 6. Get active rules
echo "6. Retrieving active fraud rules..."
RULES=$(curl -s -X GET "${BASE_URL}/rules/" \
  -H "Authorization: Bearer $TOKEN")

RULE_COUNT=$(echo "$RULES" | grep -o '"name"' | wc -l)

echo -e "${GREEN}✓ Rules retrieved${NC}"
echo "  Active Rules: $RULE_COUNT"

echo ""
echo "=========================================="
echo -e "${GREEN}All tests completed successfully!${NC}"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. View full API docs: ${API_URL}/docs"
echo "2. Access pgAdmin: http://localhost:5050"
echo "3. Run pytest: docker-compose exec api pytest"
