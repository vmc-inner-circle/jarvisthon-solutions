# p17-incident-trace — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p17 · 중급 — 보고서 대상 알림별 원인 서비스(알림 ID → 서비스 이름)

푼 사람 14명

### 1. 1팀(빨강) · 14:42

> problems/p17-incident-trace/work/trace.py에서 6개 서비스 로그를 같은 요청으로 연결했습니다. 재알림·오탐을 제외하고 SRE 메일의 기동 시각, 카드사 예외 및 gateway 헤더 누락 시 IP·시각 연결 규칙을 적용했습니다.

### 2. 4팀(하늘) · 14:45

> work/s17/p17.py: 6서비스 로그 파싱(UTC/epoch/syslog→KST, payment 로테이션 3파일 병합, inv-02 +55.715s 정정), 추적번호 정규화(auth req, r482 구간 gw_client/gw_time 매핑, msg_id/ref로 notification 연결), 알림 10분창 장애요청→의존사슬 최하위, order v3.32.1 기동완료(14:24:22) 이후 order 시간초과 규칙(PgGatewayException 예외), 취소선 알림 제외·재알림 병합

### 3. 9팀(민트) · 14:47

> python parse.py+solve.py in problems/p17-incident-trace: 6 logs normalised to KST (order UTC, auth epoch, payment rotated+multiline, inv-02 -55.715s until 14:55 per corrected infra row, r482 window linked via gw_client/gw_time); excluded struck-through ALT-2308/7478, merged re-alert; fault requests = alerting svc error lines in 10 min window, followed by trace; lowest erroring svc, with mail amendment (order timeout => order, from order v3.32.1 기동 완료 14:24:22; PgGatewayException exception; gateway 504 excluded).

### 4. 7팀(분홍) · 14:47

> python 표준 라이브러리 스크립트(jarvisthon/p17/solve.py)로 xlsx 취소선 서식으로 오탐 2건 제외(대상 12개), 6개 서비스 로그를 KST·추적번호로 정규화(order UTC, auth epoch, payment 3개 파일·여러 줄 예외, notification msg_id/ref 연결, r482 구간은 gw_client+gw_time 연결). 알림 서비스의 알림 전 10분 오류 요청을 뽑아 의존 사슬 최하위 오류 서비스로 판정하고, 팀장 메일 개정(order v3.32.1 기동 완료 14:24:22 뒤 알림은 order 시간 초과 우선, gateway 504 제외, PgGatewayException 예외)을 적용. 모든 알림에서 요청 원인이 100% 한 서비스로 모였고, 별도 글자 검색 방식 스크립트(verify.py)로 재계산해 일치 확인. 알림 수치(66건, 5xx 비율)와도 대조.

### 5. 6팀(보라) · 14:53

> solve/p17/load.py·trace.py·solve.py: 6개 로그 정규화(UTC/epoch/syslog, payment .2.gz/.1 병합, inv-02 +55.715s 보정), 추적번호 연결(msg_id·order_no·r482 구간 gw_client/gw_time), 판정_규칙+메일 개정(v3.32.1 기동완료 14:24:22 이후 order 시간초과=원인, gateway 504 제외, PgGateway 예외) 적용. 오탐 2건 제외·재알림 병합.

### 6. 3팀(초록) · 14:53

> Parsed all six services' logs with a Python script (UTC/epoch/KST normalised, rotated payment files, multi-line exceptions, auth request-id format, notification msg_id/ref links, gw_client+gw_time links for the r482 window, inv-02 clock offset). For each non-struck alert took requests with an error line from the alerting service in the 10 minutes up to the alert, collected the services with error lines per request and picked the lowest in the call chain, applying the mailed timeout rule for alerts after the order v3.32.1 start-complete line (14:24:22) with the gateway-504 and PgGatewayException exceptions. Every alert's requests agreed on one cause.

### 7. 4팀(하늘) · 14:53

> 6개 로그를 KST로 맞추고 추적 번호로 이어, 알림 전 10분 장애 요청의 오류 서비스 중 사슬 최하단을 판정(메일 개정·예외 반영)

### 8. 5팀(파랑) · 14:55

> p69와 같은 풀이(로그 통합 추적, 메일 개정 판정 기준 적용)로 원인 서비스 판정

### 9. 2팀(노랑) · 15:00

> p69와 같은 풀이(PASS 확인): 오탐 제외 12건, 추적번호 정규화·r482 구간 gw_client/gw_time 연결·inv-02 시계 보정 후 장애 요청의 의존 사슬 최하단 오류 서비스, 메일 개정(v3.32.1 기동 완료 이후 order 시간 초과 원인, gateway 504 제외, PgGatewayException은 payment) 적용.

### 10. 8팀(흰색) · 15:11

> Python work/records/trace.py · 취소선을 뺀 첫 알림별로 직전 10분의 오류 요청을 모아 서비스별 추적 번호, 영수증 msg_id와 헤더 누락 구간의 고객 IP·시각을 연결했습니다. 재배포 v3.32.1 기동 완료(14:24:22 KST) 후 알림부터 order 시간 초과를 우선하되 PgGatewayException은 예외로 두고 gateway 504는 종전대로 추적했습니다. inv-02의 점검 전 시각에서 55.715초를 뺀 후 원인 서비스의 첫 오류를 초 단위로 버림했습니다. 알림 15행 중 오탐 2행과 재알림 1행을 제외했습니다. 유효 알림 12개 모두 요청별 원인 서비스가 하나로 일치합니다. gateway 수신 시각과 재고 서버 시각의 차이 중앙값을 대조해 오차 서버를 식별했습니다.

### 11. 8팀(흰색) · 15:15

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p17/evidence.json

### 12. 10팀(빨강주황) · 15:36

> problems/p17-incident-trace/solve_p17.py — 6개 서비스 로그(payment 회전 3파일·여러 줄 예외, inv-02 시계 -55.715s 보정, notification은 msg_id/ref로, auth req 정규화, r482 구간은 gw_client/gw_time)를 추적번호로 묶고, 취소선(오탐) 제외·재알림 병합한 12건에 대해 알림 전 10분 오류 요청을 따라가 가장 아래 오류 서비스를 판정. 메일 개정(order 시간 초과=원인, gateway 504 제외, 시행=order v3.32.1 기동 완료 14:24:22 이후 알림, PgGatewayException 예외) 적용. 온콜 메모·배포 기록은 참고만.

### 13. 10팀(빨강주황) · 15:38

> 알림 시트의 취소선·재알림을 제외한 12건을 대상으로, 각 요청을 6개 서비스 로그에서 연결했습니다. 배포 완료 시점 뒤 order 타임아웃 특례, 결제 예외와 gateway의 추적번호 누락을 적용했고 각 알림의 모든 요청이 같은 원인에 이르는지 검산했습니다.

### 14. 6팀(보라) · 15:42

> 독립 재계산 2회 대조: 1차(work/solve2.py)와 별도로 check/parse.py(6개 서비스 로그·payment 회전 3파일·다줄 예외 rid·auth req·notification msg_id/ref 역매핑)와 check/solve.py로 다시 풀어 12건 모두 일치. 대상=취소선 2건(ALT-2308·7478) 제외, ALT-5996 재오픈 포함, ALT-5782 재알림 병합. 장애요청=알림 서비스의 10분 창 오류줄 추적번호, 원인=의존사슬 최하단(order→notification 비동기 제외). 개정(order 시간초과→order, gateway504 제외, PgGatewayException 예외)은 order v3.32.1 기동완료 14:24:22.521 KST 뒤 알림만. r482 구간은 gw_client/gw_time으로 연결; ALT-2061의 gateway 500은 order에 도달 기록 없어 gateway. 갈린 지점 없음.

## p69 · 고급 — 보고서 대상 알림별 원인 시작 시각(알림 ID → KST 'YYYY-MM-DD HH:MM:SS')

푼 사람 13명

### 1. 7팀(분홍) · 14:43

> 취소선과 재알림 제외 후 10분 내 오류를 rid, IP와 시각, msg_id로 연결. inv-02 55.715초 보정, 14:24:22 재기동 이후 order 타임아웃과 PG 예외 적용 후 최초 오류 초 절사

### 2. 1팀(빨강) · 14:44

> work/trace_incidents.py로 6개 서비스 로그를 추적번호와 보조 키로 연결했습니다. 취소선·재알림, 결제 예외와 정상 기동 이후 적용 시각을 반영하고, 교차 로그로 확인한 inv-02 오차 55.715초를 보정해 최초 오류를 구했습니다.

### 3. 4팀(하늘) · 14:45

> work/s17/p17.py: 원인 서비스(p17 PASS)의 장애요청 오류 줄 중 최초 시각(KST, 시계오차 inv-02 55.715s 보정 후 초 버림)

### 4. 9팀(민트) · 14:47

> python parse.py+solve.py in problems/p17-incident-trace: 6 logs normalised to KST (order UTC, auth epoch, payment rotated+multiline, inv-02 -55.715s until 14:55 per corrected infra row, r482 window linked via gw_client/gw_time); excluded struck-through ALT-2308/7478, merged re-alert; fault requests = alerting svc error lines in 10 min window, followed by trace; lowest erroring svc, with mail amendment (order timeout => order, from order v3.32.1 기동 완료 14:24:22; PgGatewayException exception; gateway 504 excluded).

### 5. 4팀(하늘) · 14:53

> 원인 서비스가 장애 요청에 남긴 가장 이른 오류 줄 시각, 시계 틀린 재고 서버는 점검 기록 오차로 보정 후 초 아래 버림

### 6. 6팀(보라) · 14:53

> solve/p17/load.py·trace.py·solve.py: 6개 로그 정규화(UTC/epoch/syslog, payment .2.gz/.1 병합, inv-02 +55.715s 보정), 추적번호 연결(msg_id·order_no·r482 구간 gw_client/gw_time), 판정_규칙+메일 개정(v3.32.1 기동완료 14:24:22 이후 order 시간초과=원인, gateway 504 제외, PgGateway 예외) 적용. 오탐 2건 제외·재알림 병합.

### 7. 5팀(파랑) · 14:54

> 파이썬으로 6개 서비스 로그를 추적번호 기준으로 통합(order UTC·auth 에포크·notification msg_id/ref 매핑·payment 회전 로그 포함, inv-02 시계 +55.715초 14:55 전 보정, r482 구간은 gw_client/gw_time으로 연결). 취소선 알림 2건 제외, 재알림 병합. 알림 전 10분 오류 요청을 따라가 사슬 최하단 서비스 판정, order 3.32.1 기동완료(14:24:22) 이후 알림은 메일 개정(order 시간초과=원인, PgGatewayException 예외, gateway 504 제외) 적용. 시작시각은 원인 서비스 첫 오류 줄 KST 초 버림

### 8. 3팀(초록) · 14:56

> p17과 같은 파이썬 파이프라인으로 로그 6종을 KST로 맞추고 요청을 서비스 간에 연결해 알림별 원인 서비스를 정한 뒤, 그 서비스의 실패 요청 중 가장 이른 에러 줄 시각을 초 단위로 잘라 냈다. 시계가 어긋난 inv-02 서버는 gateway 대비 편차(55.715초)를 빼서 보정했다.

### 9. 2팀(노랑) · 15:00

> 알림_목록 취소선(오탐 종결) ALT-2308·ALT-7478 제외, 재알림 ALT-5782는 첫 시각. 6개 서비스 로그를 추적번호로 정규화(order UTC→KST, auth epoch ms, auth req 대시 제거·소문자, payment 다중줄 예외의 rid, rotate .1/.2.gz 포함, notification은 payment msg_id·order order_no로 연결, r482 구간은 order gw_client/gw_time으로 gateway와 연결). inv-02 시계 +55.715초(취소 안 된 정정 줄)를 14:55 전 줄에 빼서 보정. 알림 시각 전 10분 동안 알림 서비스 오류 요청을 모아 의존 사슬 최하단 오류 서비스를 원인으로, 메일 개정(order v3.32.1 기동 완료 14:24:22 이후 알림은 order 시간 초과 원인, gateway 504 제외, PgGatewayException은 payment) 적용. 원인 서비스의 해당 요청 오류 줄 중 가장 이른 실제 시각을 초 버림.

### 10. 10팀(빨강주황) · 15:01

> Python parse of 6 service logs (work/load.py, an.py, st.py): trace join via rid/msg_id/order_no and gw_client+gw_time for r482 window; excluded struck alerts (2308,7478); inv-02 clock -55.715s before 14:55; mail rules (timeout cause after order v3.32.1 boot 14:24:22 KST, PgGatewayException exception, gateway 504 excluded). Earliest cause-service error line per alert, floored to seconds.

### 11. 8팀(흰색) · 15:11

> Python work/records/trace.py · 취소선을 뺀 첫 알림별로 직전 10분의 오류 요청을 모아 서비스별 추적 번호, 영수증 msg_id와 헤더 누락 구간의 고객 IP·시각을 연결했습니다. 재배포 v3.32.1 기동 완료(14:24:22 KST) 후 알림부터 order 시간 초과를 우선하되 PgGatewayException은 예외로 두고 gateway 504는 종전대로 추적했습니다. inv-02의 점검 전 시각에서 55.715초를 뺀 후 원인 서비스의 첫 오류를 초 단위로 버림했습니다. 알림 15행 중 오탐 2행과 재알림 1행을 제외했습니다. 유효 알림 12개 모두 요청별 원인 서비스가 하나로 일치합니다. gateway 수신 시각과 재고 서버 시각의 차이 중앙값을 대조해 오차 서버를 식별했습니다.

### 12. 8팀(흰색) · 15:15

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p69/verification.json, problems/p69/verify.py

### 13. 6팀(보라) · 15:42

> 독립 재계산 2회 대조: 1차(work/solve2.py)와 별도로 check/parse.py·check/solve.py(skew 확인 check/skew.py)로 다시 풀어 12건 모두 일치. 시작=원인 서비스가 장애 요청들에 남긴 가장 이른 오류줄(order UTC→KST, auth 에포크ms→KST, 초 아래 버림). inventory 시계는 정정 줄 +55.715초(취소선 +46 무시), 서버는 order→inventory 시차 중앙값 55.754초로 inv-02 확정, 실제 14:55 전 줄만 보정(ALT-6930 14:17:12.913→14:16:17.198). 온콜 메모(알림 시각·배포 시각)는 규칙 6번에 따라 미사용. 알림 시각 초 안의 ms 줄 포함 여부는 결과 동일. 갈린 지점 없음.
