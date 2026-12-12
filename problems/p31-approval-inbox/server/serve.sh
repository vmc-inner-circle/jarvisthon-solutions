#!/bin/sh
# 운영 서버 컨테이너(jarvisthon server/start.sh)가 띄운다. 연습 판만 연다(점수 = 연습 PASS, 12/11).
# 이미지는 미리 그린 seed 0~99 판을 R2 공개 주소(JV_IMAGE_BASE_URL)로 넘긴다. 비우면 JV_IMAGE_DIR, 그것도 없으면 그때 그린다.
cd "$(dirname "$0")"
export JV_IMAGE_BASE_URL="${JV_IMAGE_BASE_URL-https://pub-5d41c476e0014ccdafc006a441a8c719.r2.dev}"
export JV_IMAGE_DIR="${JV_IMAGE_ROOT:-/data/jv-images}/p31"
exec uv run -q --no-project --python 3.11 --with 'pillow>=11' python -m jarvisthon.problems.p02.server.app --variant practice --host 0.0.0.0 --port 8031
