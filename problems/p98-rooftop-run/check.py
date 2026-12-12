# /// script
# requires-python = ">=3.11"
# ///
"""p98 채점 — 완료코드가 그 세션ID·완주 틱으로 문항 서버가 준 것인지 다시 계산한다(서버에 묻지 않는다).

PASS면 --verbose일 때 stderr에 `기록 <틱>틱 (<초>초) 세션 <ID>`를 남긴다 — 연습 채점 기록(practice.jsonl)의 detail에 남아
scripts/rank.py가 팀별 최단 기록 순위를 낸다.
"""
import base64, hashlib, hmac, re, sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/
from jarvisthon.judge.common import FormatError, finish, load_submission, need  # noqa: E402


def parse(ans: dict, sub: dict) -> tuple[str, int, str]:
    code, sid = need(sub, "완료코드"), need(sub, "세션ID")
    m = re.fullmatch(rf"{ans['prefix']}-(\d{{5}})-([A-Z2-7]{{4}})-([A-Z2-7]{{4}})", str(code).strip()) if isinstance(code, str) else None
    if not m:
        raise FormatError(f"완료코드는 {ans['prefix']}-00000-XXXX-XXXX 꼴")
    if not isinstance(sid, str) or not sid.strip():
        raise FormatError("세션ID는 비어 있지 않은 문자열")
    return m.group(1), int(m.group(1)), sid.strip()


def check(ans: dict, sub: dict) -> list[str]:
    ticks_s, _, sid = parse(ans, sub)
    digest = hmac.new(ans["secret"].encode(), f"{sid}.{ticks_s}".encode(), hashlib.sha256).digest()
    token = base64.b32encode(digest).decode("ascii")[:8]
    expected = f"{ans['prefix']}-{ticks_s}-{token[:4]}-{token[4:]}"
    return [] if hmac.compare_digest(sub["완료코드"].strip(), expected) else ["완료코드와 세션ID·기록이 맞지 않음"]


if __name__ == "__main__":
    import argparse, json

    ap = argparse.ArgumentParser()
    ap.add_argument("--answer", required=True)
    ap.add_argument("--submission", required=True)
    ap.add_argument("--part")
    ap.add_argument("--verbose", action="store_true")
    a = ap.parse_args()
    ans = json.loads(Path(a.answer).read_text(encoding="utf-8"))
    try:
        sub = load_submission(a.submission)
        reasons = check(ans, sub)
    except FormatError as e:
        sys.exit(finish([], a.verbose, fmt=f"제출 형식 오류: {e}"))
    code = finish(reasons, a.verbose)
    if code == 0 and a.verbose:
        _, ticks, sid = parse(ans, sub)
        print(f"기록 {ticks}틱 ({ticks / 60:.3f}초) 세션 {sid}", file=sys.stderr)
    sys.exit(code)
