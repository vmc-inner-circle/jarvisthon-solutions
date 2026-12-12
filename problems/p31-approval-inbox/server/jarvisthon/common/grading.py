"""문제별 grader.py가 공유하는 채점 진입점."""
from __future__ import annotations

import json
from pathlib import Path

from . import util as U


def make_grade(fields: list[dict]):
    def grade(submission, answer: dict) -> dict:
        return U.grade_fields(submission, answer, fields)
    return grade


def grade_files(submission_path, answer_path, fields: list[dict]) -> dict:
    """제출 JSON 파일과 정답 JSON 파일로 채점. malformed JSON도 0점으로 처리."""
    answer = json.loads(Path(answer_path).read_text(encoding="utf-8"))
    try:
        submission = json.loads(Path(submission_path).read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError) as e:
        return {"score": 0, "max_score": sum(f["points"] for f in fields),
                "passed": False,
                "details": [{"key": "(전체)", "ok": False,
                             "reason": f"JSON 파싱 실패: {e}"}]}
    if not isinstance(submission, dict):
        return U.grade_fields(submission, answer, fields)
    if answer.get("_variant") and submission.get("variant") and \
            submission["variant"] != answer["_variant"]:
        return {"score": 0, "max_score": sum(f["points"] for f in fields),
                "passed": False,
                "details": [{"key": "variant", "ok": False,
                             "reason": f"대상 변형 불일치: 제출={submission['variant']} "
                                       f"정답={answer['_variant']}"}]}
    return U.grade_fields(submission, answer, fields)
