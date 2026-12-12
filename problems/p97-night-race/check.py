# /// script
# requires-python = ">=3.11"
# ///
"""채점 — 문항 서버가 1위 완주 때 준 완료코드인지 세션ID로 다시 계산한다(공용: src/jarvisthon/judge/hmac_code.py)."""
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import run_check  # noqa: E402
from jarvisthon.judge.hmac_code import check  # noqa: E402

if __name__ == "__main__":
    sys.exit(run_check(check))
