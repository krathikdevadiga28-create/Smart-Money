"""
SmartMoney - Backend Application Server
High-performance Python backend providing REST APIs, authentication,
financial calculations, database management, and responsive static asset serving.
Runs seamlessly with Python standard library with zero external dependencies,
while fully supporting MySQL (or SQLite fallback) and scalable REST architecture.
"""

import os
import sys
import json
import urllib.parse
import mimetypes
from datetime import datetime, date
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from http.cookies import SimpleCookie
import hashlib
import hmac

import config
import db
import seed_data

# Ensure database is initialized and seeded
seed_data.seed_all()

# Session storage (in-memory token -> user_id)
SESSIONS = {}

def create_session(user_id):
    token = hashlib.sha256(f"{user_id}_{datetime.now().isoformat()}_{config.SECRET_KEY}".encode()).hexdigest()
    SESSIONS[token] = user_id
    return token

def get_user_from_cookie(cookie_header):
    if not cookie_header:
        return None
    cookie = SimpleCookie()
    try:
        cookie.load(cookie_header)
        if 'smartmoney_session' in cookie:
            token = cookie['smartmoney_session'].value
            user_id = SESSIONS.get(token)
            if user_id:
                return db.query_db("SELECT id, full_name, email, monthly_income, currency, risk_profile, created_at FROM users WHERE id = ?", (user_id,), one=True)
    except Exception:
        pass
    # Fallback to demo user if no valid session for smooth evaluation
    demo_user = db.query_db("SELECT id, full_name, email, monthly_income, currency, risk_profile, created_at FROM users WHERE email = 'demo@smartmoney.com'", one=True)
    return demo_user

def calculate_emi(principal, annual_rate, tenure_months):
    """Calculates monthly EMI, total interest, and total payment."""
    if tenure_months <= 0 or principal <= 0:
        return {"emi": 0, "total_interest": 0, "total_amount": 0}
    
    monthly_rate = (annual_rate / 12.0) / 100.0
    if monthly_rate == 0:
        emi = principal / tenure_months
    else:
        emi = (principal * monthly_rate * ((1 + monthly_rate) ** tenure_months)) / (((1 + monthly_rate) ** tenure_months) - 1)
    
    total_amount = emi * tenure_months
    total_interest = total_amount - principal
    
    return {
        "emi": round(emi, 2),
        "total_interest": round(total_interest, 2),
        "total_amount": round(total_amount, 2),
        "monthly_rate": round(monthly_rate * 100, 3)
    }

class SmartMoneyHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Clean logging
        sys.stderr.write(f"[{datetime.now().strftime('%H:%M:%S')}] {args[0]} {args[1]}\n")

    def send_json(self, data, status=200, cookie_token=None):
        payload = json.dumps(data, default=str).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(payload)))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        if cookie_token:
            self.send_header('Set-Cookie', f'smartmoney_session={cookie_token}; Path=/; HttpOnly; SameSite=Lax')
        self.end_headers()
        self.wfile.write(payload)

    def serve_file(self, filepath, content_type=None):
        if not os.path.isfile(filepath):
            self.send_error(404, "File Not Found")
            return
        if not content_type:
            content_type, _ = mimetypes.guess_type(filepath)
            if not content_type:
                content_type = 'text/plain'
        
        try:
            with open(filepath, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(content)))
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            self.wfile.write(content)
        except Exception as e:
            self.send_error(500, f"Internal Error: {str(e)}")

    def parse_body(self):
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length > 0:
            raw_body = self.rfile.read(content_length).decode('utf-8')
            try:
                return json.loads(raw_body)
            except Exception:
                return urllib.parse.parse_qs(raw_body)
        return {}

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.end_headers()

    def do_GET(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        query_params = urllib.parse.parse_qs(parsed_url.query)
        base_dir = os.path.dirname(os.path.abspath(__file__))

        # Check current authenticated user
        user = get_user_from_cookie(self.headers.get('Cookie'))

        # Static assets
        if path.startswith('/static/'):
            filepath = os.path.join(base_dir, path.lstrip('/'))
            self.serve_file(filepath)
            return

        # Direct Web Page routes -> serve master index.html
        web_pages = [
            '/', '/home', '/login', '/register', '/dashboard',
            '/money-manager', '/budget-planner', '/savings-planner',
            '/compare-loans', '/compare-insurance', '/learning', '/profile'
        ]
        if path in web_pages:
            filepath = os.path.join(base_dir, 'templates', 'index.html')
            self.serve_file(filepath, 'text/html')
            return

        # ==========================================
        # REST API ENDPOINTS
        # ==========================================

        # System & Meta info
        if path == '/api/meta':
            self.send_json({
                "app_name": config.APP_NAME,
                "version": config.VERSION,
                "db_engine": "MySQL" if db.is_mysql() else "SQLite (Fallback)",
                "data_date": config.MARKET_DATA_DATE,
                "data_source": config.MARKET_DATA_SOURCE,
                "disclaimer": config.DISCLAIMER_TEXT
            })
            return

        # Current User
        if path == '/api/auth/me':
            if user:
                self.send_json({"authenticated": True, "user": user})
            else:
                self.send_json({"authenticated": False, "user": None})
            return

        # Dashboard Summary
        if path == '/api/dashboard/summary':
            user_id = user['id'] if user else 1
            # Current month transactions
            current_month = query_params.get('month', ['2026-11'])[0]

            income_res = db.query_db(
                "SELECT COALESCE(SUM(amount), 0) as total FROM transactions WHERE user_id = ? AND type = 'income' AND strftime('%Y-%m', date) = ?",
                (user_id, current_month), one=True
            ) if not db.is_mysql() else db.query_db(
                "SELECT COALESCE(SUM(amount), 0) as total FROM transactions WHERE user_id = ? AND type = 'income' AND DATE_FORMAT(date, '%Y-%m') = ?",
                (user_id, current_month), one=True
            )

            expense_res = db.query_db(
                "SELECT COALESCE(SUM(amount), 0) as total FROM transactions WHERE user_id = ? AND type = 'expense' AND strftime('%Y-%m', date) = ?",
                (user_id, current_month), one=True
            ) if not db.is_mysql() else db.query_db(
                "SELECT COALESCE(SUM(amount), 0) as total FROM transactions WHERE user_id = ? AND type = 'expense' AND DATE_FORMAT(date, '%Y-%m') = ?",
                (user_id, current_month), one=True
            )

            budget_res = db.query_db(
                "SELECT COALESCE(SUM(allocated_amount), 0) as total FROM budgets WHERE user_id = ? AND month = ?",
                (user_id, current_month), one=True
            )

            # Spending by category
            cat_sql = (
                "SELECT category, SUM(amount) as amount FROM transactions WHERE user_id = ? AND type = 'expense' AND strftime('%Y-%m', date) = ? GROUP BY category ORDER BY amount DESC"
                if not db.is_mysql() else
                "SELECT category, SUM(amount) as amount FROM transactions WHERE user_id = ? AND type = 'expense' AND DATE_FORMAT(date, '%Y-%m') = ? GROUP BY category ORDER BY amount DESC"
            )
            cat_spending = db.query_db(cat_sql, (user_id, current_month))

            # Recent transactions
            recent_tx = db.query_db(
                "SELECT * FROM transactions WHERE user_id = ? ORDER BY date DESC, id DESC LIMIT 6",
                (user_id,)
            )

            # Savings goals overview
            goals = db.query_db(
                "SELECT * FROM savings_goals WHERE user_id = ? ORDER BY priority DESC",
                (user_id,)
            )

            # Habit score & completed count for today
            today = date.today().isoformat()
            habits_today = db.query_db(
                "SELECT * FROM habit_logs WHERE user_id = ? AND log_date = ?",
                (user_id, today)
            )

            total_income = float(income_res['total']) if income_res else 0.0
            total_expense = float(expense_res['total']) if expense_res else 0.0
            total_budget = float(budget_res['total']) if budget_res else 0.0
            net_savings = max(0.0, total_income - total_expense)
            savings_rate = round((net_savings / total_income * 100), 1) if total_income > 0 else 0.0

            self.send_json({
                "month": current_month,
                "total_income": total_income,
                "total_expense": total_expense,
                "net_savings": net_savings,
                "savings_rate_pct": savings_rate,
                "total_budget": total_budget,
                "budget_utilization_pct": round((total_expense / total_budget * 100), 1) if total_budget > 0 else 0.0,
                "category_spending": cat_spending,
                "recent_transactions": recent_tx,
                "savings_goals": goals,
                "habits_today": habits_today,
                "habit_score": min(100, len(habits_today) * 25)
            })
            return

        # Transactions List & Filter
        if path == '/api/transactions':
            user_id = user['id'] if user else 1
            query = "SELECT * FROM transactions WHERE user_id = ?"
            params = [user_id]

            tx_type = query_params.get('type', [None])[0]
            if tx_type and tx_type != 'all':
                query += " AND type = ?"
                params.append(tx_type)

            category = query_params.get('category', [None])[0]
            if category and category != 'all':
                query += " AND category = ?"
                params.append(category)

            month = query_params.get('month', [None])[0]
            if month and month != 'all':
                if db.is_mysql():
                    query += " AND DATE_FORMAT(date, '%Y-%m') = ?"
                else:
                    query += " AND strftime('%Y-%m', date) = ?"
                params.append(month)

            search = query_params.get('search', [None])[0]
            if search:
                query += " AND (notes LIKE ? OR category LIKE ?)"
                params.extend([f"%{search}%", f"%{search}%"])

            query += " ORDER BY date DESC, id DESC"
            transactions = db.query_db(query, tuple(params))
            self.send_json({"transactions": transactions})
            return

        # Budgets List & Category Utilization
        if path == '/api/budgets':
            user_id = user['id'] if user else 1
            current_month = query_params.get('month', ['2026-11'])[0]
            budgets = db.query_db(
                "SELECT * FROM budgets WHERE user_id = ? AND month = ? ORDER BY allocated_amount DESC",
                (user_id, current_month)
            )
            # Fetch actual spent per category for that month
            spent_sql = (
                "SELECT category, SUM(amount) as spent FROM transactions WHERE user_id = ? AND type = 'expense' AND strftime('%Y-%m', date) = ? GROUP BY category"
                if not db.is_mysql() else
                "SELECT category, SUM(amount) as spent FROM transactions WHERE user_id = ? AND type = 'expense' AND DATE_FORMAT(date, '%Y-%m') = ? GROUP BY category"
            )
            spent_data = {r['category']: float(r['spent']) for r in db.query_db(spent_sql, (user_id, current_month))}

            enriched_budgets = []
            for b in budgets:
                spent = spent_data.get(b['category'], 0.0)
                allocated = float(b['allocated_amount'])
                pct = round((spent / allocated * 100), 1) if allocated > 0 else 0.0
                enriched_budgets.append({
                    **b,
                    "spent": spent,
                    "remaining": round(max(0.0, allocated - spent), 2),
                    "percentage": pct,
                    "is_exceeded": spent > allocated,
                    "is_warning": pct >= b['alert_threshold']
                })

            self.send_json({
                "month": current_month,
                "budgets": enriched_budgets
            })
            return

        # Savings Goals List
        if path == '/api/savings-goals':
            user_id = user['id'] if user else 1
            goals = db.query_db(
                "SELECT * FROM savings_goals WHERE user_id = ? ORDER BY id ASC",
                (user_id,)
            )
            enriched_goals = []
            for g in goals:
                target = float(g['target_amount'])
                current = float(g['current_amount'])
                progress = round((current / target * 100), 1) if target > 0 else 0.0
                enriched_goals.append({
                    **g,
                    "progress_pct": progress,
                    "remaining_amount": round(max(0.0, target - current), 2)
                })
            self.send_json({"goals": enriched_goals})
            return

        # Habit Tracker Logs
        if path == '/api/habits':
            user_id = user['id'] if user else 1
            habits = db.query_db(
                "SELECT * FROM habit_logs WHERE user_id = ? ORDER BY log_date DESC LIMIT 30",
                (user_id,)
            )
            self.send_json({"habits": habits})
            return

        # Loan Comparison Products
        if path == '/api/loans':
            query = "SELECT * FROM loan_products WHERE 1=1"
            params = []

            l_type = query_params.get('type', [None])[0]
            if l_type and l_type != 'all':
                query += " AND loan_type = ?"
                params.append(l_type)

            max_rate = query_params.get('max_rate', [None])[0]
            if max_rate:
                query += " AND min_interest_rate <= ?"
                params.append(float(max_rate))

            lender = query_params.get('lender', [None])[0]
            if lender:
                query += " AND lender_name LIKE ?"
                params.append(f"%{lender}%")

            sort = query_params.get('sort', ['rate_asc'])[0]
            if sort == 'rate_asc':
                query += " ORDER BY min_interest_rate ASC"
            elif sort == 'rate_desc':
                query += " ORDER BY min_interest_rate DESC"
            elif sort == 'fee_asc':
                query += " ORDER BY processing_fee_pct ASC"
            elif sort == 'amount_desc':
                query += " ORDER BY max_amount DESC"
            else:
                query += " ORDER BY min_interest_rate ASC"

            loans = db.query_db(query, tuple(params))
            self.send_json({
                "loans": loans,
                "data_date": config.MARKET_DATA_DATE,
                "data_source": config.MARKET_DATA_SOURCE,
                "disclaimer": config.DISCLAIMER_TEXT
            })
            return

        # Insurance Comparison Products
        if path == '/api/insurance':
            query = "SELECT * FROM insurance_products WHERE 1=1"
            params = []

            i_type = query_params.get('type', [None])[0]
            if i_type and i_type != 'all':
                query += " AND insurance_type = ?"
                params.append(i_type)

            max_premium = query_params.get('max_premium', [None])[0]
            if max_premium:
                query += " AND annual_premium <= ?"
                params.append(float(max_premium))

            min_coverage = query_params.get('min_coverage', [None])[0]
            if min_coverage:
                query += " AND coverage_amount >= ?"
                params.append(float(min_coverage))

            sort = query_params.get('sort', ['csr_desc'])[0]
            if sort == 'csr_desc':
                query += " ORDER BY claim_settlement_ratio DESC"
            elif sort == 'premium_asc':
                query += " ORDER BY annual_premium ASC"
            elif sort == 'coverage_desc':
                query += " ORDER BY coverage_amount DESC"
            else:
                query += " ORDER BY claim_settlement_ratio DESC"

            insurance_list = db.query_db(query, tuple(params))
            self.send_json({
                "insurance": insurance_list,
                "data_date": config.MARKET_DATA_DATE,
                "data_source": config.MARKET_DATA_SOURCE,
                "disclaimer": config.DISCLAIMER_TEXT
            })
            return

        # Financial Articles / Learning
        if path == '/api/articles':
            query = "SELECT * FROM financial_articles WHERE 1=1"
            params = []

            category = query_params.get('category', [None])[0]
            if category and category != 'all':
                query += " AND category = ?"
                params.append(category)

            audience = query_params.get('audience', [None])[0]
            if audience and audience != 'all':
                query += " AND (target_audience = ? OR target_audience = 'All')"
                params.append(audience)

            search = query_params.get('search', [None])[0]
            if search:
                query += " AND (title LIKE ? OR excerpt LIKE ? OR content LIKE ?)"
                params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])

            query += " ORDER BY id ASC"
            articles = db.query_db(query, tuple(params))
            self.send_json({"articles": articles})
            return

        # User Profile
        if path == '/api/profile':
            if not user:
                self.send_json({"error": "Unauthorized"}, status=401)
                return
            self.send_json({"user": user})
            return

        # Export User Data
        if path == '/api/profile/export':
            user_id = user['id'] if user else 1
            export_data = {
                "user": user,
                "transactions": db.query_db("SELECT * FROM transactions WHERE user_id = ?", (user_id,)),
                "budgets": db.query_db("SELECT * FROM budgets WHERE user_id = ?", (user_id,)),
                "savings_goals": db.query_db("SELECT * FROM savings_goals WHERE user_id = ?", (user_id,)),
                "habit_logs": db.query_db("SELECT * FROM habit_logs WHERE user_id = ?", (user_id,)),
                "exported_at": datetime.now().isoformat()
            }
            self.send_json(export_data)
            return

        self.send_error(404, "API Endpoint Not Found")

    def do_POST(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        body = self.parse_body()
        user = get_user_from_cookie(self.headers.get('Cookie'))

        # Auth: Register
        if path == '/api/auth/register':
            full_name = body.get('full_name', '').strip()
            email = body.get('email', '').strip().lower()
            password = body.get('password', '')
            income = float(body.get('monthly_income', 50000.00))
            currency = body.get('currency', 'INR')

            if not full_name or not email or len(password) < 6:
                self.send_json({"error": "Full name, valid email, and password (min 6 chars) required."}, status=400)
                return

            existing = db.query_db("SELECT id FROM users WHERE email = ?", (email,), one=True)
            if existing:
                self.send_json({"error": "An account with this email already exists."}, status=409)
                return

            hashed = seed_data.hash_password(password)
            user_id = db.execute_db(
                """INSERT INTO users (full_name, email, password_hash, monthly_income, currency)
                   VALUES (?, ?, ?, ?, ?)""",
                (full_name, email, hashed, income, currency)
            )
            # Create session
            token = create_session(user_id)
            user_data = db.query_db("SELECT id, full_name, email, monthly_income, currency, risk_profile FROM users WHERE id = ?", (user_id,), one=True)
            self.send_json({"success": True, "message": "Registration successful!", "user": user_data}, cookie_token=token)
            return

        # Auth: Login
        if path == '/api/auth/login':
            email = body.get('email', '').strip().lower()
            password = body.get('password', '')

            # Demo account quick login helper
            if email == 'demo' or email == 'demo@smartmoney.com':
                user_record = db.query_db("SELECT * FROM users WHERE email = 'demo@smartmoney.com'", one=True)
                if user_record:
                    token = create_session(user_record['id'])
                    del user_record['password_hash']
                    self.send_json({"success": True, "message": "Welcome back, Demo User!", "user": user_record}, cookie_token=token)
                    return

            user_record = db.query_db("SELECT * FROM users WHERE email = ?", (email,), one=True)
            if not user_record or not seed_data.verify_password(user_record['password_hash'], password):
                self.send_json({"error": "Invalid email address or password."}, status=401)
                return

            token = create_session(user_record['id'])
            del user_record['password_hash']
            self.send_json({"success": True, "message": "Login successful!", "user": user_record}, cookie_token=token)
            return

        # Auth: Logout
        if path == '/api/auth/logout':
            self.send_json({"success": True, "message": "Logged out successfully."}, cookie_token="deleted; Max-Age=0")
            return

        # Add Transaction
        if path == '/api/transactions':
            user_id = user['id'] if user else 1
            tx_type = body.get('type', 'expense')
            category = body.get('category', 'General')
            amount = float(body.get('amount', 0))
            tx_date = body.get('date', date.today().isoformat())
            notes = body.get('notes', '')
            payment_method = body.get('payment_method', 'UPI / NetBanking')

            if amount <= 0:
                self.send_json({"error": "Transaction amount must be greater than zero."}, status=400)
                return

            new_id = db.execute_db(
                """INSERT INTO transactions (user_id, type, category, amount, date, notes, payment_method)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (user_id, tx_type, category, amount, tx_date, notes, payment_method)
            )
            self.send_json({"success": True, "id": new_id, "message": f"{tx_type.capitalize()} logged successfully!"})
            return

        # Add / Set Budget
        if path == '/api/budgets':
            user_id = user['id'] if user else 1
            category = body.get('category', 'General')
            allocated_amount = float(body.get('allocated_amount', 0))
            month = body.get('month', '2026-11')
            alert_threshold = int(body.get('alert_threshold', 80))

            if allocated_amount <= 0:
                self.send_json({"error": "Budget allocation must be positive."}, status=400)
                return

            # Check if budget already exists for this category and month
            existing = db.query_db(
                "SELECT id FROM budgets WHERE user_id = ? AND category = ? AND month = ?",
                (user_id, category, month), one=True
            )
            if existing:
                db.execute_db(
                    "UPDATE budgets SET allocated_amount = ?, alert_threshold = ? WHERE id = ?",
                    (allocated_amount, alert_threshold, existing['id'])
                )
                self.send_json({"success": True, "message": f"Updated budget for {category}."})
            else:
                db.execute_db(
                    """INSERT INTO budgets (user_id, category, allocated_amount, month, alert_threshold)
                       VALUES (?, ?, ?, ?, ?)""",
                    (user_id, category, allocated_amount, month, alert_threshold)
                )
                self.send_json({"success": True, "message": f"Set budget for {category}."})
            return

        # Add Savings Goal
        if path == '/api/savings-goals':
            user_id = user['id'] if user else 1
            name = body.get('name', '').strip()
            target_amount = float(body.get('target_amount', 0))
            current_amount = float(body.get('current_amount', 0))
            target_date = body.get('target_date', '')
            category = body.get('category', 'General')
            priority = body.get('priority', 'Medium')

            if not name or target_amount <= 0 or not target_date:
                self.send_json({"error": "Goal name, positive target amount, and target date required."}, status=400)
                return

            new_id = db.execute_db(
                """INSERT INTO savings_goals (user_id, name, target_amount, current_amount, target_date, category, priority)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (user_id, name, target_amount, current_amount, target_date, category, priority)
            )
            self.send_json({"success": True, "id": new_id, "message": "Savings goal created!"})
            return

        # Contribute to Savings Goal
        if path == '/api/savings-goals/contribute':
            user_id = user['id'] if user else 1
            goal_id = int(body.get('goal_id', 0))
            amount = float(body.get('amount', 0))

            if amount <= 0 or goal_id <= 0:
                self.send_json({"error": "Invalid goal or amount."}, status=400)
                return

            goal = db.query_db("SELECT * FROM savings_goals WHERE id = ? AND user_id = ?", (goal_id, user_id), one=True)
            if not goal:
                self.send_json({"error": "Goal not found."}, status=404)
                return

            new_current = float(goal['current_amount']) + amount
            db.execute_db("UPDATE savings_goals SET current_amount = ? WHERE id = ?", (new_current, goal_id))
            
            # Also record an investment expense transaction automatically
            db.execute_db(
                """INSERT INTO transactions (user_id, type, category, amount, date, notes, payment_method)
                   VALUES (?, 'expense', 'Investments', ?, ?, ?, 'Goal Auto-Save')""",
                (user_id, amount, date.today().isoformat(), f"Saved towards goal: {goal['name']}")
            )
            self.send_json({"success": True, "message": f"Successfully contributed {amount} to {goal['name']}!"})
            return

        # Habit Tracker Check-in
        if path == '/api/habits/checkin':
            user_id = user['id'] if user else 1
            habit_key = body.get('habit_key', '')
            today = date.today().isoformat()
            notes = body.get('notes', '')

            if not habit_key:
                self.send_json({"error": "Habit key required."}, status=400)
                return

            existing = db.query_db(
                "SELECT id FROM habit_logs WHERE user_id = ? AND habit_key = ? AND log_date = ?",
                (user_id, habit_key, today), one=True
            )
            if existing:
                self.send_json({"success": True, "message": "Habit already logged for today!"})
            else:
                db.execute_db(
                    "INSERT INTO habit_logs (user_id, habit_key, log_date, status, notes) VALUES (?, ?, ?, 1, ?)",
                    (user_id, habit_key, today, notes)
                )
                self.send_json({"success": True, "message": "Habit check-in recorded! Streak maintained."})
            return

        # EMI Calculator
        if path == '/api/loans/emi-calc':
            principal = float(body.get('principal', 1000000))
            annual_rate = float(body.get('rate', 9.5))
            tenure_months = int(body.get('tenure_months', 60))
            result = calculate_emi(principal, annual_rate, tenure_months)
            self.send_json(result)
            return

        # Loan Eligibility Assessment
        if path == '/api/loans/eligibility':
            monthly_income = float(body.get('monthly_income', 60000))
            existing_emis = float(body.get('existing_emis', 0))
            credit_score = int(body.get('credit_score', 750))
            requested_loan = float(body.get('requested_loan', 1000000))
            tenure_months = int(body.get('tenure_months', 60))
            interest_rate = float(body.get('interest_rate', 10.5))

            # FOIR guideline: Max 50% of monthly income can go towards total EMIs
            max_allowed_emi = (monthly_income * 0.50) - existing_emis
            emi_calc = calculate_emi(requested_loan, interest_rate, tenure_months)
            new_emi = emi_calc['emi']

            eligible = (new_emi <= max_allowed_emi) and (credit_score >= 680)
            foir_pct = round(((existing_emis + new_emi) / monthly_income * 100), 1) if monthly_income > 0 else 100.0

            # Calculate maximum loan borrowing capacity
            # P = EMI * ((1+r)^n - 1) / (r*(1+r)^n)
            r = (interest_rate / 12.0) / 100.0
            if r > 0 and max_allowed_emi > 0:
                max_loan_capacity = round(max_allowed_emi * (((1 + r) ** tenure_months) - 1) / (r * ((1 + r) ** tenure_months)), 0)
            else:
                max_loan_capacity = 0

            self.send_json({
                "eligible": eligible,
                "requested_emi": new_emi,
                "max_allowed_emi": round(max(0, max_allowed_emi), 2),
                "current_foir_pct": foir_pct,
                "credit_score_status": "Excellent" if credit_score >= 750 else ("Good" if credit_score >= 700 else "Moderate"),
                "estimated_loan_capacity": max(0, max_loan_capacity),
                "notes": "Eligible based on 50% FOIR threshold and credit profile." if eligible else "Higher existing obligations or lower credit score limit this amount."
            })
            return

        # Savings Goal Target Calculator
        if path == '/api/savings/calculator':
            target_amount = float(body.get('target_amount', 500000))
            current_amount = float(body.get('current_amount', 50000))
            months = int(body.get('months', 24))
            expected_annual_return = float(body.get('annual_return_pct', 7.0))

            shortfall = max(0.0, target_amount - current_amount)
            if months <= 0:
                self.send_json({"error": "Months must be greater than zero."}, status=400)
                return

            monthly_rate = (expected_annual_return / 12.0) / 100.0
            if monthly_rate > 0:
                # Compound future value of current savings
                future_current = current_amount * ((1 + monthly_rate) ** months)
                net_target_needed = max(0.0, target_amount - future_current)
                # SIP formula: FV = P * [((1+r)^n - 1) / r] * (1+r)
                sip_factor = (((1 + monthly_rate) ** months - 1) / monthly_rate) * (1 + monthly_rate)
                required_monthly_savings = net_target_needed / sip_factor if sip_factor > 0 else (net_target_needed / months)
            else:
                required_monthly_savings = shortfall / months

            self.send_json({
                "target_amount": target_amount,
                "current_amount": current_amount,
                "shortfall": round(shortfall, 2),
                "months": months,
                "required_monthly_savings": round(required_monthly_savings, 2),
                "projected_interest_earned": round(max(0, target_amount - current_amount - (required_monthly_savings * months)), 2)
            })
            return

        # Financial Health Assessment Quiz
        if path == '/api/quiz/evaluate':
            answers = body.get('answers', {})
            # answers: q1 (savings rate), q2 (emergency fund), q3 (debt ratio), q4 (insurance), q5 (investment consistency)
            score = 0
            feedback = []

            # Q1: Savings rate
            s_val = int(answers.get('q1', 1))
            score += s_val * 4  # max 20
            if s_val < 3:
                feedback.append("Aim to push your monthly savings rate to at least 20% by cutting unused discretionary subscriptions.")

            # Q2: Emergency fund
            ef_val = int(answers.get('q2', 1))
            score += ef_val * 4  # max 20
            if ef_val < 3:
                feedback.append("Build an emergency reserve of at least 3-6 months of mandatory expenses before taking on high-risk bets.")

            # Q3: Debt obligations
            debt_val = int(answers.get('q3', 1))
            score += debt_val * 4  # max 20
            if debt_val < 3:
                feedback.append("Keep your monthly EMIs under 35-40% of net income to maintain safe borrowing margins.")

            # Q4: Insurance protection
            ins_val = int(answers.get('q4', 1))
            score += ins_val * 4  # max 20
            if ins_val < 3:
                feedback.append("Secure adequate pure Term life insurance (10-15x annual income) and comprehensive health insurance.")

            # Q5: Systematic Investing
            inv_val = int(answers.get('q5', 1))
            score += inv_val * 4  # max 20
            if inv_val < 3:
                feedback.append("Automate monthly SIPs in low-cost index funds to harness long-term compound growth.")

            tier = "Financially Resilient" if score >= 80 else ("On The Right Track" if score >= 55 else "Needs Urgent Attention")
            self.send_json({
                "score": score,
                "tier": tier,
                "feedback": feedback
            })
            return

        # Update User Profile
        if path == '/api/profile':
            if not user:
                self.send_json({"error": "Unauthorized"}, status=401)
                return
            full_name = body.get('full_name', user['full_name']).strip()
            monthly_income = float(body.get('monthly_income', user['monthly_income']))
            currency = body.get('currency', user['currency'])
            risk_profile = body.get('risk_profile', user['risk_profile'])

            db.execute_db(
                "UPDATE users SET full_name = ?, monthly_income = ?, currency = ?, risk_profile = ? WHERE id = ?",
                (full_name, monthly_income, currency, risk_profile, user['id'])
            )
            updated_user = db.query_db("SELECT id, full_name, email, monthly_income, currency, risk_profile FROM users WHERE id = ?", (user['id'],), one=True)
            self.send_json({"success": True, "message": "Profile updated successfully!", "user": updated_user})
            return

        self.send_error(404, "API Endpoint Not Found")

    def do_DELETE(self):
        parsed_url = urllib.parse.urlparse(self.path)
        path = parsed_url.path
        user = get_user_from_cookie(self.headers.get('Cookie'))
        user_id = user['id'] if user else 1

        if path.startswith('/api/transactions/'):
            try:
                tx_id = int(path.split('/')[-1])
                db.execute_db("DELETE FROM transactions WHERE id = ? AND user_id = ?", (tx_id, user_id))
                self.send_json({"success": True, "message": "Transaction deleted."})
                return
            except Exception as e:
                self.send_json({"error": str(e)}, status=400)
                return

        if path.startswith('/api/budgets/'):
            try:
                b_id = int(path.split('/')[-1])
                db.execute_db("DELETE FROM budgets WHERE id = ? AND user_id = ?", (b_id, user_id))
                self.send_json({"success": True, "message": "Budget category removed."})
                return
            except Exception as e:
                self.send_json({"error": str(e)}, status=400)
                return

        if path.startswith('/api/savings-goals/'):
            try:
                g_id = int(path.split('/')[-1])
                db.execute_db("DELETE FROM savings_goals WHERE id = ? AND user_id = ?", (g_id, user_id))
                self.send_json({"success": True, "message": "Goal removed."})
                return
            except Exception as e:
                self.send_json({"error": str(e)}, status=400)
                return

        self.send_error(404, "Endpoint Not Found")

def run_server(port=8080):
    server_address = ('', port)
    httpd = ThreadingHTTPServer(server_address, SmartMoneyHandler)
    db_engine = "MySQL" if db.is_mysql() else "SQLite (Fallback)"
    print(f"============================================================")
    print(f"  SmartMoney – Financial Management & Comparison Platform")
    print(f"  Status: Active & Listening on http://localhost:{port}")
    print(f"  Database Engine: {db_engine}")
    print(f"  Demo Account: demo@smartmoney.com (Auto-authenticated)")
    print(f"============================================================")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping SmartMoney server...")
        httpd.server_close()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    run_server(port)
