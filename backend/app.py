"""
Water Purity Tracker - Backend Synchronizer Bridge
"""

import sys
import os

# Redirect imports to root directory modules
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app import app
from database import init_db, get_db
from rules import get_rule_engine
from utils import calculate_purity_score
from csv_handler import get_all_readings, add_reading
from report_generator import generate_period_report

if __name__ == '__main__':
    print("Starting Water Purity Tracker Backend...")
    app.run(debug=True, port=5000)
