import json
import re

from ai.llm_service import ask_llm


def parse_query(user_query):

    prompt = f"""
You are a business analytics query parser.

Return ONLY valid JSON.

Do not explain.
Do not use markdown.
Do not use code blocks.
Do not add extra text.

Possible metrics:
- sales
- profit

Possible dimensions:
- category
- region
- month
- product

Possible operations:
- sum
- highest
- trend
- summary
- distribution
- top_products
- recommendation
- report
- forecast

Examples:

Show total sales in 2014

{{
    "metric":"sales",
    "year":2014,
    "operation":"sum"
}}

Show total profit in 2014

{{
    "metric":"profit",
    "year":2014,
    "operation":"sum"
}}

Show monthly sales trend for 2014

{{
    "metric":"sales",
    "year":2014,
    "dimension":"month",
    "operation":"trend"
}}

Which category had highest sales in 2014

{{
    "metric":"sales",
    "year":2014,
    "dimension":"category",
    "operation":"highest"
}}

Show category sales in 2014

{{
    "metric":"sales",
    "year":2014,
    "dimension":"category",
    "operation":"distribution"
}}

Show region sales in 2014

{{
    "metric":"sales",
    "year":2014,
    "dimension":"region",
    "operation":"distribution"
}}

Show top products in 2014

{{
    "metric":"sales",
    "year":2014,
    "operation":"top_products"
}}

Summarize 2014

{{
    "year":2014,
    "operation":"summary"
}}

What should management focus on in 2014

{{
    "year":2014,
    "operation":"recommendation"
}}

Give business recommendations for 2014

{{
    "year":2014,
    "operation":"recommendation"
}}

Generate report for 2014

{{
    "year":2014,
    "operation":"report"
}}

Create executive report for 2014

{{
    "year":2014,
    "operation":"report"
}}

Predict sales for next year

{{
    "operation":"forecast"
}}

Forecast sales for 2015

{{
    "year":2015,
    "operation":"forecast"
}}

IMPORTANT RULES:

If the query contains:
- category sales
- category distribution
- sales by category

Return:

{{
    "metric":"sales",
    "dimension":"category",
    "operation":"distribution"
}}

If the query contains:
- region sales
- sales by region
- regional sales

Return:

{{
    "metric":"sales",
    "dimension":"region",
    "operation":"distribution"
}}

If the query contains:
- top products
- best selling products
- highest selling products

Return:

{{
    "metric":"sales",
    "operation":"top_products"
}}

If the query contains:
- management focus
- recommendation
- business recommendation
- strategic recommendation
- growth opportunity
- management advice
- business advice
- what should management do
- focus areas

Return:

{{
    "operation":"recommendation"
}}

If the query contains:
- report
- executive report
- business report
- management report

Return:

{{
    "operation":"report"
}}

If the query contains:
- predict sales
- forecast sales
- future sales
- next year sales
- sales prediction

Return:

{{
    "operation":"forecast"
}}

Return ONLY valid JSON.

User Query:
{user_query}
"""

    response = ask_llm(prompt)

    response = response.strip()

    print("\n========================")
    print("RAW RESPONSE:")
    print(response)
    print("========================\n")

    # Try direct JSON parse first
    try:
        return json.loads(response)

    except Exception:
        pass

    # Extract JSON if model adds extra text
    match = re.search(
        r'\{[\s\S]*\}',
        response
    )

    if match:

        json_text = match.group()

        print("EXTRACTED JSON:")
        print(json_text)

        return json.loads(json_text)

    raise ValueError(
        f"No JSON found in response: {response}"
    )