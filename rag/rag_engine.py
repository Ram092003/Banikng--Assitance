import json
import numpy as np
import faiss
import requests
from sentence_transformers import SentenceTransformer


class BankingRAG:

    def __init__(self, api_key):

        self.api_key = api_key

        self.model = SentenceTransformer("all-MiniLM-L6-v2")

        with open("data/dataset.json", "r", encoding="utf-8") as f:
            self.data = json.load(f)

        self.texts = []

        for q in self.data:

            text = f"""
Topic: {q.get('topic')}
Subtopic: {q.get('sub_topic')}
Question: {q.get('question')}
Explanation: {q.get('explanation')}
"""

            self.texts.append(text)

        embeddings = self.model.encode(self.texts)

        dimension = embeddings.shape[1]

        self.index = faiss.IndexFlatL2(dimension)

        self.index.add(np.array(embeddings))


    # ---------------- SEARCH DATASET ----------------
    def search(self, query, k=3):

        query_vector = self.model.encode([query])

        D, I = self.index.search(np.array(query_vector), k)

        results = []

        for idx in I[0]:
            results.append(self.texts[idx])

        return results


    # ---------------- MAIN TUTOR FUNCTION ----------------
    def tutor(self, query):

        context = self.search(query)

        context_text = "\n".join(context)

        prompt = f"""
You are a banking exam tutor.

Use the following dataset context when answering.

Dataset Context:
{context_text}

User Query:
{query}

Rules:
- Follow banking exam patterns
- Generate questions similar to dataset
- Explain clearly like a tutor
"""

        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "openai/gpt-4o-mini",
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.7,
                "max_tokens": 800
            }
        )

        result = response.json()

        if "choices" not in result:

            if "error" in result:
                return f"API Error: {result['error']['message']}"

            return str(result)

        return result["choices"][0]["message"]["content"]


    # ---------------- AI QUESTION GENERATOR ----------------
    def generate_question(self, topic):

        examples = self.search(topic, k=3)

        context = "\n".join(examples)

        prompt = f"""
You are a banking exam question generator.

Topic: {topic}

Here are example questions from dataset:

{context}

Generate ONE NEW question similar to these patterns.

Rules:
- Banking exam level
- MCQ format
- 4 options
- Provide correct answer
- Provide explanation

Format exactly like this:

Question:
Options:
A)
B)
C)
D)

Answer:
Explanation:
"""

        response = requests.post(
            url="https://openrouter.ai/api/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "openai/gpt-4o-mini",
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.8,
                "max_tokens": 600
            }
        )

        result = response.json()

        if "choices" not in result:

            if "error" in result:
                return f"API Error: {result['error']['message']}"

            return str(result)

        return result["choices"][0]["message"]["content"]


    # ---------------- AI QUESTION PARSER ----------------
    def parse_ai_question(self, text):

        lines = text.split("\n")

        question = ""
        options = {"A": "", "B": "", "C": "", "D": ""}
        answer = ""
        explanation = ""

        mode = ""

        for line in lines:

            line = line.strip()

            if line.lower().startswith("question"):
                question = line.split(":", 1)[-1].strip()

            elif line.startswith("A"):
                options["A"] = line.split(")", 1)[-1].strip()

            elif line.startswith("B"):
                options["B"] = line.split(")", 1)[-1].strip()

            elif line.startswith("C"):
                options["C"] = line.split(")", 1)[-1].strip()

            elif line.startswith("D"):
                options["D"] = line.split(")", 1)[-1].strip()

            elif line.lower().startswith("answer"):
                answer = line.split(":", 1)[-1].strip()

            elif line.lower().startswith("explanation"):
                mode = "exp"

            elif mode == "exp":
                explanation += line + " "

        return {
            "question": question,
            "options": options,
            "answer": answer,
            "explanation": explanation
        }

def generate_pattern_questions(self, topic, count=5):

    examples = self.search(topic, k=5)

    context = "\n".join(examples)

    prompt = f"""
You are a banking exam question generator.

Topic: {topic}

Below are real banking exam questions.

{context}

Understand the pattern of these questions.

Generate {count} NEW questions following the SAME pattern.

Rules:
- Banking exam difficulty
- MCQ format
- 4 options
- Include answer
- Include explanation

Format:

Question:
Options:
A)
B)
C)
D)

Answer:
Explanation:
"""

    response = requests.post(
        url="https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        },
        json={
            "model": "openai/gpt-4o-mini",
            "messages": [
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.9,
            "max_tokens": 900
        }
    )

    result = response.json()

    if "choices" not in result:

        if "error" in result:
            return f"API Error: {result['error']['message']}"

        return str(result)

    return result["choices"][0]["message"]["content"]

def parse_multiple_questions(self, text):

    questions = []

    parts = text.split("Question:")

    for part in parts:

        part = part.strip()

        if part == "":
            continue

        parsed = self.parse_ai_question("Question:" + part)

        questions.append(parsed)

    return questions