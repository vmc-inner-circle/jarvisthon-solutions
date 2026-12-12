#!/usr/bin/env bash
# 풀이 마감(현황판 closed) 또는 19:00 KST가 지나면 최종 기록으로 다시 만들고 push한 뒤 레포를 공개로 바꾼다.
set -euo pipefail
cd "$(dirname "$0")/.."
until curl -s https://jarvisthon.vibemafiaclub.com/api/board | python3 -c "import json,sys;sys.exit(0 if json.load(sys.stdin).get('closed') else 1)" \
  || [ "$(TZ=Asia/Seoul date +%H%M)" -ge 1900 ]; do sleep 60; done
sleep 120  # 마감 직전 제출이 기록에 들어갈 시간
git pull -q --rebase
./scripts/refresh.sh
git add -A problems README.md
git diff --cached --quiet || git commit -qm "chore: 자비스톤 마감 뒤 최종 제출 기록으로 참가자 풀이를 다시 모은다

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
git push -q
gh repo edit vmc-inner-circle/jarvisthon-solutions --visibility public --accept-visibility-change-consequences
gh repo view vmc-inner-circle/jarvisthon-solutions --json visibility -q .visibility
