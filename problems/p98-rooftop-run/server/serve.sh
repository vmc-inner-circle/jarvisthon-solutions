#!/bin/sh
# 운영 서버 컨테이너(jarvisthon server/start.sh)가 띄운다. node 표준 라이브러리만 쓴다.
cd "$(dirname "$0")"
exec node src/server.mjs --host 0.0.0.0 --port 8098
