#!/usr/bin/env bash
set -euo pipefail
echo "Hitting codegen-service at http://localhost:8080/complete ..."
curl -s http://localhost:8080/complete -H "Content-Type: application/json" -d '{
  "language": "python",
  "prompt": "Implement is_palindrome(s) ignoring non-alphanumerics and case.",
  "max_tokens": 200,
  "model": "qwen2.5-coder:7b"
}' | jq .code || true
echo
echo "Done."
