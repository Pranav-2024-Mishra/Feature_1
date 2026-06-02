skills_list = [
    "python","sql","excel","tableau","power bi",
    "machine learning","deep learning","nlp",
    "pandas","numpy","scikit-learn",
    "tensorflow","pytorch","keras",
    "aws","azure","gcp",
    "hadoop","spark","kafka",
    "docker","kubernetes",
    "git","github",
    "java","c++","r",
    "data analysis","data visualization",
    "etl","data engineering","statistics"
]

def extract_skills(text):
    text = text.lower()
    return [skill for skill in skills_list if skill in text]