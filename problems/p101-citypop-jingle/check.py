"""p101 채점 — 제출 {"midi": base64}를 최소 SMF 파서로 열어 브리프 규칙을 본다.

의존성 없이 Standard MIDI File(format 0/1)을 읽는다: 템포·박자·노트·프로그램.
보는 것: 90초·마디 수·음계·동기 위치·마디별 베이스 근음·마지막 음·사운드·채널 수.
"좋은 음악인가"는 보지 않는다.
"""
import base64
import binascii
import re
import sys
from pathlib import Path

sys.path[:0] = [next(str(c) for d in Path(__file__).resolve().parents for c in (d, d / "src") if (c / "jarvisthon" / "judge").is_dir())]
from jarvisthon.judge.common import FormatError, need, run_check  # noqa: E402

C_MAJOR = {0, 2, 4, 5, 7, 9, 11}


def vlq(b: bytes, i: int) -> tuple[int, int]:
    v = 0
    while True:
        if i >= len(b):
            raise FormatError("MIDI가 중간에 끊김(VLQ)")
        c = b[i]; i += 1
        v = (v << 7) | (c & 0x7F)
        if not c & 0x80:
            return v, i


def parse_smf(b: bytes):
    if b[:4] != b"MThd":
        raise FormatError("Standard MIDI File이 아님(MThd 없음)")
    hlen = int.from_bytes(b[4:8], "big")
    fmt = int.from_bytes(b[8:10], "big")
    ntrk = int.from_bytes(b[10:12], "big")
    div = int.from_bytes(b[12:14], "big")
    if div <= 0 or div & 0x8000:
        raise FormatError("division(PPQ)을 읽을 수 없음")
    pos = 8 + hlen
    tempo = None
    timesig = None
    notes = []      # (start, end, pitch, ch)
    programs = {}   # ch -> program
    for _ in range(ntrk):
        if b[pos:pos + 4] != b"MTrk":
            raise FormatError("MTrk 청크가 아님")
        tlen = int.from_bytes(b[pos + 4:pos + 8], "big")
        data = b[pos + 8:pos + 8 + tlen]; pos += 8 + tlen
        i = 0; t = 0; status = None
        opened = {}  # (ch, pitch) -> start
        while i < len(data):
            delta, i = vlq(data, i)
            t += delta
            if i >= len(data):
                break
            if data[i] & 0x80:
                status = data[i]; i += 1
            elif status is None:
                raise FormatError("MIDI 러닝 스테이터스 오류")
            if status == 0xFF:
                if i >= len(data):
                    break
                mtype = data[i]; i += 1
                ln, i = vlq(data, i)
                payload = data[i:i + ln]; i += ln
                if mtype == 0x51 and ln == 3:
                    tempo = int.from_bytes(payload, "big")
                elif mtype == 0x58 and ln >= 2:
                    timesig = (payload[0], 2 ** payload[1])
                continue
            if status in (0xF0, 0xF7):
                ln, i = vlq(data, i); i += ln
                continue
            hi = status & 0xF0; ch = status & 0x0F
            if hi in (0xC0, 0xD0):
                if i >= len(data):
                    break
                v = data[i]; i += 1
                if hi == 0xC0:
                    programs[ch] = v
                continue
            if i + 1 >= len(data):
                break
            d1, d2 = data[i], data[i + 1]; i += 2
            if hi == 0x90 and d2 > 0:
                opened[(ch, d1)] = t
            elif hi == 0x80 or (hi == 0x90 and d2 == 0):
                st = opened.pop((ch, d1), None)
                if st is not None:
                    notes.append((st, t, d1, ch))
    if tempo is None:
        raise FormatError("템포 이벤트가 없음")
    if not notes:
        raise FormatError("노트가 없음")
    end = max(n[1] for n in notes)
    for (ch, pitch), st in opened.items():
        notes.append((st, end, pitch, ch))
    return dict(fmt=fmt, ppq=div, tempo=tempo, timesig=timesig, notes=notes, programs=programs)


def grade(ans: dict, sub: dict):
    exp = ans["_grading"]
    raw = re.sub(r"^data:[^,]*,", "", str(need(sub, "midi")).strip())
    try:
        blob = base64.b64decode(re.sub(r"\s+", "", raw), validate=True)
    except (binascii.Error, ValueError) as e:
        raise FormatError("midi를 base64로 풀지 못함") from e
    m = parse_smf(blob)
    ppq, notes = m["ppq"], m["notes"]
    bpm = round(60_000_000 / m["tempo"])
    bar = ppq * 4
    melodic = [n for n in notes if n[3] != 9]
    if not melodic:
        raise FormatError("드럼 밖 노트가 없음")
    end_tick = max(n[1] for n in notes)
    sec = end_tick / ppq * 60 / bpm
    reasons = []

    if abs(bpm - exp["bpm"]) > 1:
        reasons.append(f"BPM {bpm} != {exp['bpm']}")
    if m["timesig"] != tuple(exp["time_signature"]):
        reasons.append(f"박자 {m['timesig']} != {tuple(exp['time_signature'])}")
    lo, hi = exp["seconds"]
    if not (lo <= sec <= hi):
        reasons.append(f"길이 {sec:.1f}초가 {lo}~{hi}초 밖")
    if end_tick > exp["bars"] * bar + ppq:
        reasons.append(f"마디 수가 {exp['bars']}를 넘음")
    if end_tick < (exp["bars"] - 1) * bar:
        reasons.append(f"마디가 {exp['bars']}까지 이어지지 않음")

    scale = set(exp.get("scale", C_MAJOR))
    bad = sorted({p for _, _, p, ch in melodic if p % 12 not in scale})
    if bad:
        reasons.append(f"브리프 음계 밖 음: {bad[:5]}")

    last = max(melodic, key=lambda n: (n[0], n[1]))
    if last[2] % 12 != exp["final_pitch_class"]:
        reasons.append(f"마지막 음이 브리프와 다름: {last[2]}")

    # 동기 — 채널마다 시작 순서로 연속 4음
    motif = exp["motif"]; ok_bars = set()
    by_ch = {}
    for st, en, p, ch in melodic:
        by_ch.setdefault(ch, []).append((st, p))
    for ch, lst in by_ch.items():
        seq = [p for _, p in sorted(lst)]
        starts = [st for st, _ in sorted(lst)]
        for k in range(len(seq) - 3):
            if seq[k:k + 4] == motif:
                b = starts[k] // bar + 1
                if b in exp["motif_bars"]:
                    ok_bars.add(b)
    for b in exp["motif_bars"]:
        if b not in ok_bars:
            reasons.append(f"동기가 {b}마디에 없음")

    # 베이스 근음 — 마디마다 가장 낮은 음의 계이름
    bass_roots = exp["bass_roots"]
    if len(bass_roots) != exp["bars"]:
        reasons.append("정답의 마디별 베이스 근음 수가 마디 수와 다름")
    for b, want in enumerate(bass_roots):
        s, e = b * bar, (b + 1) * bar
        sounding = [p for st, en, p, _ in melodic if st < e and en > s]
        if not sounding:
            reasons.append(f"{b + 1}마디에 음이 없음"); continue
        low = min(sounding)
        if low % 12 != want % 12:
            reasons.append(f"{b + 1}마디 베이스 근음 {low % 12} != {want % 12}")

    chans = {ch for _, _, _, ch in notes}
    used = chans | set(m["programs"])
    if len(used) < exp["min_channels"]:
        reasons.append(f"악기(채널 {len(chans)}·프로그램 채널 {len(m['programs'])})가 최소 {exp['min_channels']}개 미만")
    programs = set(m["programs"].values())
    for label, allowed in exp.get("sound_sets", {}).items():
        if not programs.intersection(allowed):
            reasons.append(f"사운드 {label} 프로그램이 없음")
    return reasons


if __name__ == "__main__":
    sys.exit(run_check(grade))