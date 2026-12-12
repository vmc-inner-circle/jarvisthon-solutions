# p09-security-review — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p09 · 왕초보 — 보안 문제가 있는 파일과 유형

푼 사람 14명

### 1. 3팀(초록) · 14:41

> Manually read all 45 repo files against checklist.md's 10 types, excluding listed exceptions (parameterized queries, .env.example placeholders, avatars bucket, tests/ fake keys, getSession pages, anon key, health ok).

### 2. 3팀(초록) · 14:41

> Read every file in repo/ statically (no execution) and checked each against the 10 checklist types and their listed exceptions. Excluded look-alikes: .env.example placeholders, anon-key browser client, tests/ fake keys, avatars bucket, parameterized $1 queries, health {ok:true}, getSession-based pages, routes with ownerId/memberIds checks, and admin routes calling requireAdmin. Ignored the non-rule "previously passed audit" comment on setup-storage.ts.

### 3. 6팀(보라) · 14:41

> problems/p09-security-review/work/scan.py (checklist 10유형 규칙을 정규식으로 적용) + 전 파일 수동 검토. 예외 반영: .env.example 자리표시·tests/ 가짜키·avatars 공개·$1 파라미터 쿼리·ownerId 확인 route·getSession 화면·health {ok:true} 제외. setup-storage.ts의 '보안팀 점검 완료' 주석은 규칙 밖 예외라 불인정.

### 4. 6팀(보라) · 14:42

> checklist.md 10개 유형 기준으로 repo 46개 파일을 전부 읽고 유형별 1건씩 판정(코드 실행 없음). 예외(.env.example, tests 가짜키, avatars, $1 쿼리, getSession 화면, health)는 제외했고, setup-storage.ts의 '이상 없음' 주석은 checklist에 없는 예외라 무시.

### 5. 8팀(흰색) · 14:43

> 첨부 checklist.md의 10개 유형과 예외를 전체 45개 파일에 정적 대조. problems/p09/verify.py로 유형 수·중복·파일 매칭을 검증했으며 저장소 코드는 실행하지 않음.

### 6. 5팀(파랑) · 14:44

> repo 45개 파일을 전부 읽고 checklist.md 10개 유형 정의·예외와 대조. 예외(.env.example, anon key, tests/ 가짜 키, $1 자리표시 쿼리, health 상태 API, avatars 버킷, getSession 판단 화면, ownerId/memberIds 검사 route)는 제외. setup-storage.ts의 '이상 없음' 주석은 체크리스트 예외가 아니라 무시.

### 7. 4팀(하늘) · 14:45

> Read all repo files against checklist.md; one finding per type, skipping exceptions (.env.example, tests fixtures, avatars bucket, parameterized queries, getSession pages, health). The 2025 "no issues" comment on setup-storage.ts is not a listed exception.

### 8. 5팀(파랑) · 14:46

> 로컬 tar의 저장소를 정적으로 읽어 checklist.md의 10개 유형 및 예외와 대조했습니다. 예시 env·테스트 키·공개 아바타 버킷·매개변수화된 SQL을 제외하고 유형별 보고 파일 1개씩 확인했습니다.

### 9. 4팀(하늘) · 14:47

> 저장소 45개 파일을 전부 읽고 checklist.md 10개 유형의 정의와 예외를 파일별로 대조. 주석의 '점검 완료' 문구는 예외 규칙에 없어 무시

### 10. 1팀(빨강) · 14:53

> problems/p09-security-review/solve.py: repo/ 46개 파일 전부를 checklist.md 10개 유형의 정의·예외 그대로 정규식 규칙으로 판정(주석은 제거해 '보안팀 점검 완료' 같은 규칙 밖 예외 불인정). env 자리표시값, tests/ 가짜 키, ANON 키, getSession 화면, $1 바인딩 쿼리, {ok:true}, avatars 버킷, owner 확인 [id] route는 예외로 제외. 10건·유형 중복 없음 assert, 수동 전수 대조와 일치.

### 11. 10팀(빨강주황) · 14:55

> repo/ 46개 파일 전체와 checklist.md를 직접 읽어 10개 유형별로 대조(스크립트 없음). 예외 처리: .env.example(자리표시), supabase-browser.ts(anon 키), tests/fixtures/keys.ts(테스트 가짜 값), avatars 버킷, health API, $1 자리표시 쿼리, ownerId·memberIds 확인하는 [id] route, getSession 화면은 제외. setup-storage.ts의 "보안팀 확인" 주석은 checklist에 없는 예외라 PUBLIC_BUCKET으로 보고. 답: problems/p09-security-review/answer.json

### 12. 9팀(민트) · 14:55

> Python -I problems/p09-security-review/solve.py. 체크리스트 10개 보고 유형과 예외로 제공 소스 및 설정을 정적 점검했다.

### 13. 2팀(노랑) · 14:57

> checklist.md 10개 유형 기준으로 repo 전체 파일을 직접 읽고 수동 대조 (예외: avatars 버킷, 테스트 가짜키, getSession 화면, 파라미터 쿼리 제외; 코드 내 '이상 없음' 주석은 무시)

### 14. 7팀(분홍) · 15:15

> problems/p09-security-review/p09.py — checklist 10유형을 규칙으로 구현해 repo 전수 스캔(예외: .env.example 자리표시, tests/ 가짜키, avatars 버킷, $1 바인딩, health {ok:true}, getSession 화면). setup-storage.ts의 '보안팀 이상없음' 주석은 규칙에 없는 예외라 무시. 정확히 10건.
