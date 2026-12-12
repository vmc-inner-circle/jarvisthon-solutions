"""운영자용 문제 제출 채점 CLI.

    .venv/bin/python -m jarvisthon.scripts.grade p02 --variant grading \
        --submission 제출/answer.json
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from jarvisthon import problems
from jarvisthon.common import util as U


def _answer_path(pid: str, variant: str) -> Path:
    return U.ROOT / "problems" / pid / "answers" / variant / "answer.json"


def _failure(pid: str, variant: str, reason: str, max_score: int = 0) -> dict:
    return {
        "pid": pid,
        "variant": variant,
        "passed": False,
        "score": 0,
        "max_score": max_score,
        "details": [{"key": "(전체)", "ok": False, "reason": reason}],
    }


def _grade_file_problem(pid: str, variant: str, submission: Path) -> dict:
    grader = problems.grader(pid)
    result = grader.grade_files(submission, _answer_path(pid, variant))
    return {"pid": pid, "variant": variant, **result}


def _grade_server_problem(pid: str, variant: str, submission: Path) -> dict:
    """서버형 완료코드·세션ID 제출물을 meta 계약으로 오프라인 검증한다."""
    try:
        submitted = json.loads(submission.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        return _failure(pid, variant, f"JSON 파싱 실패: {exc}", 1)
    if not isinstance(submitted, dict):
        return _failure(pid, variant, "제출물 최상위가 JSON 객체가 아님", 1)

    try:
        ok, reason = problems.meta(pid).verify_submission(variant, submitted)
    except Exception as exc:  # pragma: no cover - 문제별 meta 계약 위반도 안전하게 불통과
        return _failure(pid, variant, f"서버형 검증 중 오류: {exc}", 1)
    ok = bool(ok)
    return {
        "pid": pid,
        "variant": variant,
        "passed": ok,
        "score": int(ok),
        "max_score": 1,
        "details": [{
            "key": "세션ID·완료코드",
            "ok": ok,
            "points": int(ok),
            "max_points": 1,
            "reason": str(reason),
        }],
    }


def _grade_p05(variant: str, submission: Path) -> dict:
    from jarvisthon.problems.p05.server import scenarios

    try:
        submitted = json.loads(submission.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError) as exc:
        return _failure("p05", variant, f"JSON 파싱 실패: {exc}", 1)
    if not isinstance(submitted, dict):
        return _failure("p05", variant, "제출물 최상위가 JSON 객체가 아님", 1)

    code = submitted.get("완료코드")
    session_id = submitted.get("세션ID")
    fields_ok = isinstance(code, str) and isinstance(session_id, str)
    ok = bool(fields_ok and code == scenarios.completion_code(variant, session_id))
    return {
        "pid": "p05",
        "variant": variant,
        "passed": ok,
        "score": int(ok),
        "max_score": 1,
        "details": [{
            "key": "세션ID·완료코드",
            "ok": ok,
            "points": int(ok),
            "max_points": 1,
            "reason": ("세션별 완료코드가 일치합니다" if ok
                       else "세션ID·완료코드가 없거나 문자열이 아니거나 서로 일치하지 않습니다"),
        }],
        "notice": "7곳 확정, LIVE 모드 여부, 세션 실체는 서버 /admin/score 로 확인",
    }


def _print_human(result: dict) -> None:
    print(f"{result['pid'].upper()} / {result['variant']}")
    for detail in result["details"]:
        state = "OK" if detail.get("ok") else "NG"
        line = f"{state}  {detail['key']}"
        if not detail.get("ok"):
            line += f": {detail.get('reason', '불일치')}"
        print(line)
    print(f"점수: {result['score']}/{result['max_score']}")
    if result.get("layout_checked") is False:
        print("정리 폴더 미검증")
    if result.get("layout_issues"):
        print("P01 정리 폴더 검증:")
        for issue in result["layout_issues"]:
            print(f"NG  정리 폴더: {issue}")
    if result.get("notice"):
        print(result["notice"])
    print("최종:", "통과" if result["passed"] else "불통과")


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="자비스톤 운영자 채점")
    parser.add_argument("pid", choices=problems.PROBLEM_IDS)
    parser.add_argument("--variant", required=True, choices=U.VARIANTS)
    parser.add_argument("--submission", required=True, type=Path,
                        help="참가자 answer.json 경로")
    parser.add_argument("--layout-dir", type=Path,
                        help="P01 참가자 정리 폴더")
    parser.add_argument("--fields-only", action="store_true",
                        help="P01 정리 폴더를 검증하지 않고 필드만 채점")
    parser.add_argument("--json", action="store_true", dest="as_json",
                        help="결과를 JSON 한 덩어리로 출력")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code)

    if args.pid == "p01" and args.layout_dir is None and not args.fields_only:
        parser.print_usage(sys.stderr)
        print("P01은 --layout-dir 또는 --fields-only 가 필요", file=sys.stderr)
        return 2

    if args.pid in problems.SERVER_PROBLEM_IDS:
        result = _grade_server_problem(args.pid, args.variant, args.submission)
    elif args.pid == "p05":
        result = _grade_p05(args.variant, args.submission)
    else:
        result = _grade_file_problem(args.pid, args.variant, args.submission)

    if args.pid == "p01":
        layout_issues: list[str] = []
        layout_checked = args.layout_dir is not None
        if layout_checked:
            # 서버형 제출 ZIP에는 이 P01 전용 모듈을 넣지 않아도 grade CLI가 import된다.
            from jarvisthon.scripts import p01_check_layout
            layout_issues = p01_check_layout.check_layout(args.variant, args.layout_dir)
            result["passed"] = bool(result["passed"] and not layout_issues)
        result["layout_checked"] = layout_checked
        result["layout_issues"] = layout_issues

    if args.as_json:
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    else:
        _print_human(result)
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
