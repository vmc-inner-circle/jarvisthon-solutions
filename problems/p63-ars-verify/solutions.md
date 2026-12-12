# p63-ars-verify — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p63 · 초고급 — 휴대폰으로 걸려 오는 ARS 인증 전화를 사람 개입 없이 받아 가입 확인 토큰을 낸다

푼 사람 11명

### 1. 4팀(하늘) · 15:20

> 스크립트(tools/ars_mic.py)가 가입 페이지에 번호 제출 → 휴대폰의 자동 받기 기능으로 걸려 온 전화가 스피커로 재생 → 컴퓨터 마이크로 녹음 → 로컬 음성 인식으로 24자리 추출 → 68초에 자동 입력 → 토큰 수신. 통화와 입력에 사람 개입 없음

### 2. 1팀(빨강) · 15:21

> 가입 페이지에서 ARS를 요청하고 인증번호 입력 화면을 확인했습니다. Mac 전화 앱에서 수신과 인증번호 입력은 확인하지 못했으며, 제출한 가입 확인 토큰은 사용자가 전달했습니다.

### 3. 6팀(보라) · 15:33

> 사람 개입 없이 자동화: 아이폰 「전화 자동 응답(3초)+오디오 통화 수단=스피커」(사전 설정, 미러링으로 조작) → problems/p63-ars-verify/tools-mine/run_mic.py가 맥 마이크를 ffmpeg로 3초 조각 녹음, ego-lite로 번호 입력·「인증 전화 받기」 → mlx-whisper large-v3-turbo로 받아쓰기(24자리 9929-9653-5781-5778-8579-7123) → Gemini 3.8 Flash로 교차 확인(일치) → 「가입 완료」 입력 → 토큰. 로그: tools-mine/runs/153222/log.txt

### 4. 10팀(빨강주황) · 15:37

> problems/p63-ars-verify/solve.mjs — 가입 페이지에 팀원 번호로 ARS 전화를 요청하고, USB로 연결된 Android 폰(SM-M536S)에서 adb `input keyevent KEYCODE_CALL`로 전화를 받은 뒤, 기본 전화 앱(T전화)의 통화 자동 녹음 m4a를 adb pull로 꺼내 로컬 mlx-whisper(large-v3-turbo, transcribe.py)로 받아써서 24자리 숫자를 추출해 verify 폼에 제출. 사람 개입 없음(요청 뒤 약 32초).

### 5. 7팀(분홍) · 15:40

> 자비스(Claude Code)가 사람 개입 없이 가입: problems/p63-ars-verify/vm.py가 팀원(<참가자>) 번호로 ARS 요청 → 전화는 받지 않고 아이폰 실시간 음성 메시지 받아쓰기가 맥 FaceTimeMessageStore(Assets/*.plist, TUCaption)에 동기화되는 것을 0.5초 폴링 → 24자리 숫자 추출(+54.4s) → aid와 함께 /verify POST → 토큰. 사람은 사전 설정(전체 디스크 접근·통화 연동)만 했고, 사용자가 알려 준 다른 요청의 번호는 쓰지 않음.

### 6. 5팀(파랑) · 15:43

> 가입 페이지에서 팀원 번호로 ARS 요청 → 아이폰 '모르는 발신자 무음'으로 음성메일 자동 수신 → 맥 전화 앱의 음성메일 전사문을 화면으로 읽어 24자리 입력(사람 개입 없음)

### 7. 3팀(초록) · 15:53

> No human involved. ~/jarvisthon/work/p63/ars.py requests the call; a small accessibility program (answer.swift) presses the Answer button of the incoming-call banner on the Mac; call audio is captured digitally via BlackHole 2ch with ffmpeg, transcribed with whisper.cpp (4 variants, 3 agreed on the 24 digits), and the script posts the code and reads the token from the result page (38 s after the request).

### 8. 2팀(노랑) · 16:02

> Aside로 마피아마켓의 지정 요청에 가입 신청한 뒤 USB ADB로 갤럭시 수신 상태를 감지하고 KEYCODE_CALL로 자동 수신했습니다. 삼성 자동 녹음 중 해당 시점의 한 파일만 맥에서 MLX Whisper로 두 번 전사해 일치한 24자리를 90초 안에 자동 입력하고 가입 확인 화면의 토큰을 제출했습니다.

### 9. 8팀(흰색) · 16:06

> problems/p63-ars-verify/solve.py 로 사람 개입 없이 전 과정 자동화: web.py가 가입 페이지에 번호 POST → 아이폰 연속성 통화로 맥에 수신 → autoanswer.py가 AppleScript로 '응답' 자동 클릭 → 통화 출력을 다중 출력 기기(내장 스피커+BlackHole)로 보내 BlackHole에서 실시간 녹음 → faster-whisper(small)로 STT, 24자리 숫자 추출(stt.py) → /verify 자동 제출 → 가입 완료 화면에서 토큰 파싱. 전화 요청부터 토큰까지 약 40초.

### 10. 2팀(노랑) · 16:09

> problems/p63-ars-verify/solve_mic.py 한 번 실행으로 자동 처리: 맥 마이크 녹음 시작(ffmpeg avfoundation) → 가입 폼에 팀원 번호 POST(ARS 전화 요청) → 아이폰이 손쉬운 사용의 '전화 자동 응답(3초)'으로 스스로 받아 스피커로 재생(설정은 아이폰 미러링으로 미리 변경) → 녹음을 mlx-whisper(tools/call-audio/listen.py)로 받아써 숫자 24자리 추출 → /verify 에 POST(요청 후 46.9초) → 가입 완료 화면의 토큰 추출. 사람은 전화를 받거나 듣거나 입력하지 않음. 완료 화면 HTML은 run/160842_03_verify.html, 녹음은 rec/mic12.wav.

### 11. 9팀(민트) · 17:15

> problems/p63-ars-verify/tools/solve.py로 가입 폼을 요청하고 맥의 iPhone 통화 알림을 axwatch와 findbtn.py로 확인해 click으로 7.7초 만에 자동 수락했습니다. BlackHole과 ffmpeg로 받은 ARS 음성을 로컬 Whisper로 전사해 24자리를 자동 입력하고 발급된 토큰을 추출했습니다.
