from typing import List, Optional, Dict
from pydantic import BaseModel, Field

class EvidenceSpan(BaseModel):
    text: str
    bbox: List[float]  # [x1,y1,x2,y2]
    line_id: int
    score: float

class Item(BaseModel):
    name: str
    qty: Optional[float] = None
    price: Optional[float] = None
    amount: Optional[float] = None

class ReceiptMeta(BaseModel):
    parser: str
    version: str
    time_ms: int

class Receipt(BaseModel):
    merchant: Optional[str] = None
    date: Optional[str] = None  # YYYY-MM-DD
    total: Optional[float] = None
    items: List[Item] = Field(default_factory=list)

    raw_text: str
    meta: ReceiptMeta

    # optional (bonus)
    confidence: Optional[Dict[str, float]] = None
    evidence: Optional[Dict[str, List[EvidenceSpan]]] = None
