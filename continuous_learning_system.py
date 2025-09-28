#!/usr/bin/env python3
"""
Continuous Learning Fraud Detection System
Generates random transactions and learns from them in real-time
"""
import time
import random
from datetime import datetime
from fraud_detector.transaction_generator import TransactionGenerator
from fraud_detector.continuous_learning import ContinuousLearner
import json

class ContinuousLearningSystem:
    def __init__(self):
        self.generator = TransactionGenerator()
        self.learner = ContinuousLearner()
        self.running = False
        self.learning_interval = 30  # seconds between learning sessions
        self.transaction_batch_size = 20  # transactions per batch
        
    def start_continuous_learning(self, duration_minutes=10):
        """Start continuous learning for specified duration"""
        print("🚀 Starting Continuous Learning System")
        print("=" * 50)
        print(f"⏱️  Duration: {duration_minutes} minutes")
        print(f"🔄 Learning interval: {self.learning_interval} seconds")
        print(f"📊 Batch size: {self.transaction_batch_size} transactions")
        print("=" * 50)
        
        # Load existing model
        self.learner.load_existing_model()
        
        self.running = True
        start_time = time.time()
        end_time = start_time + (duration_minutes * 60)
        session_count = 0
        
        try:
            while self.running and time.time() < end_time:
                session_count += 1
                print(f"\n🔄 Learning Session #{session_count}")
                print(f"⏰ Time: {datetime.now().strftime('%H:%M:%S')}")
                
                # Generate new transactions
                fraud_patterns = ["normal_transactions", "night_transactions", "high_amounts", "risky_locations"]
                pattern = random.choice(fraud_patterns)
                
                print(f"🎲 Generating transactions with pattern: {pattern}")
                new_transactions = self.generator.generate_batch(
                    self.transaction_batch_size, 
                    pattern
                )
                
                # Show transaction stats
                fraud_count = sum(t['is_fraud'] for t in new_transactions)
                print(f"📊 New transactions: {fraud_count}/{len(new_transactions)} fraud ({fraud_count/len(new_transactions)*100:.1f}%)")
                
                # Process and learn from transactions
                accuracy = self.learner.process_new_transactions(new_transactions)
                print(f"🎯 Model accuracy: {accuracy:.3f}")
                
                # Show learning stats
                stats = self.learner.get_learning_stats()
                if isinstance(stats, dict) and "latest_accuracy" in stats:
                    print(f"📈 Latest accuracy: {stats['latest_accuracy']:.3f}")
                    print(f"📊 Training samples: {stats['latest_training_samples']}")
                    print(f"🎯 Fraud rate: {stats['latest_fraud_rate']:.3f}")
                
                # Wait for next learning session
                remaining_time = end_time - time.time()
                if remaining_time > 0:
                    wait_time = min(self.learning_interval, remaining_time)
                    print(f"⏳ Waiting {wait_time:.1f}s for next session...")
                    time.sleep(wait_time)
                else:
                    break
                    
        except KeyboardInterrupt:
            print("\n⏹️  Learning stopped by user")
        except Exception as e:
            print(f"\n❌ Error during learning: {e}")
        finally:
            self.running = False
            print(f"\n✅ Learning completed after {session_count} sessions")
            
            # Final stats
            final_stats = self.learner.get_learning_stats()
            print(f"📊 Final Learning Stats: {json.dumps(final_stats, indent=2)}")
    
    def stop_learning(self):
        """Stop the continuous learning process"""
        self.running = False
        print("⏹️  Stopping continuous learning...")
    
    def generate_and_analyze(self, count=50):
        """Generate a batch of transactions and analyze them"""
        print(f"🎲 Generating and analyzing {count} transactions...")
        
        # Generate transactions
        transactions = self.generator.generate_batch(count)
        
        # Analyze patterns
        fraud_count = sum(t['is_fraud'] for t in transactions)
        night_count = sum(1 for t in transactions if t['timestamp'].split('T')[1].startswith(('00:', '01:', '02:', '03:', '04:', '23:')))
        high_amount_count = sum(1 for t in transactions if t['amount'] > 500)
        
        print(f"📊 Analysis Results:")
        print(f"   Total transactions: {len(transactions)}")
        print(f"   Fraud transactions: {fraud_count} ({fraud_count/len(transactions)*100:.1f}%)")
        print(f"   Night transactions: {night_count} ({night_count/len(transactions)*100:.1f}%)")
        print(f"   High amount transactions: {high_amount_count} ({high_amount_count/len(transactions)*100:.1f}%)")
        
        # Show some examples
        print(f"\n🔍 Sample Transactions:")
        for i, txn in enumerate(transactions[:5]):
            fraud_indicator = "🚨 FRAUD" if txn['is_fraud'] else "✅ LEGIT"
            print(f"   {i+1}. {txn['txn_id']}: ${txn['amount']} at {txn['timestamp']} - {fraud_indicator}")
        
        return transactions

def main():
    """Main function to run the continuous learning system"""
    system = ContinuousLearningSystem()
    
    print("🤖 Continuous Learning Fraud Detection System")
    print("=" * 50)
    print("Options:")
    print("1. Run continuous learning (10 minutes)")
    print("2. Generate and analyze transactions")
    print("3. Custom learning session")
    
    try:
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == "1":
            system.start_continuous_learning(duration_minutes=10)
        elif choice == "2":
            count = int(input("How many transactions to generate? (default 50): ") or "50")
            system.generate_and_analyze(count)
        elif choice == "3":
            duration = int(input("Learning duration in minutes (default 5): ") or "5")
            system.start_continuous_learning(duration_minutes=duration)
        else:
            print("Invalid choice. Running default analysis...")
            system.generate_and_analyze(50)
            
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
