from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class WhaleSignal(BaseModel):
    wallet: str = Field(..., min_length=32)
    signature: str
    type: str
    amount: float = Field(..., gt=0)
    score: int = 0
    risk_label: str = "Medium"
    created_at: datetime = Field(default_factory=datetime.utcnow)