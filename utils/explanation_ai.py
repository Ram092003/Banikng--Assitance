from rag.rag_engine import BankingRAG

rag = BankingRAG()


def generate_explanation(question):

    prompt = f"""
You are a banking exam tutor.

Explain the following question step by step.

Rules:
1. Explain clearly like teaching a student.
2. Show calculation steps.
3. Use simple language.
4. Banking exam preparation style explanation.

Question:
{question}

Give final answer explanation step by step.
"""

    return rag.tutor(prompt)