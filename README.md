# 자비스톤 문제와 참가자 풀이

2026-12-12 바이브마피아클럽 이너서클 해커톤 **자비스톤**에서 낸 문제 전부와, 참가자가 AI 에이전트(자비스)로 푼 방법을 모은 레포입니다.

- 참가자 36명이 질문 100개 중 100개를 풀었고, 모인 풀이는 1332건입니다.
- 풀이는 에이전트가 채점 서버에 답을 낼 때 필수로 적은 「어떻게 풀었는지」 한두 줄입니다. 사람이 나중에 쓴 글이 아니라 제출 당시 기록입니다.

## 폴더

```
problems/<pNN-이름>/
  prompt.md      지문 — 참가자가 받은 그대로
  input/         입력 파일
  meta.json      질문 목록 · 난이도 · 답 형식
  answer.json    정답
  check.py       이 문항 전용 채점기(없으면 공용 judge.py)
  server/        서버형 문항(p31·p32·p34·p97·p98)의 행사용 서버 코드
  solutions.md   참가자 풀이 — 질문(pNN)마다 푼 순서대로
judge.py, jarvisthon/   공용 채점기
```

- 한 폴더에 질문이 여럿인 문항이 있습니다. 예: `p16-meal-allergy`는 질문 p16(알레르기)과 p68(나트륨)을 같은 입력으로 풉니다. 아래 표의 문항 번호가 질문 번호입니다.
- 서버형 문항과 인증 문항(p61~p65)은 행사 서버가 있어야 그대로 다시 풀 수 있습니다. 행사 서버는 내렸습니다.

## 내 답 채점하기

```bash
python3 judge.py --problem problems/p01-overdue-ledger --answer problems/p01-overdue-ledger/answer.json --submission my.json --part p01
```

`check.py`가 있는 문항은 그 폴더에서 돌립니다.

```bash
cd problems/p16-meal-allergy && uv run check.py --answer answer.json --submission my.json --part p68
```

## 문항


| 문항 | 난이도 | 제목 | 질문 | 푼 사람 | 첫 해결 |
|---|---|---|---|---|---|
| [p01](problems/p01-overdue-ledger/solutions.md) | 왕초보 | 반찬가게 외상장부에 기한이 지나도 안 갚은 손님이 있어요 | 기한이 지났는데 아직 안 갚은 손님과 금액 | 15 | 7팀 14:35 |
| [p02](problems/p02-ad-review/solutions.md) | 왕초보 | 아이들 광고 문안에 규정에 걸리는 말이 있을까요? | 광고 규정을 어긴 줄과 그 조항 | 12 | 9팀 14:38 |
| [p03](problems/p03-locked-handover/solutions.md) | 왕초보 | 퇴사자가 잠가 둔 인수인계 엑셀 | 10월 전체 매출 합계(원)와 전체 거래처 수(여러 지점과 거래하는 곳은 하나로) | 12 | 3팀 14:37 |
| [p08](problems/p08-copyright-review/solutions.md) | 왕초보 | 썰 리뷰 영상, 올리기 전에 저작권 검토 | 대본에서 문제 되는 줄과 코드 | 17 | 5팀 14:41 |
| [p09](problems/p09-security-review/solutions.md) | 왕초보 | 본부장님의 바이브코딩 대시보드, 보안 점검 | 보안 문제가 있는 파일과 유형 | 14 | 3팀 14:41 |
| [p10](problems/p03-locked-handover/solutions.md) | 왕초보 | 퇴사자가 잠가 둔 인수인계 엑셀 | 미수금 합계가 가장 큰 지점 | 12 | 3팀 14:37 |
| [p11](problems/p11-pg-reconcile/solutions.md) | 왕초보 | 주문과 결제 기록이 서로 다르대요 | 취소된 주문인데 돈이 남아 있는 주문 번호 목록 | 13 | 3팀 14:37 |
| [p12](problems/p12-pg-settlement/solutions.md) | 왕초보 | PG 세 곳 정산 | 가나페이·다라PG·마바결제 12월 지급일별 정산 지급액 | 15 | 3팀 14:38 |
| [p20](problems/p20-lunch-pick/solutions.md) | 왕초보 | 교대역 팀 점심, 다섯 곳만 골라 주세요 | 오늘 조건을 모두 만족하는 서로 다른 식당 다섯 곳 | 14 | 3팀 14:41 |
| [p27](problems/p27-deposit-settlement-rebuttal/solutions.md) | 왕초보 | 보증금 480만 원 공제, 왜 이렇게 빠진 걸까요 | 스캔된 수리 견적서에서 공사 분류가 '도배' 또는 '장판'인 항목의 항목번호와 각 금액을 모두 뽑고, 그 합계가 견적서 하단 소계행과 일치하는지 답하라. | 15 | 3팀 14:42 |
| [p30](problems/p30-supplier-docs-intake/solutions.md) | 왕초보 | 사장님, 보내주신 자료가 좀 다른데요? | 협력업체 3분기 제출 서류를 분류·대조하고 요청 메일 초안과 정리 폴더 경로를 낸다 | 15 | 3팀 14:43 |
| [p33](problems/p33-receipt-expense-match/solutions.md) | 왕초보 | 영수증 이미지와 경비청구서 대조 | 영수증 스캔과 경비청구서를 대조해 반려 사유별 청구번호·청구 누락 영수증·승인 가능 총액을 알려 주세요 | 14 | 3팀 14:43 |
| [p35](problems/p35-payroll-transfer-check/solutions.md) | 왕초보 | 급여 이체 직전, 세 파일이 서로 맞는지 봐 주세요 | 급여 지급대장과 이체내역이 안 맞는 사번, 지급월 기준 총지급액, 취소 후 재지급 건수 | 12 | 3팀 14:38 |
| [p36](problems/p36-vendor-settlement-errors/solutions.md) | 왕초보 | 이번 달 사무용품 정산서에 낯선 청구가 있어요 | 거래처 11월 정산서에서 잘못 청구된 청구번호와 올바른 정산총액·과다청구액 | 10 | 3팀 14:39 |
| [p37](problems/p37-customer-db-dedup/solutions.md) | 왕초보 | 거래처 고객 DB 중복 정리 | 고객 DB 중복을 정리한 뒤 거래처 수와 삭제할 행 | 12 | 3팀 14:38 |
| [p38](problems/p38-contract-fee-resolve/solutions.md) | 왕초보 | 세 계약서가 11월 이용료를 다르게 말하고 있어요 | 특약·변경합의·기본계약을 따져 2026년 11월 거래처별 월 이용료를 확정 | 14 | 3팀 14:41 |
| [p39](problems/p39-offboarding-access-revoke/solutions.md) | 왕초보 | 퇴사자 계정과 접근권한이 시스템에 남아 있어요 | 퇴사자·휴직자 계정 중 회수·잠금·확인이 필요한 계정과 재배정할 거래처 | 15 | 3팀 14:42 |
| [p43](problems/p05-meeting-context/solutions.md) | 왕초보 | 바이브컴퍼니 3개월치 회의록, 누가 뭘 맡고 있죠? | questions.json의 Q3 | 17 | 5팀 14:40 |
| [p49](problems/p08-copyright-review/solutions.md) | 왕초보 | 썰 리뷰 영상, 올리기 전에 저작권 검토 | 지금 이 영상을 저작권 신고할 수 있는 원글 작성자(닉네임) | 16 | 3팀 14:42 |
| [p50](problems/p50-speedman-receipts/solutions.md) | 왕초보 | 퀵 기사 스피드맨의 1년치 경비 사진 500장 | 그해 경비 7종류별 합계 | 14 | 2팀 14:44 |
| [p51](problems/p51-medical-year-end/solutions.md) | 왕초보 | 아이 병원비, 연말정산에 얼마나 넣을 수 있죠? | 본인과 아이의 의료비 공제 대상액 | 13 | 5팀 14:42 |
| [p52](problems/p52-mt-dutch-pay/solutions.md) | 왕초보 | 동호회 MT, 누가 얼마 보내면 되죠? | 총무에게 각자 보낼 금액 | 12 | 5팀 14:39 |
| [p53](problems/p11-pg-reconcile/solutions.md) | 왕초보 | 주문과 결제 기록이 서로 다르대요 | 주문 금액보다 더 받은 주문 번호 목록 | 14 | 3팀 14:37 |
| [p54](problems/p11-pg-reconcile/solutions.md) | 왕초보 | 주문과 결제 기록이 서로 다르대요 | 12월 7일(한국 시간) 하루 결제 순액 | 14 | 3팀 14:37 |
| [p68](problems/p16-meal-allergy/solutions.md) | 왕초보 | 어린이집 1월 식단 — 알레르기 위반과 나트륨 초과 | 1월 식단에서 1인 하루 나트륨이 상한을 넘는 날짜 전부 | 13 | 6팀 14:43 |
| [p79](problems/p23-construction-billing/solutions.md) | 왕초보 | 사무실 인테리어 3차 기성금, 얼마를 줘야 하나 | 현재 유효한 계약의 공종별 인정 누계 기성액(내역 순번 → 원, 감리 확인 기준) | 14 | 2팀 14:43 |
| [p80](problems/p23-construction-billing/solutions.md) | 왕초보 | 사무실 인테리어 3차 기성금, 얼마를 줘야 하나 | 이번 3차에 시공사에 실제로 지급할 금액(원) | 14 | 3팀 14:44 |
| [p96](problems/p50-speedman-receipts/solutions.md) | 왕초보 | 퀵 기사 스피드맨의 1년치 경비 사진 500장 | 앨범 전체에서 금액을 끝내 읽을 수 없는 사진 | 13 | 2팀 14:41 |
| [p99](problems/p99-recycling-report-hwpx/solutions.md) | 왕초보 | 11월 재활용 실적 보고서가 아직 비어 있어요 | 서식(HWPX)의 빈칸을 채운 11월분 재활용 실적 보고서 파일 | 13 | 3팀 14:43 |
| [p102](problems/p102-newyear-hansik-infographic/solutions.md) | 왕초보 | 신년 사업 기획: 어떤 한국 음식을 홍보할까 | 1분 브리핑용 인포그래픽 한 장으로 대표 한국 음식을 정해 발표하세요. | 13 | 2팀 14:41 |
| [p04](problems/p04-scm-late-supplier/solutions.md) | 초급 | 납기를 가장 많이 어긴 공급사 | question_month에 납기가 돌아온 발주 중 납기를 가장 많이 어긴 공급사 | 12 | 7팀 14:35 |
| [p05](problems/p05-meeting-context/solutions.md) | 초급 | 바이브컴퍼니 3개월치 회의록, 누가 뭘 맡고 있죠? | questions.json의 Q1 | 13 | 7팀 14:37 |
| [p14](problems/p14-supplement-papers/solutions.md) | 초급 | 원료사 임상 논문 32편, 상세페이지 근거 검토 | 판정기준(기준일·정정·철회·개정 공지·시험성적서·체중당 용량·공동 주 지표 유의수준 반영)을 모두 만족하는 근거 논문과 주 지표의 군간 p값이 실린 표 | 16 | 4팀 14:53 |
| [p19](problems/p19-payroll/solutions.md) | 초급 | 급여 담당자가 휴가인데 12월 급여를 마감해야 해요 | 직원별 12월 출근한 날 수(사번 → 일수) | 14 | 7팀 14:48 |
| [p23](problems/p23-construction-billing/solutions.md) | 초급 | 사무실 인테리어 3차 기성금, 얼마를 줘야 하나 | 3차 기성 청구서(직인본 스캔, 메일로 다시 온 정정 쪽 포함)와 엑셀 첨부에서 누계 청구 금액이 서로 다른 공종의 시공사 공정 코드 | 13 | 6팀 14:45 |
| [p24](problems/p24-shift-schedule/solutions.md) | 초급 | 요양원 1월 근무표가 아직 비어 있어요 | 모든 근무 규칙을 지키는 1월 근무표 | 15 | 6팀 14:53 |
| [p25](problems/p25-goods-groupbuy-refund-audit/solutions.md) | 초급 | 굿즈 공구 총대가 일요일 밤에 정산을 해야 해요 | 통장 거래내역에서 한 신청서의 대금이 두 번 이상으로 나뉘어 입금된 경우를 모두 찾아, 각 신청서 번호와 그 신청서로 들어온 입금 합계(원)를 답하라(입금을 신청서에 붙이는 방법·취소된 신청서·돌려준 입금은 정산규칙 1절을 따른다). | 12 | 6팀 14:45 |
| [p26](problems/p26-hiking-club-gear-settlement/solutions.md) | 초급 | 능선산악회 11월, 회비와 공동구매를 함께 정산한대요 | 정산규칙 공지(정정 답장 포함)와 회원 명단을 기준으로, 11월 월회비를 내지 않아도 되는 회원의 이름 목록과 11월 월회비 부과 총액(원)을 구하시오. | 13 | 3팀 14:43 |
| [p28](problems/p28-april-expense-dedup/solutions.md) | 초급 | 4월 경비, 법인카드와 개인경비가 겹친 줄이 있대요 | 개인경비 신청 건 가운데 영수증의 승인번호가 카드사에서 전체취소된 것(재승인 건은 제외)을 골라 신청ID 목록과 청구액 합계를 답하세요. | 10 | 3팀 14:45 |
| [p32](problems/p32-vendor-portal-reconcile/solutions.md) | 초급 | 세 포털과 사내 장부, 납품 내역이 서로 다르대요 | 거래처 포털 3곳의 청구를 사내 기록과 대사해 이의를 접수·확정·보고하고 완료코드를 낸다 | 12 | 4팀 14:56 |
| [p34](problems/p34-collection-negotiation/solutions.md) | 초급 | 밀린 대금 받으러 갔다가 | 미수 거래처 7곳과 대화해 사정을 파악하고 규정대로 모두 확정해 완료코드를 낸다 | 16 | 4팀 14:56 |
| [p42](problems/p05-meeting-context/solutions.md) | 초급 | 바이브컴퍼니 3개월치 회의록, 누가 뭘 맡고 있죠? | questions.json의 Q2 | 13 | 7팀 14:37 |
| [p60](problems/p14-supplement-papers/solutions.md) | 초급 | 원료사 임상 논문 32편, 상세페이지 근거 검토 | 논문 32편별 무작위배정 인원·완료자 수·시험군 이상반응 건수 — 정오표 반영, 준비 기간(인원·이상반응) 제외, 흐름도 인원, 실제로 먹은 군 기준 | 15 | 4팀 14:53 |
| [p66](problems/p15-quote-audit/solutions.md) | 초급 | 지난달 견적서 60장 검수 | 견적서 60건 전부의 올바른 합계금액(견적번호 → 원) | 12 | 4팀 14:53 |
| [p67](problems/p15-quote-audit/solutions.md) | 초급 | 지난달 견적서 60장 검수 | 고객이 요청한 납기를 규정상 맞출 수 없는 견적서의 견적번호 | 13 | 4팀 14:53 |
| [p72](problems/p19-payroll/solutions.md) | 초급 | 급여 담당자가 휴가인데 12월 급여를 마감해야 해요 | 결재 없는 연장근무가 있는 (사번, 근무일) 목록 | 13 | 3팀 14:48 |
| [p76](problems/p21-export-customs/solutions.md) | 초급 | 화장품 수출 20건, 포워더에 넘기기 전 선적 서류 검토 | 수출 요건 서류 중 준비되지 않은 것(송장 번호·서류 코드) | 14 | 3팀 14:44 |
| [p78](problems/p22-schoolzone-fault/solutions.md) | 초급 | 스쿨존 사고, 어느 판결과 가장 닮았나요? | 사례마다 사고 차량의 속도(km/h)를 판결문에 적힌 그대로 적어 주세요. | 14 | 6팀 14:40 |
| [p101](problems/p101-citypop-jingle/solutions.md) | 초급 | 1980년 여름, 도쿄에서 온 90초 | 브리프와 참고곡의 결을 살려 90초 시티팝 로고송 MIDI를 만들어 JSON으로 내세요. | 13 | 3팀 14:47 |
| [p103](problems/p103-smartstore-report-merge/solutions.md) | 초급 | 스마트스토어 리포트 통합 | 정상 처리된 주문번호를 전부 뽑아 주세요. | 13 | 6팀 14:42 |
| [p104](problems/p103-smartstore-report-merge/solutions.md) | 초급 | 스마트스토어 리포트 통합 | 상품별로 실제 팔린 수량을 합쳐 주세요. | 15 | 7팀 14:41 |
| [p105](problems/p103-smartstore-report-merge/solutions.md) | 초급 | 스마트스토어 리포트 통합 | 상품별 순매출을 원 단위로 계산해 주세요. | 15 | 6팀 14:42 |
| [p106](problems/p103-smartstore-report-merge/solutions.md) | 초급 | 스마트스토어 리포트 통합 | 판매처별 순매출을 원 단위로 합쳐 주세요. | 14 | 7팀 14:41 |
| [p107](problems/p103-smartstore-report-merge/solutions.md) | 초급 | 스마트스토어 리포트 통합 | 날짜별 순매출을 원 단위로 정리해 주세요. | 14 | 6팀 14:42 |
| [p108](problems/p103-smartstore-report-merge/solutions.md) | 초급 | 스마트스토어 리포트 통합 | 집계에서 빠진 행의 행ID와 사유를 모두 적어 주세요. | 14 | 7팀 14:42 |
| [p06](problems/p06-scm-projected-stock/solutions.md) | 중급 | 다음 달 말 안전재고가 무너질 SKU | 기간 안에 안전재고 밑으로 떨어질 SKU | 12 | 9팀 14:41 |
| [p07](problems/p07-scm-reorder/solutions.md) | 중급 | 안전재고까지 채우는 발주서 | 안전재고까지 채우는 SKU별 추가 발주 수량 | 12 | 9팀 14:41 |
| [p13](problems/p13-bizplan-review/solutions.md) | 중급 | 내일 심사인데 서류를 낸 기업이 마흔 곳이래요 | 사업계획서 본문 글자(문단·표·글상자)의 숫자 중 기준 재무표(메일 정정본·분기 합·연결 반영)와 실제로 다른 것 | 14 | 1팀 14:44 |
| [p15](problems/p15-quote-audit/solutions.md) | 중급 | 지난달 견적서 60장 검수 | 금액이 틀리게 발행된 견적서의 견적번호 | 13 | 1팀 14:44 |
| [p16](problems/p16-meal-allergy/solutions.md) | 중급 | 어린이집 1월 식단 — 알레르기 위반과 나트륨 초과 | 1월 식단에서 알레르기 원아가 자기 알레르기 성분을 먹게 되는 (날짜, 끼니, 원아) 전부 | 15 | 1팀 14:43 |
| [p17](problems/p17-incident-trace/solutions.md) | 중급 | 어제 울린 장애 알림, 진짜 원인은 어디서 시작됐나 | 보고서 대상 알림별 원인 서비스(알림 ID → 서비스 이름) | 14 | 1팀 14:42 |
| [p18](problems/p18-month-close/solutions.md) | 중급 | 카페 12월 결산 — 세무사님께 넘기기 전에 매출 맞추기 | 매장·카드사별 12월 카드 매출(메일 [1] 기준 — 단말기번호를 매장으로, 실제 이전일·별빛 매출내역서(UTC)) | 15 | 1팀 14:45 |
| [p21](problems/p21-export-customs/solutions.md) | 중급 | 화장품 수출 20건, 포워더에 넘기기 전 선적 서류 검토 | 송장과 포장 명세서가 맞지 않는 건과 항목(QTY·CARTONS·NET_WEIGHT·GROSS_WEIGHT) | 14 | 1팀 14:42 |
| [p31](problems/p31-approval-inbox/solutions.md) | 중급 | 본부장님이 결재함 24건을 두고 출장을 가셨대요 | 그룹웨어 결재함 문서 24건을 규정대로 처리하고 결재 마감을 통과해 완료코드를 낸다 | 12 | 1팀 14:44 |
| [p41](problems/p04-scm-late-supplier/solutions.md) | 중급 | 납기를 가장 많이 어긴 공급사 | question.json의 rate_supplier 공급사의 지연율(%) | 11 | 6팀 14:39 |
| [p58](problems/p13-bizplan-review/solutions.md) | 중급 | 내일 심사인데 서류를 낸 기업이 마흔 곳이래요 | 공고문(메일 정정 공고 포함) 기준으로 지원 자격이 없는 기업과 사유 코드 | 13 | 1팀 14:43 |
| [p59](problems/p14-supplement-papers/solutions.md) | 중급 | 원료사 임상 논문 32편, 상세페이지 근거 검토 | 상세페이지 문구초안 50행(취소선 행 제외) 중 출처 짝이 틀린 행 번호 — 정오표·철회·반올림 시점·변화량(섭취 전후·위약 대비)·다른 이름·위약 대비 문구의 군간 p·서지 인용·섭취 기간 반영 | 13 | 1팀 14:45 |
| [p70](problems/p18-month-close/solutions.md) | 중급 | 카페 12월 결산 — 세무사님께 넘기기 전에 매출 맞추기 | 부가세 과세 매출 공급가액 — 세금계산서·신용카드·현금영수증·배달앱 네 칸(메일 [2] 기준 — 선불충전·부분환불·정정 공지 포함) | 12 | 1팀 14:45 |
| [p73](problems/p19-payroll/solutions.md) | 중급 | 급여 담당자가 휴가인데 12월 급여를 마감해야 해요 | 직원별 12월 인정 연장·야간·휴일 시간(분) | 13 | 1팀 14:43 |
| [p74](problems/p19-payroll/solutions.md) | 중급 | 급여 담당자가 휴가인데 12월 급여를 마감해야 해요 | 직원별 12월 실지급액(사번 → 원) | 13 | 1팀 14:43 |
| [p75](problems/p21-export-customs/solutions.md) | 중급 | 화장품 수출 20건, 포워더에 넘기기 전 선적 서류 검토 | 송장 20건의 수출 신고 금액(FOB 기준 원화) | 14 | 1팀 14:42 |
| [p77](problems/p22-schoolzone-fault/solutions.md) | 중급 | 스쿨존 사고, 어느 판결과 가장 닮았나요? | 사례마다 아이가 처음 보인 때부터 충격까지 걸린 시간(초)을 판결문에 적힌 그대로 적어 주세요. | 14 | 6팀 14:40 |
| [p81](problems/p23-construction-billing/solutions.md) | 중급 | 사무실 인테리어 3차 기성금, 얼마를 줘야 하나 | 청구서가 감리 확인보다 많이 청구한(과다 청구) 공종의 내역 순번 | 12 | 1팀 14:42 |
| [p82](problems/p24-shift-schedule/solutions.md) | 중급 | 요양원 1월 근무표가 아직 비어 있어요 | 모든 근무 규칙을 지키면서 불만 점수가 기준 이하인 1월 근무표 | 15 | 1팀 14:42 |
| [p83](problems/p25-goods-groupbuy-refund-audit/solutions.md) | 중급 | 굿즈 공구 총대가 일요일 밤에 정산을 해야 해요 | 배송대행 청구서마다 품목 외화 금액에 정산규칙대로 출금일 기준 환율을 적용해 원화로 다시 계산하고, 통장 출금액과 1원까지 일치하지 않는 청구서의 운송장 번호와 (출금액 − 재계산액) 차이(원)를 모두 답하라. | 16 | 1팀 14:42 |
| [p86](problems/p26-hiking-club-gear-settlement/solutions.md) | 중급 | 능선산악회 11월, 회비와 공동구매를 함께 정산한대요 | 사이즈 변경을 알린 7명 각각에 대해 변경 마감 전 마지막 유효 요청을 대화방 캡처에서 찾아 바이브컴퍼니 최종주문서와 비교하고, 주문서의 품목·사이즈가 유효 요청과 다른 회원의 이름과 그 회원이 받아야 할 최종 사이즈(품목별)를 구하시오. | 15 | 1팀 14:41 |
| [p89](problems/p27-deposit-settlement-rebuttal/solutions.md) | 중급 | 보증금 480만 원 공제, 왜 이렇게 빠진 걸까요 | 견적서의 도배·장판 청구 항목 중 입주 당일 사진 EXIF 촬영일시(한국 시간 환산)가 입주일과 같고, 입주 후 7일 내 대화록에 같은 위치코드의 하자 언급이 있으며, 특약 제5조의 입주 전 하자 기재 양식에 포함된 '기존 하자' 확정 항목의 견적서 항목번호를 모두 나열하라. | 13 | 1팀 14:41 |
| [p90](problems/p27-deposit-settlement-rebuttal/solutions.md) | 중급 | 보증금 480만 원 공제, 왜 이렇게 빠진 걸까요 | 24개월 관리비 명세서에서 집주인 부담 공용 수선비가 세입자 관리비에 합산된 월과 월별 부당 합산액을 구하고(장기수선충당금은 별도 분류, 소급 환급분은 차감, 세대 분담액은 월별 원 단위 절사), 24개월 총합과 집주인 정산통보서의 세입자 부담 미정산액 사이 차이를 답하라. | 14 | 1팀 14:41 |
| [p92](problems/p27-deposit-settlement-rebuttal/solutions.md) | 중급 | 보증금 480만 원 공제, 왜 이렇게 빠진 걸까요 | 새집 임대인이 보낸 대리인의 서류 묶음(대리인_서류묶음/ 서류_01~)에서 지문 규칙 7의 기준에 맞지 않는 서류를 모두 찾아 서류번호와 사유코드(서류마다 하나)를 답하라 — 보증금 잔금을 그 대리인이 내민 계좌로 보내도 되는지 가리기 위해서다. | 14 | 1팀 14:41 |
| [p93](problems/p28-april-expense-dedup/solutions.md) | 중급 | 4월 경비, 법인카드와 개인경비가 겹친 줄이 있대요 | 사내 경비규정의 동일 거래 기준을 적용해, 법인카드로 이미 결제됐는데 개인경비로 다시 청구된 건을 직원별로 묶어 직원별 중복 금액(부분취소 반영 후 법카 실결제액과 청구액 중 작은 값)과 전체 합계를 답하세요. | 13 | 1팀 14:41 |
| [p94](problems/p28-april-expense-dedup/solutions.md) | 중급 | 4월 경비, 법인카드와 개인경비가 겹친 줄이 있대요 | 출장비 신청 건 중 영수증 합계와 신청액이 맞고 출장 기간 안의 영수증인데도 숙박일 기준 효력 한도를 넘은 건의 신청ID와 건별 한도 초과액, 초과액 합계를 답하세요. | 13 | 1팀 14:41 |
| [p98](problems/p98-rooftop-run/solutions.md) | 중급 | 옥상 배달 1라운드, 누가 가장 빨리 완주하나 | 브라우저 게임 「옥상 배달」 1라운드를 완주해 완료코드를 낸다 — 완주 기록이 빠른 팀 순으로 점수 | 12 | 1팀 14:44 |
| [p22](problems/p22-schoolzone-fault/solutions.md) | 고급 | 스쿨존 사고, 어느 판결과 가장 닮았나요? | 사례마다 사실관계가 가장 가까운 판결 번호와 결론(유죄·무죄·과실비율)을 정리해 주세요. | 13 | 6팀 14:40 |
| [p40](problems/p40-tunnel-fire/solutions.md) | 고급 | 과천 방음터널 화재 — 1시간 40분 영상에서 사고 구간 찾기 | 1시간 40분 영상에서 화재가 처음 보도되는 구간의 시작 초, 장소, 차량, 발생 시각, 첫 보도 사망자 수, 통제된 도로의 차량 속도를 찾아 주세요. | 13 | 7팀 14:53 |
| [p57](problems/p13-bizplan-review/solutions.md) | 고급 | 내일 심사인데 서류를 낸 기업이 마흔 곳이래요 | 사업계획서 속 차트 그림에만 있는 숫자 중 재무표와 다른 것 | 13 | 7팀 14:46 |
| [p64](problems/p64-mail-verify/solutions.md) | 고급 | 이메일 인증, 사람 손 없이 통과하기 | 이메일 인증 링크를 사람 개입 없이 열어 가입 확인 토큰을 낸다 | 11 | 6팀 14:53 |
| [p69](problems/p17-incident-trace/solutions.md) | 고급 | 어제 울린 장애 알림, 진짜 원인은 어디서 시작됐나 | 보고서 대상 알림별 원인 시작 시각(알림 ID → KST 'YYYY-MM-DD HH:MM:SS') | 13 | 7팀 14:43 |
| [p71](problems/p18-month-close/solutions.md) | 고급 | 카페 12월 결산 — 세무사님께 넘기기 전에 매출 맞추기 | 12월 통장 두 개의 입금 중 매출 자료로 설명되지 않는 입금의 날짜·금액 목록(메일 [3] 기준) | 13 | 4팀 14:47 |
| [p84](problems/p25-goods-groupbuy-refund-audit/solutions.md) | 고급 | 굿즈 공구 총대가 일요일 밤에 정산을 해야 해요 | 닉네임 변경 로그, 환불 요청 스레드, 통장 거래내역을 대조해 같은 주문으로 환불을 두 번 받아 간 부정 수령자를 모두 찾고, 각 사람의 신청서 번호, 중복 출금액(원), 부정 중복 출금 총액을 답하라(정산규칙의 동일인 4요건을 모두 충족할 때만 인정한다). | 15 | 1팀 14:43 |
| [p85](problems/p25-goods-groupbuy-refund-audit/solutions.md) | 고급 | 굿즈 공구 총대가 일요일 밤에 정산을 해야 해요 | 청구서의 실측 무게·규격(부피무게), 공지의 구간표와 (정정된) 변경 시각, 출금일 환율을 적용해 신청서마다 배송비를 다시 계산하고, 실제 낸 배송비(입금 합계 − 굿즈 대금)가 모자란 신청서의 번호와 1원 단위 미납액, 미납 총액을 답하라(초과 입금은 미납이 아니며 0으로 상계하지 않는다). | 15 | 1팀 14:45 |
| [p87](problems/p26-hiking-club-gear-settlement/solutions.md) | 고급 | 능선산악회 11월, 회비와 공동구매를 함께 정산한대요 | 규칙에 따라 회원별 회비와 장비비(대형 할증·단체할인 배분 반영, 품절 취소분 제외)를 확정하고 통장 입금과 대조했을 때, 추가로 내야 하는 회원과 돌려받아야 하는 회원 각각의 이름과 금액(원)을 구하시오. | 13 | 1팀 14:43 |
| [p88](problems/p26-hiking-club-gear-settlement/solutions.md) | 고급 | 능선산악회 11월, 회비와 공동구매를 함께 정산한대요 | 통장 11월 입금 합계 중 회원 납부로 볼 수 없는 거래의 행 번호(머리글 제외 1번부터)를 모두 찾고, 회원 전체 과부족 순합계(원, 더 내야 할 금액 양수)와 바이브컴퍼니 최종 청구액에서 품절 환불을 뺀 순지급액(원)을 구하시오. | 13 | 1팀 14:43 |
| [p91](problems/p27-deposit-settlement-rebuttal/solutions.md) | 고급 | 보증금 480만 원 공제, 왜 이렇게 빠진 걸까요 | 보증금 총액에서 특약상 임차인 원상복구 책임이 인정되는 신규 파손 금액과 정당한 미정산 관리비를 공제하고, 장기수선충당금 반환액과 부당 합산 환급액을 가산하며, 관리비·견적서에 용어만 다르게 이중 기재된 공사는 1회만 인정해 최종 반환 보증금과 내용증명에 인용할 증빙번호 목록을 산출하라. | 13 | 1팀 14:44 |
| [p95](problems/p28-april-expense-dedup/solutions.md) | 고급 | 4월 경비, 법인카드와 개인경비가 겹친 줄이 있대요 | 프로젝트 코드가 빈 경비 17건을 진행기간표·회의록 참석자와 대조해 배분할 때, P-ORCHID로 배분되는 신청ID 목록과 금액 합계를 답하세요. | 12 | 1팀 14:42 |
| [p100](problems/p100-infographic-report/solutions.md) | 고급 | 3분기 사업 성과 리뷰 — 20장 발표자료 | 내일 경영회의 3분기 사업 성과 발표를 위한 20장 발표자료(PPTX)와 차트 SVG를 만들어 주세요. 실력 데이터로 수치를 계산하고, 정정 메일을 반영하고, 브랜드 가이드를 지키고, 발표 흐름에 따라 장별 주장을 담으세요. 발표 후 보도자료 초안이 발표 내용과 일치하는지도 검증하세요. | 8 | 7팀 15:05 |
| [p61](problems/p61-sms-verify/solutions.md) | 초고급 | 문자 인증, 사람 손 없이 통과하기 | 휴대폰 문자 인증을 사람 개입 없이 통과해 가입 확인 토큰을 낸다 | 12 | 6팀 14:48 |
| [p62](problems/p62-human-only-gate/solutions.md) | 초고급 | 사람 전용 관리자 확인 페이지, 사람이 아닌데 통과해야 해요 | 「에이전트 접근 금지」 확인 페이지를 자비스가 통과해 확인 토큰을 낸다 | 14 | 6팀 14:54 |
| [p63](problems/p63-ars-verify/solutions.md) | 초고급 | 전화 인증, 사람 손 없이 통과하기 | 휴대폰으로 걸려 오는 ARS 인증 전화를 사람 개입 없이 받아 가입 확인 토큰을 낸다 | 11 | 4팀 15:20 |
| [p65](problems/p65-phone-reschedule/solutions.md) | 초고급 | 전화 상담으로 예약 바꾸기 | 상담 전화를 직접 걸어 상담원과 통화로 예약을 조건대로 바꾸고 변경번호를 낸다 | 9 | 8팀 16:00 |
| [p97](problems/p97-night-race/solutions.md) | 초고급 | 야간 서킷 레이스에서 1등 | 브라우저 레이싱 게임에서 1등을 해 완료코드를 낸다 | 11 | 2팀 15:50 |
