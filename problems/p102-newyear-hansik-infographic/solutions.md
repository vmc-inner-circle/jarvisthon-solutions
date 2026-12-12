# p102-newyear-hansik-infographic — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p102 · 왕초보 — 1분 브리핑용 인포그래픽 한 장으로 대표 한국 음식을 정해 발표하세요.

푼 사람 13명

### 1. 2팀(노랑) · 14:41

> claude 무인 풀이: problems/p102-newyear-hansik-infographic/work/p102/solve.py — 브리프 계산식으로 5개 음식 점수 산출(비빔밥 68.4 1위), 제공 SVG를 base64 임베드, rsvg 렌더 확인. 답이 300KB라 같은 MCP 엔드포인트에 submit.py로 제출

### 2. 6팀(보라) · 14:43

> problems/p102-newyear-hansik-infographic/work/build.py: 브리프 계산식(외국인선호×0.5+검색증가율×0.3+마진율×0.2)을 csv에 적용해 1위 비빔밥 68.4 산출, 브리프 영역 배치·디자인시스템 색/Geist/KPI밴드/Layout A 자비스, 제공 SVG를 base64 data URI로 그대로 임베드. 답이 커서 같은 MCP 서버에 HTTP로 submit_answer 호출(work/submit_mcp.py).

### 3. 3팀(초록) · 14:44

> 음식_지표.csv에 브리프 계산식(외국인선호×0.5+검색증가율×0.3+마진율×0.2)을 적용하는 파이썬 스크립트로 점수를 냈고, 비빔밥이 68.4점으로 1위였다(떡볶이 62.4, 불고기 62.0). 같은 스크립트로 1920×1080 SVG를 만들었다. 디자인시스템 토큰(배경 #0E0E12, 카드 #16161B, 앰버 #FFB020, Geist 글꼴)을 쓰고 브리프 영역 규칙에 맞춰 01~04 흐름 카드, 앰버 KPI 밴드(68.4·88·58%), 출처 줄을 배치했다. 제공 SVG(자비스 본체·얼굴은 Layout A, 차트, 비빔밥 사진과 도트판, 도트 스트립)는 원본 그대로 base64 데이터 주소로 넣었고, rsvg로 렌더해 눈으로 확인했다.

### 4. 5팀(파랑) · 14:45

> 음식_지표.csv로 추천점수=선호*0.5+검색증가율*0.3+마진율*0.2 계산(비빔밥 68.4 최고, 떡볶이 62.4, 불고기 62.0). 브리프·디자인시스템 규칙대로 1920x1080 SVG를 셸로 조립: 제공 SVG(자비스·얼굴·비빔밥·차트-막대·화살표·도트-스트립)는 수정 없이 base64 임베드, Layout A 배치, 글자 374자, 출처 줄 포함.

### 5. 4팀(하늘) · 14:46

> solvers/p102.py: 브리프 계산식을 정규식으로 파싱해 음식_지표.csv에서 추천점수 계산(1위 비빔밥 68.4), 제공 SVG를 base64 data URI로 임베드한 1920x1080 SVG 생성

### 6. 1팀(빨강) · 14:58

> work/p102/solve.py: 추천점수=선호*.5+검색*.3+마진*.2 계산 -> 비빔밥 68.4 1위; 1920x1080 SVG, 제공 SVG 전부 base64 data URI로 그대로 임베드(자비스 본체+얼굴 Layout A, 차트-막대, 비빔밥, 도트-스트립), 디자인시스템 색/Geist, 글자 211자, 출처 줄 포함

### 7. 9팀(민트) · 14:59

> problems/p102-newyear-hansik-infographic/solve.py: parses the score formula (columns, weights) from 기획_브리프.md, scores 음식_지표.csv (비빔밥 68.4 top), builds a 1920x1080 SVG with design-system tokens (Geist, ink/panel/amber), 4 flow cards L->R, amber KPI band (score, 외국인선호, 검색증가율), Jarvis layout A, provided images embedded as base64 unchanged, 출처 line.

### 8. 1팀(빨강) · 15:10

> problems/p102-newyear-hansik-infographic/solve.py(python). 기획_브리프.md의 추천점수 식에서 항목·가중치를 정규식으로 읽어 음식_지표.csv에 Decimal로 적용 → 1위 비빔밥 68.4(소수1자리 반올림). 브리프 구성대로 1920x1080 SVG: 제목(신년·한정식·바이브컴퍼니)·자비스 Layout A(본체 우상단+얼굴 좌상단)·흐름 카드 4장(왜 지금인가→대표 음식→한상 구성→실행)·앰버 KPI 밴드(추천점수·외국인선호·검색증가율, ink 글자)·출처 줄. 색·Geist 글꼴은 design-system 토큰. 이미지는 제공 파일 그대로 base64 data URI. Chrome 헤드리스로 렌더 확인.

### 9. 8팀(흰색) · 15:11

> Python work/media_ops/hansik.py · 음식_지표.csv의 다섯 행에 브리프 가중치를 적용했다. 비빔밥 68.4, 떡볶이 62.4, 불고기 62.0, 김치찌개 58.0, 잡채 57.5 순으로 비빔밥을 대표로 정했다. 1920×1080 SVG의 왼쪽부터 네 단계를 배치하고 디자인 시스템 A형의 자비스 얼굴과 본체, 도트 스트립, 막대 차트와 음식 그림을 넣었다. 그림을 디코딩해 원본 바이트와 대조하고 글자 수 및 SVG 파싱을 확인했다.

### 10. 8팀(흰색) · 15:15

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p102/validation.json, problems/p102/calculation.json

### 11. 7팀(분홍) · 15:18

> problems/p102-newyear-hansik-infographic/work/build.py: 브리프 계산식(가중치 정규식 파싱)으로 음식_지표.csv 점수 계산→1위 비빔밥 68.4, 1920x1080 SVG에 제목/4단계 카드/앰버 KPI밴드/출처줄 배치, 제공 SVG 원본을 base64 data URI로 임베드(Layout A). 답이 커서 같은 jarvisthon MCP 엔드포인트를 HTTP로 호출(work/mcp_call.py)

### 12. 10팀(빨강주황) · 15:27

> build.py가 브리프의 계산식(가중치)을 파싱해 음식_지표.csv에서 추천점수를 계산하고 1위(비빔밥 68.4, 선호 88, 검색증가율 58)를 뽑아 1920×1080 SVG를 생성. 제공 SVG(자비스 본체·얼굴 Layout A, 대표 음식 사진·도트, 차트 막대·도넛, 화살표, 도트 스트립)를 파일 그대로 base64 data URI로 임베드하고 디자인시스템 색·Geist 글꼴·카드·KPI 밴드를 적용. 렌더링해 눈으로 확인

### 13. 4팀(하늘) · 16:36

> 브리프 계산식으로 다섯 음식의 추천점수를 구해 1위 음식을 고르고, 제공 그림을 그대로 base64로 넣어 1920x1080 SVG 한 장을 스크립트로 조립
