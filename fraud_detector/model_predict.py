import joblib
import pandas as pd
from fraud_detector.features import FEATURES, NIGHT_HOURS

_model = None

def load_model(path="fraud_detector/model.joblib"):
    global _model
    if _model is None:
        try:
            _model = joblib.load(path)
            print(f"✅ Loaded ML model from {path}")
        except FileNotFoundError:
            print(f"⚠️  Model file not found at {path}, using default predictions")
            _model = None
    return _model

def featurize_single(txn: dict) -> pd.DataFrame:
    # Minimal single-row features (no sender history yet; keep it simple)
    ts = pd.to_datetime(txn["timestamp"])
    hour = ts.hour
    is_night = int(hour in NIGHT_HOURS)

    channel_app = int(txn["channel"].lower() == "app")
    channel_ussd = int(txn["channel"].lower() == "ussd")
    channel_agent = int(txn["channel"].lower() == "agent")
    failed_flag = int(txn["status"].lower() == "failed")

    row = {
        "amount": float(txn["amount"]),
        "hour": hour,
        "is_night": is_night,
        "sender_txn_count": 1,           # placeholder when no history
        "amt_over_sender_mean": 0.0,     # placeholder
        "amt_z": 0.0,                    # placeholder
        "channel_app": channel_app,
        "channel_ussd": channel_ussd,
        "channel_agent": channel_agent,
        "failed_flag": failed_flag
    }
    return pd.DataFrame([row], columns=FEATURES)

def predict_proba(txn: dict) -> float:
    model = load_model()
    X = featurize_single(txn)
    
    if model is None:
        # Fallback prediction based on simple heuristics
        amount = txn.get("amount", 0)
        hour = pd.to_datetime(txn.get("timestamp", "")).hour
        is_night = hour in NIGHT_HOURS
        channel = txn.get("channel", "").lower()
        
        # Simple heuristic scoring
        risk_score = 0.0
        if amount > 500:
            risk_score += 0.3
        if is_night:
            risk_score += 0.2
        if channel == "app":
            risk_score += 0.1
        if txn.get("status") == "failed":
            risk_score += 0.2
            
        return min(risk_score, 0.8)  # Cap at 80%
    
    proba = model.predict_proba(X)[0,1]
    return float(proba)
