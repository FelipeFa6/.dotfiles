#!/usr/bin/env bash
# Show the DeepSeek API account balance for a given API key.
#
# Usage:
#   deepseek-api-usage.sh <api-key>
#   DEEPSEEK_API_KEY=sk-... deepseek-api-usage.sh
#
# Note: DeepSeek's public API only exposes account balance, not a spend history.
set -euo pipefail

key="${1:-${DEEPSEEK_API_KEY:-}}"
if [[ -z "$key" ]]; then
    printf 'usage: %s <api-key>\n' "${0##*/}" >&2
    exit 2
fi

resp=$(curl -sS --max-time 20 -w '\n%{http_code}' \
    -H "Authorization: Bearer $key" \
    -H 'Accept: application/json' \
    https://api.deepseek.com/user/balance)

body=${resp%$'\n'*}
code=${resp##*$'\n'}

if [[ "$code" != "200" ]]; then
    printf 'error: HTTP %s\n%s\n' "$code" "$body" >&2
    exit 1
fi

if command -v jq >/dev/null 2>&1; then
    printf '%s\n' "$body" | jq -r '
        "DeepSeek API balance",
        "  available: \(.is_available)",
        (.balance_infos[]
            | "  \(.currency): total \(.total_balance)"
              + " (granted \(.granted_balance), topped up \(.topped_up_balance))")
    '
else
    printf '%s\n' "$body"
fi
