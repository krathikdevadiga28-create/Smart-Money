# SmartMoney – Financial Management & Comparison Platform

A modern, responsive, and beginner-friendly fintech web application designed to help individuals and families improve money management habits and compare loans and insurance products with complete transparency.

---

## 🌟 Key Highlights & Features

### 1. 💰 Personal Money Management
- **Daily Transaction Tracker**: Real-time logging of income and expense transactions with category badges, payment mode, search, and CSV export.
- **Monthly 50/30/20 Budget Planner**: Visual category budgets with real-time threshold progress indicators (Warning at 80%, Danger alert at 100%).
- **Savings & Goals Planner**: Goal milestone tracker with progress bars, direct contribution logging, and an interactive **Compound Interest / SIP Target Calculator**.
- **Spending Category Analysis**: Interactive Donut Chart breaking down expenses by category.
- **Financial Habit Tracker**: Daily positive money micro-habits with active streak counting and habit score (out of 100).

### 2. 🏦 Finance & Loan Comparison
- Compare **Personal, Home, Education, Auto/Car, and Business loans** from top lenders.
- Displays interest rates (fixed/floating), processing fees, loan amount bounds, and repayment tenures.
- **Interactive Loan EMI Calculator**: Dynamic sliders for loan principal, interest rate, and tenure with complete monthly EMI and interest breakdown.
- **Borrowing Capacity & FOIR Checker**: Calculates Fixed Obligation to Income Ratio (FOIR) and evaluates credit score readiness.

### 3. 🛡️ Insurance Plan Comparison
- Side-by-side comparison of **Health, Term Life, and Vehicle** insurance.
- Transparent display of annual premiums, sum insured, **Claim Settlement Ratios (CSR %)**, and cashless hospital/garage counts.
- **Detailed Exclusions & Waiting Periods**: Clear, upfront display of pre-existing condition waiting times and policy exclusions.

### 4. 🎓 Financial Awareness & Education
- Practical, jargon-free guides tailored for **Students 🎓, Salaried Employees 💼, and Families 👨‍👩‍👧**.
- **Interactive 2-Minute Financial Health Assessment Quiz**: Answers 5 core money hygiene questions to deliver an instant score (0–100), resilience rating, and personalized advice.

---

## 🎨 Design & UX System

- **Palette**: Professional Navy Blue (`#0A192F`, `#0F2744`), Emerald/Mint Green (`#10B981`, `#059669`), Crisp White (`#FFFFFF`), and Slate Grays (`#F8FAFC`).
- **Typography & Layout**: Clean typography with CSS Grid, Flexbox, glassmorphic touches, and smooth transitions.
- **Responsiveness**: Fully responsive across desktop workstations, laptops, tablets, and smartphones.
- **Originality Guarantee**: Completely original branding and user experience—no copying of Policybazaar or competitors.
- **Regulatory Transparency**: Every comparison card displays the **date of data (November 2026)**, the verified source of information, and clear disclaimers that no product is guaranteed or promoted over another.

---

## 📂 Project Architecture

```
smartmoney/
├── app.py              # Main Python backend (REST APIs + Static Server + Auth)
├── db.py               # Database layer (Supports MySQL + SQLite fallback)
├── config.py           # Configuration (MySQL credentials, app secret, data date)
├── schema.sql          # SQL schema (users, transactions, budgets, loans, insurance, etc.)
├── seed_data.py        # Seed script populating realistic market products & demo data
├── requirements.txt    # Optional Python requirements for MySQL and Flask
├── run.bat             # One-click Windows launch script
├── run.sh              # One-click macOS/Linux launch script
├── test_app.py         # Automated verification test suite
├── static/
│   ├── css/
│   │   ├── variables.css   # Color palette, spacing, and design tokens
│   │   ├── main.css        # Layout, sidebar, header, footer, modals, buttons
│   │   ├── dashboard.css   # KPI cards, charts, progress meters, habit tracker
│   │   ├── comparison.css  # Product cards, rate filters, EMI sliders, matrix
│   │   └── learning.css    # Article cards, audience tabs, quiz scorecard
│   └── js/
│       ├── api.js          # Unified REST API client
│       ├── charts.js       # Lightweight native HTML5 Canvas charting engine
│       └── app.js          # SPA routing, modal controller, calculators, state
└── templates/
    └── index.html          # Unified master application view (10 responsive pages)
```

---

## 🚀 How to Run

### Method 1: Instant Launch (Zero Configuration)
The application is built using Python's standard library with zero mandatory external dependencies. It automatically creates an initial local database with pre-seeded demo data on first start.

```powershell
cd C:\Users\kd\.gemini\antigravity\scratch\smartmoney
python app.py
```
Or double-click `run.bat` on Windows.

Then open your browser to:
👉 **`http://localhost:8080`**

### Demo Account (Pre-loaded):
- **Email**: `demo@smartmoney.com`
- **Password**: `Password123!`
- *(Or click the "⚡ Try Demo Account (1-Click Login)" button directly on the login page)*

---

## 🗄️ MySQL Database Setup (Optional)

To connect to a live MySQL server:

1. Create a MySQL database:
   ```sql
   CREATE DATABASE smartmoney_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```
2. Set environment variables or update `config.py`:
   ```powershell
   $env:SMARTMONEY_DB_TYPE = "mysql"
   $env:MYSQL_HOST = "localhost"
   $env:MYSQL_PORT = "3306"
   $env:MYSQL_USER = "root"
   $env:MYSQL_PASSWORD = "your_mysql_password"
   $env:MYSQL_DATABASE = "smartmoney_db"
   ```
3. Install PyMySQL:
   ```powershell
   pip install pymysql
   ```
4. Run `python seed_data.py` to initialize tables and sample data.

*If MySQL is not active, the system automatically falls back to the embedded SQLite database (`smartmoney.db`), ensuring 100% continuous uptime.*

---

## ⚖️ Compliance & Disclaimers

> **Important Disclosure**: SmartMoney is an independent educational comparison and personal finance management utility. Interest rates, processing fees, coverage amounts, and claim settlement ratios shown are based on publicly available bank rate schedules and regulatory disclosures as of **November 2026**. SmartMoney does not guarantee loan approval or returns.
