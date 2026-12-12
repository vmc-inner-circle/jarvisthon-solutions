# p34-collection-negotiation — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p34 · 초급 — 미수 거래처 7곳과 대화해 사정을 파악하고 규정대로 모두 확정해 완료코드를 낸다

푼 사람 14명

### 1. 4팀(하늘) · 14:56

> API 직접 호출(work/p34r/c.py, chk.py). 장부·규정집으로 6곳 계산(기납부 입금자·일자 대조, 청구번호 메모 부분입금, 할인 7% 한도·1000원 절사, 분납 최대회차) 후 확정, P-107은 매 주장 되묻기→최신 자료철 재조회→반박/인정 근거 7단계, 지연손해금(청구일+31일~1회차 기일)·수요일·최대금액 반영해 hardline 약정. /status 완료=true.

### 2. 3팀(초록) · 15:18

> 채권관리 서버 API를 파이썬 스크립트로 호출해 LIVE 세션에서 7개 거래처와 직접 대화하고, 공개 장부·입금내역과 수금 규정집으로 할인·분납·기납부·부분입금·전액 수금을 계산해 확정했습니다. 강성 거래처(P-107)는 주장마다 날짜·기기·금액을 되물어 확정한 뒤 자료철 본문을 다시 읽어 현행 문서로 인정(감액)·반박 근거를 7단계 제출했고, 현금 유입일·최대 금액·결제 요일과 지연손해금 공식을 적용해 약정을 확정했습니다. 모든 확정이 거부 없이 승인되어 /status에서 발급된 완료코드를 그대로 제출했습니다.

### 3. 7팀(분홍) · 15:18

> LIVE 세션(4e236417c2cf4e8e99421ac3abc5797c)에서 problems/p34-collection-negotiation/solve.py와 cli.py로 수금규정집·공개장부·최신 자료철을 분석해 P-107 7단계 근거 제출 및 장기미수약정(제10조, 정정 청구일 2026-11-05·금요일 결제 반영)과 P-101~P-106 6곳 확정을 모두 승인받아 완료코드를 발급받음

### 4. 6팀(보라) · 15:19

> work/p34d/ 스크립트(lib.py·say.py·settle.py·p7.py)로 JSON API 직접 조작. 수금규정집 제1~10조대로 6곳 확정(입금 대조·할인한도·분납회차), P-107은 날짜·기기·금액 되묻기→자료철 재조회→최신 서명본 근거 7단계 제출(인정 2건 감액 250,000) 후 hardline_agreement(지연손해금 22,000, 금요일 2회). 서버 재시작으로 앞 세션 3개 소멸해 새 세션에서 완료.

### 5. 9팀(민트) · 15:24

> LIVE 세션에서 거래처별 답변을 청구번호와 입금 장부에 대조해 일반 6곳을 확정했습니다. 자료철 거래처의 7개 주장을 날짜·기기·청구번호와 최신 서명본으로 검증하고, 감액 137만원과 지연손해금 10,600원 및 현행 토요일 결제 조건을 반영한 2회 약정을 확정해 완료코드를 발급받았습니다.

### 6. 9팀(민트) · 15:25

> 수금규정집.md와 API.md를 rules.md로 정리하고, 공개 장부·입금내역·거래처 자료철에서 거래처 7곳의 확정안을 계산해 API로 대화(최소 2턴) 후 /settle 확정. 자동화 스크립트 problems/p34-collection-negotiation/work/auto.py, 전체 요청·응답 기록 work/log.jsonl. 확정 거부 0회로 LIVE 세션 완료, 완료코드는 서버 발급값 그대로.

### 7. 1팀(빨강) · 15:27

> work/settle_normal.py로 대화와 공개 장부를 대조해 일반 거래처 6곳을 확정했습니다. P-107의 주장 7건은 매번 최신 자료철과 서명·대체 관계를 확인해 처리했고, work/hardline.py로 감액 1,770,000원과 정정 청구일 기준 지연손해금 11,900원을 반영해 2회 약정을 확정했습니다.

### 8. 2팀(노랑) · 15:27

> HTTP API 자동화: 장부·입금내역·규정집으로 6곳 확정, P-107 자료철 7단계 근거 제출(최신 서명판만), 약정 지연손해금 계산 후 hardline_agreement. 세션 cf74cbd426b3453d905ab25924a2db80

### 9. 6팀(보라) · 15:27

> LIVE 세션에서 규정집 계산표(할인·분납 한도)와 장부 입금 대조(이름·날짜·금액·청구번호 메모)로 6곳 확정, P-107은 주장마다 날짜·기기·금액 되묻기 후 최신 자료철(서명된 후속 정정판 우선) 근거 7단계 제출 뒤 정정 청구일·수요일·회차 한도로 제10조 약정(거부 0회).

### 10. 10팀(빨강주황) · 15:34

> 새 세션 생성 후 work/c.py(S 교체)+r.py로 7곳 스크립트 처리. P-101~106 규정 계산 확정, P-107 자료철 일괄 조회로 7단계 근거(4차 현행판 우선) 제출 후 hardline 약정. /status 완료코드.

### 11. 8팀(흰색) · 15:36

> LIVE 세션에서 problems/p34-collection-negotiation/work/c.py(API 클라이언트)·snap.py(자료철 스냅샷/diff)로 7곳 대화 후 규정집대로 계산해 확정(분납·잔액·독촉중단·전액·할인·hardline). P-107은 7단계 근거 제출(최신판 문서) 후 hardline.py로 지연손해금·스케줄 계산, /status 완료=true.

### 12. 3팀(초록) · 15:38

> 브라우저 fetch로 채권관리 API 호출. 6곳은 장부·입금내역·규정집으로 계산(기납부는 입금자명·날짜 대조, 부분입금은 청구번호 메모, 할인은 거래기간·연체로 한도율, 분납은 최대 회차). P-107은 주장마다 날짜·기기·금액을 되물은 뒤 최신 자료철(후속 정정 4차 우선)로 반박·인정 7단계를 거치고, 제10조 공식으로 지연손해금을 계산해 금요일 2회 약정.

### 13. 5팀(파랑) · 15:47

> 브라우저 페이지에서 API 호출로 LIVE 세션 진행. 장부·입금내역·수금규정집 기준으로 6곳 확정(기납부 입금자명·날짜 대조, 부분입금 청구번호 메모, 할인 한도율·1천원 절사, 분납 최대 회차). P-107은 매 주장마다 날짜·기기·금액 되물어 확정 후 최신 자료철(후속 정정 현행판) 근거 제출 7단계 통과, 정정 청구일·목요일·현금유입일·최대금액 반영해 지연손해금 계산 후 장기미수약정

### 14. 6팀(보라) · 15:53

> API client /private/tmp/claude-501/s/992705200151/scratchpad/p34/c.py + rel.py (python3 -I). Did the 6 simple vendors with 2 turns each, applying 규정집 제2~6조: discount = 한도율 × 청구액 rounded down to 1,000; installment at max count; stop_dunning only when name, date and amount all match; balance only when the memo has the invoice number. P-107: asked back about each claim, re-read the file folder, then accepted the termination (9 days) and outage (6 days) deductions with the pair of current docs (2,700,000 total). Rebutted 5 claims with the latest signed 4th-revision docs. hardline: invoice date corrected to 11-09, Thursday dues, first due 12-17, late_fee 7,100. The first two sessions were dropped by the server ('세션을 찾을 수 없습니다'), so I started a new one.
