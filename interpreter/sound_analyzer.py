"""
Sound Analyzer — Rule-based analysis of audio features.
Classifies animal vocalizations into emotional/behavioral categories.
"""

from typing import Any


def analyze_sound(data: dict[str, Any]) -> dict[str, Any]:
    """
    Analyze sound features and classify emotion.

    Expected input keys (from mock data or feature extraction):
    - avg_energy (float): average signal energy 0-1
    - pitch_hz (float): dominant pitch in Hz
    - bark_count (int): number of vocalizations
    - pattern (str): short_repeated, long_sustained, etc.
    - spectral_centroid (float): brightness of sound
    - duration_s (float): duration in seconds
    """
    energy = float(data.get("avg_energy", 0.5))
    pitch = float(data.get("pitch_hz", 300))
    pattern = str(data.get("pattern", "unknown"))
    bark_count = int(data.get("bark_count", 0))
    spectral_centroid = float(data.get("spectral_centroid", 2000))

    # Rule-based classification
    emotion = "unknown"
    confidence = 0.5

    if energy > 0.7 and pitch > 400 and pattern == "short_repeated":
        emotion = "happy"
        confidence = 0.85 + (energy - 0.7) * 0.3
    elif energy > 0.8 and pitch > 500:
        emotion = "excited"
        confidence = 0.80
    elif energy > 0.6 and pitch < 200:
        emotion = "aggressive"
        confidence = 0.78
    elif energy < 0.3 and pitch < 300:
        emotion = "calm"
        confidence = 0.82
    elif energy > 0.5 and pattern == "long_sustained":
        emotion = "distress"
        confidence = 0.75
    elif pitch > 600:
        emotion = "pain"
        confidence = 0.70
    elif energy < 0.4:
        emotion = "relaxed"
        confidence = 0.72
    else:
        emotion = "alert"
        confidence = 0.65

    # Clamp confidence
    confidence = min(max(confidence, 0.0), 1.0)

    return {
        "type": "sound",
        "emotion": emotion,
        "confidence": round(confidence, 3),
        "features": {
            "avg_energy": round(energy, 3),
            "pitch_hz": round(pitch, 1),
            "bark_count": bark_count,
            "pattern": pattern,
            "spectral_centroid": round(spectral_centroid, 1),
        },
    }
