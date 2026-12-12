#!/bin/sh
# p34 문항 서버 — 공개 서버 컨테이너(jarvisthon server/start.sh)가 띄운다(12/12 최수민: 맥 + 임시 터널에서 옮김).
# 거래처 역할 AI는 Claude API haiku(ANTHROPIC_API_KEY = fly secrets, Claude Startups 크레딧 키). 연습 판만 연다(점수 = 연습 PASS).
# 상태는 메모리에만 있다 — 재배포·재시작하면 진행 중 세션이 사라진다.
# 맥에서 예전처럼 claude CLI로 띄우려면(백업): P34_PROVIDER=claude-cli JARVISTHON_P05_MODEL=haiku HOST=127.0.0.1 sh server/serve.sh
HERE="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$HERE"
PROVIDER="${P34_PROVIDER:-anthropic}"
if [ "$PROVIDER" = anthropic ] && [ -z "${ANTHROPIC_API_KEY:-}" ]; then
  # start.sh가 죽은 문항 서버를 2초마다 다시 띄우므로, 키가 없으면 로그만 남기고 오래 쉰다
  echo "[p34] ANTHROPIC_API_KEY 없음 — 문항 서버를 띄우지 않는다(fly secrets set 뒤 재배포)" >&2
  exec sleep 3600
fi
# claude CLI(백업 경로)가 이 레포의 CLAUDE.md를 읽지 않게 빈 폴더에서 돌린다
cd "$(mktemp -d)"
exec uv run -q --no-project --python 3.11 python -m p05.server.app --variant practice \
  --host "${HOST:-0.0.0.0}" --port "${PORT_P34:-8034}" --provider "$PROVIDER"
