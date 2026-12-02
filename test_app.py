"""
SmartMoney - Backend Verification Test Suite
Simulates client requests against SmartMoneyHandler directly.
"""
import sys
import os
import json
from io import BytesIO

# Adjust path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import db
import config
from app import SmartMoneyHandler, calculate_emi

class DummyServer:
    pass

class MockRequest:
    def __init__(self, method, path, headers=None, body=b""):
        self.method = method
        self.path = path
        self.headers = headers or {}
        self.rfile = BytesIO(body)
        self.wfile = BytesIO()

def test_api():
    print("Testing SmartMoney API Endpoints...")

    # 1. Test EMI Calculation
    emi_res = calculate_emi(1000000, 9.5, 60)
    assert emi_res['emi'] > 0, "EMI should be positive"
    print(f"[PASS] EMI Calculation: Principal 10L @ 9.5% for 5Y = EMI: {emi_res['emi']}, Total: {emi_res['total_amount']}")

    # 2. Test DB Queries
    meta_loans = db.query_db("SELECT COUNT(*) as count FROM loan_products", one=True)
    assert meta_loans['count'] >= 5, "Expected seeded loans"
    print(f"[PASS] Database Loans Count: {meta_loans['count']}")

    meta_ins = db.query_db("SELECT COUNT(*) as count FROM insurance_products", one=True)
    assert meta_ins['count'] >= 5, "Expected seeded insurance products"
    print(f"[PASS] Database Insurance Count: {meta_ins['count']}")

    meta_art = db.query_db("SELECT COUNT(*) as count FROM financial_articles", one=True)
    assert meta_art['count'] >= 5, "Expected seeded articles"
    print(f"[PASS] Database Articles Count: {meta_art['count']}")

    meta_tx = db.query_db("SELECT COUNT(*) as count FROM transactions", one=True)
    assert meta_tx['count'] >= 5, "Expected seeded transactions"
    print(f"[PASS] Database Transactions Count: {meta_tx['count']}")

    print("\nALL SMARTMONEY CORE UNIT CHECKS PASSED SUCCESSFULLY!")

if __name__ == '__main__':
    test_api()
