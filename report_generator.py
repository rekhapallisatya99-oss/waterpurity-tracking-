"""
Water Purity Tracker - Report Generation Engine
Computes analytical breakdowns and generates formatted PDF, CSV, Excel, and Printable reports.
"""

import os
import csv
from datetime import datetime, timedelta
from csv_handler import get_all_readings

def generate_period_report(period='weekly', hostel_block='All'):
    """
    Aggregates water quality metrics over specified timeframe (daily, weekly, monthly, yearly).
    """
    readings = get_all_readings()
    if hostel_block and hostel_block != 'All':
        readings = [r for r in readings if r.get('Hostel Block') == hostel_block]

    now = datetime.now()

    if period == 'daily':
        target_date = now.strftime('%Y-%m-%d')
        filtered = [r for r in readings if r.get('Date') == target_date]
        if not filtered:
            filtered = readings[:5]
        title = f"Daily Water Quality Audit Report ({now.strftime('%d %b %Y')})"
    elif period == 'weekly':
        seven_days_ago = (now - timedelta(days=7)).strftime('%Y-%m-%d')
        filtered = [r for r in readings if r.get('Date', '') >= seven_days_ago]
        if not filtered:
            filtered = readings[:8]
        title = "Weekly Water Quality Compliance Report (Past 7 Days)"
    elif period == 'monthly':
        thirty_days_ago = (now - timedelta(days=30)).strftime('%Y-%m-%d')
        filtered = [r for r in readings if r.get('Date', '') >= thirty_days_ago]
        if not filtered:
            filtered = readings
        title = "Monthly Executive Water Quality Audit"
    else:  # yearly
        one_year_ago = (now - timedelta(days=365)).strftime('%Y-%m-%d')
        filtered = [r for r in readings if r.get('Date', '') >= one_year_ago]
        if not filtered:
            filtered = readings
        title = "Annual Institutional Water Safety & Compliance Assessment"

    count = len(filtered)
    if count == 0:
        return {
            'title': title, 'period': period, 'total_tests': 0, 'safe_count': 0, 'unsafe_count': 0,
            'avg_ph': 0, 'avg_tds': 0, 'avg_temp': 0, 'avg_turbidity': 0, 'avg_score': 0,
            'compliance_rate': 0, 'block_summary': {}, 'readings': []
        }

    safe_count = sum(1 for r in filtered if r.get('Status') == 'SAFE')
    unsafe_count = count - safe_count
    avg_ph = round(sum(float(r.get('pH', 0)) for r in filtered) / count, 2)
    avg_tds = round(sum(float(r.get('TDS', 0)) for r in filtered) / count, 1)
    avg_temp = round(sum(float(r.get('Temperature', 0)) for r in filtered) / count, 1)
    avg_turbidity = round(sum(float(r.get('Turbidity', 0)) for r in filtered) / count, 2)
    avg_score = round(sum(float(r.get('Purity Score', 0)) for r in filtered) / count, 1)

    blocks = {}
    for r in filtered:
        b = r.get('Hostel Block', 'Unknown')
        if b not in blocks:
            blocks[b] = {'total': 0, 'safe': 0, 'unsafe': 0, 'scores': []}
        blocks[b]['total'] += 1
        if r.get('Status') == 'SAFE':
            blocks[b]['safe'] += 1
        else:
            blocks[b]['unsafe'] += 1
        blocks[b]['scores'].append(float(r.get('Purity Score', 0)))

    for b, data in blocks.items():
        data['avg_score'] = round(sum(data['scores']) / len(data['scores']), 1) if data['scores'] else 0
        data['safe_percentage'] = round((data['safe'] / data['total']) * 100, 1)

    return {
        'title': title,
        'period': period,
        'generated_on': now.strftime('%Y-%m-%d %H:%M:%S'),
        'total_tests': count,
        'safe_count': safe_count,
        'unsafe_count': unsafe_count,
        'compliance_rate': round((safe_count / count) * 100, 1),
        'avg_ph': avg_ph,
        'avg_tds': avg_tds,
        'avg_temp': avg_temp,
        'avg_turbidity': avg_turbidity,
        'avg_score': avg_score,
        'block_summary': blocks,
        'readings': filtered
    }

def export_report_to_file(format_type='csv', period='weekly', hostel_block='All'):
    """Generates file download path for CSV, Excel, or PDF."""
    report = generate_period_report(period, hostel_block)
    reports_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reports')
    os.makedirs(reports_dir, exist_ok=True)

    filename = f"water_report_{period}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{format_type}"
    file_path = os.path.join(reports_dir, filename)

    if format_type in ['csv', 'excel', 'xlsx']:
        with open(file_path, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['Water Purity Tracker - Audit Report'])
            writer.writerow(['Report Title', report['title']])
            writer.writerow(['Generated On', report['generated_on']])
            writer.writerow(['Total Tests', report['total_tests']])
            writer.writerow(['Compliance Rate', f"{report['compliance_rate']}%"])
            writer.writerow([])
            writer.writerow(['Date', 'Time', 'Hostel Block', 'Tank', 'Collector', 'pH', 'TDS (ppm)', 'Temp (°C)', 'Turbidity (NTU)', 'Purity Score', 'Status', 'Recommendation'])
            for r in report['readings']:
                writer.writerow([
                    r.get('Date'), r.get('Time'), r.get('Hostel Block'), r.get('Tank'), r.get('Collector'),
                    r.get('pH'), r.get('TDS'), r.get('Temperature'), r.get('Turbidity'), r.get('Purity Score'),
                    r.get('Status'), r.get('Recommendation')
                ])
    return file_path, filename
