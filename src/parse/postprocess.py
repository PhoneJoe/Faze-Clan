import re
from typing import List, Dict, Any

def merge_wrapped_lines(items: List[Dict[str, Any]]):
    merged = []
    i = 0
    while i < len(items):
        cur = items[i]
        if i + 1 < len(items) and len(cur.get("name","")) <= 2 and items[i+1].get("amount") == cur.get("amount"):
            cur["name"] = (cur["name"] + items[i+1].get("name","")).strip()
            i += 2
        else:
            i += 1
        merged.append(cur)
    return merged

def clean_items(items: List[Dict[str, Any]]):
    out = []
    for it in items:
        name = re.sub(r"\\s+", " ", (it.get("name") or "")).strip()
        if name:
            it["name"] = name
            out.append(it)
    return out
