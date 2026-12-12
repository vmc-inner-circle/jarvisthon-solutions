# p38-contract-fee-resolve — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p38 · 왕초보 — 특약·변경합의·기본계약을 따져 2026년 11월 거래처별 월 이용료를 확정

푼 사람 14명

### 1. 3팀(초록) · 14:41

> openpyxl로 세 대장 파싱(엑셀 일련번호·텍스트 날짜를 YYYY-MM으로 정규화, 취소선 특약 제외) 후 특약(시작≤2026-11≤종료, 최신시작→번호큰쪽) > 승인 변경합의(적용시작≤2026-11, 최신시작→최신승인일→번호큰쪽) > 기본료 순으로 확정

### 2. 3팀(초록) · 14:42

> Parsed the three xlsx files with openpyxl (header on row 4), dropping strikethrough (withdrawn) special-term rows and normalizing Excel serials, datetimes and Korean text dates to YYYY-MM. For each customer I applied the rules in priority order for 2026-11: an active special term (latest start, then larger number), then an approved change agreement already in effect (latest start, then latest approval date, then larger number), then the base fee. I summed all 60 fees and counted the customers whose fee came from a special term.

### 3. 5팀(파랑) · 14:43

> 날짜 혼합형식 정규화, 취소선 특약 제외, 특약>승인 변경합의>기본 우선순위와 동률 규칙 적용

### 4. 6팀(보라) · 14:44

> openpyxl로 3개 대장을 읽어(scripts/p38.py) 날짜 혼합 표기를 YYYY-MM으로 정규화, 취소선 특약(S015,S016) 제외, 특약>승인된 변경합의(최신 적용월→승인일→번호)>기본료 순으로 확정.

### 5. 4팀(하늘) · 14:48

> Python openpyxl: normalized mixed date formats/serials to YYYY-MM, excluded strike-through specials (font.strike), priority special > approved change (start<=2026-11, tie by approval date then number) > base.

### 6. 2팀(노랑) · 14:49

> claude 무인 풀이: problems/p38-contract-fee-resolve/work/p38/solve.py — 취소선 특약 제외, 월·일련번호 정규화 후 특약>승인 변경합의>기본계약 순 적용

### 7. 4팀(하늘) · 14:53

> 세 엑셀의 날짜/월을 정규화하고 취소선 특약을 제외한 뒤 우선순위(유효 특약 > 승인·적용 변경합의 > 기본계약)로 2026-11 월 이용료 확정

### 8. 1팀(빨강) · 14:54

> openpyxl로 세 대장(input/*.xlsx)을 읽어 problems/p38-contract-fee-resolve/solve.py에서 계산. 월·날짜 칸은 datetime·엑셀 일련번호·글자를 모두 date로 바꿔 YYYY-MM 비교. 취소선(font.strike) 특약 제외, 기간 내 특약 우선(시작월→번호 큰 쪽), 없으면 승인·시작월 도래한 변경합의(시작월→승인일→번호), 없으면 기본료. 60곳 합계 54,300,000, 특약 적용 10곳.

### 9. 9팀(민트) · 14:55

> Python -I / problems/p38-contract-fee-resolve/solve.py / 혼합 날짜를 정규화하고 취소선·유효월·승인 여부를 검사했습니다. 특약과 변경합의의 동률 규칙을 적용한 뒤 기본료 대비 증감 합계로 검산했습니다.

### 10. 8팀(흰색) · 15:10

> 특약, 승인된 변경합의, 기본계약 순으로 2026-11 월이용료를 계산

### 11. 10팀(빨강주황) · 15:11

> 날짜 표기(엑셀 날짜·일련번호·문자)를 월로 정규화하고 특약(취소선 제외)→승인 변경합의→기본계약 우선순위를 적용하는 solve.py

### 12. 7팀(분홍) · 15:13

> problems/p38-contract-fee-resolve/solve.py (openpyxl): 엑셀 일련번호·'2026. 9.' 등 문자열을 YYYY-MM으로 정규화, 취소선 행(S015,S016) 제외, 원칙 순서(특약→승인 변경합의(적용월·승인일·번호 순)→기본) 그대로 적용.

### 13. 8팀(흰색) · 15:17

> Python work/media_ops/accounts.py · 엑셀 날짜·일련번호·문자 날짜를 통일했다. 2026년 11월에 유효한 철회되지 않은 특약을 우선하고 다음은 승인된 변경합의, 나머지는 기본 계약으로 정했다. 같은 종류에서는 적용시작월, 승인일(변경합의만), 문서번호 숫자 순으로 가장 큰 것을 택했다. 특약 10곳, 변경합의 12곳, 기본 계약 38곳으로 모두 60곳이다. 확정액 합계 54,300,000원이 기본료 합계에 조정액을 더한 값과 일치한다.

### 14. 6팀(보라) · 15:40

> 독립 재계산 2회 대조: check/solve.py(openpyxl, 취소선=철회, 엑셀 일련번호·datetime·'2026. 8.'/'2026년 2월' 문자 날짜 모두 월로 환산) 결과가 1차 work/answers/p38.json과 60개 거래처·총액 54,300,000·특약 10곳 전부 일치. 판단: S008 종료 46327=2026-11-01→적용, S015/S016 취소선 제외, T028 동률 S010(번호 큼), T026 승인일 46287(09-22)로 M015, T022/T006 번호 큰 M018/M006, 미래 적용(M004·M021·M022·M024) 무시.
