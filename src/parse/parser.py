import time
from .ocr import ocr_image
from .extract_fields import extract_merchant, extract_date, extract_total, extract_items
from .postprocess import merge_wrapped_lines, clean_items
from .schemas import Receipt, ReceiptMeta, EvidenceSpan, Item

VERSION = "0.1.0"
PARSER_NAME = "paddleocr_rules_v1"

def _build_evidence(evi_lines):
    return [
        EvidenceSpan(
            text=ln["text"],
            bbox=ln["bbox"],
            line_id=ln["line_id"],
            score=ln["score"],
        )
        for ln in evi_lines
    ]

def parse(image_path: str) -> dict:
    t0 = time.time()
    lines, raw_text, _ocr_ms = ocr_image(image_path)

    merchant, e_m = extract_merchant(lines)
    date, e_d = extract_date(lines)
    total, e_t = extract_total(lines)

    items_raw = extract_items(lines)
    items_raw = clean_items(merge_wrapped_lines(items_raw))

    def avg_score(e):
        if not e:
            return 0.0
        return sum(x["score"] for x in e) / len(e)

    confidence = {
        "merchant": round(avg_score(e_m), 3) if merchant else 0.0,
        "date": round(avg_score(e_d), 3) if date else 0.0,
        "total": round(avg_score(e_t), 3) if total is not None else 0.0,
        "items": 0.6 if items_raw else 0.0,
    }

    evidence = {
        "merchant": _build_evidence(e_m),
        "date": _build_evidence(e_d),
        "total": _build_evidence(e_t),
    }

    receipt = Receipt(
        merchant=merchant,
        date=date,
        total=total,
        items=[Item(**it) for it in items_raw],
        raw_text=raw_text,
        meta=ReceiptMeta(
            parser=PARSER_NAME,
            version=VERSION,
            time_ms=int((time.time() - t0) * 1000),
        ),
        confidence=confidence,
        evidence=evidence,
    )
    return receipt.model_dump()
