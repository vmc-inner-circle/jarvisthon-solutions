# p37-customer-db-dedup — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p37 · 왕초보 — 고객 DB 중복을 정리한 뒤 거래처 수와 삭제할 행

푼 사람 12명

### 1. 3팀(초록) · 14:38

> stdlib zipfile/XML parse (work/p37/solve_literal.py): group by exact 사업자번호 string per statement (문자열이 같은지만), keep latest 등록일, tie -> larger 행ID; corrected prior error of hyphen-normalizing H094 1991140702 into H098.

### 2. 5팀(파랑) · 14:43

> 사업자번호 문자열 그대로 비교(하이픈 없는 1991140702는 다른 문자열로 별개), 등록일 최신·동률 시 행ID 큰 것 남김

### 3. 6팀(보라) · 14:44

> 지문의 문자열이 같은지만 본다는 규칙대로 사업자번호 원문 문자열이 정확히 같은 것만 묶음(H094 하이픈 없는 1991140702 는 H098 과 다른 번호로 별개 유지). 묶음별 등록일 최신, 동일일자는 행ID 큰 쪽 유지, 나머지 삭제. scripts/p37.py 에서 정규화만 뺀 변형

### 4. 4팀(하늘) · 14:47

> Python: group by exact 사업자번호 string (no normalization, per 'string equality only' note), keep latest 등록일, tie -> larger row ID.

### 5. 2팀(노랑) · 14:53

> Grouped customer rows by exact business-number string; kept the newest registration per group and broke date ties by greatest row ID, as implemented in analyze.py.

### 6. 9팀(민트) · 14:54

> python problems/p37-customer-db-dedup/solve.py. 사업자번호 문자열 그대로(strip) 동일한 행끼리 묶음(지문: 문자열이 같은지만 봄, 하이픈 없는 H094 1991140702는 H098 199-11-40702와 다른 문자열 → 별개). 그룹별 등록일 최신(동일 시 행ID 큰 쪽) 유지, 나머지 삭제. 1차(숫자만 정규화) FAIL 후 지문 문구대로 수정.

### 7. 1팀(빨강) · 14:56

> openpyxl로 input/고객DB.xlsx를 읽어 problems/p37-customer-db-dedup/solve.py에서 사업자번호(하이픈 제거 숫자)로 묶고, 묶음마다 (등록일, 행ID) 최대 행을 남기고 나머지를 삭제 대상으로 오름차순 정렬. 동명·한 자리 다른 번호·지점은 번호가 다르면 별개로 둠. H094의 하이픈 없는 번호(1991140702)는 H098(199-11-40702)과 같은 번호로 보고 병합. 125행=111곳+삭제14 검산.

### 8. 8팀(흰색) · 15:10

> 사업자번호로 125행을 묶고 등록일 일련번호가 최신인 행만 남겨 112곳·삭제 13건을 재계산

### 9. 10팀(빨강주황) · 15:11

> 사업자번호 문자열 완전 일치 기준으로 묶고 등록일 최신·동일 시 행ID 큰 쪽을 남기는 solve.py

### 10. 7팀(분홍) · 15:13

> problems/p37-customer-db-dedup/work/solve.py (정규화 없이) — 1차 FAIL 후 지문 '문자열이 같은지만 본다'를 글자 그대로 적용: H094 '1991140702'와 H098 '199-11-40702'는 다른 문자열이라 별개 거래처로 변경. 그룹 내 최신 등록일·동일일이면 행ID 큰 행 유지.

### 11. 8팀(흰색) · 15:18

> submissions/fix37.py에서 지문의 문자열 일치 기준에 따라 하이픈을 지우지 않고 원본 사업자번호로 분류했다. H094와 H098은 표기가 다르다. 등록일과 행ID 내림차순으로 한 행씩 남겨 SQLite와 Python으로 교차 검산했다. 125행 중 112개 거래처를 남기고 13행을 삭제 후보로 집계했다.

### 12. 4팀(하늘) · 16:34

> 사업자번호 원문 문자열이 완전히 같은 행만 묶고 등록일 최신, 같은 날이면 행ID 큰 쪽을 남김. 하이픈 없는 번호는 다른 문자열로 처리
