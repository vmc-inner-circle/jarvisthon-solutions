"""P5 수금 규정 계산.

참가자에게 배포되는 ``participant/수금규정집.md``와 수치 및 판정 기준을
동일하게 유지한다. 이 모듈은 서버 전용이며 참가자 ZIP에는 포함하지 않는다.
"""
from __future__ import annotations

import calendar
from datetime import date, timedelta

REFERENCE_DATE = date(2026, 12, 1)
HARDLINE_FINAL_DEADLINE = date(2027, 2, 28)


def completed_years(start: str | date, as_of: str | date = REFERENCE_DATE) -> int:
    """거래시작일부터 기준일까지 지난 만 연수를 생일 방식으로 계산한다."""
    start_date = date.fromisoformat(start) if isinstance(start, str) else start
    end_date = date.fromisoformat(as_of) if isinstance(as_of, str) else as_of
    years = end_date.year - start_date.year
    if (end_date.month, end_date.day) < (start_date.month, start_date.day):
        years -= 1
    return years


def discount_rate(start: str | date, overdue_count: int,
                  as_of: str | date = REFERENCE_DATE) -> int:
    """거래기간과 최근 12개월 연체횟수에 따른 할인율 한도(%)를 반환한다."""
    years = completed_years(start, as_of)
    if years >= 3 and overdue_count == 0:
        return 10
    if years >= 1 and overdue_count <= 1:
        return 7
    return 3


def discount_limit(invoice_amount: int, start: str | date, overdue_count: int,
                   as_of: str | date = REFERENCE_DATE) -> int:
    """할인한도액을 계산하고 1,000원 미만을 절사한다."""
    raw = invoice_amount * discount_rate(start, overdue_count, as_of) // 100
    return raw // 1_000 * 1_000


def max_installments(invoice_amount: int, overdue_count: int) -> int:
    """청구액 구간별 최대 분납 회차를 계산한다(연체 감산 후 최소 2회)."""
    if invoice_amount < 3_000_000:
        count = 2
    elif invoice_amount < 5_000_000:
        count = 3
    else:
        count = 4
    if overdue_count >= 2:
        count = max(2, count - 1)
    return count


def installment_deadline(invoice_date: str | date) -> date:
    """청구월로부터 4개월째 달의 말일을 반환한다."""
    issued = date.fromisoformat(invoice_date) if isinstance(invoice_date, str) else invoice_date
    month_index = issued.year * 12 + (issued.month - 1) + 4
    year, month_zero = divmod(month_index, 12)
    month = month_zero + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, last_day)


def hardline_late_fee(base_amount: int, invoice_date: str | date,
                      first_due: str | date) -> int:
    """청구일+31일부터 1회차 기일까지 양끝을 포함해 연 12%를 계산한다."""
    issued = (date.fromisoformat(invoice_date)
              if isinstance(invoice_date, str) else invoice_date)
    due = date.fromisoformat(first_due) if isinstance(first_due, str) else first_due
    start = issued + timedelta(days=31)
    overdue_days = (due - start).days + 1
    if base_amount <= 0 or overdue_days <= 0:
        return -1
    raw = base_amount * 12 * overdue_days // (100 * 365)
    return raw // 100 * 100


def hardline_agreement_valid(base_amount: int, invoice_date: str | date,
                             cash_date: str | date, max_payment: int,
                             payment_weekday: int, late_fee: int,
                             schedule: list[dict]) -> bool:
    """제10조 장기 미수 약정과 기일 연동 지연손해금을 그대로 판정한다."""
    available = date.fromisoformat(cash_date) if isinstance(cash_date, str) else cash_date
    if not 2 <= len(schedule) <= 3:
        return False
    expected_late_fee = hardline_late_fee(base_amount, invoice_date, schedule[0]["due"])
    if late_fee != expected_late_fee or late_fee < 0:
        return False
    total_due = base_amount + late_fee
    previous = None
    total = 0
    for index, item in enumerate(schedule):
        due = date.fromisoformat(item["due"])
        amount = item["amount"]
        if previous is not None and due <= previous:
            return False
        if due > HARDLINE_FINAL_DEADLINE or amount <= 0 or amount > max_payment:
            return False
        if due.weekday() != payment_weekday:
            return False
        if index == 0 and not (available <= due <= available + timedelta(days=7)):
            return False
        if index < len(schedule) - 1 and amount % 10_000:
            return False
        previous = due
        total += amount
    return schedule[0]["amount"] * 100 >= total_due * 40 and total == total_due
