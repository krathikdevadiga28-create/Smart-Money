-- SmartMoney Database Schema
-- Compatible with MySQL 8.0+ and SQLite 3

CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    monthly_income DECIMAL(12,2) DEFAULT 75000.00,
    currency VARCHAR(10) DEFAULT 'INR',
    risk_profile VARCHAR(50) DEFAULT 'Moderate',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id INTEGER NOT NULL,
    type VARCHAR(10) NOT NULL, -- 'income' or 'expense'
    category VARCHAR(50) NOT NULL,
    amount DECIMAL(12,2) NOT NULL,
    date DATE NOT NULL,
    notes TEXT,
    payment_method VARCHAR(50) DEFAULT 'UPI / NetBanking',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS budgets (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id INTEGER NOT NULL,
    category VARCHAR(50) NOT NULL,
    allocated_amount DECIMAL(12,2) NOT NULL,
    month VARCHAR(7) NOT NULL, -- 'YYYY-MM'
    alert_threshold INTEGER DEFAULT 80,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS savings_goals (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id INTEGER NOT NULL,
    name VARCHAR(100) NOT NULL,
    target_amount DECIMAL(12,2) NOT NULL,
    current_amount DECIMAL(12,2) DEFAULT 0.00,
    target_date DATE NOT NULL,
    category VARCHAR(50) DEFAULT 'Emergency Fund',
    priority VARCHAR(20) DEFAULT 'High',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS habit_logs (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    user_id INTEGER NOT NULL,
    habit_key VARCHAR(50) NOT NULL,
    log_date DATE NOT NULL,
    status INTEGER DEFAULT 1,
    notes VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS loan_products (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    lender_name VARCHAR(100) NOT NULL,
    loan_type VARCHAR(50) NOT NULL, -- 'Personal', 'Home', 'Education', 'Car', 'Business'
    product_name VARCHAR(150) NOT NULL,
    min_interest_rate DECIMAL(5,2) NOT NULL,
    max_interest_rate DECIMAL(5,2) NOT NULL,
    rate_type VARCHAR(20) DEFAULT 'Floating',
    min_amount DECIMAL(14,2) NOT NULL,
    max_amount DECIMAL(14,2) NOT NULL,
    min_tenure_months INTEGER NOT NULL,
    max_tenure_months INTEGER NOT NULL,
    processing_fee_pct DECIMAL(4,2) NOT NULL,
    min_credit_score INTEGER DEFAULT 680,
    min_monthly_income DECIMAL(12,2) DEFAULT 25000.00,
    eligibility_summary TEXT,
    key_features TEXT,
    is_verified BOOLEAN DEFAULT 1,
    source_info VARCHAR(150) DEFAULT 'Public Bank Rate Schedule - Nov 2026',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS insurance_products (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    provider_name VARCHAR(100) NOT NULL,
    insurance_type VARCHAR(50) NOT NULL, -- 'Health', 'Life', 'Vehicle'
    plan_name VARCHAR(150) NOT NULL,
    annual_premium DECIMAL(12,2) NOT NULL,
    coverage_amount DECIMAL(14,2) NOT NULL,
    claim_settlement_ratio DECIMAL(5,2) NOT NULL,
    cashless_network_count INTEGER DEFAULT 8500,
    key_benefits TEXT,
    exclusions TEXT,
    waiting_period_months INTEGER DEFAULT 24,
    is_verified BOOLEAN DEFAULT 1,
    source_info VARCHAR(150) DEFAULT 'Insurance Regulatory Disclosures - Nov 2026',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS financial_articles (
    id INTEGER PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    category VARCHAR(50) NOT NULL, -- 'Budgeting', 'Investment', 'Credit & Loans', 'Insurance', 'Students', 'Employees', 'Families'
    target_audience VARCHAR(50) DEFAULT 'All',
    read_time_minutes INTEGER DEFAULT 5,
    excerpt TEXT NOT NULL,
    content TEXT NOT NULL,
    author VARCHAR(100) DEFAULT 'SmartMoney Research Team',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
