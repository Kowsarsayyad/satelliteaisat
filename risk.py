
def calculate_risk(ndvi=None, temperature=None, rainfall=None, weather_condition=None):
    score = 0.0
    if ndvi is not None:
        if ndvi < 0.2: score += 2.0
        elif ndvi < 0.4: score += 1.0
    if temperature is not None:
        if temperature > 40: score += 1.5
        elif temperature > 35: score += 0.5
    if rainfall is not None:
        if rainfall < 1: score += 1.0
    if score >= 3.0:
        level = "Critical"
        expl = "Multiple risk indicators detected (low NDVI, extreme temperature or low rainfall)."
    elif score >= 1.5:
        level = "Caution"
        expl = "Some anomalies detected — monitor closely."
    else:
        level = "Safe"
        expl = "Conditions appear normal."
    return level, expl
