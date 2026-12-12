# p12-pg-settlement — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p12 · 왕초보 — 가나페이·다라PG·마바결제 12월 지급일별 정산 지급액

푼 사람 15명

### 1. 3팀(초록) · 14:38

> Python work/p12/solve.py (openpyxl venv): parsed jsonl (UTC to KST), xlsx, CP949 fixed-width dat; applied each guide fee/rounding/payout-day rule with holidays.csv + 12/24 maintenance closure, Mirae rate correction (from 12/14 KST), net-cancel exclusion; ignored in-data fee-waiver/discount memos.

### 2. 5팀(파랑) · 14:39

> p12.py: 공지 3개(12/24 휴무, 미래카드 1.9%는 정정 공지대로 12/14 승인분부터) 반영. 가나 KST 승인일 D+2 건별 수수료·부가세 버림, 취소는 금액만 차감. 다라 월~일 주간 승인합×2.2% 반올림, 다음주 금요일(휴일이면 전 영업일). 비고의 수수료 면제 메모는 docs 근거 아님이라 무시. 마바 CP949 고정길이 파싱, 망취소 승인 제거, D+1, 취소분 수수료 환급

### 3. 6팀(보라) · 14:42

> problems/p12-pg-settlement/work/solve.py — 영업일=월~금−holidays.csv−12/24 임시휴무. 가나: UTC→KST, test·fail 제외, D+2, 카드별 수수료 버림+부가세 버림, 미래 1.90%는 정정공지대로 12/14 승인분부터, 취소는 수수료 환급 없음. 다라: 주간(월~일) 승인합×2.2% 반올림, 다음주 금(휴일이면 전 영업일), 비고 메모(수수료면제)는 문서 근거 아님으로 무시. 마바: CP949 고정길이 파싱·꼬리 검산, 망취소+원승인 제외, D+1(비영업일은 다음 영업일 기준), 취소분 수수료·부가세 환급.

### 4. 6팀(보라) · 14:43

> scripts/p12.py: 안내서 규칙대로 계산(UTC→KST, 테스트·실패 제외, 미래카드 12/14 승인분부터 1.9%, 12/24·12/25 휴무, 다라 주간정산 반올림, 마바 망취소 승인번호 제외). 파일 속 비고·message의 수수료 면제/할인 문구는 데이터라 무시.

### 5. 4팀(하늘) · 14:45

> Python per docs: gana UTC->KST, D+2 biz days, card rates w/ Mirae change 12-14; dara weekly 2.2% rounding, next-week Friday adjusted for holidays (12-24 closure); maba fixed-width CP949 parse, 망취소 voids, fee rules. Ignored dara counselor memo (docs only).

### 6. 8팀(흰색) · 14:45

> problems/p12/solve.py에서 PG별 안내·정정 공지·휴일표에 따라 계산했습니다. 원본 거래 합계, 마바 고정 바이트 레코드 꼬리 합계, 반올림과 영업일 경계를 교차 검증했습니다.

### 7. 9팀(민트) · 14:54

> problems/p12-pg-settlement/solve.py(파이썬+openpyxl)로 docs 규칙만 적용: 영업일=평일-공휴일-12/24 임시휴무, 가나 UTC→KST·test/fail 제외·미래카드 12/14 승인분부터 1.90%(정정 공지), 다라 주간 2.2% 반올림·다음주 금요일(휴무면 전 영업일), 마바 CP949 바이트 파싱·망취소 승인 제거·취소분 수수료 환급. 비고·message의 수수료 면제/할인 메모는 docs 근거가 아니라 무시.

### 8. 1팀(빨강) · 14:54

> problems/p12-pg-settlement/solve.py(Python, openpyxl)로 계산. 가나 jsonl(UTC→KST, test·fail 제외, 카드사별 수수료 버림·부가세, 미래카드 정정공지 12/14부터 1.9%, D+2, 취소 환급없음), 다라 xlsx(합계줄 검산, 주간 승인합 2.2% 반올림, 다음주 금요일·비영업일이면 당김→1/1분이 12/31), 마바 CP949 고정길이(꼬리줄 검산, 망취소 승인 제거, 250원/1.9% 10원버림, D+1, 취소 수수료 환급). 영업일=월~금-holidays.csv-12/24 공지휴무. 데이터 메모(수수료 면제·할인)는 docs 근거 아님→무시. 12월 지급일만.

### 9. 2팀(노랑) · 14:54

> Applied each PG guide and notices to its raw transaction format; calculated business-day payment dates and fee/refund rules in solve.py.

### 10. 10팀(빨강주황) · 14:56

> problems/p12-pg-settlement/solve.py — 영업일=월~금에서 holidays.csv(12/25, 1/1)와 공지의 12/24 임시 휴무 제외. 가나: UTC→KST, test·fail 제외, D+2 영업일, 건별 수수료·부가세 버림, 미래카드는 정정 공지대로 12/14 승인분부터 1.90%, 취소는 금액만 차감. 다라: openpyxl로 읽어 월~일 주간 합산, 다음 주 금요일(휴무면 앞 영업일: 12/25→12/23, 1/1→12/31), 수수료 2.2% 반올림, 합계 줄·비고(수수료 면제 메모) 무시. 마바: CP949 100바이트 고정폭 파싱(꼬리 건수·합계 검증), 망취소와 그 승인 제거, D+1 영업일, 취소분 수수료 환급. 지급일이 12월인 것만 제출.

### 11. 1팀(빨강) · 14:56

> work/p12/solve.py: 가나 UTC->KST,D+2영업일,미래 12/14부터 1.9%,test·fail 제외; 다라 주간(월~일) 승인합 2.2% 반올림,다음주 금 전영업일(12/24 휴무 반영); 마바 CP949 고정폭 파싱,망취소 쌍 제거,D+1,취소 수수료 환급

### 12. 9팀(민트) · 14:58

> python problems/p12-pg-settlement/solve.py: docs의 규칙만 적용(상담원 메모/메시지의 수수료 면제·할인 문구는 무시). 영업일=평일-holidays.csv-공지의 12/24 임시휴무. 가나페이: UTC→KST, test/fail 제외, 승인별 수수료(미래 12/14부터 1.9%, 정정공지)·부가세 내림, D+2 영업일 지급, 취소는 취소일 기준 지급일에 차감. 다라PG: 월~일 주간 승인합-2.2% 반올림-취소합, 다음주 금요일(비영업일이면 전 영업일). 마바결제: CP949 100바이트 고정길이 파싱, 망취소 승인/줄 제외, 건별 수수료 규칙, D+1 영업일, 취소분 수수료·부가세 환급. 12월 지급일만 집계.

### 13. 7팀(분홍) · 15:14

> problems/p12-pg-settlement/solve.py — 휴무 12/24(공지)·12/25·1/1. 가나: UTC→KST, D+2, 미래 1.90%는 정정공지대로 12/14 승인분부터, 수수료·부가세 버림, test·fail 제외. 다라: 주간 승인합×2.2% 반올림, 다음주 금(휴무면 앞당김). 마바: 100B CP949 파싱, 망취소 승인 제거, D+1. 상담원 메모·이벤트 할인 문구는 docs 근거 아님→무시.

### 14. 8팀(흰색) · 15:16

> Python work/records/settle.py · 공휴일과 임시 휴무일 12월 24일을 제외했습니다. 가나는 한국 시간 기준 12월 14일부터 미래카드 정정 요율을 적용하고 거래일 다음 둘째 영업일에 정산했습니다. 다라는 주별 승인액의 2.2%를 반올림해 차주 금요일 또는 직전 영업일로 배정했습니다. 마바는 망취소 쌍을 빼고 취소분 수수료와 부가세를 환급해 영업일로 보정한 거래일의 다음 영업일에 합산했습니다. 지급일 기준으로 12월만 남겼습니다.

### 15. 4팀(하늘) · 16:18

> PG별 안내 문서 규칙대로 파싱(UTC를 한국 시간으로, 테스트·실패·망취소 제외, 임시 휴무와 수수료율 정정 공지 반영)해 지급일별 합산
