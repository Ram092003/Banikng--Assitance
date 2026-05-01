import json
from collections import Counter

FILE_PATH = "data/student_progress.json"


def update_progress(topic, correct):

    try:
        with open(FILE_PATH, "r") as f:
            data = json.load(f)
    except:
        data = {"attempts": [], "weak_topics": []}

    data["attempts"].append({
        "topic": topic,
        "correct": correct
    })

    with open(FILE_PATH, "w") as f:
        json.dump(data, f, indent=4)


def get_weak_topics():

    try:
        with open(FILE_PATH, "r") as f:
            data = json.load(f)
    except:
        return []

    wrong_topics = [
        a["topic"] for a in data["attempts"]
        if a["correct"] == False
    ]

    counter = Counter(wrong_topics)

    weak = [t for t, c in counter.items() if c >= 3]

    return weak