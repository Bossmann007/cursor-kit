#!/usr/bin/env bash
set -uo pipefail
export LC_ALL=C
cd "$(git rev-parse --show-toplevel)" || exit 2
TERMS_B64='ZW56b3xib3NzbWFubnxvcGVuYm90fHB1Y3ByfGNsaW5pY3xtYXJpYQ=='
HANDLE_B64='Qm9zc21hbm4wMDc='
pattern=$(printf '%s' "$TERMS_B64" | base64 -d)
handle=$(printf '%s' "$HANDLE_B64" | base64 -d)
[ -n "$pattern" ] && [ -n "$handle" ] || { echo "check-public: cannot decode the terms" >&2; exit 2; }
sep=$'\001'
echo "check-public: excluded docs/estack/; not searched: UTF-16 files, file names" >&2
raw=$(git grep -z -anE -i "$pattern" -- . ':!docs/estack/' | tr '\0' '\001')
[ $? -le 1 ] || { echo "check-public: git grep failed" >&2; exit 2; }
record="^[^${sep}]+${sep}[0-9]+${sep}"
[ -z "$(printf '%s\n' "$raw" | grep -avE "$record")" ] || { echo "check-public: unparsable grep record" >&2; exit 2; }
hits=$(printf '%s\n' "$raw" |
  sed -E "s@https://github\.com/${handle}/estack((\.git)?([^A-Za-z0-9._-]|\.([^A-Za-z0-9_-]|\$)|\$))@\1@g" |
  grep -av "^LICENSE${sep}3${sep}" | grep -aiE "${record}.*(${pattern})")
[ -n "$hits" ] && printf '%s\n' "$hits" | tr '\001' ':'
count=$(printf '%s' "$hits" | grep -ac .)
echo "count: $count"
[ "$count" -eq 0 ]
