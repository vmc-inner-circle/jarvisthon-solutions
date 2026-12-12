# /// script
# requires-python = ">=3.11"
# ///
"""p64 채점 — 관문 서버가 통과한 사람에게 준 토큰인지 서버에 묻는다(공용: src/jarvisthon/judge/challenge.py)."""
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]  # 서버 묶음 뿌리 또는 레포 src/ — 위로 올라가며 처음 만나는 jarvisthon/judge
from jarvisthon.judge.common import run_check  # noqa: E402
from jarvisthon.judge.challenge import redeem, token_of  # noqa: E402

if __name__ == "__main__":
    sys.exit(run_check(lambda ans, sub: redeem(ans, token_of(sub))))
