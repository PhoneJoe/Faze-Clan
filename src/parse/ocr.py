import time
from paddleocr import PaddleOCR

_ocr = None

def get_ocr():
    global _ocr
    if _ocr is None:
        _ocr = PaddleOCR(use_angle_cls=True, lang='ch')
    return _ocr

def _to_bbox(points):
    # points can be [[x,y],...], or other nested formats
    try:
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        return [float(min(xs)), float(min(ys)), float(max(xs)), float(max(ys))]
    except Exception:
        return None

def _parse_text_score(obj):
    """Return (text:str, score:float) from various PaddleOCR output shapes."""
    if obj is None:
        return "", 0.0
    # common: (text, score)
    if isinstance(obj, (list, tuple)):
        if len(obj) == 0:
            return "", 0.0
        if len(obj) >= 2 and isinstance(obj[0], str):
            try:
                return obj[0].strip(), float(obj[1])
            except Exception:
                return obj[0].strip(), 1.0
        # sometimes only [text]
        if len(obj) == 1 and isinstance(obj[0], str):
            return obj[0].strip(), 1.0
    # sometimes just "text"
    if isinstance(obj, str):
        return obj.strip(), 1.0
    return "", 0.0

def ocr_image(image_path: str):
    ocr = get_ocr()
    t0 = time.time()
    result = ocr.ocr(image_path)
    time_ms = int((time.time() - t0) * 1000)

    lines = []
    raw_lines = []
    line_id = 0

    # result can be nested: [ [item,...], [item,...] ] or just [item,...]
    blocks = result if isinstance(result, list) else []
    # flatten one level if needed
    if blocks and isinstance(blocks[0], dict):
        blocks = [blocks]

    for block in blocks:
        if not isinstance(block, list):
            continue
        for item in block:
            # item expected: [points, (text, score)] but may vary
            if not isinstance(item, (list, tuple)) or len(item) < 2:
                continue

            points = item[0]
            ts = item[1]
            text, score = _parse_text_score(ts)
            if not text:
                continue

            bbox = _to_bbox(points)
            if bbox is None:
                # if bbox fails, still keep text but with dummy bbox
                bbox = [0.0, 0.0, 0.0, 0.0]

            lines.append({
                "line_id": line_id,
                "text": text,
                "bbox": bbox,
                "score": float(score),
            })
            raw_lines.append(text)
            line_id += 1

    raw_text = "\\n".join(raw_lines)
    return lines, raw_text, time_ms
