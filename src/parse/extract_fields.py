import re
from typing import List, Dict, Any, Optional, Tuple

DATE_PATTERNS = [
    re.compile(r'(\\d{4})[/-年](\\d{1,2})[/-月](\\d{1,2})'),
    re.compile(r'(\\d{4})\\.(\\d{1,2})\\.(\\d{1,2})'),
]

MONEY_PATTERN = re.compile(r'([¥￥$]?\\s*\\d+(?:[.,]\\d{1,2})?)')

TOTAL_KEYWORDS = [
    "合计", "总计", "应付", "实付", "需付", "total", "amount", "grand total"
]

NOISE_TOP = ["欢迎光临", "收银", "电话", "地址", "门店", "谢谢", "发票", "税号"]

def norm_date(y: str, m: str, d: str) -> str:
    y = int(y); m = int(m); d = int(d)
    return f"{y:04d}-{m:02d}-{d:02d}"

def parse_money(s: str) -> Optional[float]:
    s = s.replace(" ", "").replace("¥", "").replace("￥", "").replace("$", "")
    s = s.replace(",", ".")
    try:
        return float(s)
    except:
        return None

def extract_merchant(lines: List[Dict[str, Any]]) -> Tuple[Optional[str], List[Dict[str, Any]]]:
    top = lines[:8]
    candidates = []
    for ln in top:
        t = ln["text"]
        if len(t) < 2:
            continue
        if any(k in t for k in NOISE_TOP):
            continue
        if re.fullmatch(r'[\\d\\W_]+', t):
            continue
        score = ln["score"] + min(len(t) / 20.0, 1.0) * 0.2
        candidates.append((score, ln))
    if not candidates:
        return None, []
    candidates.sort(key=lambda x: x[0], reverse=True)
    best = candidates[0][1]
    return best["text"], [best]

def extract_date(lines: List[Dict[str, Any]]) -> Tuple[Optional[str], List[Dict[str, Any]]]:
    for ln in lines:
        t = ln["text"]
        for pat in DATE_PATTERNS:
            m = pat.search(t)
            if m:
                return norm_date(m.group(1), m.group(2), m.group(3)), [ln]
    return None, []

def extract_total(lines: List[Dict[str, Any]]) -> Tuple[Optional[float], List[Dict[str, Any]]]:
    for i, ln in enumerate(lines):
        t = ln["text"].lower()
        if any(k in t for k in TOTAL_KEYWORDS):
            mm = MONEY_PATTERN.findall(ln["text"])
            cand = [parse_money(s) for s in mm]
            cand = [v for v in cand if v is not None]
            if cand:
                return max(cand), [ln]
            if i + 1 < len(lines):
                ln2 = lines[i + 1]
                mm2 = MONEY_PATTERN.findall(ln2["text"])
                cand2 = [parse_money(s) for s in mm2]
                cand2 = [v for v in cand2 if v is not None]
                if cand2:
                    return max(cand2), [ln, ln2]

    # fallback: pick the max amount in entire receipt
    all_vals = []
    for ln in lines:
        for s in MONEY_PATTERN.findall(ln["text"]):
            v = parse_money(s)
            if v is not None:
                all_vals.append((v, ln))
    if not all_vals:
        return None, []
    best_v, best_ln = max(all_vals, key=lambda x: x[0])
    return best_v, [best_ln]

def extract_items(lines: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    end_idx = len(lines)
    for i, ln in enumerate(lines):
        t = ln["text"].lower()
        if any(k in t for k in TOTAL_KEYWORDS):
            end_idx = i
            break

    items = []
    for ln in lines[2:end_idx]:
        t = ln["text"].strip()
        if any(k in t for k in ["电话", "地址", "收银", "欢迎", "谢谢", "找零"]):
            continue
        money = [parse_money(s) for s in MONEY_PATTERN.findall(t)]
        money = [m for m in money if m is not None]
        if not money:
            continue

        name_part = MONEY_PATTERN.split(t)[0].strip()
        if len(name_part) < 1:
            continue

        amount = max(money)
        items.append({"name": name_part, "qty": None, "price": None, "amount": amount})

    return items
