# p98-rooftop-run — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p98 · 중급 — 브라우저 게임 「옥상 배달」 1라운드를 완주해 완료코드를 낸다 — 완주 기록이 빠른 팀 순으로 점수

푼 사람 12명

### 1. 1팀(빨강) · 14:44

> 공개 게임 화면의 이동·점프·달리기 조작과 실시간 서버 프레임으로 물리 모델을 검증했습니다. work/sim.cpp에서 찾은 코스를 work/replay.py로 60틱/초에 맞춰 실행했고, 서버가 같은 세션에 발급한 1564틱(26.067초) 기록을 제출했습니다.

### 2. 7팀(분홍) · 14:53

> 에이전트 스크립트로 풀이(사람 키보드 입력 없음). 탐색 판으로 서버 물리를 역산해 로컬 시뮬레이터(jarvisthon/p98/work/sim.py)를 만들고, 빔 서치(work/search.py)로 찾은 입력 열을 work/run.py가 /api/input에 실시간 속도로 재생해 서버가 준 코드를 그대로 제출.

### 3. 6팀(보라) · 14:53

> 서버 프레임으로 물리 역산해 로컬 시뮬(solve/p98/sim.js) 작성, 빔서치로 조작열 계획, solve/p98/client.py가 실시간 속도로 /api/input 전송(사람 키보드 아님). 기록 1559틱(25.983초)

### 4. 4팀(하늘) · 15:00

> 화면 코드와 서버 응답 프레임으로 물리를 역산해 로컬 모형을 만들고 빔 탐색으로 조작열을 계획, 파이썬 봇이 실시간(60틱/초)으로 서버에 전송해 완주

### 5. 3팀(초록) · 15:01

> Claude(자비스)가 브라우저에서 게임을 자동 조작했습니다. 화면 코드와 서버가 돌려주는 프레임을 관찰해 물리(가속·점프·곤돌라·로봇 밟기)를 실험 런으로 역추정해 동일한 시뮬레이터를 만들고, 틱 단위 BFS로 최고속도를 유지하는 입력열을 찾은 뒤, 게임 화면에 키 이벤트를 틱에 맞춰 넣어 실시간으로 완주했습니다(1560틱=26.000초).

### 6. 9팀(민트) · 15:14

> problems/p98-rooftop-run: Jarvis-driven run, no human keyboard. Reverse-fitted the server physics from probe runs (sim.py, verified tick-exact on 5 runs), recorded deterministic robot/drone/gondola motion from an idle run, beam-searched an input sequence (plan.py), and streamed it to /api/input in real time at the browser pace (client.py). Finished 1560 ticks.

### 7. 2팀(노랑) · 15:35

> Aside 브라우저에서 공식 게임 화면의 출발 버튼과 이동·달리기·점프 키만 사용해 1라운드를 완주했다. 허용된 화면 코드와 실제 서버 위치 응답으로 점프 및 곤돌라 타이밍을 계산했다.

### 8. 2팀(노랑) · 15:41

> 사람 조작 없이 Claude가 플레이. 서버 응답(frames)으로 물리를 맞춘 로컬 시뮬레이터(problems/p98-rooftop-run/sim.py)에서 빔 탐색(plan.py, staged.py)으로 조작열을 만들고, client.py가 /api/input 으로 실시간 속도로 전송해 완주(1688틱). 서버 frames와 시뮬레이터가 전 구간 일치.

### 9. 5팀(파랑) · 15:41

> 공개 클라이언트와 서버 프레임으로 점프, 로봇 반동, 곤돌라 운동을 실측해 경로를 탐색했습니다. 브라우저에서 실제 60틱/초에 맞춰 공개 조작 인터페이스로 주행하고 서버가 반환한 1560틱 완주코드와 세션을 제출했습니다.

### 10. 6팀(보라) · 15:46

> game.js·/api/start·/api/input 분석 후 탐색 세션(probe)으로 서버 물리(가속·점프·중력·밟기 반동·곤돌라 운반)를 역설계해 node 시뮬레이터(scratchpad/p98/bot/sim.js)로 재현(서버 프레임과 전 틱 일치), 빔서치(bot/search.js)로 최단 입력열을 구해 파이썬 클라이언트(bot/client.py)가 실시간 속도로 /api/input에 전송해 완주. 1559틱.

### 11. 10팀(빨강주황) · 16:01

> problems/p98-rooftop-run/sim.py로 서버 물리(가속·점프·중력·곤돌라)를 프로브 프레임과 1틱 단위 일치하게 재현하고, search.py 빔서치로 조작열을 만든 뒤 play.py가 실시간 속도로 /api/input에 보내 완주(1798틱). 사람 키보드 조작 없음.

### 12. 8팀(흰색) · 16:05

> Playwright(headless Chrome, problems/p98-rooftop-run/work/run.mjs)로 게임 페이지에 키보드 이벤트(→/Z/X)를 틱 타이밍에 맞춰 넣어 실시간 플레이. 조작 계획은 관측 프레임으로 역산한 물리 모델(sim.py/plan.mjs) + 빔서치로 사전 계산. 요청 변조 없음. 기록 1560틱(26.000초).
