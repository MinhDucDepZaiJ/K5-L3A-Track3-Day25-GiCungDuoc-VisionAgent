"""Convert model boxes to xyxy on the 0–1000 scale."""
INFERRED_SCALE = 'norm1000'
INFERRED_ORDER = 'xyxy'

def to_standard_box(raw_box, img_w, img_h):
    scale, order = INFERRED_SCALE, INFERRED_ORDER
    x1, y1, x2, y2 = map(float, raw_box)
    if order == "yxyx":
        x1, y1, x2, y2 = y1, x1, y2, x2
    elif order != "xyxy":
        raise ValueError("Unknown axis order")
    if scale == "relative01":
        img_w = img_h = 1
    elif scale == "norm1000":
        img_w = img_h = 1000
    elif scale != "absolute_pixels":
        raise ValueError("Unknown coordinate scale")
    if img_w <= 0 or img_h <= 0:
        raise ValueError("Invalid image dimensions")
    x1, x2 = sorted((1000*x1/img_w, 1000*x2/img_w))
    y1, y2 = sorted((1000*y1/img_h, 1000*y2/img_h))
    return [round(max(0.0, min(1000.0, v)), 1) for v in (x1, y1, x2, y2)]
