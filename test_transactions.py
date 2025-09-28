#!/usr/bin/env python3
"""
Test script to send sample transactions to the fraud detection API
"""
import requests
import json
from datetime import datetime

# Sample transactions to test
test_transactions = [
    {
        "txn_id": "TEST_001",
        "timestamp": "2025-09-01T08:05:00",
        "amount": 25,
        "sender_id": "U1",
        "receiver_id": "U9", 
        "device_id": "D1",
        "location": "Accra",
        "channel": "app",
        "status": "success"
    },
    {
        "txn_id": "TEST_002", 
        "timestamp": "2025-09-01T01:20:00",
        "amount": 1200,
        "sender_id": "U2",
        "receiver_id": "U8",
        "device_id": "D2", 
        "location": "Tamale",
        "channel": "app",
        "status": "success"
    },
    {
        "txn_id": "TEST_003",
        "timestamp": "2025-09-01T14:30:00", 
        "amount": 50,
        "sender_id": "U3",
        "receiver_id": "U4",
        "device_id": "D3",
        "location": "Kumasi", 
        "channel": "ussd",
        "status": "success"
    }
]

def test_fraud_detection():
    """Send test transactions to the fraud detection API"""
    base_url = "http://localhost:8000"
    
    print("🧪 Testing Fraud Detection API")
    print("=" * 50)
    
    for i, txn in enumerate(test_transactions, 1):
        print(f"\n📱 Test Transaction {i}:")
        print(f"   Amount: ${txn['amount']}")
        print(f"   Time: {txn['timestamp']}")
        print(f"   Location: {txn['location']}")
        print(f"   Channel: {txn['channel']}")
        
        try:
            response = requests.post(f"{base_url}/score", json=txn)
            
            if response.status_code == 200:
                result = response.json()
                print(f"   ✅ Decision: {result['decision'].upper()}")
                print(f"   📊 Risk Score: {result['combined']}")
                print(f"   🚩 Flags: {result['flags']}")
            else:
                print(f"   ❌ Error: {response.status_code}")
                print(f"   Response: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("   ❌ Connection Error: Is the API server running?")
            print("   💡 Run: python -m uvicorn app:app --reload")
            break
        except Exception as e:
            print(f"   ❌ Error: {e}")

if __name__ == "__main__":
    test_fraud_detection()
