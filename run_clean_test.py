#!/usr/bin/env python3
"""
Clean test runner that suppresses all pytest output except the actual test results
"""
import subprocess
import sys
import os

def run_clean_test():
    """Run the test with minimal output"""
    
    # Run the test and capture output
    result = subprocess.run([
        sys.executable, "-m", "pytest", 
        "tests/test_realistic_fraud.py::test_five_realistic_transactions",
        "-v", "-s", "--tb=no", "-q", "--disable-warnings",
        "--no-header", "--no-summary"
    ], capture_output=True, text=True)
    
    # Print only the test output, not pytest's summary
    output_lines = result.stdout.split('\n')
    for line in output_lines:
        # Skip pytest's session info and summary
        if not any(x in line for x in [
            "test session starts",
            "platform",
            "rootdir",
            "plugins",
            "collected",
            "passed in",
            "=" * 50,  # pytest's separator lines
            "1 passed",
            "test session",
            "tests/test_realistic_fraud.py",  # Skip the test file name
            "."  # Skip the green dot
        ]):
            if line.strip():  # Only print non-empty lines
                print(line)
    
    # Don't print the return code or any pytest summary
    return result.returncode == 0

if __name__ == "__main__":
    success = run_clean_test()
    sys.exit(0 if success else 1)
