from pymongo import MongoClient
import datetime

# 1. Connection Setup
client = MongoClient("mongodb://localhost:27017/")
db = client["banking_ai"]
users = db["users"]

# ------------------------------------------------
# PROGRESSION & LOCKING LOGIC
# ------------------------------------------------

def update_progression(username, topic, subtopic=None, level=None, score=None):
    """
    User-oda score-ai poruthu levels (Moderate/Advanced) 
    matrum subtopics-ai unlock pannum.
    """
    user = users.find_one({"name": username})
    if not user:
        return

    update_fields = {}

    # --- A. DIFFICULTY LEVEL UNLOCK (Score >= 15/20 in Sectional Test) ---
    if level and score is not None and score >= 15:
        # User ippo entha level-la irukkangnu check pannuvom
        current_unlocked = user.get("progress", {}).get(topic, {}).get("difficulty_unlocked", "Easy")
        
        # Easy-la 15+ edutha Moderate unlock aagum, Mod-la 15+ edutha Adv unlock aagum
        if current_unlocked == "Easy" and level == "Easy":
            update_fields[f"progress.{topic}.difficulty_unlocked"] = "Moderate"
        elif current_unlocked == "Moderate" and level == "Moderate":
            update_fields[f"progress.{topic}.difficulty_unlocked"] = "Advanced"

    # --- B. SUBTOPIC COMPLETION (Score >= 75% in Practice Set) ---
    if subtopic and score is not None and score >= 75:
        # Completed subtopics list-la intha topic-ai add pannuvom
        # $addToSet use pannuvom (duplicate aagama irukka)
        users.update_one(
            {"name": username},
            {"$addToSet": {f"progress.{topic}.completed_subtopics": subtopic}}
        )

    # Database-la level updates-ai save pannuvom
    if update_fields:
        users.update_one({"name": username}, {"$set": update_fields})

# ------------------------------------------------
# HISTORY TRACKING
# ------------------------------------------------

def save_test_result(username, topic, score, total, test_type="practice"):
    """DASHBOARD-kaaga test results-ai save panna."""
    history_entry = {
        "test_type": test_type,
        "topic": topic,
        "score": score,
        "total": total,
        "percentage": (score / total) * 100,
        "date": datetime.datetime.now()
    }
    users.update_one(
        {"name": username},
        {"$push": {"test_history": history_entry}}
    )

# ------------------------------------------------
# USER UTILS
# ------------------------------------------------

def get_user_progress(username):
    """User-oda full progress data-vai return pannum."""
    user = users.find_one({"name": username})
    return user.get("progress", {}) if user else {}         