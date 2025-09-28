from setuptools import setup, find_packages

setup(
    name="fraud_detector",
    version="0.1.0",
    packages=find_packages(),
    install_requires=[
        "pydantic>=2.0.0",
        "fastapi>=0.100.0",
        "pandas>=1.5.0",
        "scikit-learn>=1.0.0",
        "joblib>=1.0.0",
    ],
    python_requires=">=3.8",
)
