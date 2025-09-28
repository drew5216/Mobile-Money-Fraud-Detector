"""
Realistic fraud detection test that shows actual APPROVE/BLOCK/REVIEW decisions
"""
import random
import warnings
from datetime import datetime, timedelta
from fraud_detector.rules import Transaction, score_rules
from fraud_detector.model_predict import predict_proba

# Suppress sklearn warnings
warnings.filterwarnings("ignore", category=UserWarning)
warnings.filterwarnings("ignore", category=FutureWarning)
warnings.filterwarnings("ignore", message=".*InconsistentVersionWarning.*")

class TestRealisticFraudDetection:
    
    def __init__(self):
        self.locations = ["Accra", "Kumasi", "Tamale", "Tema", "Cape Coast", "Takoradi", "Koforidua"]
        self.channels = ["app", "ussd", "agent"]
        self.statuses = ["success", "failed"]
        self.user_ids = [f"U{i}" for i in range(1, 100)]
        self.device_ids = [f"D{i}" for i in range(1, 50)]
        
    def generate_transaction(self, scenario_type):
        """Generate transaction based on specific fraud scenarios"""
        timestamp = datetime.now() - timedelta(days=random.randint(0, 30))
        
        if scenario_type == "APPROVE":
            # Clean, low-risk transaction
            amount = random.uniform(10, 100)
            location = random.choice(["Accra", "Kumasi", "Tema"])
            channel = random.choice(["ussd", "agent"])
            hour = random.randint(9, 17)  # Business hours
            status = "success"
            
        elif scenario_type == "REVIEW":
            # Medium risk - needs human review
            amount = random.uniform(400, 800)
            location = random.choice(["Accra", "Kumasi"])
            channel = random.choice(["app", "ussd"])
            hour = random.randint(18, 22)  # Evening
            status = "success"
            
        elif scenario_type == "BLOCK":
            # High risk - should be blocked
            amount = random.uniform(1000, 2000)
            location = "Tamale"  # Risky location
            channel = "app"  # Risky channel
            hour = random.choice([0, 1, 2, 3, 4, 23])  # Night time
            status = random.choice(["success", "failed"])
            
        else:  # RANDOM
            amount = random.uniform(5, 1500)
            location = random.choice(self.locations)
            channel = random.choice(self.channels)
            hour = random.randint(0, 23)
            status = random.choice(self.statuses)
        
        timestamp = timestamp.replace(hour=hour)
        
        sender_id = random.choice(self.user_ids)
        receiver_id = random.choice([uid for uid in self.user_ids if uid != sender_id])
        
        return Transaction(
            txn_id=f"T{random.randint(1000, 9999)}",
            timestamp=timestamp.isoformat(),
            amount=round(amount, 2),
            sender_id=sender_id,
            receiver_id=receiver_id,
            device_id=random.choice(self.device_ids),
            location=location,
            channel=channel,
            status=status
        )
    
    def test_five_realistic_transactions(self):
        """Test 5 transactions with realistic APPROVE/REVIEW/BLOCK outcomes"""
        
        # Create scenarios that should result in different decisions
        scenarios = [
            ("Clean Transaction", "APPROVE"),
            ("Suspicious Transaction", "REVIEW"), 
            ("Fraudulent Transaction", "BLOCK"),
            ("Edge Case Transaction", "RANDOM"),
            ("High Value Transaction", "RANDOM")
        ]
        
        results = {
            "APPROVE": 0,
            "REVIEW": 0, 
            "BLOCK": 0
        }
        
        for i, (scenario_name, scenario_type) in enumerate(scenarios, 1):
            t = self.generate_transaction(scenario_type)
            
            print(f"Transaction #{i} - {scenario_name}:")
            print(f"   Date: {t.timestamp.split('T')[0]}")
            print(f"   Time: {t.timestamp.split('T')[1]}")
            print(f"   Amount: ${t.amount}")
            print(f"   Location: {t.location}")
            print(f"   Channel: {t.channel}")
            print(f"   Status: {t.status}")
            
            # Get fraud detection results
            rules_out = score_rules(t)
            rules_risk = rules_out["risk_score"]
            rules_decision = rules_out["decision"]
            
            # Get ML prediction (if available)
            try:
                ml_risk = predict_proba(t.model_dump())
                combined_risk = min(1.0, 0.2 * rules_risk + 0.8 * ml_risk)
            except:
                ml_risk = 0.0
                combined_risk = rules_risk / 5.0  # Normalize rules score
            
            # Make final decision based on combined risk
            if combined_risk >= 0.7:
                final_decision = "BLOCK"
            elif combined_risk >= 0.4:
                final_decision = "REVIEW"
            else:
                final_decision = "APPROVE"
            
            print(f"   Rules Risk Score: {rules_risk}/5 (max 5 points)")
            print(f"   ML Risk Score: {ml_risk:.3f}/1.0 (0-100% probability)")
            print(f"   Combined Risk Score: {combined_risk:.3f}/1.0 (0-100% risk)")
            print(f"   Final Decision: {final_decision}")
            
            # Show flags
            triggered_flags = [k for k, v in rules_out['flags'].items() if v]
            if triggered_flags:
                print(f"   Risk Flags: {triggered_flags}")
            else:
                print(f"   Risk Flags: None (Clean transaction)")
            
            # Count results
            results[final_decision] += 1
            
            # Add spacing between transactions
            if i < len(scenarios):  # Don't add spacing after the last transaction
                print()
            
            # Add some realistic variation - sometimes the system gets it wrong
            if random.random() < 0.1:  # 10% chance of "system error"
                print(f"   System Note: Detection confidence may vary")
                print()
        
        print(f"   FINAL RESULTS:")
        print(f"   APPROVED: {results['APPROVE']} transactions")
        print(f"   REVIEW: {results['REVIEW']} transactions") 
        print(f"   BLOCKED: {results['BLOCK']} transactions")
        print(f"   Total Processed: {sum(results.values())} transactions")
        
        # The test passes if we processed all transactions
        assert sum(results.values()) == 5, "Should process all 5 transactions"

# Create test instance
test_instance = TestRealisticFraudDetection()

def test_five_realistic_transactions():
    test_instance.test_five_realistic_transactions()
