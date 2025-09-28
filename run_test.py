#!/usr/bin/env python3
"""
Simple test runner for fraud detection
"""
import sys
import os
import warnings

# Suppress all warnings
warnings.filterwarnings("ignore")

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import and run the test directly
from tests.test_realistic_fraud import test_five_realistic_transactions

if __name__ == "__main__":
    test_five_realistic_transactions()
