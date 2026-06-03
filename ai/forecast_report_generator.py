from ai.llm_service import ask_llm


def generate_forecast_report(forecast_data):

    prompt = f"""
You are a senior business consultant.

Forecast Data:

{forecast_data}

Generate:

1. Executive Summary
2. Forecast Analysis
3. Business Impact
4. Risks
5. Growth Opportunities
6. Strategic Recommendations
7. Conclusion

Professional business language.
Maximum 500 words.
"""

    return ask_llm(prompt)