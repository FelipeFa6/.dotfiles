#!/usr/bin/env bash
# Quick question -> concise answer via OpenCode (DeepSeek Flash).
# Usage: ?? <question>
#   echo "question" | ??
#
# Override the model: OPENCODE_QUESTION_MODEL=provider/model ??
set -euo pipefail

MODEL="${OPENCODE_QUESTION_MODEL:-deepseek/deepseek-flash}"

# Read the question from args, or from stdin when piped.
if [[ $# -gt 0 ]]; then
  query="$*"
elif [[ ! -t 0 ]]; then
  query="$(cat)"
else
  printf 'Usage: ?? <question>\n' >&2
  exit 1
fi

if [[ -z "${query//[[:space:]]/}" ]]; then
  printf 'Usage: ?? <question>\n' >&2
  exit 1
fi

# The `short` skill (~/.config/opencode/skills/short) holds the answer style:
# concise, actionable, no preamble and no tool use.
exec opencode run \
  --model "$MODEL" \
  --archived \
  --title "?? ${query:0:60}" \
  "@short

$query"
