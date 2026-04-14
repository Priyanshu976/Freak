import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=api_key)

model = genai.GenerativeModel("gemini-2.5-flash")

def analyze_policy(text):

    # Limit input to control token usage
    text = text[:4000]

    prompt = f"""
You are an AI Policy Analysis Expert.

Analyze the following government policy document and provide:

1. A concise summary (5-8 sentences)
2. Overall sentiment (Positive, Neutral, or Negative)
3. Key impact area (Education, Healthcare, Economy, Employment, Environment, General)
4. 5 important keywords

Policy Document:
{text}

Return output in this format:

Summary:
...

Sentiment:
...

Impact Area:
...

Keywords:
...
"""

    response = model.generate_content(prompt)

    return response.text if response and response.text else "Analysis not generated."
