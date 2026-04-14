def classify_impact(text):
    text = text.lower()

    if "education" in text or "student" in text:
        return "Education"
    elif "health" in text or "hospital" in text:
        return "Healthcare"
    elif "tax" in text or "economy" in text:
        return "Economy"
    elif "employment" in text or "job" in text:
        return "Employment"
    else:
        return "General"
