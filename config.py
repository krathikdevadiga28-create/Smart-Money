"""
SmartMoney - Configuration Module
Supports both MySQL and SQLite fallback for instant zero-config testing.
"""
import os

# Application Settings
SECRET_KEY = os.environ.get('SECRET_KEY', 'smartmoney-super-secret-key-2026-fintech')
APP_NAME = "SmartMoney"
APP_TAGLINE = "Financial Management & Comparison Platform"
VERSION = "1.0.0"

# Database Configuration (MySQL default with seamless SQLite fallback)
DB_TYPE = os.environ.get('SMARTMONEY_DB_TYPE', 'auto')  # 'mysql', 'sqlite', or 'auto'
MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE', 'smartmoney_db')

# SQLite fallback path
SQLITE_DB_PATH = os.path.join(os.path.dirname(__file__), 'smartmoney.db')

# Comparison Data Transparency & Regulatory Disclosures
MARKET_DATA_DATE = "November 2026"
MARKET_DATA_SOURCE = "Published Bank Schedules & Insurance Regulatory Disclosures"
DISCLAIMER_TEXT = (
    "SmartMoney is an independent financial education and product comparison platform. "
    "All loan interest rates, processing fees, insurance premiums, and eligibility criteria "
    "are for illustrative and informational purposes only. We do not provide credit guarantees "
    "or claim any product is universally superior. Please review official product disclosure "
    "documents before purchasing or borrowing."
)
