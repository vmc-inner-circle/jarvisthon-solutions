#!/bin/sh
# 운영 서버 컨테이너(jarvisthon server/start.sh)가 띄운다. 의존성 없는 node 서버(컨테이너에 node 22가 있다).
# 브라우저 코드(static/game.js)는 server/src/game.js·sim.mjs를 묶은 것 — 고치면 server/build.sh로 다시 묶는다.
cd "$(dirname "$0")"
exec node src/server.mjs --host 0.0.0.0 --port 8097
