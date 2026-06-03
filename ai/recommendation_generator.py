from ai.llm_service import ask_llm


def generate_recommendation(data):

    prompt = f"""
You are a senior business strategy consultant.

Business Data:

{data}

Provide:

1. Key observation  
2. Management recommendation
3. Growth opportunity

Maximum 4 sentences.
Business language only.
"""

    return ask_llm(prompt)