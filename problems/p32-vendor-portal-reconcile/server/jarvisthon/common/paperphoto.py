"""실사 빈 종이 사진 위에 결정적으로 잉크를 합성하는 공통 모듈.

좌표계와 API
-------------
``ink_layer``는 임의 크기의 ``L`` 이미지이며 0은 잉크 없음, 255는 완전한 잉크다.
그 이미지의 사각형 전체가 manifest의 종이 ``quad``(TL,TR,BR,BL)에 원근 매핑된다.
``compose``는 단일 잉크를, ``compose_layers``는 검정 인쇄·파란 수기·빨간 도장 같은
여러 잉크를 한 번에 합성한다. 반환하는 :class:`Transform`은 잉크 원본 좌표에서
최종 출력 픽셀로 가는 3x3 호모그래피다.

모든 랜덤 효과는 호출자가 준 ``random.Random``에서만 얻는다. 안전 영역 밖 잉크,
90/255 미만의 중심 대비, 요청한 출력 숫자 높이 미달은 ``ValueError``로 거부한다.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image, ImageChops, ImageFilter, ImageStat


ASSET_DIR = Path(__file__).resolve().parent / "assets" / "paper"
MANIFEST_PATH = ASSET_DIR / "manifest.json"
MIN_CONTRAST = 90.0


def _solve(matrix: list[list[float]], values: list[float]) -> list[float]:
    """작은 선형계를 부분 피벗 가우스 소거로 푼다."""
    n = len(values)
    augmented = [row[:] + [value] for row, value in zip(matrix, values)]
    for column in range(n):
        pivot = max(range(column, n), key=lambda row: abs(augmented[row][column]))
        if abs(augmented[pivot][column]) < 1e-12:
            raise ValueError("퇴화한 원근 사각형")
        augmented[column], augmented[pivot] = augmented[pivot], augmented[column]
        divisor = augmented[column][column]
        augmented[column] = [value / divisor for value in augmented[column]]
        for row in range(n):
            if row == column:
                continue
            factor = augmented[row][column]
            if factor:
                augmented[row] = [left - factor * right
                                  for left, right in zip(augmented[row], augmented[column])]
    return [augmented[row][-1] for row in range(n)]


def _homography(source: Sequence[tuple[float, float]],
                destination: Sequence[tuple[float, float]]) -> tuple[float, ...]:
    rows: list[list[float]] = []
    values: list[float] = []
    for (x, y), (u, v) in zip(source, destination):
        rows.append([x, y, 1.0, 0.0, 0.0, 0.0, -u * x, -u * y])
        values.append(u)
        rows.append([0.0, 0.0, 0.0, x, y, 1.0, -v * x, -v * y])
        values.append(v)
    return tuple(_solve(rows, values) + [1.0])


def _matmul(left: Sequence[float], right: Sequence[float]) -> tuple[float, ...]:
    return tuple(sum(left[row * 3 + k] * right[k * 3 + column] for k in range(3))
                 for row in range(3) for column in range(3))


def _inverse(matrix: Sequence[float]) -> tuple[float, ...]:
    a, b, c, d, e, f, g, h, i = matrix
    determinant = (a * (e * i - f * h) - b * (d * i - f * g)
                   + c * (d * h - e * g))
    if abs(determinant) < 1e-12:
        raise ValueError("역행렬이 없는 변환")
    return tuple(value / determinant for value in (
        e * i - f * h, c * h - b * i, b * f - c * e,
        f * g - d * i, a * i - c * g, c * d - a * f,
        d * h - e * g, b * g - a * h, a * e - b * d,
    ))


@dataclass(frozen=True)
class Transform:
    """종이/잉크 좌표와 출력 픽셀 좌표 사이의 3x3 호모그래피."""

    matrix: tuple[float, ...]

    @classmethod
    def identity(cls) -> "Transform":
        return cls((1.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0))

    @classmethod
    def from_points(cls, source: Sequence[tuple[float, float]],
                    destination: Sequence[tuple[float, float]]) -> "Transform":
        if len(source) != 4 or len(destination) != 4:
            raise ValueError("호모그래피는 대응점 4개가 필요함")
        return cls(_homography(source, destination))

    @classmethod
    def affine(cls, a: float, b: float, c: float,
               d: float, e: float, f: float) -> "Transform":
        return cls((a, b, c, d, e, f, 0.0, 0.0, 1.0))

    def map(self, x: float, y: float) -> tuple[float, float]:
        m = self.matrix
        denominator = m[6] * x + m[7] * y + m[8]
        return ((m[0] * x + m[1] * y + m[2]) / denominator,
                (m[3] * x + m[4] * y + m[5]) / denominator)

    def bbox(self, box: Sequence[float]) -> tuple[float, float, float, float]:
        left, top, right, bottom = box
        points = [self.map(left, top), self.map(right, top),
                  self.map(right, bottom), self.map(left, bottom)]
        return (min(p[0] for p in points), min(p[1] for p in points),
                max(p[0] for p in points), max(p[1] for p in points))

    def inverse(self) -> "Transform":
        return Transform(_inverse(self.matrix))

    def then(self, following: "Transform") -> "Transform":
        """이 변환 뒤에 ``following``을 적용한 합성 변환."""
        return Transform(_matmul(following.matrix, self.matrix))

    def output_height(self, source_height: float, x: float, y: float) -> float:
        top = self.map(x, y - source_height / 2)
        bottom = self.map(x, y + source_height / 2)
        return math.hypot(bottom[0] - top[0], bottom[1] - top[1])

    def pillow_inverse(self) -> tuple[float, ...]:
        inverse = self.inverse().matrix
        scale = inverse[8]
        return tuple(value / scale for value in inverse[:8])


@dataclass(frozen=True)
class Ink:
    layer: Image.Image
    rgb: tuple[int, int, int] = (18, 20, 22)
    strength: float = 1.0


@lru_cache(maxsize=1)
def load_manifest() -> dict[str, object]:
    """검증된 종이 자산 manifest를 읽는다."""
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def assets(kind: str | None = None) -> list[str]:
    """자산 ID를 정렬해 반환한다. ``kind``는 ``receipt`` 또는 ``a4``다."""
    if kind not in (None, "receipt", "a4"):
        raise ValueError(f"알 수 없는 종이 종류: {kind}")
    entries = load_manifest()["assets"]
    return sorted(asset_id for asset_id, entry in entries.items()
                  if kind is None or entry["kind"] == kind)


def _entry(asset_id: str) -> dict[str, object]:
    try:
        return load_manifest()["assets"][asset_id]
    except KeyError as exc:
        raise ValueError(f"알 수 없는 종이 자산: {asset_id}") from exc


def _asset(asset_id: str) -> Image.Image:
    entry = _entry(asset_id)
    with Image.open(ASSET_DIR / entry["file"]) as opened:
        return opened.convert("RGB")


def load_photo(asset_id: str, out_size: tuple[int, int] | None = None) -> Image.Image:
    """메타데이터 없는 RGB 사진 사본을 읽고, 필요하면 LANCZOS 크기 변경한다."""
    image = _asset(asset_id)
    return image if out_size is None else image.resize(out_size, Image.Resampling.LANCZOS)


def _scaled_quad(entry: dict[str, object], out_size: tuple[int, int]) -> list[tuple[float, float]]:
    source_width, source_height = entry["size"]
    sx, sy = out_size[0] / source_width, out_size[1] / source_height
    return [(float(x) * sx, float(y) * sy) for x, y in entry["quad"]]


def _source_corners(size: tuple[int, int]) -> list[tuple[float, float]]:
    width, height = size
    return [(0.0, 0.0), (float(width), 0.0),
            (float(width), float(height)), (0.0, float(height))]


def _ink_bbox(layer: Image.Image) -> tuple[int, int, int, int] | None:
    return layer.convert("L").point(lambda value: 255 if value else 0).getbbox()


def _validate_safe(layer: Image.Image, entry: dict[str, object]) -> None:
    grey = layer.convert("L")
    box = _ink_bbox(grey)
    if box is None:
        return
    width, height = grey.size
    left, top, right, bottom = entry["safe"]["inset"]
    allowed = (left * width, top * height, (1.0 - right) * width,
               (1.0 - bottom) * height)
    if box[0] < allowed[0] or box[1] < allowed[1] or box[2] > allowed[2] or box[3] > allowed[3]:
        raise ValueError(f"잉크가 안전 inset 밖에 있음: ink={box}, safe={allowed}")
    for excluded in entry["safe"].get("exclude", []):
        ex = (int(excluded[0] * width), int(excluded[1] * height),
              math.ceil(excluded[2] * width), math.ceil(excluded[3] * height))
        if grey.crop(ex).getbbox() is not None:
            raise ValueError(f"잉크가 금지 영역과 겹침: {excluded}")


def _coerce_inks(layers: Iterable[Ink | tuple[Image.Image, tuple[int, int, int], float]]) -> list[Ink]:
    result = []
    for layer in layers:
        if isinstance(layer, Ink):
            item = layer
        else:
            image, colour, amount = layer
            item = Ink(image, tuple(colour), float(amount))
        if item.layer.mode != "L":
            raise ValueError("ink layer는 mode L이어야 함")
        if not 0.0 < item.strength <= 1.0:
            raise ValueError("strength는 0 초과 1 이하여야 함")
        if len(item.rgb) != 3 or any(not 0 <= value <= 255 for value in item.rgb):
            raise ValueError("ink RGB 범위 오류")
        result.append(item)
    if not result:
        raise ValueError("ink layer가 없음")
    if len({item.layer.size for item in result}) != 1:
        raise ValueError("여러 ink layer의 크기는 같아야 함")
    return result


def _percentile(values: list[int], fraction: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    return float(ordered[min(len(ordered) - 1, int(len(ordered) * fraction))])


def compose_layers(
    layers: Iterable[Ink | tuple[Image.Image, tuple[int, int, int], float]],
    asset_id: str,
    *,
    out_size: tuple[int, int],
    rng,
    source_digit_height: float | None = None,
    min_digit_height: float | None = None,
) -> tuple[Image.Image, Transform]:
    """여러 색 잉크를 종이 사진에 원근/multiply 합성한다.

    ``source_digit_height``와 ``min_digit_height``를 함께 주면 종이 중앙에서 환산한
    출력 숫자 높이가 하한 이상인지 검사한다.
    """
    inks = _coerce_inks(layers)
    entry = _entry(asset_id)
    for ink in inks:
        _validate_safe(ink.layer, entry)
    if out_size[0] <= 0 or out_size[1] <= 0:
        raise ValueError("out_size는 양수여야 함")
    base = _asset(asset_id).resize(out_size, Image.Resampling.LANCZOS)
    paper_before = base.convert("L")
    quad = _scaled_quad(entry, out_size)
    layer_size = inks[0].layer.size
    transform = Transform.from_points(_source_corners(layer_size), quad)
    if (source_digit_height is None) != (min_digit_height is None):
        raise ValueError("source_digit_height와 min_digit_height는 함께 지정해야 함")
    if source_digit_height is not None:
        actual = transform.output_height(source_digit_height,
                                         layer_size[0] / 2, layer_size[1] / 2)
        if actual + 1e-6 < min_digit_height:
            raise ValueError(f"출력 숫자 높이 {actual:.2f}px < {min_digit_height:.2f}px")

    # 가장자리 번짐은 최종 출력에서 최대 0.8px이며, 종이 결은 잉크 마스크에만 아주
    # 약하게 곱해 사진의 구김/조명이 글자 위에서도 그대로 보이게 한다.
    union_core = Image.new("L", out_size, 0)
    for ink in inks:
        mask = ink.layer.transform(out_size, Image.Transform.PERSPECTIVE,
                                   transform.pillow_inverse(),
                                   resample=Image.Resampling.BICUBIC, fillcolor=0)
        radius = rng.uniform(0.28, 0.72)
        mask = mask.filter(ImageFilter.GaussianBlur(radius))
        if ink.strength != 1.0:
            mask = mask.point(lambda value, s=ink.strength: round(value * s))
        # 저주파 종이 결 잡음. 범위가 작아 판독 대비를 해치지 않는다.
        noise_w, noise_h = max(2, out_size[0] // 96), max(2, out_size[1] // 96)
        noise = Image.frombytes("L", (noise_w, noise_h),
                                bytes(rng.randrange(244, 256) for _ in range(noise_w * noise_h)))
        noise = noise.resize(out_size, Image.Resampling.BILINEAR)
        mask = ImageChops.multiply(mask, noise)
        solid = Image.new("RGB", out_size, ink.rgb)
        multiplied = ImageChops.multiply(base, solid)
        base = Image.composite(multiplied, base, mask)
        union_core = ImageChops.lighter(union_core, mask)

    core = union_core.point(lambda value: 255 if value >= 180 else 0)
    if core.getbbox() is not None:
        before_bytes = paper_before.tobytes()
        after_bytes = base.convert("L").tobytes()
        core_bytes = core.tobytes()
        differences = [before - after for before, after, selected
                       in zip(before_bytes, after_bytes, core_bytes) if selected]
        contrast = _percentile(differences, 0.10)
        if contrast < MIN_CONTRAST:
            raise ValueError(f"잉크 중심 대비 {contrast:.1f}/255 < {MIN_CONTRAST:.1f}/255")
    return base.convert("RGB"), transform


def compose(ink_layer: Image.Image, asset_id: str, *, out_size: tuple[int, int], rng,
            ink_rgb: tuple[int, int, int] = (18, 20, 22), strength: float = 1.0,
            source_digit_height: float | None = None,
            min_digit_height: float | None = None) -> tuple[Image.Image, Transform]:
    """단일 L 잉크 레이어를 합성한다. 자세한 계약은 :func:`compose_layers` 참조."""
    return compose_layers([Ink(ink_layer, ink_rgb, strength)], asset_id,
                          out_size=out_size, rng=rng,
                          source_digit_height=source_digit_height,
                          min_digit_height=min_digit_height)


def _cut(asset_id: str, out_height: int, rng, source: Image.Image | None
         ) -> tuple[Image.Image, Transform]:
    if out_height <= 0:
        raise ValueError("out_height는 양수여야 함")
    entry = _entry(asset_id)
    image = _asset(asset_id) if source is None else source.convert("RGB")
    if image.size != tuple(entry["size"]):
        raise ValueError("cut source 크기는 원본 자산 크기와 같아야 함")
    polygon = [tuple(map(float, point)) for point in entry.get("cut_polygon", entry["quad"])]
    mask = Image.new("L", image.size, 0)
    from PIL import ImageDraw  # 모듈 import 시 가벼움을 유지
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    # 실제 사진의 가장자리 그림자를 재현하는 얕은 검정 halo.
    shadow_radius = rng.uniform(5.0, 8.0)
    halo = mask.filter(ImageFilter.GaussianBlur(shadow_radius)).point(lambda value: value * 42 // 255)
    alpha = ImageChops.lighter(mask, halo)
    box = alpha.getbbox()
    if box is None:
        raise ValueError("빈 종이 마스크")
    pad = 10
    crop_box = (max(0, box[0] - pad), max(0, box[1] - pad),
                min(image.width, box[2] + pad), min(image.height, box[3] + pad))
    rgba = Image.new("RGBA", image.size, (25, 22, 20, 0))
    rgba.putalpha(halo)
    paper = image.convert("RGBA")
    paper.putalpha(mask)
    rgba.alpha_composite(paper)
    rgba = rgba.crop(crop_box)
    out_width = max(1, round(rgba.width * out_height / rgba.height))
    resized = rgba.resize((out_width, out_height), Image.Resampling.LANCZOS)
    sx, sy = out_width / rgba.width, out_height / rgba.height
    transform = Transform.affine(sx, 0.0, -crop_box[0] * sx,
                                 0.0, sy, -crop_box[1] * sy)
    return resized, transform


def cut_paper(asset_id: str, out_height: int, rng) -> Image.Image:
    """종이와 얕은 가장자리 그림자만 오린 결정적 RGBA 조각을 반환한다."""
    return _cut(asset_id, out_height, rng, None)[0]


def cut_composed_paper(source: Image.Image, asset_id: str, out_height: int, rng
                       ) -> tuple[Image.Image, Transform]:
    """합성된 원본 크기 사진을 오리고, 자산→조각 변환도 함께 반환한다.

    P4처럼 먼저 종이에 여러 잉크를 합성한 뒤 다른 배경에 붙일 때 사용한다.
    """
    return _cut(asset_id, out_height, rng, source)
