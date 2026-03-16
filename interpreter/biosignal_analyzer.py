"""
Biosignal Analyzer — Threshold-based analysis of vital signs.
Classifies health status from heart rate, temperature, cortisol, SpO2.
"""

from typing import Any


# Normal ranges by general category
NORMAL_RANGES = {
    "heartRate_bpm": {"low": 40, "high": 80, "critical_high": 120},
    "temperature_c": {"low": 37.5, "high": 39.0, "critical_high": 40.5},
    "cortisol_ngml": {"low": 0, "high": 10, "critical_high": 20},
    "spO2_pct": {"critical_low": 90, "low": 95, "high": 100},
}


def analyze_biosignal(data: dict[str, Any]) -> dict[str, Any]:
    """
    Analyze biosignal data and determine health status.

    Expected input keys:
    - heartRate_bpm (float)
    - temperature_c (float)
    - cortisol_ngml (float)
    - spO2_pct (float)
    - activity_level (str): low, medium, high
    - ambient_temp_c (float, optional)
    """
    hr = float(data.get("heartRate_bpm", 60))
    temp = float(data.get("temperature_c", 38.5))
    cortisol = float(data.get("cortisol_ngml", 5))
    spo2 = float(data.get("spO2_pct", 98))
    activity = str(data.get("activity_level", "medium"))
    ambient_temp = float(data.get("ambient_temp_c", 25))
    territory_breach = bool(data.get("territory_breach", False))

    # Count abnormal signals
    alerts: list[str] = []
    severity_score = 0.0

    # Heart rate
    if hr > NORMAL_RANGES["heartRate_bpm"]["critical_high"]:
        alerts.append(f"Heart rate critically high: {hr} bpm")
        severity_score += 0.3
    elif hr > NORMAL_RANGES["heartRate_bpm"]["high"]:
        alerts.append(f"Heart rate elevated: {hr} bpm")
        severity_score += 0.15

    # Temperature
    if temp > NORMAL_RANGES["temperature_c"]["critical_high"]:
        alerts.append(f"Temperature critically high: {temp}°C")
        severity_score += 0.3
    elif temp > NORMAL_RANGES["temperature_c"]["high"]:
        alerts.append(f"Temperature elevated: {temp}°C")
        severity_score += 0.15

    # Cortisol
    if cortisol > NORMAL_RANGES["cortisol_ngml"]["critical_high"]:
        alerts.append(f"Cortisol critically high: {cortisol} ng/ml")
        severity_score += 0.3
    elif cortisol > NORMAL_RANGES["cortisol_ngml"]["high"]:
        alerts.append(f"Cortisol elevated: {cortisol} ng/ml")
        severity_score += 0.15

    # SpO2
    if spo2 < NORMAL_RANGES["spO2_pct"]["critical_low"]:
        alerts.append(f"SpO2 critically low: {spo2}%")
        severity_score += 0.3
    elif spo2 < NORMAL_RANGES["spO2_pct"]["low"]:
        alerts.append(f"SpO2 below normal: {spo2}%")
        severity_score += 0.1

    # Heat stress check
    if ambient_temp > 33 and temp > 39:
        alerts.append(f"Possible heat stress (ambient: {ambient_temp}°C)")
        severity_score += 0.2

    # Territory breach
    if territory_breach:
        alerts.append("Territory breach detected")
        severity_score += 0.25

    # Determine status
    severity_score = min(severity_score, 1.0)

    if severity_score >= 0.6:
        status = "critical"
        confidence = 0.90
    elif severity_score >= 0.4:
        status = "stressed"
        confidence = 0.85
    elif severity_score >= 0.2:
        status = "elevated"
        confidence = 0.78
    else:
        status = "healthy"
        confidence = 0.92

    return {
        "type": "biosignal",
        "health_status": status,
        "confidence": round(confidence, 3),
        "alerts": alerts,
        "severity_score": round(severity_score, 3),
        "features": {
            "heartRate_bpm": hr,
            "temperature_c": temp,
            "cortisol_ngml": cortisol,
            "spO2_pct": spo2,
            "activity_level": activity,
            "num_alerts": len(alerts),
        },
    }
