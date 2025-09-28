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
    print(f"\nTESTING: High Amount at Night Transaction")
    print(f"   Date: {t.timestamp.split('T')[0]}")
    print(f"   Time: {t.timestamp.split('T')[1]}")
    print(f"   Amount: ${t.amount}")
    print(f"   Location: {t.location}")
    print(f"   Channel: {t.channel}")
    
    out = score_rules(t)
    print(f"   Risk Score: {out['risk_score']}/5 (max 5 points)")
    print(f"   Decision: {out['decision'].upper()}")
    print(f"   Flags: {[k for k, v in out['flags'].items() if v]}")
    
    assert out["risk_score"] >= 2
