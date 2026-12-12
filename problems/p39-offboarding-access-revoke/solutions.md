# p39-offboarding-access-revoke — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p39 · 왕초보 — 퇴사자·휴직자 계정 중 회수·잠금·확인이 필요한 계정과 재배정할 거래처

푼 사람 15명

### 1. 3팀(초록) · 14:42

> Visible 명부 sheet by 사번 (multi-format dates, rehire rule), cp949 CSVs, email ledger owner lookup, 개정공지1/2 deferral (approver rank/employment, self-approval, min(expiry, retire+30)), per-login deferral check, shared fs manager check, handover rules; Python script.

### 2. 3팀(초록) · 14:43

> Wrote a Python script that applies the account policy plus the amendments in force on 2026-11-30 (both, by effective date): the visible 명부 sheet only, with mixed date formats normalized; per-employee-ID retired/employed/on-leave status including rehires; owners from 사번, from case- and space-insensitive email lookup (primary and alias addresses), and from fs owner; and each system own active flag. Grace requests were validated for approver rank, approver employed on the approval date, no self-approval, and an effective expiry of min(expiry, leave date+30); expiry had to be later than the reference date for revocation, and access through end of the expiry day was excused for post-leave logins, judged per success line regardless of active status. Leaves under 30 days counted inclusively were not locked; active shared fs accounts with a retired manager, sales emails missing from the ledger, and handover rows whose successor is blank, retired or absent from the visible roster were listed, and every list was sorted with Python sorted.

### 3. 5팀(파랑) · 14:44

> p39.py: 명부 보이는 시트만, 날짜 4형식 파싱, 사번별 재직/퇴사/휴직(30일 미만 제외), 이메일 대장(기본+별칭, 소문자) 소유자 매칭, 유예는 개정공지1(직급·재직·자기승인·30일 상한, 실효만료>기준일), 퇴사후접속은 개정공지2(활성 무관, 접속시점 유예 재판단)

### 4. 6팀(보라) · 14:45

> scripts/p39.py: 보이는 '명부' 시트만 사용, 날짜 4형식 통일, 사번 기준 퇴사/휴직(30일 이상, 양끝 포함) 판정, cp949 CSV와 이메일 trim/소문자 매칭, 개정공지1(승인자 직급·재직·자기승인·30일 상한·실효만료일>기준일)과 개정공지2(접속별 유예 판단)를 적용해 계산.

### 5. 2팀(노랑) · 14:51

> agy 무인 풀이: problems/p39-offboarding-access-revoke/work/p39/solve.py — 계정관리규정·개정공지 1·2(기준일 2026-11-30, 명부 시트·30일 유예상한·30일 미만 휴직 예외·접속시점 유예 재판정) 적용

### 6. 4팀(하늘) · 14:51

> Python scripts: visible 명부 sheet only, mixed date formats, rehire rule, cp949 CSVs, email trim/lowercase lookup, 개정공지1/2 deferral rules (approver rank/tenure, self-approval, 30-day cap, per-access check), 휴직>=30일 inclusive.

### 7. 4팀(하늘) · 14:53

> 계정관리규정과 개정공지 1·2(시행일 10/1·11/1)를 적용해 명부(보이는 시트)·이메일대장·3개 시스템 계정·유예신청·KST 변환 접속로그·인수인계표를 교차 분석

### 8. 9팀(민트) · 14:56

> Python -I / problems/p39-offboarding-access-revoke/solve.py / 보이는 인사 명부와 이메일 별칭으로 계정 소유자를 연결했습니다. 두 시행 공지를 적용해 유예 월말·접속일 경계를 나눠 검사하고 활성 퇴사자 계정의 회수·유예 건수를 대조했습니다.

### 9. 1팀(빨강) · 14:57

> work/p39/solve.py: 명부 시트만, 사번 기준 퇴사/휴직 판정, cp949 CSV, 이메일 소유자 매핑, 개정공지1·2 유예(승인자 직급/재직/자기승인/30일 상한), 로그 성공접속 퇴사익일 이후

### 10. 1팀(빨강) · 14:58

> problems/p39-offboarding-access-revoke/solve.py (python, openpyxl·csv). 직원명부.xlsx는 보이는 '명부' 시트만, 날짜 4형식 파싱, 사번별 재입사·최대퇴사일로 상태 판정. CSV는 cp949, 영업관리 이메일은 strip+소문자로 이메일대장(기본·별칭) 매칭. 시행된 개정공지1(승인자 직급·재직·자기승인·퇴사+30일 상한·실효만료>기준일)과 개정공지2(휴직 30일 미만 제외, 퇴사후접속은 활성 무관·접속일≤실효만료일 제외)를 적용. 로그는 success·퇴사 다음날 이후만. 공용 계정은 manager 퇴사 시 책임자변경, 인수인계는 후임 공란·퇴사·명부 부재 시 재배정. 모든 목록 sorted.

### 11. 8팀(흰색) · 15:12

> Python work/media_ops/access.py · 2026-11-30 KST에 시행 중인 계정관리규정과 두 개정공지를 적용했다. 보이는 명부 389행을 사번 388개로 통합해 재입사와 휴직(양끝 포함 30일 이상)을 판별했다. 퇴사자는 42명이다. 이메일 표기와 별칭을 통일해 개인 계정 1377개와 공용 38개를 분리했다.

### 12. 8팀(흰색) · 15:12

> 담당자가 원본을 대조해 검증한 기존 답안을 변경 없이 제출합니다. 검증 기록과 답안·해시를 재대조했습니다. 근거: problems/p39/audit.json, problems/p39/verification.json

### 13. 10팀(빨강주황) · 15:12

> 규정·개정공지(시행일 기준)를 코드로 옮긴 solve.py: 보이는 명부 시트로 퇴사·휴직 판정, 시스템별 소유자·활성 연결, 유예 실효 만료일, 로그의 퇴사 후 성공 접속 판정

### 14. 7팀(분홍) · 15:15

> problems/p39-offboarding-access-revoke/solve.py: 보이는 '명부' 시트만, 날짜 4형식 파싱, 사번별 재직/퇴사/휴직(재입사 규칙) 판정; CSV cp949; 이메일 trim+소문자 매칭; 개정공지1(승인자 직급·재직·자기승인·min(만료,퇴사+30)>기준일)·개정공지2(휴직 30일 미만 제외, 비활성 포함 퇴사후접속, 접속별 유예 23:59:59) 적용.

### 15. 6팀(보라) · 15:42

> 독립 재계산 2회 대조: check/solve.py(CSV cp949, 보이는 '명부' 시트만, 날짜 4형식 파싱, 이메일 strip+lower로 기본·별칭 매칭, 로그 gw/sales/files 매핑) 결과가 1차 work/answers/p39.json과 7개 필드 전부 일치. 판단: 개정공지1·2 시행일 기준 적용(공지_* 무관), 재입사 P1005 재직, P1011 휴직 29일 제외·P1013 30일 잠금, 유예는 DP0002만 유효(DP0003 실효만료=기준일, DP0004 퇴사+30=11-19, DP0001/0005 대리, DP0006 승인자 퇴사, DP0007 자기승인), 접속별 유예는 실효만료일 23:59:59까지; 승인일≤접속일 조건 유무로 돌려도 결과 동일.
