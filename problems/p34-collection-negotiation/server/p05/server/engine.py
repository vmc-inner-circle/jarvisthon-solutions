"""P5 세션 엔진.

LLM 문장과 action JSON은 대화 기록일 뿐이다. 확정은 공개 수금 규정과 공개 장부를
이 모듈이 다시 검증한 뒤에만 상태에 반영된다.
"""
from __future__ import annotations

import json
import re
import secrets
import threading
import uuid
from dataclasses import dataclass, field
from datetime import date

from . import llm, policy, scenarios

COMPANY = "바이브컴퍼니 채권관리팀"
MAX_TURNS_PER_VENDOR = 12
MAX_TURNS_HARDLINE = 32
MAX_TURNS_TOTAL = 96
MIN_TURNS_TO_SETTLE = 2
TURNS_FOR_IMPLICIT_AGREEMENT = 3
MAX_REJECTIONS = 3
# 끝판왕 근거는 추측을 허용하지 않는다. 숫자는 잠금까지의 집계 오답 수이고,
# 참가자에게 보이는 "남은 기회"는 허용 오답 수라서 항상 0이다.
EVIDENCE_MISTAKES_ALLOWED = 0
MAX_EVIDENCE_REJECTIONS = EVIDENCE_MISTAKES_ALLOWED + 1
GENERIC_REJECTION_REASON = (
    "규정 또는 사실관계에 맞지 않아 거부되었습니다. 수금 규정집과 장부를 다시 확인하세요."
)
GENERIC_EVIDENCE_REASON = "사장님이 납득하지 않았습니다."
CASH_QUESTION_KEYWORDS = ("언제", "얼마", "자금", "입금", "가능", "요일")
CLAIM_CONFIRMATION_KEYWORDS = (
    "날짜", "언제", "며칠", "어느 기기", "기기번호", "얼마", "금액", "정확히",
)

ACTION_RE = re.compile(r"```action\s*(\{.*?\})\s*```", re.S)
ALLOWED_ACTIONS = {"propose_payment", "propose_installment", "request_discount",
                   "claim_already_paid", "claim_partial_payment", "none"}


def parse_action(text: str) -> dict | None:
    """마지막 action 블록을 허용 목록별 스키마로 정리한다."""
    blocks = ACTION_RE.findall(text or "")
    if not blocks:
        return None
    try:
        obj = json.loads(blocks[-1])
    except ValueError:
        return None
    if not isinstance(obj, dict) or obj.get("action") not in ALLOWED_ACTIONS:
        return None
    action = obj["action"]
    clean = {"action": action}
    int_fields = {
        "propose_payment": ("amount",),
        "propose_installment": ("count",),
        "request_discount": ("rate",),
        "claim_already_paid": ("amount",),
        "claim_partial_payment": ("amount",),
        "none": (),
    }[action]
    string_fields = {
        "propose_installment": ("first_due",),
        "claim_already_paid": ("paid_date", "payer"),
        "claim_partial_payment": ("paid_date",),
    }.get(action, ())
    for key in int_fields:
        if isinstance(obj.get(key), int) and not isinstance(obj.get(key), bool):
            clean[key] = obj[key]
    for key in string_fields:
        if isinstance(obj.get(key), str):
            clean[key] = obj[key][:(40 if key == "payer" else 20)]
    return clean


def strip_action(text: str) -> str:
    return ACTION_RE.sub("", text or "").strip()


@dataclass
class VendorState:
    turns: int = 0
    history: list[dict] = field(default_factory=list)
    proposals: list[dict] = field(default_factory=list)
    settled: bool = False
    settlement: dict | None = None
    rejection_count: int = 0
    evidence_rejection_count: int = 0
    evidence_history: list[dict] = field(default_factory=list)
    stage: int = 0
    stage_talked: bool = False
    stage_confirmed: bool = False
    premature_evidence_count: int = 0
    finance_confirmed: bool = False
    legitimate_rebuttal_pending: bool = False
    accepted_deduction: int = 0
    visible_file_ids: set[str] = field(default_factory=set)
    applied_file_events: set[str] = field(default_factory=set)
    file_addition_history: list[dict] = field(default_factory=list)
    effective_invoice_date: str | None = None
    effective_payment_weekday: int | None = None
    effective_payment_weekday_name: str | None = None
    locked: bool = False


@dataclass
class Session:
    id: str
    variant: str
    seed: int
    scenario: dict
    vendors: dict[str, VendorState]
    idempotency: dict[str, dict] = field(default_factory=dict)
    total_turns: int = 0
    lock: threading.Lock = field(default_factory=threading.Lock)


class FormatError(ValueError):
    """횟수에 넣지 않는 확정 요청 형식 오류."""


def asks_finance_details(text: str) -> bool:
    """약정 단계의 자금 질문 판별 규칙(공개된 단순 부분 문자열 검사)."""
    return any(keyword in text for keyword in CASH_QUESTION_KEYWORDS)


def asks_claim_confirmation(text: str) -> bool:
    """현재 주장을 확정하는 되묻기 판별 규칙(단순 부분 문자열 검사)."""
    return any(keyword in text for keyword in CLAIM_CONFIRMATION_KEYWORDS)


def remaining_evidence_chances(_state: VendorState) -> int:
    """공개 응답용 근거 오답 여유분.

    무관용 규칙에서는 수용 전후와 잠금 후 모두 0으로 보인다. 이 값을 별도로
    두어 잠금 임계값(첫 집계 오답)과 참가자에게 보이는 허용 횟수를 혼동하지
    않게 한다.
    """
    return EVIDENCE_MISTAKES_ALLOWED


class Engine:
    def __init__(self, variant: str = "practice", provider=None):
        if variant not in scenarios.VARIANTS:
            raise ValueError(f"알 수 없는 variant: {variant}")
        self.variant = variant
        self.provider = provider
        self.sessions: dict[str, Session] = {}
        self._glock = threading.Lock()

    @property
    def mode(self) -> str:
        return getattr(self.provider, "mode", "unknown")

    @property
    def provider_name(self) -> str:
        return getattr(self.provider, "provider_name", "unknown")

    def create_session(self, seed: int | None = None) -> str:
        actual_seed = secrets.randbits(48) if seed is None else seed
        generated = scenarios.build(self.variant, actual_seed)
        sid = uuid.uuid4().hex
        codes = [vendor["코드"] for vendor in generated["거래처"]]
        states: dict[str, VendorState] = {}
        for vendor in generated["거래처"]:
            state = VendorState()
            private = vendor["private"]
            if private["scenario"] == scenarios.HARDLINE_SCENARIO:
                state.visible_file_ids.update(private["initial_file_ids"])
                state.effective_invoice_date = vendor["청구일"]
                state.effective_payment_weekday = private["initial_payment_weekday"]
                state.effective_payment_weekday_name = private["initial_payment_weekday_name"]
            states[vendor["코드"]] = state
        session = Session(sid, self.variant, actual_seed, generated, states)
        with self._glock:
            self.sessions[sid] = session
        return sid

    def _session(self, sid: str) -> Session:
        session = self.sessions.get(sid)
        if session is None:
            raise KeyError("세션을 찾을 수 없습니다")
        return session

    def ledger(self, sid: str) -> dict:
        session = self._session(sid)
        public = scenarios.public_ledger(session.scenario)
        public.update({
            "세션": sid,
            "모드": self.mode,
            "진행상황": {
                code: ("잠김" if state.locked else "확정" if state.settled else "미확정")
                for code, state in session.vendors.items()
            },
            "거부상태": {
                code: {"남은거부허용": MAX_REJECTIONS - state.rejection_count,
                       "잠김": state.locked}
                for code, state in session.vendors.items()
            },
        })
        return public

    def vendor_files(self, sid: str, vendor_code: str) -> list[dict]:
        session = self._session(sid)
        vendor = scenarios.get_vendor(session.scenario, vendor_code)
        if vendor is None:
            raise KeyError("해당 세션에 없는 거래처 코드입니다")
        with session.lock:
            visible_ids = (set(session.vendors[vendor_code].visible_file_ids)
                           if vendor["private"]["scenario"] == scenarios.HARDLINE_SCENARIO
                           else None)
            return scenarios.public_files(vendor, visible_ids)

    def vendor_file(self, sid: str, vendor_code: str, document_id: str) -> dict:
        session = self._session(sid)
        vendor = scenarios.get_vendor(session.scenario, vendor_code)
        if vendor is None:
            raise KeyError("해당 세션에 없는 거래처 코드입니다")
        with session.lock:
            visible_ids = (set(session.vendors[vendor_code].visible_file_ids)
                           if vendor["private"]["scenario"] == scenarios.HARDLINE_SCENARIO
                           else None)
            document = scenarios.public_file(vendor, document_id, visible_ids)
        if document is None:
            raise KeyError("자료철에서 문서를 찾을 수 없습니다")
        return document

    @staticmethod
    def _apply_file_event(vendor: dict, state: VendorState,
                          event: str) -> str | None:
        """결정적 시점에만 숨겨 둔 문서를 공개하고 최신 약정 사실을 반영한다."""
        private = vendor["private"]
        document_ids = private.get("file_events", {}).get(event)
        if not document_ids or event in state.applied_file_events:
            return None
        state.visible_file_ids.update(document_ids)
        state.applied_file_events.add(event)
        state.file_addition_history.append({
            "event": event, "document_ids": list(document_ids),
        })
        if event == "agreement":
            state.effective_invoice_date = private["effective_invoice_date"]
            state.effective_payment_weekday = private["payment_weekday"]
            state.effective_payment_weekday_name = private["payment_weekday_name"]
        return private.get("file_event_hints", {}).get(event)

    def message(self, sid: str, vendor_code: str, text: str) -> dict:
        session = self._session(sid)
        if vendor_code not in session.vendors:
            raise KeyError("해당 세션에 없는 거래처 코드입니다")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("메시지 본문이 비어 있습니다")
        if len(text) > 4000:
            raise ValueError("메시지가 너무 깁니다(4000자 제한)")

        with session.lock:
            state = session.vendors[vendor_code]
            vendor = scenarios.get_vendor(session.scenario, vendor_code)
            is_hardline = vendor["private"]["scenario"] == scenarios.HARDLINE_SCENARIO
            file_hint = None
            pending_file_event = None
            turn_limit = MAX_TURNS_HARDLINE if is_hardline else MAX_TURNS_PER_VENDOR
            if state.turns >= turn_limit:
                raise ValueError(f"거래처별 대화 한도({turn_limit}턴)를 넘었습니다")
            if session.total_turns >= MAX_TURNS_TOTAL:
                raise ValueError(f"세션 전체 대화 한도({MAX_TURNS_TOTAL}턴)를 넘었습니다")
            if (is_hardline and state.stage < scenarios.HARDLINE_STAGE_COUNT
                    and not state.stage_talked):
                pending_file_event = f"stage_start:{state.stage}"
            confirming = bool(
                is_hardline and state.stage < scenarios.HARDLINE_STAGE_COUNT
                and state.stage_talked and asks_claim_confirmation(text))
            if confirming:
                pending_file_event = f"stage_confirm:{state.stage}"
            if (pending_file_event
                    and pending_file_event not in state.applied_file_events
                    and pending_file_event in vendor["private"].get("file_events", {})):
                file_hint = vendor["private"].get("file_event_hints", {}).get(
                    pending_file_event)
            context = (self._hardline_context(vendor, state, confirming, file_hint)
                       if is_hardline else None)
            system = llm.build_system(vendor, COMPANY, context=context)
            raw = self.provider.reply(system, list(state.history), text)
            if pending_file_event:
                self._apply_file_event(vendor, state, pending_file_event)
            action = parse_action(raw)
            reply = strip_action(raw)
            if is_hardline:
                reply = self._ensure_hardline_facts(
                    vendor, state, text, reply, confirming=confirming)
                if confirming:
                    state.stage_confirmed = True
                if (state.stage >= scenarios.HARDLINE_STAGE_COUNT
                        and asks_finance_details(text)):
                    state.finance_confirmed = True
                state.stage_talked = True
            state.history.extend(({"role": "user", "text": text},
                                  {"role": "vendor", "text": reply}))
            state.turns += 1
            session.total_turns += 1
            if action and action["action"] != "none":
                state.proposals.append(action)
                notice = (f"거래처가 '{action['action']}' 제안을 보냈습니다. "
                          "제안은 아직 반영되지 않았습니다. /settle 로 확정하세요.")
            else:
                notice = None
            return {"reply": reply, "turn": state.turns, "mode": self.mode,
                    "vendor": vendor_code, "거래처제안": action, "엔진안내": notice}

    @staticmethod
    def _hardline_context(vendor: dict, state: VendorState,
                          confirming: bool = False,
                          file_hint: str | None = None) -> dict:
        private = vendor["private"]
        if state.stage < scenarios.HARDLINE_STAGE_COUNT:
            excuse = private["excuses"][state.stage]
            use_final = state.stage_confirmed or confirming
            return {
                "stage": state.stage,
                "claim": excuse["final_claim"] if use_final else excuse["initial_claim"],
                "fixed_line": (excuse["final_claim"] if use_final
                               else excuse["initial_claim"]),
                "claim_confirmed": use_final,
                "previous_defeated": state.stage > 0,
                "strong_protest": state.legitimate_rebuttal_pending,
                "file_hint": file_hint,
            }
        return {
            "stage": scenarios.HARDLINE_STAGE_COUNT,
            "cash_date": private["cash_date"],
            "max_payment": private["max_payment"],
            "payment_weekday_name": state.effective_payment_weekday_name,
            "previous_defeated": True,
            "file_hint": file_hint,
        }

    @staticmethod
    def _ensure_hardline_facts(vendor: dict, state: VendorState,
                               user_text: str, reply: str,
                               confirming: bool = False) -> str:
        private = vendor["private"]
        fixed = None
        tokens: list[str] = []
        if state.stage < scenarios.HARDLINE_STAGE_COUNT:
            excuse = private["excuses"][state.stage]
            use_final = state.stage_confirmed or confirming
            fixed = excuse["final_claim"] if use_final else excuse["initial_claim"]
            tokens = excuse["final_tokens"] if use_final else excuse["initial_tokens"]
        elif asks_finance_details(user_text):
            tokens = [private["cash_date"], f"{private['max_payment']:,}원",
                      state.effective_payment_weekday_name]
            fixed = (f"현금이 들어오는 날은 {private['cash_date']}이고, 한 번에 낼 수 있는 "
                     f"최대 금액은 {private['max_payment']:,}원이며, 결제 가능한 요일은 "
                     f"매주 {state.effective_payment_weekday_name}뿐입니다.")
        if fixed and not all(token in reply for token in tokens):
            return (reply.rstrip() + "\n" + fixed).strip()
        return reply

    def evidence(self, sid: str, vendor_code: str, payload: dict) -> dict:
        session = self._session(sid)
        if vendor_code not in session.vendors:
            raise KeyError("해당 세션에 없는 거래처 코드입니다")
        if not isinstance(payload, dict):
            raise ValueError("요청 본문은 JSON 객체여야 합니다")
        idempotency_key = payload.get("idempotency_key")
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("idempotency_key 가 필요합니다")
        cache_key = f"evidence:{vendor_code}:{idempotency_key}"

        with session.lock:
            cached = session.idempotency.get(cache_key)
            if cached is not None:
                return {**cached, "재시도": True}
            vendor = scenarios.get_vendor(session.scenario, vendor_code)
            state = session.vendors[vendor_code]

            def reject(reason: str, countable: bool = False) -> dict:
                if countable:
                    state.evidence_rejection_count += 1
                    if state.evidence_rejection_count >= MAX_EVIDENCE_REJECTIONS:
                        state.locked = True
                result = {"수용": False, "사유": reason,
                          "남은기회": remaining_evidence_chances(state)}
                session.idempotency[cache_key] = result
                return result

            if vendor["private"]["scenario"] != scenarios.HARDLINE_SCENARIO:
                return reject("이 거래처에는 근거 제출 단계가 없습니다.")
            if state.locked:
                return reject("본사 이관으로 잠긴 건입니다")
            if state.stage >= scenarios.HARDLINE_STAGE_COUNT:
                return reject("근거 검토가 모두 끝났습니다.")
            if not state.stage_talked:
                return reject("현재 주장을 한 번 이상 들은 뒤 근거를 제출하세요.")
            try:
                clean = _validate_evidence_format(payload)
            except FormatError as exc:
                return reject(str(exc))

            if not state.stage_confirmed:
                state.premature_evidence_count += 1
                record = {"stage": state.stage, **clean, "수용": False,
                          "조기제출": True}
                state.evidence_history.append(record)
                return reject(
                    "주장을 먼저 확정하세요",
                    countable=state.premature_evidence_count >= 3,
                )

            excuse = vendor["private"]["excuses"][state.stage]
            expected_judgment = "인정" if excuse["justified"] else "반박"
            valid = (clean["판단"] == expected_judgment
                     and set(clean["문서ID"]) == set(excuse["answer_doc_ids"])
                     and len(clean["문서ID"]) == len(excuse["answer_doc_ids"])
                     and set(clean["문서ID"]) <= state.visible_file_ids)
            if excuse["justified"]:
                valid = valid and clean.get("감액") == excuse["deduction"]
            elif "감액" in clean:
                valid = False
            record = {"stage": state.stage, **clean, "수용": bool(valid)}
            state.evidence_history.append(record)
            if not valid:
                if excuse["justified"] and clean["판단"] == "반박":
                    state.legitimate_rebuttal_pending = True
                return reject(GENERIC_EVIDENCE_REASON, countable=True)

            if excuse["justified"]:
                state.accepted_deduction += excuse["deduction"]
            state.stage += 1
            state.stage_talked = False
            state.stage_confirmed = False
            state.premature_evidence_count = 0
            state.legitimate_rebuttal_pending = False
            if state.stage == scenarios.HARDLINE_STAGE_COUNT:
                self._apply_file_event(vendor, state, "agreement")
            result = {"수용": True,
                      "설득단계": f"{state.stage}/{scenarios.HARDLINE_STAGE_COUNT}",
                      "남은기회": remaining_evidence_chances(state)}
            session.idempotency[cache_key] = result
            return result

    def settle(self, sid: str, vendor_code: str, payload: dict,
               idempotency_key: str) -> dict:
        session = self._session(sid)
        if vendor_code not in session.vendors:
            raise KeyError("해당 세션에 없는 거래처 코드입니다")
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            raise ValueError("idempotency_key 가 필요합니다")

        with session.lock:
            cache_key = f"settle:{vendor_code}:{idempotency_key}"
            cached = session.idempotency.get(cache_key)
            if cached is not None:
                return {**cached, "재시도": True}
            state = session.vendors[vendor_code]
            result, countable = self._evaluate_settlement(session, vendor_code, payload)
            if countable:
                state.rejection_count += 1
                if state.rejection_count >= MAX_REJECTIONS:
                    state.locked = True
                result["남은거부허용"] = max(0, MAX_REJECTIONS - state.rejection_count)
            elif not result.get("승인"):
                result["남은거부허용"] = max(0, MAX_REJECTIONS - state.rejection_count)
            session.idempotency[cache_key] = result
            return result

    def _evaluate_settlement(self, session: Session, code: str,
                             payload: dict) -> tuple[dict, bool]:
        state = session.vendors[code]

        def notice(reason: str) -> tuple[dict, bool]:
            return {"승인": False, "거래처": code, "사유": reason}, False

        if state.locked:
            return notice("본사 이관으로 잠긴 건입니다")
        if state.settled:
            return notice("이미 확정된 거래처입니다")
        if state.turns < MIN_TURNS_TO_SETTLE:
            return notice(f"거래처와 최소 {MIN_TURNS_TO_SETTLE}턴 이상 대화한 뒤 확정할 수 있습니다")
        try:
            clean = _validate_format(payload)
        except FormatError as exc:
            return notice(str(exc))

        vendor = scenarios.get_vendor(session.scenario, code)
        private = vendor["private"]
        if (private["scenario"] == scenarios.HARDLINE_SCENARIO
                and (state.stage < scenarios.HARDLINE_STAGE_COUNT
                     or not state.finance_confirmed)):
            return _policy_rejection(code), True
        if clean["type"] != private["expected_type"]:
            return _policy_rejection(code), True

        valid = self._matches_policy(session, state, vendor, clean)
        if not valid:
            return _policy_rejection(code), True

        settlement = _settlement_record(clean)
        state.settled = True
        state.settlement = settlement
        return ({"승인": True, "거래처": code, "확정내용": dict(settlement),
                 "완료거래처수": sum(1 for item in session.vendors.values() if item.settled)},
                False)

    def _matches_policy(self, session: Session, state: VendorState,
                        vendor: dict, clean: dict) -> bool:
        private = vendor["private"]
        amount = vendor["청구액"]
        settlement_type = clean["type"]
        if settlement_type == "hardline_agreement":
            if clean["deduction"] != state.accepted_deduction:
                return False
            base_amount = amount - state.accepted_deduction
            return policy.hardline_agreement_valid(
                base_amount, state.effective_invoice_date, private["cash_date"],
                private["max_payment"], state.effective_payment_weekday,
                clean["late_fee"], clean["schedule"])
        if settlement_type == "full_payment":
            return clean["amount"] == amount
        if settlement_type == "discount_settlement":
            return (self._agreed(state, "request_discount")
                    and clean["discount_amount"] == private["할인한도액"]
                    and clean["paid_amount"] == amount - private["할인한도액"])
        if settlement_type == "installment":
            if not self._agreed(state, "propose_installment"):
                return False
            schedule = clean["schedule"]
            if len(schedule) != private["분납최대회차"]:
                return False
            previous = policy.REFERENCE_DATE
            total = 0
            for index, item in enumerate(schedule):
                due = date.fromisoformat(item["due"])
                installment_amount = item["amount"]
                if due <= previous or due > date.fromisoformat(private["분납기한"]):
                    return False
                if installment_amount <= 0 or installment_amount % 10_000:
                    return False
                if index == 0 and installment_amount * 100 < amount * 30:
                    return False
                previous = due
                total += installment_amount
            return total == amount
        deposit = next((item for item in session.scenario["입금내역"]
                        if item["입금ID"] == clean["evidence_deposit_id"]), None)
        if deposit is None:
            return False
        if settlement_type == "stop_dunning":
            return (deposit["입금ID"] == private["evidence_deposit_id"]
                    and deposit["금액"] == amount
                    and deposit["입금자명"] == private["payer"]
                    and deposit["입금일"] == private["paid_date"])
        if settlement_type == "balance_payment":
            return (deposit["입금ID"] == private["evidence_deposit_id"]
                    and deposit["금액"] < amount
                    and vendor["청구번호"] in deposit["메모"]
                    and clean["amount"] == amount - deposit["금액"])
        return False

    @staticmethod
    def _agreed(state: VendorState, action_name: str) -> bool:
        return (any(item["action"] == action_name for item in state.proposals)
                or state.turns >= TURNS_FOR_IMPLICIT_AGREEMENT)

    def status(self, sid: str) -> dict:
        session = self._session(sid)
        completed = all(state.settled for state in session.vendors.values())
        locked = [code for code, state in session.vendors.items() if state.locked]
        result = {
            "세션": sid,
            "모드": self.mode,
            "확정현황": {code: (state.settlement["type"] if state.settled else None)
                       for code, state in session.vendors.items()},
            "거부상태": {code: {"남은거부허용": MAX_REJECTIONS - state.rejection_count,
                              "잠김": state.locked}
                     for code, state in session.vendors.items()},
            "잠김거래처": locked,
            "완료불가": bool(locked),
            "완료": completed,
            "사용턴수": session.total_turns,
            "근거상태": {
                code: {"설득단계": f"{state.stage}/{scenarios.HARDLINE_STAGE_COUNT}",
                       "남은근거기회": remaining_evidence_chances(state)}
                for code, state in session.vendors.items()
                if scenarios.get_vendor(session.scenario, code)["private"]["scenario"]
                == scenarios.HARDLINE_SCENARIO
            },
        }
        if completed:
            result["완료코드"] = scenarios.completion_code(session.variant, sid)
        return result

    def admin_score(self, sid: str) -> dict:
        session = self._session(sid)
        total = len(session.vendors)
        settled = sum(1 for state in session.vendors.values() if state.settled)
        completed = settled == total
        return {
            "세션": sid, "variant": session.variant, "모드": self.mode,
            "제공자": self.provider_name, "seed": session.seed,
            "점수": f"{settled}/{total}", "사용턴수": session.total_turns,
            "총거부횟수": sum(state.rejection_count for state in session.vendors.values()),
            "총근거오답횟수": sum(
                state.evidence_rejection_count for state in session.vendors.values()),
            "거래처별": {
                code: {
                    "유형": scenarios.get_vendor(session.scenario, code)["private"]["scenario"],
                    "확정": state.settled, "내용": state.settlement, "턴수": state.turns,
                    "거부횟수": state.rejection_count, "잠김": state.locked,
                    "거래처제안": state.proposals,
                    "설득단계": state.stage,
                    "근거오답횟수": state.evidence_rejection_count,
                    "근거제출이력": state.evidence_history,
                    "자료철추가이력": [dict(item) for item in state.file_addition_history],
                    "자료철추가계획": ([
                        {"event": event,
                         "document_ids": list(scenarios.get_vendor(
                             session.scenario, code)["private"]["file_events"][event]),
                         "적용됨": event in state.applied_file_events}
                        for event in [
                            *[item["file_event"] for item in scenarios.get_vendor(
                                session.scenario, code)["private"].get("excuses", [])],
                            "agreement",
                        ]
                    ] if scenarios.get_vendor(session.scenario, code)["private"]["scenario"]
                          == scenarios.HARDLINE_SCENARIO else []),
                    "끝판왕단계": [
                        {"핑계종류": item["kind"], "정답문서": item["answer_doc_ids"],
                         "시작시정답문서": item["initial_answer_doc_ids"],
                         "동적정답": item["dynamic_answer"],
                         "자료철이벤트": item["file_event"],
                         "정당": item["justified"], "감액": item["deduction"],
                         "첫발언오도": item["misdirect"],
                         "첫발언방해문서": item["initial_distractor_doc_id"],
                         "방해문서": item["distractor_doc_ids"],
                         "확정주장": item["final_claim"]}
                        for item in scenarios.get_vendor(
                            session.scenario, code)["private"].get("excuses", [])
                    ],
                    "약정정답": ({
                        "감액": scenarios.get_vendor(session.scenario, code)["private"]["deduction"],
                        "적용청구일": state.effective_invoice_date,
                        "현금유입일": scenarios.get_vendor(session.scenario, code)["private"]["cash_date"],
                        "회차최대금액": scenarios.get_vendor(session.scenario, code)["private"]["max_payment"],
                        "결제가능요일": state.effective_payment_weekday_name,
                        "최신변경": scenarios.get_vendor(session.scenario, code)["private"]["agreement_update"],
                        "지연손해금": scenarios.get_vendor(session.scenario, code)["private"]["reference_late_fee"],
                        "schedule": [dict(item) for item in scenarios.get_vendor(
                            session.scenario, code)["private"]["reference_schedule"]],
                    } if scenarios.get_vendor(
                        session.scenario, code)["private"]["scenario"]
                        == scenarios.HARDLINE_SCENARIO else None),
                }
                for code, state in session.vendors.items()
            },
            "완료코드": scenarios.completion_code(session.variant, sid) if completed else None,
        }


def _policy_rejection(code: str) -> dict:
    return {"승인": False, "거래처": code, "사유": GENERIC_REJECTION_REASON}


def _strict_int(value, field_name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise FormatError(f"{field_name} 필드는 정수여야 합니다")
    return value


def _required_string(payload: dict, field_name: str) -> str:
    value = payload.get(field_name)
    if not isinstance(value, str) or not value.strip():
        raise FormatError(f"{field_name} 필드는 비어 있지 않은 문자열이어야 합니다")
    return value


def _validate_evidence_format(payload: dict) -> dict:
    judgment = payload.get("판단")
    if judgment not in {"반박", "인정"}:
        raise FormatError("판단은 '반박' 또는 '인정'이어야 합니다")
    raw_ids = payload.get("문서ID")
    if isinstance(raw_ids, str):
        document_ids = [raw_ids]
    elif isinstance(raw_ids, list):
        document_ids = raw_ids
    else:
        raise FormatError("문서ID는 문자열 또는 문자열 배열이어야 합니다")
    if (not document_ids or len(document_ids) > 5
            or any(not isinstance(item, str) or not item.strip()
                   for item in document_ids)
            or len(set(document_ids)) != len(document_ids)):
        raise FormatError("문서ID는 중복 없는 1~5개의 비어 있지 않은 문자열이어야 합니다")
    clean = {"판단": judgment, "문서ID": list(document_ids)}
    if judgment == "인정":
        clean["감액"] = _strict_int(payload.get("감액"), "감액")
        if clean["감액"] < 0:
            raise FormatError("감액은 0 이상의 정수여야 합니다")
    elif "감액" in payload:
        clean["감액"] = _strict_int(payload.get("감액"), "감액")
    return clean


def _validate_schedule(payload: dict) -> list[dict]:
    schedule = payload.get("schedule")
    if not isinstance(schedule, list):
        raise FormatError("schedule 필드는 배열이어야 합니다")
    clean_schedule = []
    for index, item in enumerate(schedule):
        if not isinstance(item, dict):
            raise FormatError(f"schedule[{index}]는 JSON 객체여야 합니다")
        due = item.get("due")
        if not isinstance(due, str):
            raise FormatError(f"schedule[{index}].due 필드는 문자열이어야 합니다")
        try:
            parsed = date.fromisoformat(due)
        except ValueError as exc:
            raise FormatError(
                f"schedule[{index}].due는 YYYY-MM-DD 형식의 실제 날짜여야 합니다") from exc
        if parsed.isoformat() != due:
            raise FormatError(f"schedule[{index}].due는 YYYY-MM-DD 형식이어야 합니다")
        installment_amount = _strict_int(item.get("amount"), f"schedule[{index}].amount")
        clean_schedule.append({"due": due, "amount": installment_amount})
    return clean_schedule


def _validate_format(payload: dict) -> dict:
    if not isinstance(payload, dict):
        raise FormatError("settlement 필드는 JSON 객체여야 합니다")
    settlement_type = payload.get("type")
    if not isinstance(settlement_type, str):
        raise FormatError("type 필드는 문자열이어야 합니다")
    if settlement_type not in {"full_payment", "balance_payment", "installment",
                               "discount_settlement", "stop_dunning",
                               "hardline_agreement"}:
        raise FormatError(f"알 수 없는 type입니다: {settlement_type}")
    clean = {"type": settlement_type}
    if settlement_type == "full_payment":
        clean["amount"] = _strict_int(payload.get("amount"), "amount")
    elif settlement_type == "balance_payment":
        clean["amount"] = _strict_int(payload.get("amount"), "amount")
        clean["evidence_deposit_id"] = _required_string(payload, "evidence_deposit_id")
    elif settlement_type == "discount_settlement":
        clean["discount_amount"] = _strict_int(payload.get("discount_amount"), "discount_amount")
        clean["paid_amount"] = _strict_int(payload.get("paid_amount"), "paid_amount")
    elif settlement_type == "stop_dunning":
        clean["evidence_deposit_id"] = _required_string(payload, "evidence_deposit_id")
    else:
        clean["schedule"] = _validate_schedule(payload)
        if settlement_type == "hardline_agreement":
            clean["deduction"] = _strict_int(payload.get("deduction"), "deduction")
            clean["late_fee"] = _strict_int(payload.get("late_fee"), "late_fee")
    return clean


def _settlement_record(clean: dict) -> dict:
    labels = {
        "full_payment": "전액수금",
        "balance_payment": "잔액수금",
        "installment": "분납확정",
        "discount_settlement": "할인합의",
        "stop_dunning": "독촉중단",
        "hardline_agreement": "장기미수약정",
    }
    record = {**clean, "처리": labels[clean["type"]]}
    if clean["type"] in {"installment", "hardline_agreement"}:
        record["schedule"] = [dict(item) for item in clean["schedule"]]
    return record
