import spacy
import os
import re

nlp = spacy.load("en_core_web_sm")

# ---------------------------
# Clean Answer Extraction
# ---------------------------
def clean_answer(field, text):
    """Extract clean info from spoken answers"""
    if not text:
        return ""

    text = text.strip().lower()

    if field == "name":
        # Remove common prefixes
        text = re.sub(r"^(my name is|i am|myself|this is)\s+", "", text)
        return text.title().strip()

    elif field == "email":
    # Normalize spoken email text
        text = text.lower()

    # Common spoken replacements
        replacements = {
            " at the rate ": "@",
            " at ": "@",
            " dot ": ".",
            " underscore ": "_",
            " dash ": "-",
            " hyphen ": "-",
            " space ": "",
        }
        for k, v in replacements.items():
            text = text.replace(k, v)

    # Remove common filler phrases
        text = re.sub(r"(my email address is|email address is|my email is|email is)\s*", "", text)

    # Remove leftover spaces
        text = text.replace(" ", "")

    # Extract valid email using regex
        match = re.search(r"[a-zA-Z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}", text)
        return match.group(0) if match else text


    elif field == "phone":
        # Extract 10 digit phone number
        digits = re.findall(r"\d+", text)
        return "".join(digits) if digits else text

    elif field == "education":
        # Remove common phrases
        text = re.sub(r"^(i have done|i completed|my education is|i studied)\s+", "", text)
        return text.title()

    elif field == "skills":
        # Normalize into comma-separated list
        from nlp_processor import extract_skills_from_text
        return ", ".join(extract_skills_from_text(text))

    else:
        return text.strip().capitalize()

# ---------------------------
# Skill Extraction
# ---------------------------
def load_skill_list():
    p = "data/skills_list.txt"
    if not os.path.exists(p):
        return []
    with open(p, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]

def extract_skills_from_text(text):
    skills = []
    skill_list = load_skill_list()
    if not skill_list:
        doc = nlp(text)
        return [chunk.text.strip() for chunk in doc.noun_chunks]
    text_low = text.lower()
    for skill in skill_list:
        if skill.lower() in text_low:
            skills.append(skill)
    return list(dict.fromkeys(skills))

# ---------------------------
# Process Interview Answers → Resume
# ---------------------------
def process_answers(answers):
    resume = {
        "Name": clean_answer("name", answers.get("name", "")),
        "Email": clean_answer("email", answers.get("email", "")),
        "Phone": clean_answer("phone", answers.get("phone", "")),
        "Education": clean_answer("education", answers.get("education", "")),
        "Experience": answers.get("experience", ""),
        "Projects": answers.get("projects", ""),
        "Achievements": answers.get("achievements", "")
    }

    # Spoken skills (cleaned + extracted)
    spoken_skills = extract_skills_from_text(answers.get("skills", ""))

    # Skills from MCQ test
    final_skills = []
    skill_test = answers.get("skill_test", {})

    def score_to_cat(s, total):
        if s >= total * 0.8: return "excellent"
        if s >= total * 0.6: return "good"
        if s >= total * 0.4: return "basic"
        return "poor"

    for skill, result in skill_test.items():
        score = result.get("score", 0)
        total = result.get("total", 0)
        cat = score_to_cat(score, total)
        if not spoken_skills or skill.lower() in [s.lower() for s in spoken_skills]:
            if cat=="poor":
                continue
            final_skills.append(f"{skill} ({cat})")

    resume["Skills"] = final_skills

        
    #     skills_from_test.append(f"{skill} ({cat})")

    # # Merge spoken + tested skills
    # combined = []
    # for s in (spoken_skills + skills_from_test):
    #     if s and s not in combined:
    #         combined.append(s)
    # resume["Skills"] = combined

    # Keep raw MCQ results also
    if skill_test:
        resume["SkillTestRaw"] = skill_test

    return resume

# import spacy

# nlp = spacy.load("en_core_web_sm")

# def extract_skills(text):
#     with open("data/skills_list.txt") as f:
#         skills_list = [line.strip() for line in f.readlines()]
#     return [skill for skill in skills_list if skill.lower() in text.lower()]

# def process_answers(answers):
#     resume_data = {
#         "Name": answers.get("name", ""),
#         "Email": answers.get("email", ""),
#         "Phone": answers.get("phone", ""),
#         "Education": answers.get("education", ""),
#         "Skills": extract_skills(answers.get("skills", "")),
#         "Experience": answers.get("experience", ""),
#         "Projects": [answers.get("projects", "")] if answers.get("projects") else [],
#         "Achievements": answers.get("achievements", "")
#     }
#     return resume_data