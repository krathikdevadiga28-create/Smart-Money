"""
SmartMoney - Seed Data Module
Populates rich, realistic sample data for demo user, loan options, insurance plans, and financial guides.
"""
import hashlib
import os
import db

def hash_password(password: str) -> str:
    """Secure password hashing using PBKDF2-HMAC-SHA256."""
    salt = "smartmoney_salt_fintech_2026"
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return pwd_hash.hex()

def verify_password(stored_hash: str, provided_password: str) -> bool:
    return hash_password(provided_password) == stored_hash

def seed_all():
    """Seeds the database if empty."""
    db.init_db()
    
    # 1. Seed Demo User
    demo_user = db.query_db("SELECT id FROM users WHERE email = ?", ('demo@smartmoney.com',), one=True)
    if not demo_user:
        hashed = hash_password("Password123!")
        user_id = db.execute_db(
            """INSERT INTO users (full_name, email, password_hash, monthly_income, currency, risk_profile)
               VALUES (?, ?, ?, ?, ?, ?)""",
            ('Alex Sharma', 'demo@smartmoney.com', hashed, 85000.00, 'INR', 'Moderate-Growth')
        )
    else:
        user_id = demo_user['id']

    # 2. Seed Transactions for Demo User
    tx_count = db.query_db("SELECT COUNT(*) as count FROM transactions WHERE user_id = ?", (user_id,), one=True)
    if tx_count and tx_count['count'] == 0:
        sample_transactions = [
            (user_id, 'income', 'Salary', 85000.00, '2026-11-01', 'Monthly Salary from TechCorp Solutions', 'Direct Deposit'),
            (user_id, 'income', 'Freelance', 12500.00, '2026-11-14', 'UI/UX Consulting Project Client X', 'Bank Transfer'),
            (user_id, 'income', 'Investments', 2400.00, '2026-11-19', 'Quarterly Mutual Fund Dividend', 'Direct Credit'),
            (user_id, 'expense', 'Housing', 24000.00, '2026-11-02', 'Apartment Rent & Maintenance', 'NetBanking'),
            (user_id, 'expense', 'Food & Dining', 8200.00, '2026-11-05', 'Weekly Groceries at Nature Basket', 'Credit Card'),
            (user_id, 'expense', 'Utilities', 3400.00, '2026-11-07', 'Electricity, Gas & High-Speed WiFi', 'UPI'),
            (user_id, 'expense', 'Transportation', 4200.00, '2026-11-10', 'Fuel & Metro Smartcard Recharge', 'Debit Card'),
            (user_id, 'expense', 'Entertainment', 5600.00, '2026-11-12', 'Weekend Dining, Movies & Streaming', 'UPI'),
            (user_id, 'expense', 'Healthcare', 2200.00, '2026-11-15', 'Monthly Health Cover & Vitamin Supplements', 'UPI'),
            (user_id, 'expense', 'Personal Care', 3800.00, '2026-11-18', 'Apparel & Salon Services', 'Credit Card'),
            (user_id, 'expense', 'Education', 2900.00, '2026-11-20', 'Fintech & Investment Masterclass Subscription', 'NetBanking'),
            (user_id, 'expense', 'Investments', 15000.00, '2026-11-05', 'Automated Index SIP (Nifty 50 & Midcap)', 'Auto-Debit')
        ]
        for tx in sample_transactions:
            db.execute_db(
                """INSERT INTO transactions (user_id, type, category, amount, date, notes, payment_method)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                tx
            )

    # 3. Seed Monthly Budgets
    budget_count = db.query_db("SELECT COUNT(*) as count FROM budgets WHERE user_id = ? AND month = '2026-11'", (user_id,), one=True)
    if budget_count and budget_count['count'] == 0:
        sample_budgets = [
            (user_id, 'Housing', 25000.00, '2026-11', 85),
            (user_id, 'Food & Dining', 12000.00, '2026-11', 80),
            (user_id, 'Utilities', 4000.00, '2026-11', 80),
            (user_id, 'Transportation', 6000.00, '2026-11', 80),
            (user_id, 'Entertainment', 7000.00, '2026-11', 75),
            (user_id, 'Healthcare', 4000.00, '2026-11', 90),
            (user_id, 'Personal Care', 5000.00, '2026-11', 80),
            (user_id, 'Education', 4500.00, '2026-11', 80),
            (user_id, 'Investments', 20000.00, '2026-11', 95)
        ]
        for b in sample_budgets:
            db.execute_db(
                """INSERT INTO budgets (user_id, category, allocated_amount, month, alert_threshold)
                   VALUES (?, ?, ?, ?, ?)""",
                b
            )

    # 4. Seed Savings Goals
    goals_count = db.query_db("SELECT COUNT(*) as count FROM savings_goals WHERE user_id = ?", (user_id,), one=True)
    if goals_count and goals_count['count'] == 0:
        sample_goals = [
            (user_id, '6-Month Emergency Reserve', 300000.00, 195000.00, '2027-06-30', 'Emergency Fund', 'High'),
            (user_id, 'Down Payment - Clean EV Car', 250000.00, 110000.00, '2027-12-31', 'Vehicle', 'Medium'),
            (user_id, 'Japan Cultural Exploration Trip', 160000.00, 68000.00, '2027-10-15', 'Travel', 'Medium'),
            (user_id, 'Cloud & AI Professional Certifications', 60000.00, 42000.00, '2027-03-31', 'Education', 'High')
        ]
        for g in sample_goals:
            db.execute_db(
                """INSERT INTO savings_goals (user_id, name, target_amount, current_amount, target_date, category, priority)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                g
            )

    # 5. Seed Habit Logs
    habits_count = db.query_db("SELECT COUNT(*) as count FROM habit_logs WHERE user_id = ?", (user_id,), one=True)
    if habits_count and habits_count['count'] == 0:
        sample_habits = [
            (user_id, 'daily_expense_tracking', '2026-11-23', 1, 'Logged all transactions before 9 PM'),
            (user_id, 'stayed_in_daily_budget', '2026-11-23', 1, 'Under daily budget limit of ₹1,200'),
            (user_id, 'zero_impulse_spending', '2026-11-23', 1, 'Passed on spontaneous flash sale item'),
            (user_id, 'micro_investment_transfer', '2026-11-23', 1, 'Transferred ₹250 spare change to liquid fund')
        ]
        for h in sample_habits:
            db.execute_db(
                """INSERT INTO habit_logs (user_id, habit_key, log_date, status, notes)
                   VALUES (?, ?, ?, ?, ?)""",
                h
            )

    # 6. Seed Loan Comparison Products
    loans_count = db.query_db("SELECT COUNT(*) as count FROM loan_products", one=True)
    if loans_count and loans_count['count'] == 0:
        sample_loans = [
            (
                'HDFC Bank', 'Personal', 'HDFC Express Personal Loan', 10.50, 14.50, 'Reducing Balance',
                50000.00, 4000000.00, 12, 60, 1.25, 720, 30000.00,
                'Salaried professionals with minimum 1-year total work experience. Net monthly income >= ₹30,000.',
                'Disbursal in 10 seconds for pre-approved customers; Zero foreclosure charges after 12 months; Minimal digital paperwork.',
                1, 'Public Schedule of Charges (Nov 2026)'
            ),
            (
                'State Bank of India', 'Home', 'SBI Regular Home Loan', 8.40, 9.15, 'Floating (EBLR Linked)',
                500000.00, 50000000.00, 36, 360, 0.35, 700, 35000.00,
                'Indian resident aged 18 to 70 years with regular source of verified income.',
                'Lowest market processing fee; Interest concession of 5 bps for women borrowers; No prepayment penalties.',
                1, 'SBI Retail Lending Interest Circular (Nov 2026)'
            ),
            (
                'ICICI Bank', 'Personal', 'ICICI Instant Personal Credit', 10.75, 15.00, 'Reducing Balance',
                50000.00, 5000000.00, 12, 72, 1.50, 710, 25000.00,
                'Salaried individuals working with private/public sector companies or self-employed professionals.',
                'Flexible tenure up to 6 years; Option for part-payment after 6 EMIs; Instant approval via mobile banking.',
                1, 'Bank Interest Rate Schedule (Nov 2026)'
            ),
            (
                'Axis Bank', 'Education', 'Axis Education Loan (Global & Domestic)', 9.25, 12.50, 'Floating',
                100000.00, 15000000.00, 12, 180, 0.75, 680, 20000.00,
                'Secured admission to recognized premier institutes in India or overseas with co-applicant.',
                '100% financing for tuition, living expenses and travel; Moratorium period up to course duration + 6 months; Section 80E tax deduction.',
                1, 'Axis Education Lending Guidelines (Nov 2026)'
            ),
            (
                'Bank of Baroda', 'Home', 'Baroda Home Loan Advantage', 8.35, 9.20, 'Floating (BRLLR)',
                500000.00, 100000000.00, 36, 360, 0.25, 715, 30000.00,
                'Salaried or self-employed individuals with stable 2-year income tax filings.',
                'Overdraft facility linked to savings account saves interest on surplus funds; Free accidental insurance.',
                1, 'BOB Product Disclosure (Nov 2026)'
            ),
            (
                'Tata Capital', 'Car', 'Tata Green & Standard Auto Loan', 8.70, 11.20, 'Fixed/Reducing',
                150000.00, 5000000.00, 12, 84, 0.85, 680, 25000.00,
                'Salaried or self-employed borrowers purchasing new electric or petrol/diesel passenger vehicles.',
                'Up to 100% on-road funding for top EV models; Step-up EMI options available for growing incomes.',
                1, 'Tata Capital Auto Rates (Nov 2026)'
            ),
            (
                'Bajaj Finserv', 'Business', 'Bajaj SME Flexi Term Loan', 13.50, 18.00, 'Reducing',
                200000.00, 8000000.00, 12, 60, 2.00, 680, 50000.00,
                'Registered MSME or business vintage >= 2 years with GST filings and audited balance sheet.',
                'Flexi loan facility allows interest-only payments for first 12 months; Collateral-free options up to ₹40L.',
                1, 'NBFC Lending Matrix (Nov 2026)'
            ),
            (
                'Kotak Mahindra Bank', 'Personal', 'Kotak Smart Personal Loan', 10.90, 14.80, 'Reducing Balance',
                50000.00, 3500000.00, 12, 60, 1.40, 700, 28000.00,
                'Salaried employees with leading corporate employers.',
                'Quick digital verification with zero physical documentation; Attractive rates for salary account holders.',
                1, 'Kotak Loan Matrix (Nov 2026)'
            )
        ]
        for l in sample_loans:
            db.execute_db(
                """INSERT INTO loan_products (
                    lender_name, loan_type, product_name, min_interest_rate, max_interest_rate,
                    rate_type, min_amount, max_amount, min_tenure_months, max_tenure_months,
                    processing_fee_pct, min_credit_score, min_monthly_income,
                    eligibility_summary, key_features, is_verified, source_info
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                l
            )

    # 7. Seed Insurance Comparison Products
    ins_count = db.query_db("SELECT COUNT(*) as count FROM insurance_products", one=True)
    if ins_count and ins_count['count'] == 0:
        sample_insurance = [
            (
                'Care Health Insurance', 'Health', 'Care Supreme Comprehensive', 9850.00, 1500000.00, 95.20, 9400,
                'Unlimited automatic recharge of sum insured; 500% cumulative bonus for claim-free years; Wellness discount up to 30%; OPD and dental coverage add-on available.',
                'Pre-existing diseases covered after 36 months; Cosmetic surgeries; Non-allopathic alternative therapies exceeding sub-limits.',
                36, 1, 'Care Health Public Filing & IRDAI Annual Report (Nov 2026)'
            ),
            (
                'HDFC ERGO', 'Health', 'Optima Secure Individual & Family', 11400.00, 2000000.00, 97.40, 11500,
                '4X coverage from day 1 with Secure, Plus, Protect and Automatic Restore benefits; Zero deduction on non-medical expenses (consumables); No room rent sub-limit.',
                'Self-inflicted injuries; Hazardous sports; 2-year waiting period for specific illnesses (hernia, joint replacement).',
                24, 1, 'HDFC ERGO Product Brochure & IRDAI Disclosures (Nov 2026)'
            ),
            (
                'Star Health', 'Health', 'Star Comprehensive Health Guard', 10200.00, 1000000.00, 89.90, 14000,
                'No capping on room rent; Maternity expenses covered after 24 months; Free annual health check-up for all insured members; Organ donor expenses covered in full.',
                'Weight control and bariatric treatment; Infertility treatments; Congenital external disease.',
                24, 1, 'Star Health Published Policy Terms (Nov 2026)'
            ),
            (
                'Max Life Insurance', 'Life', 'Max Life Smart Secure Plus Term', 8200.00, 15000000.00, 99.50, 10000,
                'Pure risk term insurance with 100% payout on diagnosis of terminal illnesses; Special lower rates for non-smokers and female policyholders; Return of premium option.',
                'Suicide during first 12 months from inception; Death under influence of narcotics or participating in illegal acts.',
                0, 1, 'Max Life Solvency & Claim Ratio Disclosures (Nov 2026)'
            ),
            (
                'Tata AIA Life', 'Life', 'Tata AIA Sampoorna Raksha Supreme', 7900.00, 10000000.00, 99.01, 8500,
                'Choice of lump-sum or monthly income payout to family; Inbuilt waiver of premium on permanent disability; Coverage up to 100 years of age.',
                'Breach of law with criminal intent; Self-harm within first 1 year of policy issuance.',
                0, 1, 'Tata AIA Published Claim Settlement Stats (Nov 2026)'
            ),
            (
                'ICICI Prudential', 'Life', 'iProtect Smart Term Cover', 8600.00, 20000000.00, 98.60, 9500,
                'Covers 34 critical illnesses with accelerated cash payout; Accidental death benefit rider available; Easy online policy issuance with video KYC.',
                'Pre-existing critical illness undisclosed at inception; Hazardous aviation activities as non-fare-paying passenger.',
                0, 1, 'ICICI Pru Life IRDAI Certified Return (Nov 2026)'
            ),
            (
                'Digit Insurance', 'Vehicle', 'Digit Car Protect Comprehensive', 4800.00, 750000.00, 96.00, 6800,
                'Zero depreciation bumper-to-bumper cover; Engine & gearbox protection against waterlogging; 24x7 roadside towing assistance; Self-inspection via smartphone video.',
                'Wear and tear; Driving without valid license or under influence of alcohol; Consequential damage outside coverage scope.',
                0, 1, 'Digit General Insurance Public Filing (Nov 2026)'
            ),
            (
                'HDFC ERGO General', 'Vehicle', 'Motor Comprehensive Zero-Dep Package', 5300.00, 850000.00, 97.10, 8200,
                'Cashless repairs at 8,200+ authorized workshops; Consumable cover included; Personal accident cover of ₹15 Lakhs for owner-driver; Return to invoice protection.',
                'Mechanical breakdown; Depreciation on tires/tubes unless damaged in accident; Unlicensed driver.',
                0, 1, 'HDFC ERGO Motor Tariff Sheet (Nov 2026)'
            )
        ]
        for ins in sample_insurance:
            db.execute_db(
                """INSERT INTO insurance_products (
                    provider_name, insurance_type, plan_name, annual_premium, coverage_amount,
                    claim_settlement_ratio, cashless_network_count, key_benefits, exclusions,
                    waiting_period_months, is_verified, source_info
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                ins
            )

    # 8. Seed Financial Learning Articles
    art_count = db.query_db("SELECT COUNT(*) as count FROM financial_articles", one=True)
    if art_count and art_count['count'] == 0:
        sample_articles = [
            (
                'The 50/30/20 Budgeting Rule: Master Your Monthly Cash Flow',
                'Budgeting', 'All', 6,
                'A foolproof, beginner-friendly framework to divide your take-home pay into Needs, Wants, and Savings for long-term financial security.',
                'The 50/30/20 rule was popularized by Senator Elizabeth Warren. It breaks your net post-tax income into three straightforward buckets: 50% for Essential Needs (housing, utilities, groceries, insurance, minimum debt payments), 30% for Lifestyle Wants (dining out, entertainment, vacations, hobbies), and 20% for Wealth & Savings (emergency funds, retirement SIPs, additional debt prepayments). For someone earning ₹60,000 monthly, that means ₹30,000 for essentials, ₹18,000 for lifestyle, and ₹12,000 invested automatically. If your essentials exceed 50%, look for quick optimizations in rent and recurring subscriptions.',
                'SmartMoney Editorial Team'
            ),
            (
                'How to Build a Resilient 6-Month Emergency Fund',
                'Budgeting', 'Families', 7,
                'Why an emergency fund is your greatest financial shield and the exact steps to calculate and park your safety cushion.',
                'An emergency fund is not an investment meant to generate alpha—it is financial insurance against life surprises such as unexpected medical expenses, vehicle breakdowns, or sudden job loss. Financial advisors recommend keeping 3 to 6 months of mandatory living expenses (rent, EMIs, food, utilities, essential insurance premiums) in liquid or semi-liquid instruments. The ideal split: keep 1 month in a high-interest savings account, 2 months in an instant-redemption Liquid Mutual Fund, and 3 months in sweep-in Fixed Deposits. Never invest emergency money in stocks or equity funds.',
                'Fintech Advisory Group'
            ),
            (
                'Credit Score Demystified: How to Hit 750+ Fast',
                'Credit & Loans', 'All', 8,
                'Understand what drives your CIBIL / Experian credit score and actionable techniques to boost it within 90 days.',
                'Your credit score ranges between 300 and 900. Lenders generally consider 750+ excellent, qualifying you for the lowest loan interest rates. The score is computed using 5 core components: Payment History (35% weight—always pay credit card bills and EMIs in full before the due date), Credit Utilization Ratio (30% weight—keep credit card spending under 30% of total limit), Credit History Length (15% weight—keep your oldest card active), Credit Mix (10% weight—healthy balance between secured loans like home loans and unsecured credit), and Hard Inquiries (10% weight—never apply to multiple banks simultaneously).',
                'Credit Intelligence Desk'
            ),
            (
                'Term vs Whole Life Insurance: Don’t Buy the Wrong Policy',
                'Insurance', 'Employees', 6,
                'Why mixing investment with insurance is a costly mistake and why pure term insurance gives 20x higher coverage for lower premiums.',
                'Many beginners fall into the trap of buying Endowment or Money-Back policies because "they return money if you survive." In reality, traditional policies yield modest 4% to 5.5% annual returns—barely beating inflation—while offering inadequate life coverage. Pure Term Insurance provides massive protection (e.g., ₹1 Crore coverage for as little as ₹700/month for a healthy 28-year-old) with zero investment clutter. By separating insurance (Pure Term Plan) and investments (Low-cost Index Funds or PPF), you build substantially more wealth while fully protecting your family.',
                'Insurance Research Council'
            ),
            (
                'Smart Money for College Students: Campus Budgeting 101',
                'Students', 'Students', 5,
                'Actionable tips for college students to handle pocket money, avoid debt traps, and start investing as low as ₹500/month.',
                'College is the best time to develop foundational money hygiene. Key habits to adopt: 1) Track every rupee using the SmartMoney tracker—awareness instantly curbs mindless snacking and impulse purchases. 2) Leverage student discounts for transport passes, software subscriptions, and laptops. 3) Learn the dangerous reality of Buy Now Pay Later (BNPL) apps that entice students with easy credit but wreck credit profiles with harsh default penalties. 4) Start a ₹500 monthly Mutual Fund SIP as soon as you earn internship stipends or pocket money—the magic of 15 years of compound interest is your greatest superpower!',
                'Youth Financial Literacy Initiative'
            ),
            (
                'Understanding Fixed vs Floating Interest Rates on Loans',
                'Credit & Loans', 'Families', 7,
                'A clear breakdown of how repo rates, benchmark linked rates (EBLR), and reset clauses impact your total loan interest.',
                'When borrowing for a home or car, choosing between Fixed and Floating interest rates directly influences your monthly cash flow. A Fixed Rate remains constant throughout the loan tenure, providing predictability for household budgeting, but typically starts 1% to 2% higher. A Floating Rate is benchmarked to the Reserve Bank of India repo rate (Repo Linked Lending Rate - RLLR); when RBI cuts rates, your EMI or tenure drops automatically, and vice-versa. For long-term 15-25 year home loans, floating rates historically outperform fixed rates due to zero foreclosure penalties.',
                'Banking & Mortgage Analyst'
            ),
            (
                'SIPs & Mutual Funds 101: Beating Inflation Without Stress',
                'Investment', 'Employees', 9,
                'Demystifying Systematic Investment Plans (SIPs), Rupee Cost Averaging, and how index funds create long-term wealth.',
                'Inflation silently erodes purchasing power: ₹100,000 today will feel like ₹55,000 in 10 years at 6% inflation. Traditional savings accounts offer 3%, meaning your real return is negative. Investing in equity mutual funds via a monthly SIP (Systematic Investment Plan) allows you to purchase units across market cycles—buying more units during market dips and fewer during market highs (Rupee Cost Averaging). For beginners, a simple Broad Market Index Fund (Nifty 50 or S&P 500) offers instant diversification, ultra-low expense ratios, and historical annualized returns of 11-13% over 7+ year horizons.',
                'Wealth Advisory Collective'
            ),
            (
                'Health Insurance Fine Print: Waiting Periods, Co-pays, & Exclusions',
                'Insurance', 'Families', 8,
                'The critical hidden clauses you must check before signing a health insurance policy to avoid hospital billing surprises.',
                'A health insurance policy with a shiny ₹20 Lakh cover is useless if your claim is rejected due to overlooked fine print. Before selecting a plan, always verify: 1) Room Rent Capping: Ensure "No Room Rent Limit", otherwise a proportional deduction will slash your doctor fees and OT charges too. 2) Pre-Existing Disease (PED) Waiting Period: Standard policies mandate 2 to 4 years of waiting before covering chronic conditions like diabetes or hypertension. 3) Co-Payment Clause: Avoid policies that force you to pay 10% to 20% of every hospital bill out-of-pocket. 4) Consumables Cover: Make sure PPE kits, gloves, and syringes are included via an optional rider.',
                'Consumer Health Rights Desk'
            )
        ]
        for a in sample_articles:
            db.execute_db(
                """INSERT INTO financial_articles (
                    title, category, target_audience, read_time_minutes, excerpt, content, author
                ) VALUES (?, ?, ?, ?, ?, ?, ?)""",
                a
            )
    print("SmartMoney database initialization and seed data complete.")

if __name__ == '__main__':
    seed_all()
