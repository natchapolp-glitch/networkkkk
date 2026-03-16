"""
Semantic Mapper — Maps analyzer output to use-case-specific semantic messages.
Combines analysis results with context to produce human-readable meaning + recommended action.
"""

from typing import Any


def map_semantic(analysis: dict[str, Any], use_case: str) -> dict[str, Any]:
    """
    Map raw analysis to semantic output with meaning, action, and priority.

    Args:
        analysis: output from sound/movement/biosignal analyzer
        use_case: 'wildlife', 'livestock', or 'companion'

    Returns:
        dict with keys: meaning, label, confidence, action, priority, rawFeatures, details
    """
    analysis_type = analysis.get("type", "unknown")
    features = analysis.get("features", {})
    confidence = analysis.get("confidence", 0.5)

    if analysis_type == "sound":
        return _map_sound(analysis, use_case, features, confidence)
    elif analysis_type == "movement":
        return _map_movement(analysis, use_case, features, confidence)
    elif analysis_type == "biosignal":
        return _map_biosignal(analysis, use_case, features, confidence)
    else:
        return _default_result(features, confidence)


def _map_sound(analysis: dict, use_case: str, features: dict, confidence: float) -> dict:
    emotion = analysis.get("emotion", "unknown")

    # Use-case specific mappings
    mappings = {
        "companion": {
            "happy": {
                "meaning": "สุนัขแสดงอารมณ์ดีใจ กระตือรือร้น ต้องการเล่นหรือได้รับความสนใจ",
                "label": "Happy / Excited",
                "action": "🎾 เล่นกับเขาเถอะ! สุนัขมีพลังงานเหลือเฟือ เหมาะกับการพาไปวิ่งหรือเล่น fetch",
                "priority": "LOW",
            },
            "distress": {
                "meaning": "สัตว์เลี้ยงส่งสัญญาณ distress อาจรู้สึกไม่สบายหรือกลัว",
                "label": "Distress Signal",
                "action": "🏥 ตรวจสอบสัตว์เลี้ยงทันที — หากมีอาการผิดปกติควรพาไปพบสัตวแพทย์",
                "priority": "HIGH",
            },
            "pain": {
                "meaning": "ตรวจพบสัญญาณเสียงที่บ่งบอกถึงความเจ็บปวด",
                "label": "Pain Detected",
                "action": "🚨 พาสัตว์เลี้ยงไปพบสัตวแพทย์โดยเร็ว",
                "priority": "CRITICAL",
            },
            "calm": {
                "meaning": "สัตว์เลี้ยงอยู่ในสภาวะสงบ ผ่อนคลาย",
                "label": "Calm / Relaxed",
                "action": "😸 สัตว์เลี้ยงสบายดี ไม่ต้องดำเนินการใด ๆ",
                "priority": "BACKGROUND",
            },
        },
        "wildlife": {
            "distress": {
                "meaning": "ตรวจพบเสียงร้องเตือนภัยจากสัตว์ป่า อาจมีภัยคุกคาม",
                "label": "Distress / Alarm Call",
                "action": "🚨 แจ้งเจ้าหน้าที่พิทักษ์ป่าทันที — ตรวจสอบพื้นที่รอบ ๆ",
                "priority": "CRITICAL",
            },
            "aggressive": {
                "meaning": "สัตว์ป่าแสดงพฤติกรรมก้าวร้าว อาจมีการปกป้องอาณาเขต",
                "label": "Aggressive / Territorial",
                "action": "⚠️ เจ้าหน้าที่ควรเว้นระยะ ห้ามเข้าใกล้จนกว่าจะปลอดภัย",
                "priority": "HIGH",
            },
        },
        "livestock": {
            "distress": {
                "meaning": "สัตว์เศรษฐกิจส่งสัญญาณ distress อาจมีปัญหาสุขภาพหรือสวัสดิภาพ",
                "label": "Distress Signal",
                "action": "🔍 ตรวจสอบสภาพคอกและสัตว์ อาจต้องปรับสภาพแวดล้อม",
                "priority": "HIGH",
            },
        },
    }

    uc_map = mappings.get(use_case, {})
    result = uc_map.get(emotion, {
        "meaning": f"ตรวจพบอารมณ์: {emotion}",
        "label": emotion.capitalize(),
        "action": "📝 บันทึกข้อมูลเพื่อติดตามต่อ",
        "priority": "MEDIUM" if emotion in ("alert", "excited") else "LOW",
    })

    return {
        **result,
        "confidence": confidence,
        "rawFeatures": {k: str(v) if not isinstance(v, (int, float)) else v for k, v in features.items()},
        "details": f"วิเคราะห์จากเสียง: energy={features.get('avg_energy')}, pitch={features.get('pitch_hz')}Hz, pattern={features.get('pattern')}",
    }


def _map_movement(analysis: dict, use_case: str, features: dict, confidence: float) -> dict:
    behavior = analysis.get("behavior", "unknown")

    mappings = {
        "wildlife": {
            "migrating": {
                "meaning": "สัตว์กำลังอพยพตามฤดูกาล เส้นทางปกติ",
                "label": "Seasonal Migration",
                "action": "📡 แจ้งเจ้าหน้าที่เฝ้าระวังเส้นทางล่วงหน้า เพื่อป้องกันความขัดแย้งกับชุมชน",
                "priority": "MEDIUM",
            },
            "fleeing": {
                "meaning": "สัตว์วิ่งหนี! ตรวจพบการเคลื่อนที่เร็วผิดปกติ อาจมีภัยคุกคาม",
                "label": "Fleeing / Emergency",
                "action": "🚨 แจ้งเตือนเร่งด่วน — ตรวจสอบพื้นที่ทันที อาจมีผู้ลักลอบล่าสัตว์",
                "priority": "CRITICAL",
            },
            "foraging": {
                "meaning": "สัตว์กำลังหากิน เคลื่อนไหวตามแบบแผนปกติ",
                "label": "Foraging",
                "action": "✅ พฤติกรรมปกติ บันทึกข้อมูลเพื่อวิจัย",
                "priority": "BACKGROUND",
            },
            "resting": {
                "meaning": "สัตว์กำลังพักผ่อน ตำแหน่งคงที่",
                "label": "Resting",
                "action": "✅ สภาวะปกติ ไม่ต้องดำเนินการ",
                "priority": "BACKGROUND",
            },
            "agitated": {
                "meaning": "สัตว์เคลื่อนไหวกระวนกระวาย อาจมีปัจจัยรบกวน",
                "label": "Agitated",
                "action": "⚠️ ตรวจสอบปัจจัยแวดล้อม อาจมีสัตว์ผู้ล่าหรือเสียงรบกวน",
                "priority": "HIGH",
            },
        },
        "livestock": {
            "agitated": {
                "meaning": "สัตว์เศรษฐกิจเคลื่อนไหวผิดปกติ อาจมีความเครียด",
                "label": "Agitated",
                "action": "🔍 ตรวจสอบสภาพคอก ลดความหนาแน่น ให้น้ำเพิ่ม",
                "priority": "MEDIUM",
            },
        },
    }

    uc_map = mappings.get(use_case, {})
    result = uc_map.get(behavior, {
        "meaning": f"ตรวจพบพฤติกรรม: {behavior}",
        "label": behavior.replace("_", " ").capitalize(),
        "action": "📝 บันทึกข้อมูล",
        "priority": "LOW",
    })

    return {
        **result,
        "confidence": confidence,
        "rawFeatures": {k: str(v) if not isinstance(v, (int, float)) else v for k, v in features.items()},
        "details": f"วิเคราะห์จากการเคลื่อนไหว: velocity={features.get('avg_velocity_kmh')}km/h, distance={features.get('distance_km')}km, dir_changes={features.get('direction_changes')}",
    }


def _map_biosignal(analysis: dict, use_case: str, features: dict, confidence: float) -> dict:
    status = analysis.get("health_status", "unknown")
    alerts = analysis.get("alerts", [])

    mappings = {
        "livestock": {
            "critical": {
                "meaning": "สัตว์มีสัญญาณวิกฤต ต้องดำเนินการทันที",
                "label": "Critical Health Alert",
                "action": "🚨 เรียกสัตวแพทย์ทันที — แยกสัตว์ออกจากฝูง ให้การดูแลเฉพาะ",
                "priority": "CRITICAL",
            },
            "stressed": {
                "meaning": "สัตว์มีสัญญาณความเครียด ค่า cortisol สูงผิดปกติ",
                "label": "Heat Stress",
                "action": "🚿 ลดอุณหภูมิในคอก — เปิดพัดลม/สเปรย์น้ำ ลดความแออัด ให้น้ำเย็น",
                "priority": "HIGH",
            },
            "elevated": {
                "meaning": "ค่าบางตัวสูงกว่าปกติเล็กน้อย ควรติดตาม",
                "label": "Elevated Vitals",
                "action": "📊 ติดตามค่าชีพทุก 30 นาที — หากไม่ลดลงให้ปรึกษาสัตวแพทย์",
                "priority": "MEDIUM",
            },
            "healthy": {
                "meaning": "สัญญาณชีพปกติ สัตว์สุขภาพดี",
                "label": "Healthy",
                "action": "✅ ค่าทั้งหมดปกติ ไม่ต้องดำเนินการ",
                "priority": "BACKGROUND",
            },
        },
        "companion": {
            "healthy": {
                "meaning": "สัตว์เลี้ยงสุขภาพดี ผ่อนคลาย",
                "label": "Relaxed / Content",
                "action": "😸 สัตว์เลี้ยงอารมณ์ดี ไม่ต้องดำเนินการ",
                "priority": "BACKGROUND",
            },
            "stressed": {
                "meaning": "สัตว์เลี้ยงมีความเครียด ควรหาสาเหตุ",
                "label": "Stressed",
                "action": "💆 ลดสิ่งกระตุ้น สร้างสภาพแวดล้อมที่สงบ หากไม่ดีขึ้นปรึกษาสัตวแพทย์",
                "priority": "MEDIUM",
            },
            "critical": {
                "meaning": "สัตว์เลี้ยงมีสัญญาณผิดปกติรุนแรง",
                "label": "Health Emergency",
                "action": "🚨 พาไปพบสัตวแพทย์ทันที",
                "priority": "CRITICAL",
            },
        },
        "wildlife": {
            "critical": {
                "meaning": "สัตว์ป่ามีสัญญาณวิกฤต อาจมีการบุกรุกอาณาเขต",
                "label": "Territorial Stress",
                "action": "🚨 แจ้งเตือนเจ้าหน้าที่ทันที — ตรวจสอบพื้นที่อาณาเขต",
                "priority": "CRITICAL",
            },
            "stressed": {
                "meaning": "สัตว์ป่ามีความเครียดสูง อาจมีปัจจัยรบกวน",
                "label": "Environmental Stress",
                "action": "⚠️ ตรวจสอบปัจจัยแวดล้อม เสียง กลิ่น หรือผู้บุกรุก",
                "priority": "HIGH",
            },
            "healthy": {
                "meaning": "สัตว์ป่าสุขภาพดี สัญญาณชีพปกติ",
                "label": "Healthy",
                "action": "✅ บันทึกข้อมูลเพื่อการวิจัย",
                "priority": "BACKGROUND",
            },
        },
    }

    uc_map = mappings.get(use_case, {})
    result = uc_map.get(status, {
        "meaning": f"สถานะ: {status}",
        "label": status.capitalize(),
        "action": "📝 ติดตามต่อ",
        "priority": "LOW",
    })

    alert_text = " | ".join(alerts) if alerts else "ไม่มี alert"

    return {
        **result,
        "confidence": confidence,
        "rawFeatures": {k: str(v) if not isinstance(v, (int, float)) else v for k, v in features.items()},
        "details": f"Alerts: {alert_text}",
    }


def _default_result(features: dict, confidence: float) -> dict:
    return {
        "meaning": "วิเคราะห์ข้อมูลเบื้องต้นแล้ว",
        "label": "Analysis Complete",
        "confidence": confidence,
        "action": "📝 บันทึกข้อมูลเพื่อติดตามต่อ",
        "priority": "LOW",
        "rawFeatures": features,
        "details": "ใช้ rule-based interpretation",
    }
