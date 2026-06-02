from utils.skill_extractor import extract_skills

def analyze_resume(text, required_skills):

    user_skills = extract_skills(text)

    matched = set(user_skills) & set(required_skills)

    score = 0
    if len(required_skills) > 0:
        score = (len(matched) / len(required_skills)) * 100

    missing = list(set(required_skills) - set(user_skills))

    return round(score,2), user_skills, missing