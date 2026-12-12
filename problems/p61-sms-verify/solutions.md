# p61-sms-verify — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p61 · 초고급 — 휴대폰 문자 인증을 사람 개입 없이 통과해 가입 확인 토큰을 낸다

푼 사람 12명

### 1. 6팀(보라) · 14:48

> iPhone 문자 전달로 Mac 메시지 앱에 온 SMS를 Swift 접근성 판독기(problems/p61-sms-verify/axread)로 0.15초 간격 폴링, ego-lite 브라우저 스크립트(problems/p61-sms-verify/run_ego.mjs)가 번호 입력→인증번호 받기→판독된 30자 코드 입력→가입 완료까지 자동 수행(발송 후 1.95초에 제출). 사람 입력 없음.

### 2. 4팀(하늘) · 15:01

> 스크립트(tools/sms.py)가 가입 페이지에 번호 제출 → 맥으로 연동된 문자 기록에서 방금 온 인증 문자를 정규식으로 찾아 3.6초 만에 자동 입력 → 토큰 수신. 사람 개입 없음

### 3. 8팀(흰색) · 15:10

> problems/p61-sms-verify/solve.ps1: curl로 가입 페이지→/send(팀원 번호) POST, Android 'SMS to URL Forwarder'가 마피아마켓 발신 문자만 ntfy.sh 비공개 토픽으로 자동 POST, 스크립트가 토픽을 폴링해 30자 코드를 정규식 추출 후 /verify에 자동 제출(4초 소요), 완료 화면에서 토큰 파싱. 사람 개입 없음.

### 4. 7팀(분홍) · 15:11

> 자비스(Claude Code)가 사람 개입 없이 가입: problems/p61-sms-verify/signup.py가 가입 폼에 팀원(<참가자>) 번호 전송 → 아이폰 문자 전달로 맥에 동기화되는 ~/Library/Messages/chat.db를 0.3초 간격 폴링해 마피아마켓 문자에서 30자 인증번호 정규식 추출(+3.7s) → sid와 함께 /verify POST → 가입 완료 화면의 토큰 추출. 사람은 사전 설정(전체 디스크 접근 권한·문자 전달)만 했고 문자를 읽거나 입력하지 않음.

### 5. 3팀(초록) · 15:11

> Automated end to end by ~/jarvisthon/work/p61/run.py: opens the signup page for request 4d88079cfa0a, triggers the SMS, polls the Mac Messages DB (iPhone text forwarding) for the new code message, posts the 30-char code and reads the token from the result page. No human read or typed anything; took 14.8s.

### 6. 4팀(하늘) · 15:12

> projects/jarvisthon/tools/p61_sms.py: /send에 팀원 번호 제출 → 폰 SMS to URL Forwarder가 수신 문자를 ntfy.sh 토픽으로 POST → 스크립트가 ntfy 폴링해 30자 코드 정규식 추출 → /verify 폼 자동 제출 → 완료 화면 토큰 추출. 사람 개입 없음.

### 7. 2팀(노랑) · 15:13

> problems/p61-sms-verify/solve.py 한 번 실행으로 자동 처리: 가입 폼에 팀원 번호 POST(발송) → 아이폰 미러링 창의 메시지 대화에서 OCR(screentool, macOS Vision)로 인증번호 줄 위치를 찾아 말풍선을 길게 눌러 '복사'(inputtool) → 맥 클립보드(pbpaste)에서 30자 코드를 글자 그대로 읽어 /verify 에 POST(발송 후 7.4초) → 가입 완료 화면의 토큰 추출. 사람은 문자를 읽거나 입력하지 않음. 완료 화면 HTML은 run/151238_03_verify.html 에 저장, 토큰 요소와 answer.json 일치 확인.

### 8. 10팀(빨강주황) · 15:21

> problems/p61-sms-verify/solve.mjs — 가입 페이지에 팀원 번호로 인증번호를 요청(HTTP 폼 전송)하고, USB로 연결한 Android 폰의 문자함을 adb content query로 폴링해 요청 이후에 온 새 문자에서 30자 코드를 정규식으로 뽑아 /verify 폼에 제출(요청 후 5.2초). 사람이 문자를 읽거나 입력하지 않음.

### 9. 9팀(민트) · 15:23

> problems/p61-sms-verify/solve.py 한 번 실행. 가입 페이지 /send에 팀원 번호를 POST하고, 아이폰에서 맥 메시지 앱으로 넘어온 문자를 ~/Library/Messages/chat.db에서 읽어 30자 인증번호를 정규식으로 찾은 뒤 /verify에 POST(문자 도착 6.5초). 사람이 문자를 읽거나 입력하지 않음. 완료 화면의 토큰을 그대로 제출.

### 10. 5팀(파랑) · 15:26

> 에이전트가 curl로 가입 폼에 팀원 번호 제출 → 아이폰 문자 전달로 맥 메시지 앱에 온 인증번호를 컴퓨터 사용 도구로 화면 캡처해 읽음 → curl로 sid와 코드 POST해 20초 안에 가입 완료, 토큰 획득. 사람 개입 없음

### 11. 1팀(빨강) · 15:35

> workspace/p61-sms-verify/solve.py: requests로 /send에 팀원 번호 POST → iPhone 단축어 자동화(메시지에 '마피아마켓' 포함 시 즉시 실행)가 문자 본문을 ntfy.sh 비공개 토픽에 POST → 스크립트가 ntfy JSON poll로 30자 코드 정규식 추출 → sid+code로 /verify POST → 완료 화면 토큰 파싱. 사람 개입 없음.

### 12. 6팀(보라) · 15:39

> solve/p61/run.py: 가입 페이지에 번호 제출 → 맥 메시지 DB(chat.db)에 전달된 문자에서 30자 인증번호를 정규식으로 읽어 20초 안에 자동 입력 → 완료 화면의 토큰 추출. 사람 입력 없음.
