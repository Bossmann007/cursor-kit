#!/usr/bin/env bash
set -uo pipefail
cd "$(git rev-parse --show-toplevel)"
TERMS_B64='ZW56b3xib3NzbWFubnxvcGVuYm90fHB1Y3ByfGNsaW5pY3xtYXJpYQ=='
HANDLE_B64='Qm9zc21hbm4wMDc='
pattern=$(printf '%s' "$TERMS_B64" | base64 -d)
handle=$(printf '%s' "$HANDLE_B64" | base64 -d)
echo "check-public: excluded docs/estack/" >&2
hits=$(git grep -niE "$pattern" -- . ':!docs/estack/' |
  sed -E "s@https://github\.com/${handle}/estack((\.git)?([^A-Za-z0-9._-]|\.([^A-Za-z0-9_-]|\$)|\$))@\1@g" |
  grep -v '^LICENSE:3:' | grep -iE "$pattern")
[ -n "$hits" ] && printf '%s\n' "$hits"
count=$(printf '%s' "$hits" | grep -c .)
echo "count: $count"
[ "$count" -eq 0 ]
