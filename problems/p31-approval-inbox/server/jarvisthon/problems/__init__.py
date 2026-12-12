"""문제 모듈 레지스트리."""
from __future__ import annotations

import importlib

PROBLEM_IDS = [f"p{i:02d}" for i in range(1, 11)]
# 서버형은 서버가 세션별로 문제를 만들고 ``server.meta`` 규약으로만 채점한다.
SERVER_PROBLEM_IDS = ["p02", "p03"]
# p05는 별도 LLM 인터랙션 과제로, 기존 전용 파이프라인을 유지한다.
LLM_PROBLEM_IDS = ["p05"]
FILE_PROBLEM_IDS = [p for p in PROBLEM_IDS
                    if p not in {*SERVER_PROBLEM_IDS, *LLM_PROBLEM_IDS}]


def load(pid: str):
    return importlib.import_module(f"jarvisthon.problems.{pid}.generator")


def solver(pid: str):
    return importlib.import_module(f"jarvisthon.problems.{pid}.solver")


def grader(pid: str):
    return importlib.import_module(f"jarvisthon.problems.{pid}.grader")


def meta(pid: str):
    """서버형 문제의 운영 규약 모듈을 읽는다."""
    if pid not in SERVER_PROBLEM_IDS:
        raise ValueError(f"서버형 문제가 아닙니다: {pid}")
    return importlib.import_module(f"jarvisthon.problems.{pid}.server.meta")
