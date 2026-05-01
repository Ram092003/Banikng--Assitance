# progression_engine.py

def distribute_days(total_days):
    """Calculates day distribution based on banking exam weightage."""
    
    # 🔥 ERROR FIX: total_days None-ah iruntha default-ah 60-nu maathiduvom
    if total_days is None or total_days == 0:
        total_days = 60
        
    weights = {
        "Quantitative Aptitude": 0.40,
        "Reasoning": 0.35,
        "English": 0.25
    }
    
    plan = {}
    for topic, weight in weights.items():
        # Ippo total_days kandippa number-ah irukkum, so multiplication error varaathu
        topic_days = round(total_days * weight)
        plan[topic] = {
            "total_days": topic_days,
            "difficulty_split": {
                "Easy": round(topic_days * 0.25),
                "Moderate": round(topic_days * 0.35),
                "Advanced": round(topic_days * 0.40)
            }
        }
    return plan