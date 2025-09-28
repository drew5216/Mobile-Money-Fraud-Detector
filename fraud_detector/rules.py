from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

NIGHT_HOURS = set(range(0,5)) | {23}

class Transaction(BaseModel):
    txn_id: str
    timestamp: str
    amount: float = Field(ge=0)
    sender_id: str
    receiver_id: str
    device_id: str
    location: str
    channel: str
    status: str

def score_rules(txn: Transaction) -> Dict[str, Any]:
    ts = datetime.fromisoformat(txn.timestamp)
    hour = ts.hour

    # Toy thresholds (tune these later)
    flags = {
        "high_amount": txn.amount >= 800,                 # unusually large
        "night_time": hour in NIGHT_HOURS,                # odd time
        "failed_then_success": txn.status == "failed",    # repeated failures can be risky
        "risky_location": txn.location.lower() in {"tamale"},  # pretend hot-spot
        "risky_channel": txn.channel.lower() in {"app"}   # demo-only
    }

    # Simple additive score
    risk_score = sum(int(v) for v in flags.values())

    decision = "review" if risk_score >= 2 else "approve"
    return {"risk_score": risk_score, "decision": decision, "flags": flags}
