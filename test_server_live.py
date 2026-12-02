"""
SmartMoney - Live HTTP Server Integration Test
Starts server on a test port, fires HTTP GET and POST requests, verifies status 200 and JSON structure.
"""
import threading
import urllib.request
import urllib.error
import json
import time
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from app import run_server
from http.server import ThreadingHTTPServer
from app import SmartMoneyHandler

def run_test():
    test_port = 8899
    server = ThreadingHTTPServer(('127.0.0.1', test_port), SmartMoneyHandler)
    server_thread = threading.Thread(target=server.serve_forever, daemon=True)
    server_thread.start()
    time.sleep(1)

    base_url = f"http://127.0.0.1:{test_port}"
    print(f"Testing server on {base_url}...")

    # 1. Test /api/meta
    with urllib.request.urlopen(f"{base_url}/api/meta") as response:
        assert response.status == 200
        data = json.loads(response.read().decode('utf-8'))
        assert data['app_name'] == 'SmartMoney'
        print("[PASS] GET /api/meta:", data['app_name'], "-", data['db_engine'])

    # 2. Test /api/dashboard/summary
    with urllib.request.urlopen(f"{base_url}/api/dashboard/summary") as response:
        assert response.status == 200
        data = json.loads(response.read().decode('utf-8'))
        assert 'total_income' in data
        assert 'total_expense' in data
        print(f"[PASS] GET /api/dashboard/summary: Income={data['total_income']}, Expense={data['total_expense']}, Net={data['net_savings']}")

    # 3. Test /api/loans
    with urllib.request.urlopen(f"{base_url}/api/loans") as response:
        assert response.status == 200
        data = json.loads(response.read().decode('utf-8'))
        assert len(data['loans']) > 0
        print(f"[PASS] GET /api/loans: Retrieved {len(data['loans'])} loans")

    # 4. Test /api/insurance
    with urllib.request.urlopen(f"{base_url}/api/insurance") as response:
        assert response.status == 200
        data = json.loads(response.read().decode('utf-8'))
        assert len(data['insurance']) > 0
        print(f"[PASS] GET /api/insurance: Retrieved {len(data['insurance'])} insurance plans")

    # 5. Test POST /api/loans/emi-calc
    req = urllib.request.Request(
        f"{base_url}/api/loans/emi-calc",
        data=json.dumps({"principal": 1000000, "rate": 9.5, "tenure_months": 60}).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req) as response:
        assert response.status == 200
        data = json.loads(response.read().decode('utf-8'))
        assert data['emi'] > 0
        print(f"[PASS] POST /api/loans/emi-calc: EMI={data['emi']}")

    # 6. Test GET / (HTML template)
    with urllib.request.urlopen(f"{base_url}/") as response:
        assert response.status == 200
        content = response.read().decode('utf-8')
        assert "SmartMoney" in content
        assert "Personal Money Management" in content
        print(f"[PASS] GET / (Master Template): {len(content)} bytes served successfully")

    server.shutdown()
    print("\nALL LIVE SERVER TESTS COMPLETED SUCCESSFULLY!")

if __name__ == '__main__':
    run_test()
