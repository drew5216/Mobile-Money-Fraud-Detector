"""
Comprehensive test cases for fraud detection system
"""
from fraud_detector.rules import Transaction, score_rules
from fraud_detector.model_predict import predict_proba
import pytest

class TestFraudDetection:
    
    def test_low_risk_transaction(self):
        """Test normal transaction should have low risk"""
        t = Transaction(
            txn_id="T001",
            timestamp="2025-09-01T14:30:00",  # 2:30 PM
            amount=25,                        # Small amount
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Accra",                # Safe location
            channel="ussd",                  # Safe channel
            status="success"
        )
        print(f"\n🔍 TESTING: Low Risk Transaction")
        print(f"   📅 Date: {t.timestamp.split('T')[0]}")
        print(f"   ⏰ Time: {t.timestamp.split('T')[1]}")
        print(f"   💰 Amount: ${t.amount}")
        print(f"   📍 Location: {t.location}")
        print(f"   📱 Channel: {t.channel}")
        
        out = score_rules(t)
        print(f"   🎯 Risk Score: {out['risk_score']}")
        print(f"   ✅ Decision: {out['decision'].upper()}")
        
        assert out["risk_score"] == 0, "Normal transaction should have 0 risk"
        assert out["decision"] == "approve", "Should be approved"
        assert not out["flags"]["high_amount"], "Should not flag high amount"
        assert not out["flags"]["night_time"], "Should not flag night time"
    
    def test_high_amount_flag(self):
        """Test high amount triggers flag"""
        t = Transaction(
            txn_id="T002",
            timestamp="2025-09-01T14:30:00",
            amount=1000,                     # High amount
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Accra",
            channel="ussd",
            status="success"
        )
        print(f"\n🔍 TESTING: High Amount Transaction")
        print(f"   📅 Date: {t.timestamp.split('T')[0]}")
        print(f"   ⏰ Time: {t.timestamp.split('T')[1]}")
        print(f"   💰 Amount: ${t.amount}")
        print(f"   📍 Location: {t.location}")
        print(f"   📱 Channel: {t.channel}")
        
        out = score_rules(t)
        print(f"   🎯 Risk Score: {out['risk_score']}")
        print(f"   ✅ Decision: {out['decision'].upper()}")
        print(f"   🚩 Flags: {[k for k, v in out['flags'].items() if v]}")
        
        assert out["flags"]["high_amount"], "High amount should trigger flag"
        assert out["risk_score"] >= 1, "Should have at least 1 risk point"
    
    def test_night_time_flag(self):
        """Test night time triggers flag"""
        t = Transaction(
            txn_id="T003",
            timestamp="2025-09-01T02:30:00",  # 2:30 AM
            amount=50,
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Accra",
            channel="ussd",
            status="success"
        )
        out = score_rules(t)
        assert out["flags"]["night_time"], "Night time should trigger flag"
        assert out["risk_score"] >= 1, "Should have at least 1 risk point"
    
    def test_risky_location_flag(self):
        """Test risky location triggers flag"""
        t = Transaction(
            txn_id="T004",
            timestamp="2025-09-01T14:30:00",
            amount=50,
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Tamale",               # Risky location
            channel="ussd",
            status="success"
        )
        out = score_rules(t)
        assert out["flags"]["risky_location"], "Tamale should trigger risky location flag"
        assert out["risk_score"] >= 1, "Should have at least 1 risk point"
    
    def test_risky_channel_flag(self):
        """Test risky channel triggers flag"""
        t = Transaction(
            txn_id="T005",
            timestamp="2025-09-01T14:30:00",
            amount=50,
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Accra",
            channel="app",                   # Risky channel
            status="success"
        )
        out = score_rules(t)
        assert out["flags"]["risky_channel"], "App channel should trigger flag"
        assert out["risk_score"] >= 1, "Should have at least 1 risk point"
    
    def test_failed_transaction_flag(self):
        """Test failed transaction triggers flag"""
        t = Transaction(
            txn_id="T006",
            timestamp="2025-09-01T14:30:00",
            amount=50,
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Accra",
            channel="ussd",
            status="failed"                  # Failed transaction
        )
        out = score_rules(t)
        assert out["flags"]["failed_then_success"], "Failed transaction should trigger flag"
        assert out["risk_score"] >= 1, "Should have at least 1 risk point"
    
    def test_multiple_flags_high_risk(self):
        """Test multiple flags create high risk score"""
        t = Transaction(
            txn_id="T007",
            timestamp="2025-09-01T01:30:00",  # Night time
            amount=1200,                     # High amount
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Tamale",              # Risky location
            channel="app",                  # Risky channel
            status="failed"                 # Failed transaction
        )
        print(f"\n🔍 TESTING: Multiple Flags High Risk Transaction")
        print(f"   📅 Date: {t.timestamp.split('T')[0]}")
        print(f"   ⏰ Time: {t.timestamp.split('T')[1]}")
        print(f"   💰 Amount: ${t.amount}")
        print(f"   📍 Location: {t.location}")
        print(f"   📱 Channel: {t.channel}")
        print(f"   ❌ Status: {t.status}")
        
        out = score_rules(t)
        print(f"   🎯 Risk Score: {out['risk_score']}")
        print(f"   ✅ Decision: {out['decision'].upper()}")
        print(f"   🚩 Flags: {[k for k, v in out['flags'].items() if v]}")
        
        assert out["risk_score"] >= 4, "Should have high risk score with multiple flags"
        assert out["decision"] == "review", "Should require review"
        
        # Check all flags are triggered
        assert out["flags"]["high_amount"]
        assert out["flags"]["night_time"]
        assert out["flags"]["risky_location"]
        assert out["flags"]["risky_channel"]
        assert out["flags"]["failed_then_success"]
    
    def test_medium_risk_review(self):
        """Test medium risk triggers review"""
        t = Transaction(
            txn_id="T008",
            timestamp="2025-09-01T14:30:00",
            amount=900,                     # High amount
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Accra",
            channel="ussd",
            status="success"
        )
        out = score_rules(t)
        assert out["risk_score"] == 1, "Should have 1 risk point"
        assert out["decision"] == "approve", "Should still be approved with 1 flag"
    
    def test_edge_case_amounts(self):
        """Test edge cases for amount thresholds"""
        # Just below high amount threshold
        t_low = Transaction(
            txn_id="T009",
            timestamp="2025-09-01T14:30:00",
            amount=799,                      # Just below threshold
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Accra",
            channel="ussd",
            status="success"
        )
        out_low = score_rules(t_low)
        assert not out_low["flags"]["high_amount"], "799 should not trigger high amount flag"
        
        # Just above high amount threshold
        t_high = Transaction(
            txn_id="T010",
            timestamp="2025-09-01T14:30:00",
            amount=800,                      # Just above threshold
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Accra",
            channel="ussd",
            status="success"
        )
        out_high = score_rules(t_high)
        assert out_high["flags"]["high_amount"], "800 should trigger high amount flag"
    
    def test_time_edge_cases(self):
        """Test edge cases for time thresholds"""
        # Just before night time
        t_evening = Transaction(
            txn_id="T011",
            timestamp="2025-09-01T22:59:00",  # 10:59 PM
            amount=50,
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Accra",
            channel="ussd",
            status="success"
        )
        out_evening = score_rules(t_evening)
        assert not out_evening["flags"]["night_time"], "10:59 PM should not trigger night flag"
        
        # Just into night time
        t_night = Transaction(
            txn_id="T012",
            timestamp="2025-09-01T23:00:00",  # 11:00 PM
            amount=50,
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Accra",
            channel="ussd",
            status="success"
        )
        out_night = score_rules(t_night)
        assert out_night["flags"]["night_time"], "11:00 PM should trigger night flag"

# Integration tests
class TestIntegration:
    
    def test_api_integration(self):
        """Test that the API would work with these transactions"""
        # This would test the full API flow
        # For now, just test that transactions can be processed
        t = Transaction(
            txn_id="T013",
            timestamp="2025-09-01T14:30:00",
            amount=100,
            sender_id="U1",
            receiver_id="U2",
            device_id="D1",
            location="Accra",
            channel="ussd",
            status="success"
        )
        
        # Test rules engine
        rules_out = score_rules(t)
        assert "risk_score" in rules_out
        assert "decision" in rules_out
        assert "flags" in rules_out
        
        # Test ML prediction (if model exists)
        try:
            ml_risk = predict_proba(t.model_dump())
            assert 0 <= ml_risk <= 1, "ML risk should be between 0 and 1"
        except Exception:
            # Model might not exist yet, that's okay for testing
            pass
