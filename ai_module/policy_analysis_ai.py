import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=api_key)

def analyze_policy_with_ai(policy_text):
    prompt = f"""
You are an expert public policy analyst.

Analyze the following policy document and provide:

1. A clear, citizen-friendly summary
2. Overall sentiment (Positive / Neutral / Negative) with reasoning
3. Key impact areas
4. Pros and cons
5. Who benefits the most
6. Why this policy matters (AI explanation)

Return the response in MARKDOWN format.

Policy Text:
{policy_text}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text