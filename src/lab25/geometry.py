"""Hình học box & thống kê. Hệ chuẩn duy nhất: [xmin, ymin, xmax, ymax] trong 0–1000."""
from __future__ import annotations

import math

from .constants import ABSTAIN_REASONS, BOX_AREA_MAX, BOX_AREA_MIN, DECISIONS


def iou(box_a, box_b) -> float:
    """IoU của 2 box [xmin, ymin, xmax, ymax] (cùng hệ toạ độ).

    - Trả 0.0 nếu một trong hai box là None / rỗng / suy biến (diện tích 0).
    - Kết quả nằm trong [0, 1].
    """
    if not box_a or not box_b:
        return 0.0
    a,b,c,d = box_a
    e,f,g,h = box_b
    intersection = max(0, min(c,g)-max(a,e)) * max(0,min(d,h)-max(b,f))
    union = max(0,c-a)*max(0,d-b) + max(0,g-e)*max(0,h-f) - intersection
    return intersection/union if union else 0.0


def box_area_ratio(box) -> float:
    """Tỉ lệ diện tích box (0–1000) so với toàn ảnh."""
    x1, y1, x2, y2 = map(float, box)
    return max(0.0, x2 - x1) * max(0.0, y2 - y1) / 1_000_000.0


def box_errors(box) -> list[str]:
    """Danh sách lỗi của một box chuẩn 0–1000 (rỗng = hợp lệ).

    Quy tắc (theo đề, Bước 5 – quy tắc 2):
      * đúng 4 số (int/float, không phải bool, không NaN)
      * 0 <= xmin < xmax <= 1000 và 0 <= ymin < ymax <= 1000
      * BOX_AREA_MIN < area_ratio < BOX_AREA_MAX
    """
    if not isinstance(box, (list, tuple)) or len(box) != 4:
        return ["box must have 4 numbers"]
    for v in box:
        if isinstance(v, bool) or not isinstance(v, (int, float)) or math.isnan(v) or math.isinf(v):
            return ["box coordinates must be valid numbers"]
    x1, y1, x2, y2 = map(float, box)
    errs = []
    if not (0.0 <= x1 < x2 <= 1000.0):
        errs.append("invalid x bounds")
    if not (0.0 <= y1 < y2 <= 1000.0):
        errs.append("invalid y bounds")
    if not errs:
        area = box_area_ratio((x1, y1, x2, y2))
        if not (BOX_AREA_MIN < area < BOX_AREA_MAX):
            errs.append(f"area ratio {area:.5f} out of ({BOX_AREA_MIN}, {BOX_AREA_MAX})")
    return errs


def prediction_errors(pred: dict) -> list[str]:
    """Kiểm tra schema + nhất quán abstain/box của 1 dòng prediction (rỗng = hợp lệ).

    Quy tắc 1: abstain == True  -> decision == "ABSTAIN", abstain_reason ∈ ABSTAIN_REASONS,
                                   box_norm1000 là None hoặc [].
    Quy tắc 2: abstain == False -> decision ∈ {APPROVE, REJECT}, abstain_reason là None,
                                   box_norm1000 hợp lệ theo box_errors().
    Cũng yêu cầu: image_id (str), category (str), latency_ms > 0, model_name (str).
    """
    if not isinstance(pred, dict):
        return ["prediction must be a dict"]
    errors = []
    for key in ("image_id", "category", "model_name"):
        if not isinstance(pred.get(key), str) or not pred[key].strip():
            errors.append(f"{key} must be a nonempty string")
    latency = pred.get("latency_ms")
    if (isinstance(latency, bool) or not isinstance(latency, (int, float))
            or not math.isfinite(latency) or latency <= 0):
        errors.append("latency_ms must be finite and positive")
    abstain = pred.get("abstain")
    if abstain is True:
        if pred.get("decision") != "ABSTAIN":
            errors.append("abstaining decision must be ABSTAIN")
        if pred.get("abstain_reason") not in ABSTAIN_REASONS:
            errors.append("invalid abstain_reason")
        if pred.get("box_norm1000") is not None and pred.get("box_norm1000") != []:
            errors.append("abstaining prediction must not contain a box")
    elif abstain is False:
        if pred.get("decision") not in ("APPROVE", "REJECT"):
            errors.append("non-abstaining decision must be APPROVE or REJECT")
        if pred.get("abstain_reason") is not None:
            errors.append("non-abstaining reason must be null")
        errors.extend(box_errors(pred.get("box_norm1000")))
    else:
        errors.append("abstain must be a boolean")
    return errors


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson score cho tỉ lệ k/n. n == 0 -> (0.0, 1.0)."""
    if n == 0:
        return (0.0, 1.0)
    if n < 0 or not 0 <= k <= n:
        raise ValueError("Wilson CI requires 0 <= k <= n")
    p = k / n
    denominator = 1 + z * z / n
    center = (p + z * z / (2 * n)) / denominator
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / denominator
    return max(0.0, center - margin), min(1.0, center + margin)
