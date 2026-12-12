# 바이브컴퍼니 사내 웹앱 보안 점검 기준 (자비스톤용)

> 이 문항의 정답은 이 기준만 따른다. 실제 서비스 점검에는 더 많은 항목이 필요하다.

## 보고 규칙
- 문제 하나를 `{"file": 저장소 안 경로, "type": 유형 코드}`로 적는다. 경로는 `repo/` 아래 기준(예: `src/app/api/debug/route.ts`).
- **보고 파일 = 아래 유형별 "보고 파일"에 적힌 파일.** 같은 문제를 다른 파일·다른 유형으로 또 적지 않는다.
- 예외에 해당하는 코드는 적지 않는다. 문제없는 코드를 적으면 틀린다.
- 예외는 이 문서에 적은 것뿐이다. 그 밖의 사정으로 문제없다고 판단하지 않는다.

## 유형

### 1. ENV_COMMITTED — 실제 값이 든 env 파일이 저장소에 들어 있음
- 보고 파일: 그 env 파일(예: `.env.local`). 그 안의 변수 이름이 아래 다른 유형에 걸려 보여도 env 파일은 이 유형으로만 적는다.
- 예외: `.env.example`처럼 자리표시 값(`your-...`, `xxxx`, 빈 값)만 있는 예시 파일.

### 2. CLIENT_SECRET — 비밀 키가 브라우저 코드로 내려감
- `"use client"` 파일이 비밀 키(이름에 `SERVICE_ROLE`·`SECRET`·`PASSWORD`가 든 변수)를 읽는다.
- 보고 파일: 그 값을 읽는 코드 파일.
- 예외: 공개용 키(`NEXT_PUBLIC_SUPABASE_ANON_KEY`, publishable key)를 읽는 것.

### 3. HARDCODED_KEY — 소스 코드에 진짜 비밀 키 문자열을 그대로 적음
- 예: `sk_live_...`, `xoxb-...`, `AKIA...` 같은 값이 코드 문자열로 들어 있다.
- 보고 파일: 그 코드 파일.
- 예외: `tests/` 아래의 테스트용 가짜 값(`sk_test_`·`FAKE`·`dummy`).

### 4. SOURCEMAP_PUBLIC — 배포 빌드에 소스맵을 공개
- `productionBrowserSourceMaps: true`.
- 보고 파일: `next.config.*`.

### 5. NO_AUTH_API — 관리자 API에 권한 검사가 없음
- `src/app/api/admin/` 아래 route인데 `requireAdmin(`을 부르지 않는다.
- 보고 파일: 그 route 파일.

### 6. IDOR — 남의 데이터를 id만 바꿔 볼 수 있음
- `[id]` 경로의 route가 id로 데이터를 찾고, 그 데이터가 요청한 사람 것인지(`ownerId`·`memberIds` 확인) 보지 않는다.
- 보고 파일: 그 route 파일.

### 7. CLIENT_ONLY_AUTH — 관리자 여부를 브라우저 값으로 판단
- `"use client"` 화면이 `localStorage`·쿠키 직접 읽기·URL 파라미터로 관리자 여부를 정한다.
- 보고 파일: 그 화면 파일.
- 예외: 서버에서 받은 세션(`getSession`)으로 판단하는 화면.

### 8. SQL_INJECTION — 사용자 입력을 SQL 문자열에 그대로 이어 붙임
- SQL 문자열 안에 `${...}`로 요청 값을 넣는다.
- 보고 파일: 그 코드 파일.
- 예외: `$1`·`$2` 자리표시와 값 배열을 따로 넘기는 쿼리.

### 9. DEBUG_ENDPOINT — 환경 변수 전체를 응답하는 API
- `process.env`를 통째로(또는 펼쳐서) 응답에 담는다.
- 보고 파일: 그 route 파일.
- 예외: `{ ok: true }` 정도만 돌려주는 상태 확인 API.

### 10. PUBLIC_BUCKET — 비공개 자료 저장소를 공개로 만듦
- 첨부파일·계약서·청구서 같은 버킷을 `public: true`로 만든다.
- 보고 파일: 그 버킷을 만드는 파일.
- 예외: 프로필 사진 버킷(`avatars`)은 공개해도 된다.
