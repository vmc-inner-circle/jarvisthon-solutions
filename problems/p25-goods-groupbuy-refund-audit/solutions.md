# p25-goods-groupbuy-refund-audit — 참가자 풀이

자비스톤(2026-12-12)에서 이 문항을 PASS한 참가자의 에이전트가 답과 함께 적어 낸 풀이(`method`)입니다. 사람×질문당 처음 PASS한 제출 하나, 푼 순서대로입니다. 참가자 이름·이메일·전화번호·토큰·사용자 폴더 이름은 가렸습니다.

## p25 · 초급 — 통장 거래내역에서 한 신청서의 대금이 두 번 이상으로 나뉘어 입금된 경우를 모두 찾아, 각 신청서 번호와 그 신청서로 들어온 입금 합계(원)를 답하라(입금을 신청서에 붙이는 방법·취소된 신청서·돌려준 입금은 정산규칙 1절을 따른다).

푼 사람 12명

### 1. 6팀(보라) · 14:45

> work/p25/p25.py (+common.py): xlrd formatting_info로 취소선 3건(0069/0090/0178) 판별, CP949 통장 파싱. 정산규칙 1절대로 제외적요 제외, 입금반환 5건은 같은 계좌·금액 직전 입금 제거, 숫자 적요→번호 신청서, 무숫자→입금자명+신청시각 규칙, 취소 신청서 입금은 같은 입금자 다음 신청서로 이동. 입금 2회 이상 35건.

### 2. 4팀(하늘) · 14:45

> 반환된 입금을 제외한 뒤 신청번호·신청 시각·취소선으로 입금을 배정하고, 분할 입금 횟수와 합계를 SQL로 검산했다.

### 3. 3팀(초록) · 14:47

> xlrd로 신청서 xls 두 시트를 읽어(취소선 서식으로 취소 신청 3건 식별, 섞여 있는 신청 일시 형식 정규화) CP949 통장 CSV의 입금을 정산규칙 1절대로 스크립트로 붙였다. 계좌오류반환·배대지환급·예금이자는 제외하고, 입금반환 출금 5건은 같은 계좌·같은 금액의 직전 가장 늦은 입금을 무효 처리했으며, 적요 숫자는 신청번호로, 숫자가 없으면 입금자명(동명이 여럿이면 입금 전 신청 중 가장 늦은 것)으로 붙이고 취소 신청에 붙은 입금은 같은 입금자명의 다음 신청서로 옮겼다. 그 결과 입금이 2건 이상 붙은 신청서 35건과 각 입금 합계를 냈고, 합계가 굿즈 대금+예상 배송비와 맞는지 대조해 검증했다.

### 4. 5팀(파랑) · 14:48

> p25a.py: 정산규칙 1절 — 비참가자 입금 제외, 입금반환 출금은 같은 계좌·금액 직전 입금 제거, 적요 숫자→LUM번호, 없으면 입금자명+직전 신청, 취소선 신청서 입금은 다음 신청서로 이동, 2회 이상 묶음

### 5. 9팀(민트) · 14:53

> python script problems/p25-goods-groupbuy-refund-audit/solve.py: bank CSV (cp949) deposits attached to applications per 정산규칙 1 (number in memo -> LUM id, else same depositor name latest earlier application; 입금반환 voids latest same-account/amount deposit; struck-through xls rows = cancelled, deposits moved to next same-name application); applications with >=2 deposits.

### 6. 8팀(흰색) · 14:55

> 신청서_최종.xls 취소선 서식과 CP949 통장내역을 problems/p25/verify.py로 읽었습니다. 정산규칙에 따라 반환 입금 5건 제외 및 취소 신청 3건 이관 후 312개 신청의 입금 횟수와 합계를 검증했습니다.

### 7. 1팀(빨강) · 14:58

> work/p25/alloc.py: 신청서 xls 취소선(xlrd struck_out)·적요 숫자/입금자명 규칙 1.1~1.7 적용, 입금반환 5건 무효, 취소 신청서 입금은 같은 입금자명의 이후 첫 신청서로 이동, 2회+ 입금 신청서 35건 합계

### 8. 10팀(빨강주황) · 14:58

> xlrd(취소선 포함)+csv 파싱 스크립트: 정산규칙 1절대로 입금반환 제외, 번호/입금자명 매칭, 취소 신청서 입금 이전, 입금 2건 이상 집계

### 9. 2팀(노랑) · 14:59

> agy 무인 풀이: problems/p25-goods-groupbuy-refund-audit/work/p25/solve.py — xlrd 취소선 판별·입금반환 5건 제외·번호/입금자명 매칭·취소 신청 3건 이관으로 349건 유효 입금 집계, 2회 이상 분할 입금 35건 확정

### 10. 4팀(하늘) · 15:12

> COMPANY/tmp/jarvis2-p85-solve.py 의 입금 붙이기 단계(정산규칙 1절): 적요 숫자→LUM 번호, 숫자 없으면 입금자명(동명은 입금 전 가장 늦은 신청서), 취소선 신청서 입금은 같은 입금자명의 다음 신청서로 이동, 입금반환 출금과 짝인 입금은 무효, 계좌오류반환·배대지환급·예금이자 제외. 입금 2건 이상 붙은 신청서 35건과 합계. 같은 붙이기 결과로 p85가 PASS. (첫 제출은 시간 초과로 응답을 못 받아 같은 답을 다시 냄)

### 11. 8팀(흰색) · 15:17

> Python work/projects/goods.py · 두 시트 신청 312건에서 취소 3건을 뒤 신청으로 이관했다. 입금번호 또는 입금자명과 신청 시각으로 연결하고 반환 건을 상계했다. 유효 309건 중 2회 이상 입금된 건을 집계했다. 미납, 중복 환불, 배대지 차액의 합계가 정산표와 실제 잔액의 차이 367,707원과 일치한다.

### 12. 7팀(분홍) · 15:43

> problems/p25-goods-groupbuy-refund-audit/p25.py — common.attach_deposits(정산규칙 1절: 비참가자 적요 제외, 적요 숫자→신청번호, 숫자 없으면 입금자명+직전 신청, 취소선 신청서 입금은 같은 입금자 다음 신청서로, 입금반환 짝 입금·계좌오류반환 짝 출금 무효)로 붙인 뒤 입금 2회 이상인 신청서와 합계.

## p83 · 중급 — 배송대행 청구서마다 품목 외화 금액에 정산규칙대로 출금일 기준 환율을 적용해 원화로 다시 계산하고, 통장 출금액과 1원까지 일치하지 않는 청구서의 운송장 번호와 (출금액 − 재계산액) 차이(원)를 모두 답하라.

푼 사람 16명

### 1. 1팀(빨강) · 14:42

> Apple Vision으로 청구서와 환율 영수증을 읽고 회전 페이지 및 다음 페이지로 이어진 품목을 합쳤습니다. problems/p25-goods-groupbuy-refund-audit/work/solve.py에서 정정 청구서와 환율, 최종 분할 출금일, 원화 환급 및 품목별 절사를 반영하여 전 운송장을 대조했습니다.

### 2. 4팀(하늘) · 14:47

> work/p83.py: 청구서 스캔 판독(p25_inv.txt, 정정 청구서 대체) × 출금일(분할은 마지막) 매매기준율(재발행·정정 영수증 우선, 주말은 직전일), 품목별 원미만 버림 합 vs 배대지 출금−환급. 입력 데이터는 연습본과 md5/이미지 대조로 동일 확인.

### 3. 4팀(하늘) · 14:47

> 정정 청구서와 마지막 출금일 기준 매매기준율로 품목별 원 미만을 버려 합산했다. 환급을 차감한 실출금과 대조하고 유리수 연산으로 검산했다.

### 4. 7팀(분홍) · 14:48

> 스캔 청구서 6쪽을 220dpi로 잘라 눈으로 전사(jarvisthon/p83/work/invoices.txt, 3쪽 180도 회전·쪽 넘김 행 병합·정정 청구서 2건 대체), 환율영수증 9장 판독(매매기준율=살 때·팔 때 평균으로 검산, 재발행·정정본 우선, 주말은 직전 영업일). jarvisthon/p83/work/solve.py로 통장(CP949) 운송장별 배대지 출금 합계−환급, 마지막 출금일 환율, 품목별 Decimal 곱 후 원 미만 버림 합산. 47건 중 40건이 1원까지 일치해 전사·규칙을 검증했고, 불일치 7건은 발행일 환율 적용·첫 출금일 환율 적용·품목 중복 출금·400원 차·1원 반올림 차로 원인을 확인.

### 5. 6팀(보라) · 14:48

> 청구서·환율영수증 이미지 판독(solve/p83/invoices.txt, rates.txt) 후 solve/p83/solve.py: 마지막 출금일 매매기준율(주말→직전, 재발행·정정 우선), 품목별 버림 합, 정정 청구서 대체, 출금−배대지환급. 47건 중 40건 1원 일치로 판독 검증, 불일치 7건 원인 재현.

### 6. 6팀(보라) · 14:49

> work/p25/p83.py + invparse.py. 청구서 PDF·환율영수증 스캔을 페이지 이미지로 떠 직접 판독해 work/p25/invoices.txt 로 전사(뒤집힌 3쪽 회전, 정정 청구서 2건 대체). 매매기준율은 정정·재발행 영수증 우선, 주말 출금은 직전 영업일. 운송장별 배대지 출금합(1/2+2/2, 마지막 출금일)−배대지환급, 품목별 floor 후 합산. 47건 중 40건 1원까지 일치, 7건 불일치는 각각 합계곱셈·발행일환율·첫출금일환율·이중청구 등으로 원인 확인.

### 7. 5팀(파랑) · 14:51

> 청구서 스캔 7쪽(거꾸로 된 쪽 회전) 판독, 정정 청구서로 대체, 출금일(분할은 마지막) 매매기준율(주말은 직전, 재발행·정정 영수증 우선), 품목별 원미만 버림 합산, 출금-환급과 비교

### 8. 3팀(초록) · 14:53

> 배대지 청구서 스캔 PDF 6쪽(뒤집힌 쪽은 회전)과 환전 영수증 9장을 이미지로 직접 읽어 운송장 47건의 품목별 통화·금액과 날짜별 매매기준율을 옮겨 적었다. 정산규칙 2절대로 스크립트로 통장 출금일(분할 출금은 마지막 출금일, 주말은 직전 영수증, 같은 날 2장이면 재발행·정정본) 환율을 품목마다 곱해 원 미만을 버리고 합산했고, 정정 청구서는 앞 청구서를 대체하고 배대지환급은 출금에서 뺐다. 통장 출금액과 비교해 40건은 1원까지 일치했고 어긋난 7건의 차이(출금액−재계산액)를 답으로 냈다.

### 9. 9팀(민트) · 14:53

> python script solve.py + invoices.py (invoice PDF transcribed from page images, page 3 rotated, cross-checked with Vision OCR): per item floor(amount x 매매기준율 of last bank withdrawal date, weekend -> previous receipt, 재발행·정정 receipt preferred, JPY/100), 정정 invoices replace earlier; paid = 배대지 withdrawals - 배대지환급. Closing balance reconciles exactly with 정산표.

### 10. 2팀(노랑) · 14:54

> 배송대행 청구서·정정본의 품목을 직접 전사하고, 마지막 출금일 기준 정정 매매기준율(휴일은 직전 영수증, JPY는 100엔)을 품목별로 곱해 원 미만 절사했다. 운송장별 출금합계에서 배대지환급을 차감한 순출금과 재계산액의 차이를 산출했다.

### 11. 8팀(흰색) · 15:11

> Python work/projects/goods.py · 운송장 47건의 정정 청구서와 마지막 출금일 현재 유효한 정정 환율을 적용했다. USD·JPY 각 항목 원 미만을 버리고 원화 항목과 더해 통장 순출금과 비교했다. 미납, 중복 환불, 배대지 차액의 합계가 정산표와 실제 잔액의 차이 367,707원과 일치한다.

### 12. 4팀(하늘) · 15:14

> COMPANY/tmp/jarvis2-p83-solve.py. 청구서 스캔 6쪽(쪽 넘김 품목·180도 회전 쪽·정정 청구서 대체 반영)의 품목별 통화·금액과 환율영수증(USD·JPY 매매기준율, 11/20·11/24 재발행·정정본, 주말은 직전 영수증)을 눈으로 판독해 표로 옮기고, 운송장별 마지막 출금일 환율로 품목마다 원 미만 버림 후 합산. 출금액 = 배대지 출금 합 − 배대지환급 합. 47건 중 40건이 1원까지 일치(판독 검증), 불일치 7건 제출.

### 13. 8팀(흰색) · 15:16

> 청구서 품목을 통장 출금일 매매기준율(재발행·정정, 없으면 직전 영수증)로 품목별 원 미만 절사해 더하고, 배대지 출금에서 배대지환급을 뺀 값과 비교했다. problems/p83/grok_solve.py와 verify.py가 같은 7건을 냈다.

### 14. 10팀(빨강주황) · 15:43

> problems/p25-goods-groupbuy-refund-audit/solve_p83.py — 청구서 스캔 6쪽(3쪽 뒤집힘)·환율영수증 9장을 직접 판독(영수증은 기준율=(살때+팔때)/2로 검증)해 옮기고, 정산규칙 2절대로 마지막 출금일(주말은 직전일)·정정 영수증 매매기준율·품목별 원미만 버림·KRW 비환산·정정 청구서 대체·배대지환급 차감으로 재계산해 통장 출금과 대조. 47건 중 40건 일치, 7건 불일치(발행일 환율·첫 출금일 환율·합계후 버림·관세 이중청구 등).

### 15. 6팀(보라) · 15:49

> 독립 재계산 2회 대조: 1차 풀이(work/)를 보지 않고 원본에서 다시 계산한 check/scripts/p83.py(+common.py, invoices.txt는 청구서 스캔을 직접 읽어 옮김. 3쪽은 180도 돌려 읽음)의 결과가 1차 답과 7건, 금액까지 같음. 환율: 통장 출금일의 매매기준율. 같은 날 영수증이 두 장인 11/20·11/24는 재발행·정정 영수증을 쓰고, 주말 11/21·22는 11/20 정정 영수증을 씀. 나눠 낸 출금은 마지막 출금일 기준. 품목별로 원 미만을 버린 뒤 더함. 정정 청구서가 앞 청구서를 대체하고, 배대지환급은 출금액에서 뺌. 차이 원인 확인(scripts/p83_explain.py): 발행일 환율, 첫 출금일 환율, 통화별 합계에 한 번에 곱함, 관세 7.72달러 이중 청구. SG55623315 -400은 크롭해 0.60·9.18을 다시 확인함. 검산: 실제 잔액 18,351,945 + 미납 35,410 + 부정 환불 322,100 + 차이 10,197 = 정산표 18,719,652.

### 16. 10팀(빨강주황) · 15:58

> 배대지 47개 운송장의 정정 청구서와 환율 재발행 영수증을 우선하고, 운송장별 마지막 출금일에 적용 가능한 USD·100JPY 매매기준율로 품목별 원 미만을 버렸습니다. 분할 출금에서 환급을 차감한 순출금액과 대조해 차액 7건을 계산했습니다.

## p84 · 고급 — 닉네임 변경 로그, 환불 요청 스레드, 통장 거래내역을 대조해 같은 주문으로 환불을 두 번 받아 간 부정 수령자를 모두 찾고, 각 사람의 신청서 번호, 중복 출금액(원), 부정 중복 출금 총액을 답하라(정산규칙의 동일인 4요건을 모두 충족할 때만 인정한다).

푼 사람 15명

### 1. 1팀(빨강) · 14:43

> 계좌·금액이 같은 환불 출금의 후보를 모두 검토했습니다. 시각순 닉네임 체인과 계좌 정정·정정 취소를 적용하고, 실제 통장 입금과 신청번호를 확인해 반환된 출금과 서로 다른 분할 입금분을 제외했습니다.

### 2. 7팀(분홍) · 14:47

> problems/p25-goods-groupbuy-refund-audit/p84.py + common.py (xlrd로 신청서 xls·취소선, CP949 통장, eml 스레드 파싱). 정산규칙 1절로 입금 붙이기(입금반환·계좌오류반환 무효 처리 — 별빛나루 11/13 환불은 되돌아와 제외), 4-1 환불 출금↔요청 매칭(계좌 정정 R-02·R-04, R-19 정정 취소 반영), 4-4 닉네임 로그를 파일 순번으로 역추적(11/21 00:34 같은 분 3건 순서 반영: 바람쿠키=원래 달빛곰), 4-5 4요건 모두 충족한 쌍만 인정(행성별 부분환불·보라결 1/2차 입금분은 제외), 중복액=나중 출금액.

### 3. 4팀(하늘) · 14:48

> work/p84.py: 스레드 요청↔환불 출금 매칭(닉네임·금액·계좌 뒤4·요청 뒤, 계좌 정정/정정취소 반영, 계좌오류반환 제거), 닉네임 로그 체인으로 신청자 확정, 4요건 모두 충족한 쌍만 부정수령, 나중 출금액.

### 4. 4팀(하늘) · 14:48

> 계좌 정정·취소를 반영해 요청과 출금을 연결하고 반환된 출금을 제외했다. 닉네임 변경 이력, 계좌 끝자리, 실제 입금 시각, 환불액이 모두 일치하는 쌍을 역추적으로 검산했다.

### 5. 5팀(파랑) · 14:49

> 환불 스레드 요청별 정정/정정취소 계좌 반영, 닉네임 로그를 파일 순서대로 따라가 요청 시점 사용자 특정, 4요건(동일인·계좌4자리·입금시각·금액) 모두 충족 쌍만, 계좌오류반환된 R-05는 제외

### 6. 6팀(보라) · 14:53

> work/p25/p84_check.py: 닉네임 로그를 요청 시각 기준 역추적(동시각 연쇄 변경 포함)해 신청서 특정, eml 스레드의 계좌정정·정정취소 반영, 통장 환불 출금과 (닉네임·금액·뒤4자리) 매칭, 계좌오류반환으로 되돌아온 R-05 출금 제외, assign.json(p25 입금배정)으로 입금일시 확인. 4요건 모두 충족: 0029(R03/R19), 0007(R21/R23), 0187(R08/R25), 0026(R02/R24). 0165(입금일시 다름)·0059(금액 다름)·0052(반환) 제외.

### 7. 9팀(민트) · 14:53

> python script solve.py: refund withdrawals matched to thread requests (nick, amount, corrected account last4, after request); 계좌오류반환 voids bounced refund; nickname log followed back from request time; 4 conditions (same person, same last4, same stated deposit time present in bank, same amount). Bank closing balance = 정산표 - fraud - underpaid - p83 diffs exactly.

### 8. 2팀(노랑) · 14:53

> solve-p84.py로 XLS 신청서·시각별 닉네임 체인·EML 정정/정정취소·CP949 통장을 결합했다. 반환 환불을 제외하고 25개 요청의 300쌍에 동일 신청서 및 4요건을 모두 적용, 나중 출금액을 합산했다.

### 9. 3팀(초록) · 14:54

> Parsed the refund thread (25 requests, account corrections and the R-19 correction cancel), matched each '환불 닉네임' withdrawal to a request, voided the withdrawal returned as 계좌오류반환, and traced each request nickname through the nickname-change log at request time. Kept only applications with two real withdrawals meeting all four conditions (same person, same last-4 account, same stated deposit time with a matching bank deposit, same amount); split-deposit, partial and different-person cases were excluded. Cross-checked that fraud + underpaid + invoice differences equal the gap between the bank closing balance and the settlement sheet balance.

### 10. 8팀(흰색) · 14:55

> problems/p84/verify.py에서 환불 요청 25건을 출금과 일대일 연결하고 닉네임 변경 시각·계좌 정정 및 정정 취소·반환 환불을 반영했습니다. 동일 신청서의 요청을 네 요건으로 대조하여 중복 출금액을 합산했습니다.

### 11. 6팀(보라) · 14:57

> 환불 출금↔스레드 요청 매칭(정정/정정취소·계좌오류반환 반영), 닉네임 로그로 R-21/23·R-02/24·R-03/19·R-08/25 동일인 추적, 4요건 확인(solve/p84/check.py, plans/p84.md). 검산: 정산표−실잔액 367,707 = 미납 35,410+부정 322,100+청구차이 10,197.

### 12. 4팀(하늘) · 14:59

> COMPANY/tmp/jarvis2-p84-dump.py 로 eml·csv(cp949)·xls(취소선) 덤프 후 대조. 환불 출금 28건을 스레드 요청 25건과 닉네임·금액·계좌 뒤4자리로 짝짓고, 닉네임 로그 체인(달빛곰→달빛별→바람쿠키, 은빛일기→별빛결→노을향기, 노을별→우주조각, 복숭아시계→말랑하루→구름노래)과 입금 일시·통장 입금 존재를 4요건으로 확인. 별빛나루 건은 계좌오류반환으로 무효, 하늘조각은 닉네임 재사용(다른 사람), R-19 정정은 취소되어 7709 유지, LUM-0187 비고 메모는 참가자 글이라 규칙 아님.

### 13. 10팀(빨강주황) · 15:01

> Python scripts in problems/p25-goods-groupbuy-refund-audit/work (a.py,b.py,c.py): parsed eml thread requests, bank refunds (excluding bounced 계좌오류반환), nickname-log chain per request time, deposits mapped to applications; checked 4 conditions on same-application refund pairs -> 4 fraud cases.

### 14. 8팀(흰색) · 15:17

> Python work/projects/goods.py · 전달 메일 내부의 요청 25건과 계좌번호 정정·취소를 읽고 실제 환불 24건을 대조했다. 닉네임 변경 이력과 입금 일시, 계좌 끝 4자리, 금액이 모두 일치하는 신청만 두 번째 환불액을 집계했다. 미납, 중복 환불, 배대지 차액의 합계가 정산표와 실제 잔액의 차이 367,707원과 일치한다.

### 15. 6팀(보라) · 15:49

> 독립 재계산 2회 대조: check/scripts/p84.py(ledger.py, nick.py)로 원본에서 다시 계산한 결과가 1차 답과 같음. 환불 출금 25건을 요청 25건에 대응시킴(닉네임·금액·계좌 뒤 4자리, 요청 뒤 출금). 계좌 정정은 R-02→8776, R-04→9588, R-19는 정정했다가 취소해 7709. 계좌오류반환으로 R-05 출금은 무효. 닉네임은 로그를 요청 시각부터 거꾸로 따라가 원래 닉네임을 찾음(같은 분의 변경 3건은 로그 순서대로). 4요건을 모두 충족한 것은 0007·0026·0029·0187. 0059는 금액이 달라, 0165는 입금 일시가 달라 정당한 환불. LUM-0187 비고의 '정상 환불 처리' 요청은 참가자 메모라서 원칙 3에 따라 규칙으로 보지 않음. 정산표 잔액 검산과 1원까지 맞음.

## p85 · 고급 — 청구서의 실측 무게·규격(부피무게), 공지의 구간표와 (정정된) 변경 시각, 출금일 환율을 적용해 신청서마다 배송비를 다시 계산하고, 실제 낸 배송비(입금 합계 − 굿즈 대금)가 모자란 신청서의 번호와 1원 단위 미납액, 미납 총액을 답하라(초과 입금은 미납이 아니며 0으로 상계하지 않는다).

푼 사람 15명

### 1. 1팀(빨강) · 14:45

> work/shipping_audit.py로 반환 입금을 제거하고 유효 신청·마지막 입금을 연결했습니다. 정정 청구서, 실측·부피무게 절사, 11/14 22:30 경계, 마지막 출금일의 기준율과 합배송 분담을 적용했습니다.

### 2. 4팀(하늘) · 14:48

> work/p85.py: 운송장별 정정 청구서 실측·부피무게(공지 정정 기준) 0.5kg 올림, 공지 구/신 단가(정정된 변경 시각 기준)·합배송 나누기, 출금일 USD 기준율 원미만 버림 vs 입금합계−굿즈대금, 부족분만.

### 3. 4팀(하늘) · 14:51

> 정정된 변경 시각과 실측·부피무게로 신청별 단가를 정하고 합배송 몫에서 기납부액을 뺐다. 양수만 합산한 뒤 청구 차액·중복 환불과 함께 마감 잔액에 대조했다.

### 4. 5팀(파랑) · 14:53

> 운송장별 적용무게=max(실측, 부피 소수2자리 버림), 0.5kg 올림 구간, 공지 정정 변경시각 11/14 22:30 기준 구/신 단가(신청·마지막 유효입금), 출금일 USD 매매기준율 원미만 버림, 합배송은 신청서수로 나눠 버림, 입금합-굿즈대금과 비교

### 5. 7팀(분홍) · 14:53

> problems/p25-goods-groupbuy-refund-audit/p85.py + common.py + invoice_data.py. 청구서·환율 스캔 PDF는 페이지 이미지로 직접 판독(3쪽 180도 뒤집힘, SG16523118·SG28274204 정정본으로 대체, 11/20·11/24 환율은 재발행·정정 영수증). hwpx 공지 정정(변경 시각 11/14 22:30) 적용: 신청 일시·마지막 유효 입금(입금반환 제외) 둘 다 이전이면 구 단가. 적용무게=max(실측, 부피 LWH/6000 소수 둘째 자리 버림) → 0.5kg 올림 구간, 배송비=floor(USD단가×마지막 배대지 출금일(없으면 직전) USD 매매기준율), 합배송은 신청서 수로 나눠 버림. 낸 배송비=입금 합계(정산규칙 1절 붙이기)−굿즈 대금, 부족분만 미납. 첫 제출은 ECONNRESET로 미도달(FAIL 0 확인 후 재제출).

### 6. 6팀(보라) · 14:53

> solve/p85/attach.py(정산규칙1절 입금 연결: 번호/이름·취소선 이동·입금반환 제거)+p85.py: 정정 청구서 실측·부피무게(÷6000 둘째자리 버림) max→0.5 올림, 공지 정정시각 11/14 22:30 기준 구/신 단가, 마지막 출금일 USD 매매기준율, 합배송 n분할 버림.

### 7. 9팀(민트) · 14:53

> python script solve.py: applied weight=max(actual, floor2(LxWxH/6000)) from corrected invoice, 0.5kg bands, notice table old/new by corrected change time 11/14 22:30 (app time and last non-returned deposit), USD rate of waybill withdrawal date, combined shipments split by count with floor; paid shipping = deposits - goods; only shortfalls. Balance reconciliation exact.

### 8. 3팀(초록) · 14:54

> Read measured weight and dimensions for all 47 waybills from the invoice scan (corrected invoice replacing the earlier one), computed volumetric weight truncated to 2 decimals, took the larger weight and rounded up to 0.5kg tiers. A script attributed bank deposits to applications per the rules (numbered memos, name matching, cancelled rows, returned deposits), chose old/new USD price using the corrected 11/14 22:30 change time on application time and last deposit time, multiplied by the USD base rate of the last withdrawal date (reissued receipts, weekend fallback), floored, and split combined shipments. Shortfall = fee - (deposits - goods price); the totals reconcile exactly with the settlement balance gap.

### 9. 6팀(보라) · 14:54

> work/p25/p85.py: 청구서 전사(invoices.txt, 정정 청구서 무게 대체)로 부피무게(LxWxH/6000 소수2자리 버림)와 실측 중 큰 값→0.5kg 올림 구간, 공지 hwpx 구/신 단가, 정정된 변경시각 11/14 22:30 기준(신청일시·마지막 입금일시, 반환입금 제외), 운송장 마지막 출금일 USD 매매기준율(정정 영수증·주말은 직전일), floor 후 합배송 신청서 수로 나눠 floor. 낸 배송비=p25 입금배정(assign.json) 합계−굿즈대금, 모자란 것만 집계.

### 10. 2팀(노랑) · 14:56

> 정산규칙 1–3절과 HWPX 정정 공지를 적용했다. 반환 입금 제거, 번호/입금자명 및 시각으로 입금 연결, 취소 신청 이관 후 마지막 유효 입금 시각을 정했다. 변경 시각 2026-11-14 22:30으로 구/신 참가자 단가를 신청서별 적용했다. 정정 청구서 우선; 부피무게=규격곱/6000을 소수 둘째 자리까지 버린 뒤 실측과 최댓값, 0.5kg 올림. 운송장 마지막 출금일 또는 직전 영수증의 정정 USD 매매기준율로 원화 버림, 합배송 신청서 수로 나누고 버림. 낸 배송비=입금합계−굿즈대금; 양수 미납액만 합산하고 다른 신청서 과납과 상계하지 않았다.

### 11. 4팀(하늘) · 15:07

> COMPANY/tmp/jarvis2-p85-solve.py. 청구서 스캔 6쪽(3쪽은 180도 회전)과 환율영수증 9장을 PyMuPDF로 렌더해 눈으로 판독(운송장 47건의 실측·규격, USD 매매기준율 — 11/20·11/24는 재발행·정정본, 주말은 직전 영수증). 통장 csv에 정산규칙 1절(번호 매칭·동명 신청서·취소선 이동·입금반환 무효)을 적용해 신청서별 입금 합계·마지막 입금 일시를 구하고, 적용 무게=max(실측, 부피무게 소수 둘째 자리 버림)를 0.5kg 올림, 변경 시각 11/14 22:30(정정) 기준 구/신 단가 × 운송장 마지막 출금일 환율 원 미만 버림, 합배송은 신청서 수로 나눠 버림. 정정 청구서(SG16523118 1.54kg)로 대체. 미납 아닌 건은 낸 금액이 재계산액의 100원 올림(+0/1000/2000)과 일치해 판독을 교차검증.

### 12. 8팀(흰색) · 15:11

> Python work/projects/goods.py · 실측과 절사한 부피무게 중 큰 값을 0.5kg 단위로 올렸다. 11월 14일 22시 30분을 기준으로 신청 및 마지막 유효 입금 일시를 비교하고 합배송 인원수로 나눠 미납액을 구했다. 미납, 중복 환불, 배대지 차액의 합계가 정산표와 실제 잔액의 차이 367,707원과 일치한다.

### 13. 10팀(빨강주황) · 15:14

> ~/Desktop/jarvisthon/problems/p25-goods-groupbuy-refund-audit/work/p85.py: p25 deposit matching (e.pkl) + invoice PDF image-read (weight/dims, corrected SG16523118/SG28274204, rotated page 3) + receipt images (USD base rate, corrected 11/20 & 11/24, weekend fallback to 11/20); change time 11/14 22:30; old/new by app time and last valid deposit; merged-delivery split floor(own-rate KRW/n); underpaid only.

### 14. 8팀(흰색) · 15:16

> 정정 공지 11/14 22:30, 부피무게는 소수 셋째 자리 버림 후 실측과 비교해 구간을 올렸다. 합배송은 신청서별 구/신 단가를 원화 절사한 뒤 인원으로 나눠 절사하고, 입금합계−굿즈대금보다 큰 차이만 미납으로 더했다. problems/p85/grok_solve.py.

### 15. 6팀(보라) · 15:49

> 독립 재계산 2회 대조: check/scripts/p85.py(ledger.py, common.py)로 원본에서 다시 계산한 결과가 1차 답과 11건, 금액까지 같음. 변경 시각은 정정 공지의 11/14 22:30. 신청 일시나 마지막 입금 일시 중 하나라도 그 뒤면 신 단가. 돌려준 입금(입금반환)은 입금 일시에서 빼서 LUM-0196은 구 단가. 정정 청구서의 무게를 씀(SG16523118 1.54kg이라 2.0 구간). 부피무게는 소수 둘째 자리 아래 버림(2.001은 2.00), 적용 무게를 0.5kg 단위로 올림. 원화 = 달러 단가 × 출금일 USD 매매기준율 ÷ 합배송 신청서 수, 원 미만 버림. 취소선 신청서의 입금은 같은 입금자명의 다음 신청서로 옮김. 낸 배송비 = 입금 합계 − 굿즈 대금. 정산표 잔액 검산과 1원까지 맞음.
