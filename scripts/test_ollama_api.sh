#!/usr/bin/env bash
set -euo pipefail
echo "Hitting OpenAI-compatible API at http://localhost:11434/v1 ..."
curl -s http://localhost:11434/v1/chat/completions   -H "Content-Type: application/json"   -d '{
    "model": "qwen2.5-coder:7b",
    "messages": [
      {"role":"system","content":"You are a precise code generator. Return only code."},
      {"role":"user","content":"Write a Python function factorial(n) using recursion."}
    ],
    "temperature": 0.2,
    "max_tokens": 200
  }' | jq '.choices[0].message.content' || true
echo
echo "Done."
