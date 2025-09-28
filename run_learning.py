#!/usr/bin/env python3
"""
Quick script to run the continuous learning system
"""
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from continuous_learning_system import ContinuousLearningSystem

if __name__ == "__main__":
    print("🤖 Starting Continuous Learning Fraud Detection System")
    print("=" * 60)
    
    system = ContinuousLearningSystem()
    
    # Run continuous learning for 5 minutes
    system.start_continuous_learning(duration_minutes=5)
