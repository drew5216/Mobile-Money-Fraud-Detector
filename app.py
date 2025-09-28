from fastapi import FastAPI
from pydantic import BaseModel, Field
from fraud_detector.rules import Transaction, score_rules
from fraud_detector.model_predict import predict_proba

app = FastAPI(title="Mobile Money Fraud Detector", version="0.1")

class ScoreResponse(BaseModel):
    decision: str
    rules_risk: int
    ml_risk: float
    combined: float
    flags: dict

@app.post("/score", response_model=ScoreResponse)
def score(txn: Transaction):
    # 1) Rules
    rule_out = score_rules(txn)
    rules_risk = rule_out["risk_score"]

    # 2) ML probability (0..1)
    ml_risk = predict_proba(txn.model_dump())

    # 3) Combine (simple demo: normalized sum)
    combined = min(1.0, 0.2 * rules_risk + 0.8 * ml_risk)

    # Thresholds for demo
    if combined >= 0.7:
        decision = "block"
    elif combined >= 0.4:
        decision = "review"
    else:
        decision = "approve"

    return ScoreResponse(
        decision=decision,
        rules_risk=rules_risk,
        ml_risk=round(ml_risk, 3),
        combined=round(combined, 3),
        flags=rule_out["flags"],
    )
