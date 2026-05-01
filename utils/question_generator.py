from rag.rag_engine import BankingRAG

API_KEY = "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"

rag = BankingRAG(API_KEY)


def generate_similar_questions(question, topic, subtopic):

    prompt = f"""
You are a banking exam question generator.

Original question:
{question}

Topic: {topic}
Subtopic: {subtopic}

Generate 3 similar banking exam questions.

Rules:
- Same pattern
- Same difficulty
- MCQ format
- Options A B C D
"""

    result = rag.tutor(prompt)

    return result