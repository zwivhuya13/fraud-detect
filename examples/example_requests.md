# Example API Requests

This document contains example curl commands for testing the Fraud Detection API.

## Table of Contents
- [Authentication](#authentication)
- [Clean Transactions](#clean-transactions)
- [Risky Transactions](#risky-transactions)
- [Querying Transactions](#querying-transactions)
- [Audit Trails](#audit-trails)
- [Invalid Requests](#invalid-requests)

---

## Authentication

### 1. Register a User

```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo_user",
    "password": "SecurePass123!"
  }'
```

**Expected Response (201):**
```json
{
  "id": "uuid-here",
  "username": "demo_user"
}
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo_user",
    "password": "SecurePass123!"
  }'
```

**Expected Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Important:** Save the access_token and use it in subsequent requests:
```bash
export TOKEN="your-token-here"
```

---

## Clean Transactions

### 1. Normal Transaction (Low Risk)

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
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
    "transaction_time": "2024-01-15T14:30:00",
    "local_hour": 14
  }'
```

**Expected Response:**
- `fraud_score`: 0.0
- `risk_level`: "low"
- `status`: "approved"
- `triggered_rules`: []

### 2. Small Online Purchase

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_002",
    "amount": 299.99,
    "merchant_name": "Takealot",
    "merchant_category_code": "5399",
    "payment_method": "credit_card",
    "is_virtual_card": false,
    "country_code": "ZA",
    "ip_address": "41.71.85.201",
    "uses_proxy": false,
    "uses_vpn": false,
    "uses_tor": false,
    "account_age_days": 365,
    "recent_failed_logins": 0,
    "recent_password_resets": 0,
    "transaction_time": "2024-01-15T10:15:00",
    "local_hour": 10
  }'
```

---

## Risky Transactions

### 1. High-Risk Country

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_003",
    "amount": 1200.00,
    "merchant_name": "International Store",
    "merchant_category_code": "5399",
    "payment_method": "credit_card",
    "is_virtual_card": false,
    "country_code": "NG",
    "ip_address": "197.210.55.23",
    "uses_proxy": false,
    "uses_vpn": false,
    "uses_tor": false,
    "account_age_days": 180,
    "recent_failed_logins": 0,
    "recent_password_resets": 0,
    "transaction_time": "2024-01-15T16:45:00",
    "local_hour": 16
  }'
```

**Expected Response:**
- `fraud_score`: 20.0
- `risk_level`: "low" or "medium"
- `status`: "approved" or "flagged"
- `triggered_rules`: Contains "high_risk_country"

### 2. TOR Network Usage (Critical Risk)

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_004",
    "amount": 2500.00,
    "merchant_name": "Electronics Store",
    "merchant_category_code": "5732",
    "payment_method": "credit_card",
    "is_virtual_card": false,
    "country_code": "ZA",
    "ip_address": "185.220.101.34",
    "uses_proxy": false,
    "uses_vpn": false,
    "uses_tor": true,
    "account_age_days": 90,
    "recent_failed_logins": 0,
    "recent_password_resets": 0,
    "transaction_time": "2024-01-15T22:30:00",
    "local_hour": 22
  }'
```

**Expected Response:**
- `fraud_score`: 25.0+
- `risk_level`: "medium"
- `triggered_rules`: Contains "proxy_vpn_tor_usage"

### 3. Unusual Time (2-4 AM)

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_005",
    "amount": 850.00,
    "merchant_name": "Online Retailer",
    "merchant_category_code": "5399",
    "payment_method": "credit_card",
    "is_virtual_card": false,
    "country_code": "ZA",
    "ip_address": "105.184.23.45",
    "uses_proxy": false,
    "uses_vpn": false,
    "uses_tor": false,
    "account_age_days": 200,
    "recent_failed_logins": 0,
    "recent_password_resets": 0,
    "transaction_time": "2024-01-16T03:15:00",
    "local_hour": 3
  }'
```

**Expected Response:**
- `fraud_score`: 15.0
- `triggered_rules`: Contains "unusual_login_time"

### 4. New Account + High Value

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_006",
    "amount": 8500.00,
    "merchant_name": "Luxury Goods",
    "merchant_category_code": "5094",
    "payment_method": "credit_card",
    "is_virtual_card": false,
    "country_code": "ZA",
    "ip_address": "41.71.85.201",
    "uses_proxy": false,
    "uses_vpn": false,
    "uses_tor": false,
    "account_age_days": 7,
    "recent_failed_logins": 0,
    "recent_password_resets": 0,
    "transaction_time": "2024-01-15T18:00:00",
    "local_hour": 18
  }'
```

**Expected Response:**
- `fraud_score`: 25.0
- `risk_level`: "medium"
- `triggered_rules`: Contains "new_account_high_value"

### 5. Virtual Card High Value

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_007",
    "amount": 12000.00,
    "merchant_name": "International Vendor",
    "merchant_category_code": "5399",
    "payment_method": "virtual_card",
    "is_virtual_card": true,
    "country_code": "ZA",
    "ip_address": "105.184.23.45",
    "uses_proxy": false,
    "uses_vpn": false,
    "uses_tor": false,
    "account_age_days": 450,
    "recent_failed_logins": 0,
    "recent_password_resets": 0,
    "transaction_time": "2024-01-15T15:20:00",
    "local_hour": 15
  }'
```

**Expected Response:**
- `fraud_score`: 20.0
- `triggered_rules`: Contains "virtual_card_high_value"

### 6. Gambling Transaction

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_008",
    "amount": 3500.00,
    "merchant_name": "Online Casino",
    "merchant_category_code": "7995",
    "payment_method": "credit_card",
    "is_virtual_card": false,
    "country_code": "ZA",
    "ip_address": "41.71.85.201",
    "uses_proxy": false,
    "uses_vpn": false,
    "uses_tor": false,
    "account_age_days": 100,
    "recent_failed_logins": 0,
    "recent_password_resets": 0,
    "transaction_time": "2024-01-15T20:30:00",
    "local_hour": 20
  }'
```

**Expected Response:**
- `fraud_score`: 15.0
- `triggered_rules`: Contains "high_risk_merchant"

### 7. Account Takeover Pattern

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_009",
    "amount": 1800.00,
    "merchant_name": "Electronics",
    "merchant_category_code": "5732",
    "payment_method": "credit_card",
    "is_virtual_card": false,
    "country_code": "ZA",
    "ip_address": "105.184.23.45",
    "uses_proxy": false,
    "uses_vpn": false,
    "uses_tor": false,
    "account_age_days": 500,
    "recent_failed_logins": 8,
    "recent_password_resets": 3,
    "transaction_time": "2024-01-15T17:45:00",
    "local_hour": 17
  }'
```

**Expected Response:**
- `fraud_score`: 20.0
- `triggered_rules`: Contains "frequent_password_reset"

### 8. Multiple Red Flags (Should be BLOCKED)

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_010",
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
    "transaction_time": "2024-01-16T02:45:00",
    "local_hour": 2
  }'
```

**Expected Response:**
- `fraud_score`: 80.0+ (CRITICAL)
- `risk_level`: "critical"
- `status`: "blocked"
- `is_fraudulent`: true
- Multiple rules triggered

---

## Querying Transactions

### 1. Get Specific Transaction

```bash
# Replace TRANSACTION_ID with actual ID from previous response
curl -X GET "http://localhost:8000/api/v1/transactions/TRANSACTION_ID" \
  -H "Authorization: Bearer $TOKEN"
```

### 2. Query by User ID

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/query" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_001",
    "limit": 50,
    "offset": 0
  }'
```

### 3. Query Flagged Transactions

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/query" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "is_fraudulent": true,
    "limit": 100,
    "offset": 0
  }'
```

### 4. Query by Risk Level

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/query" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "risk_level": "high",
    "limit": 50,
    "offset": 0
  }'
```

### 5. Query by Amount Range

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/query" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "min_amount": 1000.0,
    "max_amount": 5000.0,
    "limit": 50,
    "offset": 0
  }'
```

### 6. Get Fraud Statistics

```bash
curl -X GET "http://localhost:8000/api/v1/transactions/statistics/fraud" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
{
  "total_transactions": 10,
  "fraudulent_transactions": 3,
  "fraud_rate": 30.0,
  "average_fraud_score": 35.5,
  "by_status": {
    "pending": 0,
    "approved": 5,
    "flagged": 4,
    "blocked": 1
  },
  "by_risk_level": {
    "low": 6,
    "medium": 3,
    "high": 0,
    "critical": 1
  }
}
```

---

## Audit Trails

### 1. Get Transaction Audit Trail

```bash
# Replace TRANSACTION_ID with actual ID
curl -X GET "http://localhost:8000/api/v1/audit/transaction/TRANSACTION_ID" \
  -H "Authorization: Bearer $TOKEN"
```

### 2. Get User Audit Trail

```bash
curl -X GET "http://localhost:8000/api/v1/audit/user/customer_001?limit=50" \
  -H "Authorization: Bearer $TOKEN"
```

---

## Rules Information

### 1. Get Active Rules

```bash
curl -X GET "http://localhost:8000/api/v1/rules/" \
  -H "Authorization: Bearer $TOKEN"
```

**Expected Response:**
```json
[
  {
    "name": "high_transaction_amount",
    "description": "Transaction amount significantly higher than user average",
    "max_risk_score": 25.0
  },
  {
    "name": "unusual_login_time",
    "description": "Transaction during suspicious hours (2-4 AM local time)",
    "max_risk_score": 15.0
  },
  ...
]
```

### 2. Get Rules System Info

```bash
curl -X GET "http://localhost:8000/api/v1/rules/info" \
  -H "Authorization: Bearer $TOKEN"
```

---

## Invalid Requests

### 1. Missing Required Fields

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_001",
    "amount": 100.0
  }'
```

**Expected Response (422):**
```json
{
  "detail": [
    {
      "loc": ["body", "payment_method"],
      "msg": "field required",
      "type": "value_error.missing"
    },
    ...
  ]
}
```

### 2. Invalid Amount (Negative)

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_001",
    "amount": -100.0,
    "payment_method": "card",
    "transaction_time": "2024-01-15T14:30:00"
  }'
```

**Expected Response (422):** Validation error for negative amount

### 3. Invalid Country Code

```bash
curl -X POST "http://localhost:8000/api/v1/transactions/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "user_id": "customer_001",
    "amount": 100.0,
    "payment_method": "card",
    "country_code": "INVALID",
    "transaction_time": "2024-01-15T14:30:00"
  }'
```

**Expected Response (422):** Validation error for country code

### 4. No Authentication Token

```bash
curl -X GET "http://localhost:8000/api/v1/transactions/123"
```

**Expected Response (403):**
```json
{
  "detail": "Not authenticated"
}
```

### 5. Invalid Token

```bash
curl -X GET "http://localhost:8000/api/v1/rules/" \
  -H "Authorization: Bearer invalid-token-here"
```

**Expected Response (401):**
```json
{
  "detail": "Could not validate credentials"
}
```

---

## Testing Flow

**Recommended Testing Sequence:**

1. **Setup**: Register user → Login → Save token
2. **Clean Transaction**: Submit normal transaction → Verify approved
3. **Single Risk Factor**: Submit transaction with one red flag → Verify flagged
4. **Multiple Risk Factors**: Submit high-risk transaction → Verify blocked
5. **Query**: Retrieve transactions with filters
6. **Audit**: Check audit trail for explainability
7. **Statistics**: View fraud statistics
8. **Invalid Cases**: Test error handling

**Tip:** Use the Swagger UI at http://localhost:8000/docs for interactive testing!
