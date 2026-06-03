from ai.llm_service import ask_llm

def generate_insight(question, result):

    prompt = f"""
You are a senior business analyst.

User Question:
{question}

Analytics Result:
{result}

Generate a concise business insight.

Rules:
- Maximum 2 sentences.
- Business language.
- No bullet points.
- Mention trends if possible.
"""

    return ask_llm(prompt)