from ai.llm_service import ask_llm


def generate_report(data):

    prompt = f"""
You are a senior business consultant.

Business Data:

{data}

Generate a professional report with:

1. Executive Summary
2. Key Findings
3. Sales Performance Analysis
4. Category Performance Analysis
5. Regional Performance Analysis
6. Improvement Opportunities
7. Strategic Recommendations
8. Future Growth Opportunities
9. Conclusion

Professional business language.
Maximum 600 words.
"""

    return ask_llm(prompt)