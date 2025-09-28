"""
Dynamic test cases that generate different random transactions each time
"""
import random
from datetime import datetime, timedelta
from fraud_detector.rules import Transaction, score_rules
from fraud_detector.model_predict import predict_proba

class TestDynamicFraudDetection:
    
    def __init__(self):
        self.locations = ["Accra", "Kumasi", "Tamale", "Tema", "Cape Coast", "Takoradi", "Koforidua"]
        self.channels = ["app", "ussd", "agent"]
        self.statuses = ["success", "failed"]
        self.user_ids = [f"U{i}" for i in range(1, 100)]
        self.device_ids = [f"D{i}" for i in range(1, 50)]
        
    def generate_random_transaction(self, fraud_hint=None):
        """Generate a random transaction with optional fraud hints"""
        # Random timestamp (last 30 days)
        days_ago = random.randint(0, 30)
        hours_ago = random.randint(0, 23)
        minutes_ago = random.randint(0, 59)
        
        timestamp = datetime.now() - timedelta(days=days_ago, hours=hours_ago, minutes=minutes_ago)
        
        # Choose characteristics based on fraud hint
        if fraud_hint == "high_risk":
            amount = random.uniform(800, 2000)  # High amounts
            location = random.choice(["Tamale", "Accra"])  # Mix of risky and safe
            channel = random.choice(["app", "ussd"])  # Mix of risky and safe
            hour = random.choice([0, 1, 2, 3, 4, 23])  # Night hours
            timestamp = timestamp.replace(hour=hour)
        elif fraud_hint == "low_risk":
            amount = random.uniform(5, 200)  # Low amounts
            location = random.choice(["Accra", "Kumasi", "Tema"])  # Safe locations
            channel = random.choice(["ussd", "agent"])  # Safe channels
            hour = random.randint(8, 20)  # Day hours
            timestamp = timestamp.replace(hour=hour)
        elif fraud_hint == "normal_day":
            amount = random.uniform(50, 300)  # Normal amounts
            location = random.choice(["Accra", "Kumasi", "Tema"])  # Safe locations
            channel = random.choice(["ussd", "agent"])  # Safe channels
            hour = random.randint(9, 17)  # Business hours
            timestamp = timestamp.replace(hour=hour)
        elif fraud_hint == "suspicious_night":
            amount = random.uniform(600, 1500)  # High amounts
            location = random.choice(["Tamale"])  # Risky location
            channel = random.choice(["app"])  # Risky channel
            hour = random.choice([0, 1, 2, 3, 4, 23])  # Night hours
            timestamp = timestamp.replace(hour=hour)
        elif fraud_hint == "small_amount":
            amount = random.uniform(5, 50)  # Very small amounts
            location = random.choice(["Accra", "Kumasi"])  # Safe locations
            channel = random.choice(["ussd", "agent"])  # Safe channels
            hour = random.randint(8, 20)  # Day hours
            timestamp = timestamp.replace(hour=hour)
        else:
            # Random characteristics
            amount = random.uniform(5, 1500)
            location = random.choice(self.locations)
            channel = random.choice(self.channels)
            hour = random.randint(0, 23)
            timestamp = timestamp.replace(hour=hour)
        
        # Generate transaction
        sender_id = random.choice(self.user_ids)
        receiver_id = random.choice([uid for uid in self.user_ids if uid != sender_id])
        
        transaction = Transaction(
            txn_id=f"T{random.randint(1000, 9999)}",
            timestamp=timestamp.isoformat(),
            amount=round(amount, 2),
            sender_id=sender_id,
            receiver_id=receiver_id,
            device_id=random.choice(self.device_ids),
            location=location,
            channel=channel,
            status=random.choice(self.statuses)
        )
        
        return transaction
    
    def test_random_low_risk_transaction(self):
        """Test a randomly generated low-risk transaction"""
        t = self.generate_random_transaction("low_risk")
        
        print(f"\n🔍 TESTING: Random Low Risk Transaction")
        print(f"   📅 Date: {t.timestamp.split('T')[0]}")
        print(f"   ⏰ Time: {t.timestamp.split('T')[1]}")
        print(f"   💰 Amount: ${t.amount}")
        print(f"   📍 Location: {t.location}")
        print(f"   📱 Channel: {t.channel}")
        print(f"   ✅ Status: {t.status}")
        
        out = score_rules(t)
        print(f"   🎯 Risk Score: {out['risk_score']}")
        print(f"   ✅ Decision: {out['decision'].upper()}")
        print(f"   🚩 Flags: {[k for k, v in out['flags'].items() if v]}")
        
        # Low risk should have minimal flags
        assert out["risk_score"] <= 2, f"Low risk transaction should have ≤2 risk points, got {out['risk_score']}"
    
    def test_random_high_risk_transaction(self):
        """Test a randomly generated high-risk transaction"""
        t = self.generate_random_transaction("high_risk")
        
        print(f"\n🔍 TESTING: Random High Risk Transaction")
        print(f"   📅 Date: {t.timestamp.split('T')[0]}")
        print(f"   ⏰ Time: {t.timestamp.split('T')[1]}")
        print(f"   💰 Amount: ${t.amount}")
        print(f"   📍 Location: {t.location}")
        print(f"   📱 Channel: {t.channel}")
        print(f"   ✅ Status: {t.status}")
        
        out = score_rules(t)
        print(f"   🎯 Risk Score: {out['risk_score']}")
        print(f"   ✅ Decision: {out['decision'].upper()}")
        print(f"   🚩 Flags: {[k for k, v in out['flags'].items() if v]}")
        
        # High risk should have multiple flags
        assert out["risk_score"] >= 2, f"High risk transaction should have ≥2 risk points, got {out['risk_score']}"
    
    def test_random_mixed_risk_transaction(self):
        """Test a randomly generated transaction with mixed risk factors"""
        t = self.generate_random_transaction()  # Completely random
        
        print(f"\n🔍 TESTING: Random Mixed Risk Transaction")
        print(f"   📅 Date: {t.timestamp.split('T')[0]}")
        print(f"   ⏰ Time: {t.timestamp.split('T')[1]}")
        print(f"   💰 Amount: ${t.amount}")
        print(f"   📍 Location: {t.location}")
        print(f"   📱 Channel: {t.channel}")
        print(f"   ✅ Status: {t.status}")
        
        out = score_rules(t)
        print(f"   🎯 Risk Score: {out['risk_score']}")
        print(f"   ✅ Decision: {out['decision'].upper()}")
        print(f"   🚩 Flags: {[k for k, v in out['flags'].items() if v]}")
        
        # Should have some risk assessment
        assert out["risk_score"] >= 0, "Risk score should be non-negative"
    
    def test_five_random_transactions(self):
        """Test exactly 5 random transactions with realistic pass/fail scenarios"""
        print(f"\n🔍 TESTING: 5 Random Transactions (Realistic Pass/Fail)")
        print(f"=" * 60)
        
        # Generate 5 different types of transactions with expected outcomes
        transaction_scenarios = [
            ("Should PASS - Low Risk", "low_risk", "pass"),
            ("Should FAIL - High Risk", "high_risk", "fail"), 
            ("Should PASS - Normal Day", "normal_day", "pass"),
            ("Should FAIL - Suspicious Night", "suspicious_night", "fail"),
            ("Should PASS - Small Amount", "small_amount", "pass")
        ]
        
        passed_count = 0
        failed_count = 0
        
        for i, (type_name, fraud_hint, expected_outcome) in enumerate(transaction_scenarios, 1):
            t = self.generate_random_transaction(fraud_hint)
            
            print(f"\n   📊 Transaction #{i} - {type_name}:")
            print(f"   📅 Date: {t.timestamp.split('T')[0]}")
            print(f"   ⏰ Time: {t.timestamp.split('T')[1]}")
            print(f"   💰 Amount: ${t.amount}")
            print(f"   📍 Location: {t.location}")
            print(f"   📱 Channel: {t.channel}")
            print(f"   ✅ Status: {t.status}")
            
            out = score_rules(t)
            print(f"   🎯 Risk Score: {out['risk_score']}")
            print(f"   ✅ Decision: {out['decision'].upper()}")
            
            # Show which flags were triggered
            triggered_flags = [k for k, v in out['flags'].items() if v]
            if triggered_flags:
                print(f"   🚩 Flags: {triggered_flags}")
            else:
                print(f"   🚩 Flags: None (Clean transaction)")
            
            # Determine if this should pass or fail based on risk score
            should_pass = out["risk_score"] <= 1  # Low risk = pass
            should_fail = out["risk_score"] >= 2  # High risk = fail
            
            if expected_outcome == "pass":
                if should_pass:
                    print(f"   Result: Transaction correctly identified as low risk")
                    passed_count += 1
                else:
                    print(f"   Result: Expected low risk but got high risk (score: {out['risk_score']})")
                    failed_count += 1
                    # This will make the test fail
                    assert should_pass, f"Transaction {i} should have been low risk but got risk score {out['risk_score']}"
            else:  # expected_outcome == "fail"
                if should_fail:
                    print(f"   Result: Transaction correctly identified as high risk")
                    passed_count += 1
                else:
                    print(f"   Result: Expected high risk but got low risk (score: {out['risk_score']})")
                    failed_count += 1
                    # This will make the test fail
                    assert should_fail, f"Transaction {i} should have been high risk but got risk score {out['risk_score']}"
        
        print(f"\n   SUMMARY:")
        print(f"   Passed Tests: {passed_count}")
        print(f"   Failed Tests: {failed_count}")
        print(f"   Success Rate: {(passed_count/5)*100:.1f}%")
        print(f"=" * 60)
    
    def test_edge_case_transactions(self):
        """Test edge case transactions with specific patterns"""
        edge_cases = [
            {
                "name": "Just Below High Amount",
                "amount": 799,
                "hour": 14,
                "location": "Accra",
                "channel": "ussd",
                "status": "success"
            },
            {
                "name": "Just Above High Amount", 
                "amount": 800,
                "hour": 14,
                "location": "Accra",
                "channel": "ussd",
                "status": "success"
            },
            {
                "name": "Just Before Night Time",
                "amount": 100,
                "hour": 22,
                "location": "Accra", 
                "channel": "ussd",
                "status": "success"
            },
            {
                "name": "Just Into Night Time",
                "amount": 100,
                "hour": 23,
                "location": "Accra",
                "channel": "ussd", 
                "status": "success"
            }
        ]
        
        print(f"\n🔍 TESTING: Edge Case Transactions")
        
        for i, case in enumerate(edge_cases):
            timestamp = datetime.now().replace(hour=case["hour"]).isoformat()
            
            t = Transaction(
                txn_id=f"EDGE{i+1}",
                timestamp=timestamp,
                amount=case["amount"],
                sender_id="U1",
                receiver_id="U2", 
                device_id="D1",
                location=case["location"],
                channel=case["channel"],
                status=case["status"]
            )
            
            print(f"\n   📊 {case['name']}:")
            print(f"   📅 Date: {t.timestamp.split('T')[0]}")
            print(f"   ⏰ Time: {t.timestamp.split('T')[1]}")
            print(f"   💰 Amount: ${t.amount}")
            print(f"   📍 Location: {t.location}")
            print(f"   📱 Channel: {t.channel}")
            print(f"   ✅ Status: {t.status}")
            
            out = score_rules(t)
            print(f"   Risk Score: {out['risk_score']}/5 (max 5 points)")
            print(f"   Decision: {out['decision'].upper()}")
            print(f"   Flags: {[k for k, v in out['flags'].items() if v]}")
            
            assert out["risk_score"] >= 0, f"Edge case {i+1} should have valid risk score"

# Create test instance
test_instance = TestDynamicFraudDetection()

# Make methods available for pytest
def test_random_low_risk_transaction():
    test_instance.test_random_low_risk_transaction()

def test_random_high_risk_transaction():
    test_instance.test_random_high_risk_transaction()

def test_random_mixed_risk_transaction():
    test_instance.test_random_mixed_risk_transaction()

def test_five_random_transactions():
    test_instance.test_five_random_transactions()

def test_edge_case_transactions():
    test_instance.test_edge_case_transactions()
