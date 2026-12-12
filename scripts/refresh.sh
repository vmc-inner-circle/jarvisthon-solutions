#!/usr/bin/env bash
# 운영 서버 제출 기록을 받아 풀이를 다시 만든다(제출 기록 파일은 끝나면 지운다).
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
bundle="${1:-$here/../jarvisthon/server/problems}"
log="$(mktemp -t jt-practice).jsonl"
trap 'rm -f "$log"' EXIT
fly ssh console -a jarvisthon -C "cat /data/practice.jsonl" > "$log" 2>/dev/null
python3 "$here/scripts/build.py" "$bundle" "$log"
