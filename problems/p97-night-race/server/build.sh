#!/bin/sh
# 브라우저 코드 묶기 — src/game.js + src/sim.mjs → static/game.js (압축). three.js는 static/three.module.min.js(r160) 그대로.
cd "$(dirname "$0")/src"
exec npx -y esbuild@0.24.0 game.js --bundle --format=esm --minify --external:/static/three.module.min.js --outfile=../static/game.js
