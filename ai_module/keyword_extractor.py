from sklearn.feature_extraction.text import TfidfVectorizer

def extract_keywords(text, n=8):
    vectorizer = TfidfVectorizer(stop_words='english')
    X = vectorizer.fit_transform([text])
    keywords = vectorizer.get_feature_names_out()
    return keywords[:n].tolist()
