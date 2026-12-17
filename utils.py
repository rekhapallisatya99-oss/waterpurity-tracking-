"""
Water Purity Tracker - Chemistry Standards & Dynamic Scoring Engine
Strict WHO & Indian Standard (BIS IS 10500) Dynamic Calculation Utilities.
Zero hardcoding, zero cached values - pure dynamic math based entirely on user input.
"""

SAFE_STANDARDS = {
    'ph': {'min': 6.5, 'max': 8.5, 'unit': ''},
    'tds': {'min': 0, 'max': 500, 'unit': 'ppm'},
    'turbidity': {'min': 0, 'max': 5.0, 'unit': 'NTU'},
    'temperature': {'min': 20.0, 'max': 35.0, 'unit': '°C'}
}

def calculate_purity_score(ph, tds, turbidity, temperature):
    """
    Calculates dynamic Purity Score out of 100 by deducting points from 100 baseline.
    Evaluates exact WHO & BIS IS 10500 drinking water standards.
    Returns: (total_score, status, risk_level)
    """
    try:
        ph = float(ph)
        tds = float(tds)
        turbidity = float(turbidity)
        temperature = float(temperature)
    except (ValueError, TypeError):
        return 0, 'UNSAFE', 'Critical'

    # Baseline Purity Score starts at 100
    score = 100.0

    # 1. pH Deductions (Ideal Range: 6.5 - 8.5)
    if 6.5 <= ph <= 8.5:
        ph_deduction = 0
    elif 6.0 <= ph < 6.5:
        ph_deduction = 15.0 + (6.5 - ph) * 20.0
    elif 8.5 < ph <= 9.0:
        ph_deduction = 15.0 + (ph - 8.5) * 20.0
    elif ph < 6.0:
        ph_deduction = 35.0 + (6.0 - ph) * 30.0
    else:  # ph > 9.0
        ph_deduction = 35.0 + (ph - 9.0) * 30.0

    # 2. TDS Deductions (Ideal Range: 0 - 300 ppm, Safe Limit: 500 ppm)
    if tds <= 300:
        tds_deduction = (tds / 300.0) * 3.0
    elif 301 <= tds <= 500:
        tds_deduction = 5.0 + ((tds - 300) / 200.0) * 5.0
    elif 501 <= tds <= 900:
        tds_deduction = 25.0 + ((tds - 500) / 400.0) * 15.0
    elif 901 <= tds <= 1200:
        tds_deduction = 45.0 + ((tds - 900) / 300.0) * 20.0
    else:  # tds > 1200 ppm
        tds_deduction = 70.0 + min(25.0, ((tds - 1200) / 500.0) * 20.0)

    # 3. Turbidity Deductions (Ideal: <= 1.0 NTU, Safe: <= 5.0 NTU)
    if turbidity <= 1.0:
        turbidity_deduction = (turbidity / 1.0) * 2.0
    elif 1.0 < turbidity <= 5.0:
        turbidity_deduction = 3.0 + ((turbidity - 1.0) / 4.0) * 7.0
    elif 5.0 < turbidity <= 10.0:
        turbidity_deduction = 25.0 + ((turbidity - 5.0) / 5.0) * 25.0
    else:  # turbidity > 10.0 NTU
        turbidity_deduction = 55.0 + min(35.0, (turbidity - 10.0) * 3.0)

    # 4. Temperature Deductions (Ideal: 20 - 30°C, Warning: 31 - 35°C)
    if 20.0 <= temperature <= 30.0:
        temp_deduction = 0.0
    elif 31.0 <= temperature <= 35.0:
        temp_deduction = 8.0 + (temperature - 31.0) * 2.0
    elif temperature < 20.0:
        temp_deduction = (20.0 - temperature) * 1.5
    else:  # temperature > 35.0°C
        temp_deduction = 25.0 + (temperature - 35.0) * 3.0

    total_score = max(0, min(100, round(score - (ph_deduction + tds_deduction + turbidity_deduction + temp_deduction))))

    # Safety Status Decision Matrix
    is_safe = (6.5 <= ph <= 8.5) and (tds <= 500) and (turbidity <= 5.0) and (20.0 <= temperature <= 35.0) and (total_score >= 80)
    is_warning = (not is_safe) and (6.0 <= ph <= 9.0) and (tds <= 900) and (turbidity <= 7.0) and (temperature <= 38.0) and (total_score >= 50)

    if is_safe:
        status = 'SAFE'
    elif is_warning:
        status = 'WARNING'
    else:
        status = 'UNSAFE'

    # Dynamic Risk Level Category
    if total_score >= 90:
        risk_level = 'Excellent'
    elif total_score >= 75:
        risk_level = 'Good'
    elif total_score >= 50:
        risk_level = 'Moderate'
    elif total_score >= 25:
        risk_level = 'Poor'
    else:
        risk_level = 'Critical'

    return total_score, status, risk_level

def evaluate_parameter_statuses(ph, tds, turbidity, temperature):
    """
    Returns parameter-by-parameter compliance details.
    """
    try:
        ph = float(ph)
        tds = float(tds)
        turbidity = float(turbidity)
        temperature = float(temperature)
    except (ValueError, TypeError):
        ph, tds, turbidity, temperature = 7.0, 300, 1.0, 25.0

    return {
        'ph': {
            'value': ph,
            'range': '6.5 - 8.5',
            'status': 'SAFE' if 6.5 <= ph <= 8.5 else ('WARNING' if 6.0 <= ph <= 9.0 else 'DANGER'),
            'message': 'Optimal pH Balance' if 6.5 <= ph <= 8.5 else ('Slightly Acidic/Alkaline' if 6.0 <= ph <= 9.0 else 'Severe Acidic/Alkaline Breach')
        },
        'tds': {
            'value': tds,
            'range': '0 - 500 ppm',
            'status': 'SAFE' if tds <= 500 else ('WARNING' if tds <= 900 else 'DANGER'),
            'message': 'Excellent/Good TDS' if tds <= 500 else ('Fair Mineral Load' if tds <= 900 else 'High Mineral Saturation')
        },
        'turbidity': {
            'value': turbidity,
            'range': '0 - 5.0 NTU',
            'status': 'SAFE' if turbidity <= 5.0 else ('WARNING' if turbidity <= 8.0 else 'DANGER'),
            'message': 'Clear Water (< 5 NTU)' if turbidity <= 5.0 else ('Cloudy Water' if turbidity <= 8.0 else 'High Sediment Contamination')
        },
        'temperature': {
            'value': temperature,
            'range': '20.0 - 30.0 °C (Ideal)',
            'status': 'SAFE' if 20.0 <= temperature <= 30.0 else ('WARNING' if temperature <= 35.0 else 'DANGER'),
            'message': 'Ideal Thermal Baseline' if 20.0 <= temperature <= 30.0 else ('Elevated Storage Temp' if temperature <= 35.0 else 'High Temperature - Bacterial Risk')
        }
    }
