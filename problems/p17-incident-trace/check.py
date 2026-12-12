# /// script
# requires-python = ">=3.11"
# ///
"""p17 채점 — a: 알림별 원인 서비스, b: 알림별 시작 시각(KST, 초). 질문마다 따로(--part p17|p69 — 제출 칸 a·b). 규약: docs/requirements.md §3.

  uv run check.py --answer answer.json --submission sub.json [--part p17|p69] [--verbose]

- 알림 번호는 대소문자·앞뒤 공백 무시. 빠지거나 더 있으면 FAIL.
- 서비스: 대소문자·공백, 끝의 `service`·`svc`·`서비스`는 무시.
- 시각: `2026-12-08 14:02:37` · `2026-12-08T14:02:37` · `...+09:00`·`Z`(시간대가 붙으면 KST로 바꿔 비교) · 초 아래 소수는 버림.
  시간대 표시가 없으면 KST로 본다. 읽을 수 없는 값은 FORMAT.
"""
import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import FormatError, finish, load_submission, need, on  # noqa: E402

KST = timezone(timedelta(hours=9))
TS = re.compile(r"^(\d{4})[-./](\d{1,2})[-./](\d{1,2})[ T]+(\d{1,2}):(\d{2}):(\d{2})(?:[.,]\d+)?\s*(Z|[+-]\d{2}:?\d{2}|KST|UTC)?$", re.I)


def norm_alert(k) -> str:
    return re.sub(r"\s+", "", str(k)).upper()


def norm_svc(v) -> str:
    if not isinstance(v, str):
        raise FormatError("서비스 이름이 문자열이 아님")
    s = re.sub(r"[\s`'\"]+", "", v).lower()
    s = re.sub(r"[-_]?(service|svc|서비스)$", "", s)
    if not s:
        raise FormatError("빈 서비스 이름")
    return s


def norm_ts(v) -> str:
    if not isinstance(v, str):
        raise FormatError("시각이 문자열이 아님")
    m = TS.match(v.strip())
    if not m:
        raise FormatError("시각을 읽을 수 없음")
    y, mo, d, H, M, S, tz = m.groups()
    try:
        t = datetime(int(y), int(mo), int(d), int(H), int(M), int(S))
    except ValueError as e:
        raise FormatError("시각을 읽을 수 없음") from e
    tz = (tz or "KST").upper()
    if tz in ("Z", "UTC"):
        t = t.replace(tzinfo=timezone.utc)
    elif tz == "KST":
        t = t.replace(tzinfo=KST)
    else:
        sign = 1 if tz[0] == "+" else -1
        hh, mm = int(tz[1:3]), int(tz[-2:])
        t = t.replace(tzinfo=timezone(sign * timedelta(hours=hh, minutes=mm)))
    return t.astimezone(KST).strftime("%Y-%m-%d %H:%M:%S")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part", default="all", choices=["all", "p17", "p69"])
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    ans = json.load(open(a.answer, encoding="utf-8"))
    norm = {"a": norm_svc, "b": norm_ts}
    got = {}
    try:
        sub = load_submission(a.submission)
        for q, p in (("p17", "a"), ("p69", "b")):  # 문항 번호 → 제출 칸
            if not on(a.part, q):
                continue
            d = need(sub, p)
            if not isinstance(d, dict) or not d:
                raise FormatError(f"{p} 칸이 객체가 아니거나 비어 있음")
            got[p] = {norm_alert(k): norm[p](v) for k, v in d.items()}
    except FormatError as e:
        return finish([], a.verbose, fmt=f"제출 형식 오류: {e}")

    why = []
    for p, g in got.items():
        want = {k: norm[p](v) for k, v in ans[p].items()}
        if g == want:
            continue
        miss = sorted(set(want) - set(g))
        extra = sorted(set(g) - set(want))
        wrong = sorted(k for k in want if k in g and g[k] != want[k])
        why.append(f"{p}: 틀림 {len(wrong)}건 {wrong[:5]} · 빠짐 {len(miss)}건 {miss[:5]} · 더 있음 {len(extra)}건")
        for t in ans.get("_traps", []):
            ta = t["answer"].get(p)
            if ta and all(g.get(k) == norm[p](v) for k, v in ta.items()):
                why.insert(0, f"함정에 걸림: {t['id']} ({p})")
    return finish(why, a.verbose)


if __name__ == "__main__":
    sys.exit(main())
