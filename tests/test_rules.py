from fraud_detector.rules import Transaction, score_rules

def test_high_amount_at_night():
    t = Transaction(
        txn_id="X1",
        timestamp="2025-09-01T00:10:00",
        amount=1000,
        sender_id="U1",
        receiver_id="U2",
        device_id="D1",
        location="Tamale",
        channel="app",
        status="success"
    )
    out = score_rules(t)
    assert out["risk_score"] >= 2
