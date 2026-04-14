import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=api_key)

def generate_scheme_advice(profile):
    prompt = f"""
You are an AI Government Policy Advisor for Indian citizens.

Analyze the following user profile and recommend relevant government schemes
(Central or State level).

User Profile:
- Age: {profile['age']}
- Gender: {profile['gender']}
- Income: {profile['income']}
- Occupation: {profile['occupation']}
- State: {profile['state']}
- Area Type: {profile['area_type']}
- Need: {profile['need']}

Your response should include:
1. List of suitable schemes (3–5 best options)
2. Key benefits
3. Eligibility criteria
4. How and where to apply
5. Tips to maximize benefits
6. Provide a lists of suitable schemes names (10-20 schemes names)

Make the explanation simple, friendly, and easy to understand.
Format nicely with clear headings.
Use Markdown formatting.
Use bullet points, headings, and clickable links.
"""

    model = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)

    return response.text if response and response.text else "No recommendations generated."
