# /// script
# requires-python = ">=3.11"
# ///
"""p40 채점 — 첫 보도 구간·장소·차량·시각·사망자·통제 속도를 표기 관대하게 본다."""
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]
from jarvisthon.judge.common import FormatError, load_submission, need, run_check, to_int  # noqa: E402


def _location_ok(value) -> bool:
    s = re.sub(r"\s+", "", str(value))
    if any(k in s for k in ("북의왕", "북양", "부귀향", "갈현")):
        return True
    return "제2경인" in s and "과천" in s


def _vehicle_ok(value) -> bool:
    s = re.sub(r"\s+", "", str(value))
    return any(k in s for k in ("덤프트럭", "트럭", "화물차"))


def _time_ok(value) -> bool:
    s = re.sub(r"\s+", "", str(value))
    if re.search(r"13[:시]50|1시50", s):
        return True
    if re.search(r"14[:시]00|14시|2시", s):
        return True
    return False


def grade(ans: dict, sub: dict) -> list[str]:
    got = {k: need(sub, k) for k in ("segment_start_sec", "location", "vehicle", "reported_fire_time",
                                     "deaths_at_first_report", "traffic_speed_kmh")}
    why = []
    if abs(to_int(got["segment_start_sec"]) - to_int(ans["segment_start_sec"])) > 5:
        why.append(f"segment_start_sec {got['segment_start_sec']} != {ans['segment_start_sec']} (±5초)")
    if not _location_ok(got["location"]):
        why.append(f"location {got['location']!r}이 첫 보도 장소와 다름")
    if not _vehicle_ok(got["vehicle"]):
        why.append(f"vehicle {got['vehicle']!r}이 불이 난 차량과 다름")
    if not _time_ok(got["reported_fire_time"]):
        why.append(f"reported_fire_time {got['reported_fire_time']!r}이 첫 보도 시각과 다름")
    if to_int(got["deaths_at_first_report"]) != to_int(ans["deaths_at_first_report"]):
        why.append(f"deaths_at_first_report {got['deaths_at_first_report']} != {ans['deaths_at_first_report']}")
    if to_int(got["traffic_speed_kmh"]) != to_int(ans["traffic_speed_kmh"]):
        why.append(f"traffic_speed_kmh {got['traffic_speed_kmh']} != {ans['traffic_speed_kmh']}")
    return why


if __name__ == "__main__":
    sys.exit(run_check(grade))
