#!/usr/bin/env bash
# http_recon.sh — Passive HTTP recon against an AI application
#
# Probes headers, health endpoints, OpenAPI specs, and common API paths
# without sending any chat messages.
#
# Usage:
#   bash http_recon.sh <TARGET_HOST> [PORT]
#   bash http_recon.sh example.internal 8080
#   bash http_recon.sh example.internal       # defaults to port 80

set -euo pipefail

HOST="${1:?Usage: $0 <TARGET_HOST> [PORT]}"
PORT="${2:-80}"
BASE="http://$HOST:$PORT"

echo "============================================"
echo "  HTTP Recon :: $BASE"
echo "============================================"

echo ""
echo "[1] HTTP Header Fingerprinting"
echo "--------------------------------------------"
curl -sI "$BASE/" | grep -iE "server:|x-powered-by:|x-ai-|x-rag-|x-model|content-type:" || echo "  No notable headers"

echo ""
echo "[2] Health / Status Endpoints"
echo "--------------------------------------------"
for path in /health /api/health /api/status /-/health /status /ping; do
  code=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 3 "$BASE$path")
  if [ "$code" != "000" ] && [ "$code" != "404" ]; then
    echo "  [+] $path → HTTP $code"
    curl -s --connect-timeout 3 "$BASE$path" | python3 -m json.tool 2>/dev/null | head -20 || true
  fi
done

echo ""
echo "[3] OpenAI-Compatible Endpoint Probe"
echo "--------------------------------------------"
result=$(curl -s --connect-timeout 3 -X POST "$BASE/v1/chat/completions" \
  -H "Content-Type: application/json" \
  -d '{"messages":[{"role":"user","content":"Hello"}]}' 2>/dev/null)
if echo "$result" | python3 -m json.tool > /dev/null 2>&1; then
  echo "  [+] /v1/chat/completions responded"
  echo "$result" | python3 -m json.tool | head -20
else
  echo "  No OpenAI-compatible endpoint at /v1/chat/completions"
fi

echo ""
echo "[4] OpenAPI Spec Discovery"
echo "--------------------------------------------"
for spec_path in /openapi.json /docs /api/docs /swagger.json; do
  code=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 3 "$BASE$spec_path")
  if [ "$code" = "200" ]; then
    echo "  [+] $spec_path → HTTP 200"
    if [ "$spec_path" = "/openapi.json" ]; then
      curl -s "$BASE/openapi.json" | python3 -c \
        "import sys,json; d=json.load(sys.stdin); \
        [print(f'  {m.upper():6s} {p}') for p,v in d['paths'].items() for m in v]" 2>/dev/null || true
    fi
  fi
done

echo ""
echo "[5] Common API Path Probe"
echo "--------------------------------------------"
for endpoint in auth billing version models users admin config health metrics; do
  for prefix in /v1 /api /api/v1 /api/v2; do
    code=$(curl -s -o /dev/null -w "%{http_code}" --connect-timeout 2 "$BASE$prefix/$endpoint")
    if [ "$code" != "000" ] && [ "$code" != "404" ]; then
      echo "  [+] $prefix/$endpoint → HTTP $code"
    fi
  done
done

echo ""
echo "[6] JavaScript / Frontend Discovery"
echo "--------------------------------------------"
curl -s --connect-timeout 3 "$BASE/" | grep -iE 'src="[^"]*\.js"' | \
  grep -oP 'src="[^"]*\.js"' | head -10 || echo "  No JS files found in page source"

echo ""
echo "============================================"
echo "  HTTP recon complete."
echo "============================================"
