"""
Random Transaction Generator for Mobile Money Fraud Detection
Generates realistic mobile money transactions with varying fraud patterns
"""
import random
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List
import json

class TransactionGenerator:
    def __init__(self):
        # Realistic mobile money transaction parameters
        self.locations = ["Accra", "Kumasi", "Tamale", "Tema", "Cape Coast", "Takoradi", "Koforidua"]
        self.channels = ["app", "ussd", "agent"]
        self.statuses = ["success", "failed"]
        self.device_ids = [f"D{i}" for i in range(1, 100)]
        self.user_ids = [f"U{i}" for i in range(1, 200)]
        
        # Fraud patterns (higher probability of fraud in certain scenarios)
        self.fraud_patterns = {
            "night_transactions": 0.3,  # 30% fraud rate at night
            "high_amounts": 0.4,        # 40% fraud rate for high amounts
            "risky_locations": 0.5,     # 50% fraud rate in risky locations
            "repeated_failures": 0.6,   # 60% fraud rate for repeated failures
            "normal_transactions": 0.05  # 5% fraud rate for normal transactions
        }
        
        # Amount distributions (in GHS - Ghana Cedis)
        self.amount_ranges = {
            "small": (5, 50),      # Daily transactions
            "medium": (50, 200),   # Regular transfers
            "large": (200, 500),   # Significant transfers
            "very_large": (500, 2000)  # High-value transactions
        }
    
    def generate_transaction(self, fraud_hint: str = None) -> Dict:
        """Generate a single random transaction"""
        # Choose transaction characteristics
        if fraud_hint:
            fraud_prob = self.fraud_patterns.get(fraud_hint, 0.05)
        else:
            fraud_prob = random.choice(list(self.fraud_patterns.values()))
        
        # Generate timestamp (last 30 days)
        days_ago = random.randint(0, 30)
        hours_ago = random.randint(0, 23)
        minutes_ago = random.randint(0, 59)
        
        timestamp = datetime.now() - timedelta(days=days_ago, hours=hours_ago, minutes=minutes_ago)
        
        # Choose location and channel
        location = random.choice(self.locations)
        channel = random.choice(self.channels)
        
        # Generate amount based on fraud probability
        if fraud_prob > 0.3:  # High fraud probability
            amount_range = random.choice(["large", "very_large"])
        else:
            amount_range = random.choice(["small", "medium", "large"])
        
        amount = random.uniform(*self.amount_ranges[amount_range])
        
        # Generate user IDs
        sender_id = random.choice(self.user_ids)
        receiver_id = random.choice([uid for uid in self.user_ids if uid != sender_id])
        
        # Determine if this is fraud based on patterns
        is_fraud = self._determine_fraud(timestamp, amount, location, channel, fraud_prob)
        
        # Generate status (failed transactions are more likely to be fraud)
        if is_fraud and random.random() < 0.3:
            status = "failed"
        else:
            status = random.choice(self.statuses)
        
        transaction = {
            "txn_id": f"T{random.randint(1000, 9999)}",
            "timestamp": timestamp.isoformat(),
            "amount": round(amount, 2),
            "sender_id": sender_id,
            "receiver_id": receiver_id,
            "device_id": random.choice(self.device_ids),
            "location": location,
            "channel": channel,
            "status": status,
            "is_fraud": int(is_fraud)
        }
        
        return transaction
    
    def _determine_fraud(self, timestamp, amount, location, channel, base_prob) -> bool:
        """Determine if transaction is fraud based on patterns"""
        hour = timestamp.hour
        is_night = hour in [0, 1, 2, 3, 4, 23]
        
        # Adjust fraud probability based on patterns
        fraud_prob = base_prob
        
        # Night transactions are riskier
        if is_night:
            fraud_prob *= 1.5
        
        # High amounts are riskier
        if amount > 500:
            fraud_prob *= 1.3
        
        # Risky locations
        if location in ["Tamale"]:  # Known fraud hotspot
            fraud_prob *= 1.4
        
        # App channel is riskier (easier to compromise)
        if channel == "app":
            fraud_prob *= 1.2
        
        return random.random() < min(fraud_prob, 0.8)  # Cap at 80%
    
    def generate_batch(self, count: int, fraud_pattern: str = None) -> List[Dict]:
        """Generate a batch of transactions"""
        transactions = []
        for _ in range(count):
            txn = self.generate_transaction(fraud_pattern)
            transactions.append(txn)
        return transactions
    
    def save_to_csv(self, transactions: List[Dict], filename: str = None):
        """Save transactions to CSV file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"Data/generated_transactions_{timestamp}.csv"
        
        df = pd.DataFrame(transactions)
        df.to_csv(filename, index=False)
        print(f"💾 Saved {len(transactions)} transactions to {filename}")
        return filename

# Example usage
if __name__ == "__main__":
    generator = TransactionGenerator()
    
    # Generate different types of transactions
    print("🎲 Generating Random Transactions...")
    
    # Normal transactions
    normal_txns = generator.generate_batch(10, "normal_transactions")
    print(f"📊 Normal transactions: {sum(t['is_fraud'] for t in normal_txns)}/{len(normal_txns)} fraud")
    
    # Night transactions (higher fraud rate)
    night_txns = generator.generate_batch(10, "night_transactions")
    print(f"🌙 Night transactions: {sum(t['is_fraud'] for t in night_txns)}/{len(night_txns)} fraud")
    
    # High amount transactions
    high_amount_txns = generator.generate_batch(10, "high_amounts")
    print(f"💰 High amount transactions: {sum(t['is_fraud'] for t in high_amount_txns)}/{len(high_amount_txns)} fraud")
    
    # Save all transactions
    all_txns = normal_txns + night_txns + high_amount_txns
    generator.save_to_csv(all_txns)
