"""
Movement Analyzer — Rule-based analysis of animal movement data.
Classifies movement patterns into behavioral categories.
"""

from typing import Any


def analyze_movement(data: dict[str, Any]) -> dict[str, Any]:
    """
    Analyze movement data from CSV-parsed input.

    Expected input keys:
    - avg_velocity_kmh (float)
    - max_velocity_kmh (float)
    - distance_km (float)
    - direction_changes (int)
    - rest_periods (int)
    - duration_hours (float)
    - total_points (int)
    """
    avg_vel = float(data.get("avg_velocity_kmh", 0))
    max_vel = float(data.get("max_velocity_kmh", 0))
    distance = float(data.get("distance_km", 0))
    dir_changes = int(data.get("direction_changes", 0))
    rest_periods = int(data.get("rest_periods", 0))
    duration = float(data.get("duration_hours", 1))

    # Calculate derived metrics
    velocity_ratio = max_vel / max(avg_vel, 0.1)
    movement_rate = distance / max(duration, 0.1)

    # Rule-based classification
    behavior = "unknown"
    confidence = 0.5

    if avg_vel > 5 and dir_changes < 5 and distance > 10:
        behavior = "migrating"
        confidence = 0.82
    elif avg_vel > 8 and velocity_ratio > 3:
        behavior = "fleeing"
        confidence = 0.88
    elif avg_vel < 1 and rest_periods > 5:
        behavior = "resting"
        confidence = 0.90
    elif dir_changes > 15 and avg_vel > 2:
        behavior = "agitated"
        confidence = 0.76
    elif 1 <= avg_vel <= 4 and dir_changes > 8:
        behavior = "foraging"
        confidence = 0.79
    elif avg_vel < 2 and dir_changes < 3:
        behavior = "stationary"
        confidence = 0.85
    elif movement_rate > 3:
        behavior = "traveling"
        confidence = 0.74
    else:
        behavior = "normal_activity"
        confidence = 0.65

    confidence = min(max(confidence, 0.0), 1.0)

    return {
        "type": "movement",
        "behavior": behavior,
        "confidence": round(confidence, 3),
        "features": {
            "avg_velocity_kmh": round(avg_vel, 2),
            "max_velocity_kmh": round(max_vel, 2),
            "distance_km": round(distance, 2),
            "direction_changes": dir_changes,
            "rest_periods": rest_periods,
            "movement_rate": round(movement_rate, 2),
        },
    }
