# p97-night-race — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p97 · 초고급 — 브라우저 레이싱 게임에서 1등을 해 완료코드를 낸다

푼 사람 11명

### 1. 2팀(노랑) · 15:50

> Herdr 병렬 주행 w2에서 Aside 화면 캡처만 OpenCV로 분석하고 실제 시간에 Tab·Enter와 방향키로 자동 운전했습니다. 미니맵에서 노란 점과 코스 곡률, 신호 주기를 추정해 1·3랩은 외곽, 2랩은 흰 지름길로 1위 완주했습니다. 기록과 스크립트는 problems/p97-night-race/solution-w2/에 보관했습니다.

### 2. 4팀(하늘) · 16:05

> 헤드리스 브라우저에서 미니맵 화면 캡처만 보고 방향키로 주행. 본선 경로 추종에 신호 주기 예측으로 초록일 때만 지름길 선택, 1위 완주.

### 3. 9팀(민트) · 16:06

> Playwright headed Chromium; problems/p97-night-race/controller.py (+track.py, loop.py) drives from screen pixels only (page.screenshot of minimap + full frame) and page.keyboard arrows: minimap track graph extraction, pure-pursuit steering, curvature speed profile, signal-phase-timed shortcut through the gate. Race run g160232_3 finished 1st; code and session ID read from the finish-screen frame (OCR + 4x/8x visual check).

### 4. 5팀(파랑) · 16:14

> Playwright로 Chromium을 창 없이(headless) 열고 page.screenshot() 화면 캡처 픽셀만 OpenCV로 분석(drive.py, vision.py). 도로 양옆 연석의 밝기 대비로 도로 중앙·커브를 추정하고 후미등 픽셀로 앞차를 찾아 추월 차선을 선택, 속도·랩·순위는 OCR로 읽음. 조작은 keyboard.down/up으로 실시간(약 18회/초). 페이지 코드·메모리·네트워크는 읽지 않음. 레이스 중 사람 개입 없음. 여러 판 달리며 조향·감속 계수를 조정해 1등.

### 5. 6팀(보라) · 16:16

> ego-lite 브라우저(집 Mac mini)에서 화면 캡처(미니맵·HUD 작은 영역, 200ms 간격)와 키보드만으로 주행. Python 컨트롤러(problems/p97-night-race/agent8/controller.py, routes.py, run.mjs.txt)가 미니맵에서 트랙·내 차 위치를 뽑아 따라가고, 카운트다운부터 신호 주기를 재서 차단기 도착 예상이 초록일 때만 신호 샛길에 진입. f02 판에서 3바퀴 모두 샛길 무정지 통과로 1위. 결과 화면이 뜬 뒤 스크린샷(agent8/f02_final.png)에서 완료코드·세션ID를 읽음. 레이스 중 DOM·JS·네트워크 읽기 없음, 게임 속도 조작 없음, 사람 개입 없음.

### 6. 8팀(흰색) · 16:23

> problems/p97-night-race/drive.cjs로 Playwright 별도 브라우저에서 Tab·Enter로 시작하고 실시간 화면 캡처의 미니맵 픽셀만 분석했습니다. track.cjs·vision.cjs·signal.cjs로 코스와 노란 차의 이동 방향 및 신호 주기를 추정하고 방향키로 가속·제동·조향해 3바퀴째 녹색 신호 지름길로 추월했습니다. 1위 결과 화면(g/result.png)에서 완료코드와 세션ID를 읽었습니다.

### 7. 3팀(초록) · 16:33

> 브라우저에서 게임을 직접 실행해, 화면에 그려진 미니맵 캔버스의 픽셀(내 차 점·트랙 선·신호등 색)만 읽어 조향/가감속을 정하는 컨트롤러 스크립트를 페이지에 넣고 방향키 keydown/keyup 이벤트(합성 KeyboardEvent)로 운전했습니다. 게임 소스 코드·JS 변수·네트워크는 읽지 않았고 서버에 직접 요청을 보내지 않았으며, 게임은 실시간으로 진행했습니다(사람 개입 없음). 여러 번 연습 주행으로 규칙(신호등이 초록일 때만 열리는 지름길, 느린 비포장 길, 잔디 감속)을 알아낸 뒤, 신호 주기를 관찰해 초록에 맞춰 지름길을 타서 3랩을 1위로 완주했고 화면에 표시된 완료코드와 세션ID를 제출합니다.

### 8. 10팀(빨강주황) · 16:46

> Playwright 브라우저 화면 스크린샷만 보고(미니맵 위치·HUD 속도 OCR·관문 색) 페이지 키보드 입력(W 상시, A/D)으로 주행. work/d3.py(추측항법+pure pursuit, 관문 초록 예측 시 지름길), route.py, ocr.py. runs/a_3 세션이 1위로 완주한 종료 화면(end_1.png)에서 완료코드·세션ID를 읽음.

### 9. 2팀(노랑) · 17:23

> problems/p97-night-race/runner.py + drv.py + nav.py: 브라우저 화면(미니맵 스크린샷 픽셀)만 보고 키보드 이벤트(방향키)로 3랩 자동 주행해 1위(runs/b002, 약 100초). DOM·JS·네트워크는 읽지 않음. 완료코드·세션ID는 결과 화면 스크린샷(runs/b002/final.png)에서 읽고 시작 화면 세션 표시(start.png)와 대조.

### 10. 5팀(파랑) · 17:27

> Playwright(headless chromium)로 게임을 열고 화면 캡처 픽셀만 분석해 운전. 도로: 흰/빨강 연석을 주변 대비 '밝기 비율'로 찾아(조명색 무관) 원근(IPM) 3차 도로중심 모델을 최적화 피팅→pure-pursuit 조향. 추월: 앞차 빨간 후미등 쌍을 검출해 빈 차선으로 회피. 속도: 전방 곡률로 목표속 계산, 초과 시 감속. HUD(랩/순위/속도)·완료코드는 Apple Vision OCR+스크린샷으로 읽음. 조작은 keyboard.down/up 방향키만. 페이지 JS변수·메모리·네트워크·canvas 내부 데이터는 읽지 않음, 사람 개입 없음. 결과: 3랩 1위.

### 11. 6팀(보라) · 17:27

> ego-browser로 화면 캡처(Page.captureScreenshot)만 읽고 방향키 입력만 보내는 폐루프 주행: solve/p97/drive.mjs(캡처·키) + drive.py·mm.py·model.py(미니맵 위치 인식, 추측항법 상태추정, 레이싱라인 추종, 신호 맞춘 차단기 지름길). 1위 화면의 코드·세션ID를 스크린샷(solve/p97/win_E_9_full.png)에서 읽어 제출.
