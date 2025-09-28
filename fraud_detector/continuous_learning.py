"""
Continuous Learning System for Fraud Detection
Processes new transactions and updates the ML model in real-time
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, accuracy_score
import joblib
import os
from datetime import datetime
from typing import List, Dict
import json

class ContinuousLearner:
    def __init__(self, model_path="fraud_detector/model.joblib", data_path="Data/"):
        self.model_path = model_path
        self.data_path = data_path
        self.model = None
        self.feature_columns = [
            "amount", "hour", "is_night", "sender_txn_count", 
            "amt_over_sender_mean", "amt_z", "channel_app", 
            "channel_ussd", "channel_agent", "failed_flag"
        ]
        self.learning_log = []
        
    def load_existing_model(self):
        """Load existing model if available"""
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
            print("✅ Loaded existing model")
        else:
            print("⚠️  No existing model found, will train new one")
            self.model = None
    
    def prepare_training_data(self, transactions: List[Dict]) -> pd.DataFrame:
        """Convert transactions to training features"""
        df = pd.DataFrame(transactions)
        
        # Convert timestamp to datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df['hour'] = df['timestamp'].dt.hour
        df['is_night'] = (df['hour'].isin([0, 1, 2, 3, 4, 23])).astype(int)
        
        # Calculate sender statistics
        df['sender_txn_count'] = df.groupby('sender_id')['txn_id'].transform('count')
        df['sender_mean_amt'] = df.groupby('sender_id')['amount'].transform('mean')
        df['sender_std_amt'] = df.groupby('sender_id')['amount'].transform('std').fillna(0.0)
        df['amt_over_sender_mean'] = (df['amount'] - df['sender_mean_amt']).fillna(0.0)
        df['amt_z'] = (df['amt_over_sender_mean'] / df['sender_std_amt'].replace(0, 1)).fillna(0.0)
        
        # Encode categorical variables
        df['channel_app'] = (df['channel'] == 'app').astype(int)
        df['channel_ussd'] = (df['channel'] == 'ussd').astype(int)
        df['channel_agent'] = (df['channel'] == 'agent').astype(int)
        df['failed_flag'] = (df['status'] == 'failed').astype(int)
        
        return df
    
    def train_model(self, df: pd.DataFrame):
        """Train or retrain the model"""
        print("🧠 Training/Retraining Model...")
        
        # Prepare features and target
        X = df[self.feature_columns]
        y = df['is_fraud']
        
        # Split data for validation
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Train model
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            class_weight='balanced'
        )
        
        self.model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = self.model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"📊 Model Accuracy: {accuracy:.3f}")
        print(f"📈 Training samples: {len(X_train)}")
        print(f"🔍 Test samples: {len(X_test)}")
        
        # Log learning session
        self.learning_log.append({
            "timestamp": datetime.now().isoformat(),
            "training_samples": len(X_train),
            "test_samples": len(X_test),
            "accuracy": accuracy,
            "fraud_rate": y.mean()
        })
        
        return accuracy
    
    def save_model(self):
        """Save the trained model"""
        if self.model is not None:
            joblib.dump(self.model, self.model_path)
            print(f"💾 Model saved to {self.model_path}")
    
    def process_new_transactions(self, new_transactions: List[Dict]):
        """Process new transactions and update model"""
        print(f"🔄 Processing {len(new_transactions)} new transactions...")
        
        # Convert to DataFrame
        df = self.prepare_training_data(new_transactions)
        
        # Load existing data if available
        existing_data = self._load_existing_data()
        
        # Combine with existing data
        if existing_data is not None:
            combined_df = pd.concat([existing_data, df], ignore_index=True)
        else:
            combined_df = df
        
        print(f"📊 Total dataset size: {len(combined_df)}")
        print(f"🎯 Fraud rate: {combined_df['is_fraud'].mean():.3f}")
        
        # Train/retrain model
        accuracy = self.train_model(combined_df)
        
        # Save updated model
        self.save_model()
        
        # Save updated data
        self._save_combined_data(combined_df)
        
        return accuracy
    
    def _load_existing_data(self) -> pd.DataFrame:
        """Load existing transaction data"""
        try:
            # Look for existing CSV files
            csv_files = [f for f in os.listdir(self.data_path) if f.endswith('.csv')]
            if csv_files:
                latest_file = max(csv_files, key=lambda x: os.path.getctime(os.path.join(self.data_path, x)))
                df = pd.read_csv(os.path.join(self.data_path, latest_file))
                return self.prepare_training_data(df.to_dict('records'))
        except Exception as e:
            print(f"⚠️  Could not load existing data: {e}")
        return None
    
    def _save_combined_data(self, df: pd.DataFrame):
        """Save combined dataset"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = os.path.join(self.data_path, f"combined_dataset_{timestamp}.csv")
        df.to_csv(filename, index=False)
        print(f"💾 Combined dataset saved to {filename}")
    
    def get_learning_stats(self):
        """Get learning statistics"""
        if self.learning_log:
            latest = self.learning_log[-1]
            return {
                "total_learning_sessions": len(self.learning_log),
                "latest_accuracy": latest["accuracy"],
                "latest_training_samples": latest["training_samples"],
                "latest_fraud_rate": latest["fraud_rate"]
            }
        return {"message": "No learning sessions yet"}

# Example usage
if __name__ == "__main__":
    from transaction_generator import TransactionGenerator
    
    # Initialize components
    generator = TransactionGenerator()
    learner = ContinuousLearner()
    
    # Load existing model
    learner.load_existing_model()
    
    # Generate new transactions
    print("🎲 Generating new transactions...")
    new_transactions = generator.generate_batch(50, "normal_transactions")
    new_transactions.extend(generator.generate_batch(20, "night_transactions"))
    new_transactions.extend(generator.generate_batch(15, "high_amounts"))
    
    # Process and learn from new transactions
    accuracy = learner.process_new_transactions(new_transactions)
    
    # Show learning stats
    stats = learner.get_learning_stats()
    print(f"📈 Learning Stats: {stats}")
