#!/bin/bash
# ──────────────────────────────────────────────────────────────
# SCRIP API smoke test script
# Tests all major REST endpoints via curl
#
# Usage:
#   chmod +x scripts/test_api.sh
#   ./scripts/test_api.sh
#
# Requirements: curl, jq (optional — for pretty output)
# ──────────────────────────────────────────────────────────────

BASE="http://localhost:5000/api"
TOKEN=""
ORG_ID=""
SUPPLIER_ID=""

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m' # No Color

pass() { echo -e "${GREEN}✅ PASS${NC}: $1"; }
fail() { echo -e "${RED}❌ FAIL${NC}: $1"; }

check_status() {
  local label=$1
  local expected=$2
  local actual=$3
  if [ "$actual" -eq "$expected" ]; then pass "$label (HTTP $actual)"; else fail "$label (expected $expected, got $actual)"; fi
}

echo ""
echo "═══════════════════════════════════════════════"
echo "  SCRIP API Smoke Tests — $BASE"
echo "═══════════════════════════════════════════════"

# ── 1. Health check ───────────────────────────────
echo -e "\n── 1. Health Check"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/../ping")
check_status "GET /ping" 200 "$STATUS"

# ── 2. Register ───────────────────────────────────
echo -e "\n── 2. Auth: Register"
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE/auth/register" \
  -H "Content-Type: application/json" \
  -c /tmp/scrip_cookies.txt \
  -d '{
    "firstName": "Test",
    "lastName": "User",
    "email": "test.user.smoke@example.com",
    "password": "TestPass123!",
    "organizationName": "Smoke Test Org",
    "industry": "automotive"
  }')
HTTP_CODE=$(echo "$RESPONSE" | tail -1)
BODY=$(echo "$RESPONSE" | head -1)
check_status "POST /auth/register" 201 "$HTTP_CODE"

# ── 3. Login ──────────────────────────────────────
echo -e "\n── 3. Auth: Login"
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE/auth/login" \
  -H "Content-Type: application/json" \
  -c /tmp/scrip_cookies.txt \
  -d '{"email": "test.user.smoke@example.com", "password": "TestPass123!"}')
HTTP_CODE=$(echo "$RESPONSE" | tail -1)
BODY=$(echo "$RESPONSE" | head -1)
check_status "POST /auth/login" 200 "$HTTP_CODE"

TOKEN=$(echo "$BODY" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['data']['accessToken'])" 2>/dev/null)
if [ -n "$TOKEN" ]; then pass "Access token received"; else fail "No access token in response"; fi

# ── 4. Get me ─────────────────────────────────────
echo -e "\n── 4. Auth: Get Me"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/auth/me" \
  -H "Authorization: Bearer $TOKEN")
check_status "GET /auth/me" 200 "$STATUS"

# ── 5. Create supplier ────────────────────────────
echo -e "\n── 5. Suppliers: Create"
RESPONSE=$(curl -s -w "\n%{http_code}" -X POST "$BASE/suppliers" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "name": "Test Textile Co",
    "tier": 1,
    "category": "Textile",
    "criticality": "high",
    "location": {"city": "Surat", "state": "Gujarat", "country": "IN"}
  }')
HTTP_CODE=$(echo "$RESPONSE" | tail -1)
BODY=$(echo "$RESPONSE" | head -1)
check_status "POST /suppliers" 201 "$HTTP_CODE"
SUPPLIER_ID=$(echo "$BODY" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d['data']['supplier']['_id'])" 2>/dev/null)

# ── 6. Get suppliers ──────────────────────────────
echo -e "\n── 6. Suppliers: List"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/suppliers" \
  -H "Authorization: Bearer $TOKEN")
check_status "GET /suppliers" 200 "$STATUS"

# ── 7. Get map suppliers ──────────────────────────
echo -e "\n── 7. Suppliers: Map"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/suppliers/map" \
  -H "Authorization: Bearer $TOKEN")
check_status "GET /suppliers/map" 200 "$STATUS"

# ── 8. Get single supplier ────────────────────────
if [ -n "$SUPPLIER_ID" ]; then
  echo -e "\n── 8. Suppliers: Get by ID"
  STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/suppliers/$SUPPLIER_ID" \
    -H "Authorization: Bearer $TOKEN")
  check_status "GET /suppliers/:id" 200 "$STATUS"
fi

# ── 9. Dashboard ──────────────────────────────────
echo -e "\n── 9. Dashboard"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/dashboard/overview" \
  -H "Authorization: Bearer $TOKEN")
check_status "GET /dashboard/overview" 200 "$STATUS"

# ── 10. Risk events ───────────────────────────────
echo -e "\n── 10. Risk Events"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/risk-events" \
  -H "Authorization: Bearer $TOKEN")
check_status "GET /risk-events" 200 "$STATUS"

# ── 11. Alerts ────────────────────────────────────
echo -e "\n── 11. Alerts"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/alerts" \
  -H "Authorization: Bearer $TOKEN")
check_status "GET /alerts" 200 "$STATUS"

# ── 12. Alerts unread count ───────────────────────
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/alerts/unread-count" \
  -H "Authorization: Bearer $TOKEN")
check_status "GET /alerts/unread-count" 200 "$STATUS"

# ── 13. News ──────────────────────────────────────
echo -e "\n── 13. News"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/news" \
  -H "Authorization: Bearer $TOKEN")
check_status "GET /news" 200 "$STATUS"

# ── 14. Reports ───────────────────────────────────
echo -e "\n── 14. Reports"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" "$BASE/reports" \
  -H "Authorization: Bearer $TOKEN")
check_status "GET /reports" 200 "$STATUS"

# ── 15. Refresh token ─────────────────────────────
echo -e "\n── 15. Auth: Refresh"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE/auth/refresh" \
  -b /tmp/scrip_cookies.txt -c /tmp/scrip_cookies.txt)
check_status "POST /auth/refresh" 200 "$STATUS"

# ── 16. Logout ────────────────────────────────────
echo -e "\n── 16. Auth: Logout"
STATUS=$(curl -s -o /dev/null -w "%{http_code}" -X POST "$BASE/auth/logout" \
  -H "Authorization: Bearer $TOKEN" \
  -b /tmp/scrip_cookies.txt)
check_status "POST /auth/logout" 200 "$STATUS"

rm -f /tmp/scrip_cookies.txt
echo -e "\n═══════════════════════════════════════════════"
echo "  Smoke tests complete"
echo "═══════════════════════════════════════════════"
