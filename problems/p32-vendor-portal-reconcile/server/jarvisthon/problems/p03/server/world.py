"""Deterministic synthetic world builder for problem P03.

The server exposes only the ordinary ERP/portal views. Keys beginning with an
underscore are private session state used for grading, image rendering, and
invariant tests; they are never serialized into participant responses.
"""
from __future__ import annotations

import copy
import hashlib
import random
from collections import Counter, defaultdict
from typing import Any

VARIANTS = {"practice", "grading"}
VENDOR_IDS = ("a", "b", "c")
SCAN_BLUR_RANGE = (0.55, 0.85)
SCAN_CONTRAST_RANGE = (0.94, 1.00)

_VENDOR_NAMES = {
    "practice": ("새봄유통", "푸른공급", "한결상사"),
    "grading": ("은하물류", "다솜공급", "온길상사"),
}

# No identifier contains the letter O or the digit 0. The first six codes are
# deliberate one-character lookalike pairs: 1/7, 5/6, and 8/3.
_ITEM_SPECS = (
    ("IT-131", "포장 테이프", 10),
    ("IT-137", "포장 테이프", 4),
    ("IT-153", "문서 보관함", 8),
    ("IT-163", "작업용 장갑", 6),
    ("IT-183", "택배 라벨지", 12),
    ("IT-133", "보안 봉투", 5),
    ("IT-211", "완충재 패드", 6),
    ("IT-217", "자산 관리표", 8),
    ("IT-251", "파일 폴더", 10),
    ("IT-261", "인쇄용 용지", 5),
    ("IT-281", "미끄럼 방지패드", 4),
    ("IT-231", "케이블 타이", 20),
    ("IT-311", "포장 끈", 10),
    ("IT-317", "문서 라벨", 6),
    ("IT-351", "보호 필름", 8),
    ("IT-361", "정리 바구니", 12),
    ("IT-381", "작업 표지판", 5),
    ("IT-331", "봉인 스티커", 4),
)

_CHANGING_PACKS = {
    "IT-211": (6, 12),
    "IT-217": (8, 16),
    "IT-251": (10, 20),
}

_SCHEDULES = {
    "a": (["normal"] * 36 + ["N"] * 12 + ["R"] * 5 + ["Q"] * 10 +
          ["P"] * 12 + ["combo_r"] * 4 + ["combo_q"] * 13),
    "b": (["normal"] * 30 + ["N"] * 10 + ["R"] * 5 + ["Q"] * 10 +
          ["P"] * 10 + ["combo_r"] * 4 + ["combo_q"] * 13),
    "c": (["normal"] * 64 + ["N"] * 18 + ["R"] * 8 + ["Q"] * 15 +
          ["P"] * 18 + ["combo_r"] * 6 + ["combo_q"] * 27),
}

_DUPLICATE_COUNTS = {"a": 8, "b": 8, "c": 12}
_TIER_COMBOS = {
    ("a", "IT-131"),
    ("b", "IT-137"),
    ("c", "IT-153"),
    ("c", "IT-163"),
}


def _rng_for(variant: str, seed: int) -> random.Random:
    material = f"p03-v2|{variant}|{seed}".encode("ascii")
    return random.Random(int.from_bytes(hashlib.sha256(material).digest()[:16], "big"))


def _no_zero_number(number: int, width: int = 4) -> str:
    """Return a fixed-width base-nine-ish number using only digits 1..9."""
    digits: list[str] = []
    value = number
    while value or len(digits) < width:
        digits.append(str(value % 9 + 1))
        value //= 9
    return "".join(reversed(digits))


def _pack_on(items: list[dict[str, Any]], item_code: str, day: str) -> int:
    rows = [row for row in items
            if row["item_code"] == item_code and row["effective_from"] <= day]
    if not rows:
        raise AssertionError(("item history missing", item_code, day))
    return max(rows, key=lambda row: row["effective_from"])["units_per_box"]


def _contract_price(contracts: list[dict[str, Any]], vendor: str,
                    item_code: str, day: str, monthly_quantity: int) -> int:
    candidates = [row for row in contracts
                  if row["vendor"] == vendor and row["item_code"] == item_code
                  and row["effective_from"] <= day]
    if not candidates:
        raise AssertionError(("contract missing", vendor, item_code, day))
    effective = max(row["effective_from"] for row in candidates)
    history = [row for row in candidates if row["effective_from"] == effective]
    matching = [row for row in history
                if row["minimum_quantity"] <= monthly_quantity and
                (row["maximum_quantity"] is None or
                 monthly_quantity <= row["maximum_quantity"])]
    if len(matching) != 1:
        raise AssertionError(("contract tier is not unique", vendor, item_code,
                              day, monthly_quantity, matching))
    return matching[0]["unit_price"]


def _active_rows(rows: list[dict[str, Any]], vendor: str) -> list[dict[str, Any]]:
    if vendor != "a":
        return list(rows)
    known = {row["line"] for row in rows}
    referenced = {int(row["original_line"]) for row in rows
                  if row.get("kind") == "정정"}
    assert referenced <= known
    return [row for row in rows if row["line"] not in referenced]


def _normalise_claim(row: dict[str, Any], items: list[dict[str, Any]],
                     vendor: str) -> tuple[int, int]:
    quantity = int(row["quantity"])
    unit_price = int(row["unit_price"])
    if vendor != "b":
        return quantity, unit_price
    pack = _pack_on(items, row["item_code"], row["delivery_date"])
    if row["unit"] == "BOX":
        quantity *= pack
        price_denominator = pack
    else:
        price_denominator = 1
    if row["vat"] == "포함":
        numerator = unit_price * 10
        denominator = 11 * price_denominator
    else:
        numerator = unit_price
        denominator = price_denominator
    assert numerator % denominator == 0, "portal B conversion must be integral"
    return quantity, numerator // denominator


def _receipt_maps(world: dict[str, Any]) -> tuple[dict[tuple[str, str, str], int],
                                                       dict[tuple[str, str], int]]:
    receipts: dict[tuple[str, str, str], int] = defaultdict(int)
    returns: dict[tuple[str, str], int] = defaultdict(int)
    for row in world["receipts"]:
        if row["inspection_result"] == "합격":
            receipts[(row["po_number"], row["item_code"],
                      row["received_date"])] += row["quantity"]
    for row in world["returns"]:
        if row["processed_date"] <= "2026-11-30":
            returns[(row["po_number"], row["item_code"])] += row["quantity"]
    return receipts, returns


def _monthly_accepted(world: dict[str, Any], receipts: dict[tuple[str, str, str], int],
                      returns: dict[tuple[str, str], int]) -> dict[tuple[str, str], int]:
    totals: dict[tuple[str, str], int] = defaultdict(int)
    for vendor in VENDOR_IDS:
        rows = _active_rows(world["claims"][vendor], vendor)
        first: dict[tuple[str, str, str], int] = {}
        for row in rows:
            triple = (row["po_number"], row["item_code"], row["delivery_date"])
            first[triple] = min(first.get(triple, row["line"]), row["line"])
        for row in rows:
            triple = (row["po_number"], row["item_code"], row["delivery_date"])
            if row["line"] != first[triple]:
                continue
            receipt_quantity = receipts.get(triple, 0)
            if (not row["delivery_date"].startswith("2026-11-") or
                    receipt_quantity == 0):
                continue
            key = (row["po_number"], row["item_code"])
            totals[(vendor, row["item_code"])] += max(
                0, receipt_quantity - returns.get(key, 0))
    return totals


def _evaluate(world: dict[str, Any]) -> tuple[dict[str, list[dict[str, Any]]],
                                               int, dict[str, dict[int, str]],
                                               dict[tuple[str, str], int]]:
    receipts, returns = _receipt_maps(world)
    monthly = _monthly_accepted(world, receipts, returns)
    disputes: dict[str, list[dict[str, Any]]] = {key: [] for key in VENDOR_IDS}
    classes: dict[str, dict[int, str]] = {key: {} for key in VENDOR_IDS}
    payable = 0

    for vendor in VENDOR_IDS:
        all_rows = world["claims"][vendor]
        active = _active_rows(all_rows, vendor)
        active_lines = {row["line"] for row in active}
        first_line: dict[tuple[str, str, str], int] = {}
        for row in active:
            triple = (row["po_number"], row["item_code"], row["delivery_date"])
            first_line[triple] = min(first_line.get(triple, row["line"]), row["line"])

        for row in all_rows:
            if row["line"] not in active_lines:
                classes[vendor][row["line"]] = "superseded"
                continue
            triple = (row["po_number"], row["item_code"], row["delivery_date"])
            key = (row["po_number"], row["item_code"])
            claim_quantity, claim_price = _normalise_claim(row, world["items"], vendor)
            receipt_quantity = receipts.get(triple, 0)
            returned = returns.get(key, 0)
            accepted_quantity = max(0, receipt_quantity - returned)
            reason: str | None = None
            corrected_quantity: int | None = None
            corrected_price: int | None = None

            if row["line"] != first_line[triple]:
                reason = "D"
                label = "D"
            elif (not row["delivery_date"].startswith("2026-11-") or
                  receipt_quantity == 0):
                reason = "N"
                label = "N"
            else:
                accepted_price = _contract_price(
                    world["contracts"], vendor, row["item_code"],
                    row["delivery_date"], monthly[(vendor, row["item_code"])])
                if returned > 0 and claim_quantity == receipt_quantity and \
                        accepted_quantity != receipt_quantity:
                    reason, corrected_quantity = "R", accepted_quantity
                    label = "R"
                elif returned == 0 and claim_quantity != receipt_quantity:
                    reason, corrected_quantity = "Q", receipt_quantity
                    label = "Q"
                elif claim_price != accepted_price:
                    reason, corrected_price = "P", accepted_price
                    label = "P"
                else:
                    label = "normal"

                if claim_price != accepted_price and reason in {"R", "Q"}:
                    corrected_price = accepted_price
                    label = "combo"
                payable += accepted_quantity * accepted_price

            classes[vendor][row["line"]] = label
            if reason:
                disputes[vendor].append({
                    "line": row["line"],
                    "reason": reason,
                    "corrected_quantity": corrected_quantity,
                    "corrected_unit_price": corrected_price,
                })

    for rows in disputes.values():
        rows.sort(key=lambda row: row["line"])
    return disputes, payable, classes, dict(monthly)


def _new_items() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for code, name, pack in _ITEM_SPECS:
        rows.append({"item_code": code, "item_name": name,
                     "effective_from": "2026-01-01", "units_per_box": pack})
        if code in _CHANGING_PACKS:
            old, new = _CHANGING_PACKS[code]
            assert old == pack
            rows.append({"item_code": code, "item_name": name,
                         "effective_from": "2026-11-17", "units_per_box": new})
    return rows


def _new_contracts() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    codes = [spec[0] for spec in _ITEM_SPECS]
    for vendor_index, vendor in enumerate(VENDOR_IDS):
        for item_index, item_code in enumerate(codes):
            base = (800 + item_index * 110 + vendor_index * 70) // 10 * 10
            for effective, change in (("2026-01-01", 0), ("2026-11-16", 60)):
                current = base + change
                if (vendor, item_code) in _TIER_COMBOS:
                    rows.extend((
                        {"vendor": vendor, "item_code": item_code,
                         "effective_from": effective, "pricing_type": "수량 구간",
                         "minimum_quantity": 1, "maximum_quantity": 499,
                         "unit_price": current},
                        {"vendor": vendor, "item_code": item_code,
                         "effective_from": effective, "pricing_type": "수량 구간",
                         "minimum_quantity": 500, "maximum_quantity": None,
                         "unit_price": current - 100},
                    ))
                else:
                    rows.append({"vendor": vendor, "item_code": item_code,
                                 "effective_from": effective, "pricing_type": "일반",
                                 "minimum_quantity": 1, "maximum_quantity": None,
                                 "unit_price": current})
    return rows


def _take(labels: list[str], wanted: str) -> str:
    labels.remove(wanted)
    return wanted


def _build_logical_rows(rng: random.Random, items: list[dict[str, Any]]) -> tuple[
        dict[str, list[dict[str, Any]]], list[dict[str, Any]],
        list[dict[str, Any]], list[dict[str, Any]]]:
    """Create claim-independent ERP facts and canonical claim rows."""
    names = {code: name for code, name, _ in _ITEM_SPECS}
    codes = [code for code, _, _ in _ITEM_SPECS]
    logical: dict[str, list[dict[str, Any]]] = {vendor: [] for vendor in VENDOR_IDS}
    orders: list[dict[str, Any]] = []
    receipts: list[dict[str, Any]] = []
    returns: list[dict[str, Any]] = []
    receipt_serial = 1
    return_serial = 1
    global_serial = 1

    dedicated: dict[str, list[tuple[str, str, str, int, int]]] = {
        "a": [("normal", "IT-131", f"2026-11-{day:02d}", 100, 0)
              for day in (5, 9, 15, 16, 23)],
        "b": [("R", "IT-137", "2026-11-08", 104, 32)] +
             [("normal", "IT-137", f"2026-11-{day:02d}", 104, 0)
              for day in (12, 16, 21, 27)],
        "c": ([("normal", "IT-153", f"2026-11-{day:02d}", 112, 0)
               for day in (4, 10, 16, 22, 28)] +
              [("normal", "IT-163", f"2026-11-{day:02d}", 96, 0)
               for day in (6, 12, 17, 23, 29)]),
    }

    for vendor_index, vendor in enumerate(VENDOR_IDS):
        labels = list(_SCHEDULES[vendor])
        specs: list[tuple[str, str | None, str | None, int | None, int | None,
                          list[str]]] = []
        for label, item_code, date, quantity, returned in dedicated[vendor]:
            _take(labels, label)
            features = ["tier"]
            if vendor == "a":
                features.append("tier_boundary")
            if vendor == "b":
                features.append("tier_return_switch")
            specs.append((label, item_code, date, quantity, returned, features))

        if vendor == "b":
            for offset, item_code in enumerate(_CHANGING_PACKS):
                for date, label in ((f"2026-11-{12 + offset:02d}", "normal"),
                                    (f"2026-11-{19 + offset:02d}", "Q")):
                    _take(labels, label)
                    specs.append((label, item_code, date, None, None,
                                  ["box_history", "force_box"]))

        rng.shuffle(labels)
        for label in labels:
            specs.append((label, None, None, None, None, []))

        n_seen = 0
        available = [code for code in codes if (vendor, code) not in _TIER_COMBOS]
        for local_index, (label, item_code, date, fixed_quantity,
                          fixed_return, preset_features) in enumerate(specs, 1):
            features = list(preset_features)
            if item_code is None:
                item_code = available[(local_index * 5 + vendor_index * 3) % len(available)]
                if vendor == "a" and local_index in (7, 8):
                    item_code = ("IT-183", "IT-133")[local_index - 7]
            if date is None:
                date = f"2026-11-{rng.randint(2, 29):02d}"
            if label == "N":
                n_seen += 1
                if vendor == "a" and n_seen <= 3:
                    date = f"2026-12-{1 + (n_seen - 1) % 2:02d}"
                    features.append("december_claim")
                elif n_seen <= (5 if vendor == "a" else 2):
                    features.append("inspection_excluded")
                else:
                    features.append("other_date_receipt")

            pack = _pack_on(items, item_code, date)
            receipt_quantity = fixed_quantity or pack * rng.randint(5, 14)
            return_quantity = fixed_return or 0
            if label in {"R", "combo_r"} and return_quantity == 0:
                return_quantity = pack
            claim_quantity = (receipt_quantity + pack
                              if label in {"Q", "combo_q"} else receipt_quantity)

            if vendor == "a" and local_index == 1:
                po_number = "PR-A-131"
            elif vendor == "a" and local_index == 2:
                po_number = "PR-A-137"
            elif vendor == "a" and local_index in (7, 8):
                po_number = "PR-A-581"
            else:
                po_number = f"PR-{vendor.upper()}-X{_no_zero_number(global_serial)}"
            uid = f"{vendor}-{_no_zero_number(global_serial, 5)}"
            global_serial += 1

            orders.append({"po_number": po_number, "vendor": vendor,
                           "item_code": item_code, "item_name": names[item_code],
                           "ordered_date": f"2026-10-{rng.randint(1, 28):02d}",
                           "quantity": receipt_quantity + pack * rng.randint(1, 4)})

            if "december_claim" in features:
                receipt_date = f"2026-11-{26 + n_seen % 3:02d}"
                inspection = "합격"
            elif "inspection_excluded" in features:
                receipt_date = date
                inspection = "불합격" if n_seen % 2 else "검수중"
            elif "other_date_receipt" in features:
                receipt_date = f"2026-10-{rng.randint(3, 28):02d}"
                inspection = "합격"
            else:
                receipt_date = date
                inspection = "합격"

            parts = [receipt_quantity]
            if inspection == "합격" and local_index % 2 == 0:
                first = receipt_quantity // 2
                parts = [first, receipt_quantity - first]
            for part in parts:
                receipts.append({"receipt_id": f"RC-{vendor.upper()}-{_no_zero_number(receipt_serial)}",
                                 "po_number": po_number, "item_code": item_code,
                                 "received_date": receipt_date, "quantity": part,
                                 "inspection_result": inspection})
                receipt_serial += 1

            if return_quantity:
                returns.append({"return_id": f"RT-{vendor.upper()}-{_no_zero_number(return_serial)}",
                                "po_number": po_number, "item_code": item_code,
                                "processed_date": f"2026-11-{rng.randint(20, 30):02d}",
                                "quantity": return_quantity})
                return_serial += 1

            logical[vendor].append({
                "_uid": uid,
                "_expected": "combo" if label.startswith("combo") else label,
                "_kind_source": label,
                "_claim_quantity_each": claim_quantity,
                "_receipt_quantity": receipt_quantity,
                "_features": features,
                "po_number": po_number,
                "item_code": item_code,
                "item_name": names[item_code],
                "delivery_date": date,
                "kind": "원청구",
                "original_line": "",
            })

    traps: list[dict[str, Any]] = []
    for vendor in VENDOR_IDS:
        traps.extend([row for row in logical[vendor]
                      if row["_kind_source"] == "normal" and
                      "tier" not in row["_features"]][:4])
    for row in traps[:10]:
        pack = _pack_on(items, row["item_code"], row["delivery_date"])
        returns.append({"return_id": f"RT-X-{_no_zero_number(return_serial)}",
                        "po_number": row["po_number"], "item_code": row["item_code"],
                        "processed_date": f"2026-12-{1 + return_serial % 5:02d}",
                        "quantity": pack})
        row["_features"].append("withdrawn_cutoff_trap")
        return_serial += 1

    assert len(logical["a"]) == 92
    assert len(logical["b"]) == 82
    assert len(logical["c"]) == 156
    return logical, orders, receipts, returns


def _add_corrections_and_duplicates(logical: dict[str, list[dict[str, Any]]],
                                    rng: random.Random) -> dict[str, list[dict[str, Any]]]:
    rows_by_vendor = {vendor: list(rows) for vendor, rows in logical.items()}
    a_rows = rows_by_vendor["a"]
    candidates: list[dict[str, Any]] = []
    for label in ("normal", "Q", "P", "combo"):
        candidates.append(next(row for row in a_rows if row["_expected"] == label and
                               "tier" not in row["_features"]))
    correction_serial = 1
    for index, source in enumerate(candidates):
        active = copy.deepcopy(source)
        active["_uid"] = f"a-corr-{correction_serial}"
        active["kind"] = "정정"
        active["_original_uid"] = source["_uid"]
        active["_features"] = list(active["_features"]) + ["correction_active"]
        correction_serial += 1
        source["_features"].append("correction_superseded")
        if index == 3:
            intermediate = active
            intermediate["_features"] = ["correction_superseded", "correction_chain"]
            terminal = copy.deepcopy(source)
            terminal["_uid"] = f"a-corr-{correction_serial}"
            terminal["kind"] = "정정"
            terminal["_original_uid"] = intermediate["_uid"]
            terminal["_features"] = [
                feature for feature in terminal["_features"]
                if feature != "correction_superseded"] + [
                    "correction_active", "correction_chain"]
            correction_serial += 1
            a_rows.extend((intermediate, terminal))
        else:
            a_rows.append(active)

    for vendor in VENDOR_IDS:
        rows = rows_by_vendor[vendor]
        active_sources = [row for row in rows
                          if "correction_superseded" not in row["_features"] and
                          row.get("kind") != "정정"]
        rng.shuffle(active_sources)
        duplicate_rows: list[dict[str, Any]] = []
        for index, source in enumerate(active_sources[:_DUPLICATE_COUNTS[vendor]], 1):
            duplicate = copy.deepcopy(source)
            duplicate["_uid"] = f"{vendor}-dup-{index}"
            duplicate["_expected"] = "D"
            duplicate["_source_uid"] = source["_uid"]
            duplicate["_features"] = ["duplicate"]
            duplicate_rows.append(duplicate)

        non_duplicates = list(rows)
        rng.shuffle(non_duplicates)
        for line, row in enumerate(non_duplicates, 1):
            row["line"] = line
        for line, row in enumerate(duplicate_rows, len(non_duplicates) + 1):
            row["line"] = line
        uid_to_line = {row["_uid"]: row["line"]
                       for row in non_duplicates + duplicate_rows}
        for row in non_duplicates:
            if row.get("kind") == "정정":
                row["original_line"] = uid_to_line[row["_original_uid"]]
        combined = non_duplicates + duplicate_rows
        rng.shuffle(combined)
        rows_by_vendor[vendor] = combined
    return rows_by_vendor


def _fill_claim_values(world: dict[str, Any]) -> None:
    receipts, returns = _receipt_maps(world)
    monthly = _monthly_accepted(world, receipts, returns)
    by_uid: dict[str, dict[str, Any]] = {}
    for vendor in VENDOR_IDS:
        for row in world["claims"][vendor]:
            by_uid[row["_uid"]] = row
            total = monthly.get((vendor, row["item_code"]), 1)
            accepted_price = _contract_price(world["contracts"], vendor,
                                              row["item_code"], row["delivery_date"],
                                              max(1, total))
            if row["_kind_source"] in {"P", "combo_r", "combo_q"}:
                row["_claim_price_each"] = accepted_price + 30 + 10 * (row["line"] % 3)
            else:
                row["_claim_price_each"] = accepted_price

    for vendor in VENDOR_IDS:
        for row in world["claims"][vendor]:
            source_uid = row.get("_source_uid")
            if source_uid:
                source = by_uid[source_uid]
                row["_claim_quantity_each"] = source["_claim_quantity_each"]
                row["_claim_price_each"] = source["_claim_price_each"]

    for row in world["claims"]["a"]:
        if "correction_superseded" in row["_features"]:
            pack = _pack_on(world["items"], row["item_code"], row["delivery_date"])
            row["_claim_quantity_each"] += pack
            row["_claim_price_each"] += 20

    for vendor in VENDOR_IDS:
        for row in world["claims"][vendor]:
            each_quantity = row["_claim_quantity_each"]
            each_price = row["_claim_price_each"]
            if vendor == "b":
                unit = ("BOX" if "force_box" in row["_features"] or row["line"] % 3 != 0
                        else "EA")
                vat = "포함" if row["line"] % 2 else "별도"
                pack = _pack_on(world["items"], row["item_code"], row["delivery_date"])
                if unit == "BOX":
                    assert each_quantity % pack == 0
                    quantity = each_quantity // pack
                    price = each_price * pack
                else:
                    quantity = each_quantity
                    price = each_price
                if vat == "포함":
                    assert price % 10 == 0
                    price = price * 11 // 10
                row.update({"unit": unit, "vat": vat, "quantity": quantity,
                            "unit_price": price, "amount": quantity * price})
            else:
                row.update({"quantity": each_quantity, "unit_price": each_price,
                            "amount": each_quantity * each_price})


def _add_manual_corrections(claims: dict[str, list[dict[str, Any]]],
                            items: list[dict[str, Any]], rng: random.Random) -> None:
    candidates = [row for row in claims["c"] if row["_expected"] not in {"D", "N"}]
    rng.shuffle(candidates)
    for index, row in enumerate(candidates[:4]):
        valid = index < 2
        field = "quantity" if index % 2 == 0 else "unit_price"
        row["printed_quantity"] = row["quantity"]
        row["printed_unit_price"] = row["unit_price"]
        if field == "quantity":
            alternate = row["quantity"] + _pack_on(items, row["item_code"],
                                                     row["delivery_date"])
            if valid:
                row["printed_quantity"] = alternate
                handwritten = row["quantity"]
            else:
                handwritten = alternate
        else:
            alternate = row["unit_price"] + 70
            if valid:
                row["printed_unit_price"] = alternate
                handwritten = row["unit_price"]
            else:
                handwritten = alternate
        row["manual_field"] = field
        row["handwritten_value"] = handwritten
        row["correction_seal"] = valid
        row["_features"].append("manual_valid" if valid else "manual_invalid")

    for row in claims["c"]:
        row.setdefault("printed_quantity", row["quantity"])
        row.setdefault("printed_unit_price", row["unit_price"])
        row.setdefault("manual_field", "")
        row.setdefault("handwritten_value", None)
        row.setdefault("correction_seal", False)
        row["printed_amount"] = row["printed_quantity"] * row["printed_unit_price"]


def _prior_a(items: list[dict[str, Any]], contracts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for index in range(45):
        code, name, _ = _ITEM_SPECS[(index + 5) % len(_ITEM_SPECS)]
        date = f"2026-10-{2 + index % 27:02d}"
        quantity = _pack_on(items, code, date) * (3 + index % 6)
        price = _contract_price(contracts, "a", code, date, 100)
        rows.append({"line": index + 1, "kind": "원청구", "original_line": "",
                     "po_number": f"PR-A-P{_no_zero_number(index + 1)}",
                     "item_code": code, "item_name": name, "delivery_date": date,
                     "quantity": quantity, "unit_price": price,
                     "amount": quantity * price})
    return rows


def _scan_pages(claim_rows: list[dict[str, Any]], rng: random.Random) -> list[dict[str, Any]]:
    assert len(claim_rows) == 168
    printed_order = list(claim_rows)
    rng.shuffle(printed_order)
    pages_by_number: dict[int, dict[str, Any]] = {}
    for printed_page in range(1, 8):
        rows = copy.deepcopy(printed_order[(printed_page - 1) * 24:printed_page * 24])
        pages_by_number[printed_page] = {
            "printed_page": printed_page,
            "rows": rows,
            "subtotal": sum(row["printed_amount"] for row in rows),
        }
    scan_order = list(range(1, 8))
    rng.shuffle(scan_order)
    if scan_order == list(range(1, 8)):
        scan_order[0], scan_order[1] = scan_order[1], scan_order[0]
    upside_down = set(rng.sample(range(1, 8), 2))
    result: list[dict[str, Any]] = []
    for scan_index, printed_page in enumerate(scan_order, 1):
        page = pages_by_number[printed_page]
        page.update({"scan_index": scan_index,
                     "angle": round(rng.uniform(-3.0, 3.0), 3),
                     "upside_down": scan_index in upside_down,
                     "blur_radius": round(rng.uniform(*SCAN_BLUR_RANGE), 2),
                     "contrast": round(rng.uniform(*SCAN_CONTRAST_RANGE), 2),
                     "noise_seed": rng.getrandbits(32)})
        result.append(page)
    return result


def _feature_map(claims: dict[str, list[dict[str, Any]]]) -> dict[str, list[tuple[str, int]]]:
    features: dict[str, list[tuple[str, int]]] = defaultdict(list)
    for vendor in VENDOR_IDS:
        for row in claims[vendor]:
            for feature in row["_features"]:
                features[feature].append((vendor, row["line"]))
    return {key: sorted(value) for key, value in sorted(features.items())}


def build(variant: str, seed: int) -> dict[str, Any]:
    """Build one deterministic session world and its private answer."""
    if variant not in VARIANTS:
        raise ValueError("variant must be practice or grading")
    if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
        raise ValueError("seed must be a non-negative integer")
    rng = _rng_for(variant, seed)
    names = _VENDOR_NAMES[variant]
    vendors = [
        {"id": key, "code": f"V-{_no_zero_number(index + 1, 3)}", "name": names[index]}
        for index, key in enumerate(VENDOR_IDS)
    ]
    items = _new_items()
    contracts = _new_contracts()
    logical, orders, receipts, returns = _build_logical_rows(rng, items)
    claims = _add_corrections_and_duplicates(logical, rng)
    shell = {"items": items, "contracts": contracts, "orders": orders,
             "receipts": receipts, "returns": returns, "claims": claims}
    _fill_claim_values(shell)
    _add_manual_corrections(claims, items, rng)

    world: dict[str, Any] = {
        "variant": variant, "seed": seed, "company": "바이브컴퍼니",
        "vendors": vendors, "items": items, "contracts": contracts,
        "orders": orders, "receipts": receipts, "returns": returns,
        "claims": claims, "prior_a": _prior_a(items, contracts),
    }
    disputes, payable, classes, monthly = _evaluate(world)
    world["_audit"] = {"disputes": disputes, "payable_total": payable,
                       "classes": classes, "monthly_accepted": monthly}
    world["_features"] = _feature_map(claims)
    world["_image_rows"] = copy.deepcopy(claims["c"])
    world["_scan_pages"] = _scan_pages(claims["c"], rng)

    assert [len(claims[key]) for key in VENDOR_IDS] == [105, 90, 168]
    assert [row["line"] for row in claims["a"]] != sorted(row["line"] for row in claims["a"])
    assert [row["delivery_date"] for row in claims["a"]] != sorted(
        row["delivery_date"] for row in claims["a"])
    assert 250 <= len(orders) <= 350
    assert 400 <= len(receipts) <= 550
    assert 40 <= len(returns) <= 60
    assert 150 <= sum(len(rows) for rows in disputes.values()) <= 250
    for vendor in VENDOR_IDS:
        counts = Counter(classes[vendor].values())
        for label in ("D", "N", "R", "Q", "P", "combo", "normal"):
            assert counts[label] >= 2, (vendor, label, counts)
        for row in claims[vendor]:
            expected = ("superseded" if "correction_superseded" in row["_features"]
                        else row["_expected"])
            assert classes[vendor][row["line"]] == expected, (
                vendor, row["line"], expected, classes[vendor][row["line"]])

    assert len(world["_features"]["correction_active"]) == 4
    assert len(world["_features"]["correction_superseded"]) == 5
    assert len(world["_features"]["inspection_excluded"]) >= 6
    assert len(world["_features"]["december_claim"]) == 3
    assert len(world["_features"]["box_history"]) == 6
    assert len(world["_features"]["manual_valid"]) == 2
    assert len(world["_features"]["manual_invalid"]) == 2
    assert len(world["_features"]["withdrawn_cutoff_trap"]) >= 10
    assert monthly[("a", "IT-131")] == 500
    assert monthly[("b", "IT-137")] == 488
    gross_b = sum(row["quantity"] for row in receipts
                  if row["po_number"].startswith("PR-B-") and
                  row["item_code"] == "IT-137" and row["inspection_result"] == "합격")
    assert gross_b == 520 and monthly[("b", "IT-137")] < 500
    assert any(row["po_number"] == "PR-A-581" and row["item_code"] == "IT-183"
               for row in orders)
    assert any(row["po_number"] == "PR-A-581" and row["item_code"] == "IT-133"
               for row in orders)
    assert all("0" not in row["po_number"] and "O" not in row["po_number"]
               for row in orders)
    assert all("0" not in row["item_code"] and "O" not in row["item_code"]
               for row in orders)
    for row in claims["b"]:
        quantity, price = _normalise_claim(row, items, "b")
        assert quantity == row["_claim_quantity_each"]
        assert price == row["_claim_price_each"]
    assert {row["unit"] for row in claims["b"]} == {"BOX", "EA"}
    assert {row["vat"] for row in claims["b"]} == {"포함", "별도"}
    for page in world["_scan_pages"]:
        assert len(page["rows"]) == 24
        assert page["subtotal"] == sum(row["printed_amount"] for row in page["rows"])
    assert [page["printed_page"] for page in world["_scan_pages"]] != list(range(1, 8))
    assert sum(page["upside_down"] for page in world["_scan_pages"]) == 2
    assert payable > 0
    return world


__all__ = ["build"]
