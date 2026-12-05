#!/usr/bin/env bash
set -uo pipefail
export LC_ALL=C
cd "$(git rev-parse --show-toplevel)" || exit 2
TERMS_B64='ZW56b3xib3NzbWFubnxvcGVuYm90fHB1Y3ByfGNsaW5pY3xtYXJpYQ=='
HANDLE_B64='Qm9zc21hbm4wMDc='
pattern=$(printf '%s' "$TERMS_B64" | base64 -d)
handle=$(printf '%s' "$HANDLE_B64" | base64 -d)
[ -n "$pattern" ] && [ -n "$handle" ] || { echo "check-public: cannot decode the terms" >&2; exit 2; }
echo "check-public: excluded docs/estack/" >&2
raw=$(git grep -anE -i "$pattern" -- . ':!docs/estack/')
[ $? -le 1 ] || { echo "check-public: git grep failed" >&2; exit 2; }
hits=$(printf '%s\n' "$raw" |
  sed -E "s@https://github\.com/${handle}/estack((\.git)?([^A-Za-z0-9._-]|\.([^A-Za-z0-9_-]|\$)|\$))@\1@g" |
  grep -v '^LICENSE:3:' | grep -iE "^[^:]+:[0-9]+:.*(${pattern})")
[ -n "$hits" ] && printf '%s\n' "$hits"
count=$(printf '%s' "$hits" | grep -c .)
echo "count: $count"
[ "$count" -eq 0 ]
