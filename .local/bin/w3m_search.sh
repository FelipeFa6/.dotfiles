#!/usr/bin/env bash
# Search DuckDuckGo Lite in w3m.
# Usage: ? <query>
set -euo pipefail

query="$*"
if [[ -z "$query" ]]; then
  exec w3m 'https://lite.duckduckgo.com/lite/'
fi

# Minimal URL encoding for common searches: spaces -> +
# (Good enough for typical queries; avoids extra deps.)
encoded="${query// /+}"
exec w3m "https://lite.duckduckgo.com/lite/?q=${encoded}"
