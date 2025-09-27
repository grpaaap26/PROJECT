import speech_recognition as sr
import pyttsx3
import streamlit as st
import json
import os
from nlp_processor import clean_answer

recognizer = sr.Recognizer()

# ---------------- Voice Functions ----------------
def speak(text):
    engine = pyttsx3.init(driverName='sapi5')
    engine.setProperty('rate', 170)
    engine.say(text)
    engine.runAndWait()
    engine.stop()

def listen():
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=1)
        try:
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=15)
            response = recognizer.recognize_google(audio)
            return response.lower()
        except sr.WaitTimeoutError:
            return "No response"
        except sr.UnknownValueError:
            return "Sorry, I didn't catch that."
        except sr.RequestError:
            return "Service error"

# ---------------- MCQ Form ----------------
def run_mcq_form(mcqs, form_key):
    """
    Run MCQs inline and show score immediately.
    Returns True if MCQ is fully done and ready to move to next skill, else False.
    """
    if "mcq_answers" not in st.session_state:
        st.session_state.mcq_answers = {}
    if "mcq_submitted" not in st.session_state:
        st.session_state.mcq_submitted = {}

    # Show previous answers if already submitted
    if st.session_state.mcq_submitted.get(form_key, False):
        prev = st.session_state.mcq_answers[form_key]
        st.markdown("**Your previous answers:**")
        for q, ans in prev["answers"].items():
            st.write(f"- {q} → **{ans}**")
        st.success(f"✅ Your Score: {prev['score']}/{len(mcqs)}")

        # Show Next Skill button
        if st.button("➡️ Next ", key=f"next_{form_key}"):
            return True  # signal to move to next skill
        return False

    # MCQ form   streamlit 
    with st.form(form_key):
        answers = {}
        for i, q in enumerate(mcqs):#    _____________
            
            choice = st.radio(q["question"], q["options"], key=f"{form_key}_q{i}")#option list
            answers[q["question"]] = choice

        submitted = st.form_submit_button("Submit")

        if submitted:
            score = sum(1 for q in mcqs if answers[q["question"]] == q["answer"])
            st.session_state.mcq_answers[form_key] = {"answers": answers, "score": score}
            st.session_state.mcq_submitted[form_key] = True
            st.success(f"✅ Your Score: {score}/{len(mcqs)}")

            return False  # wait for user to click Next Skill

    return False  # not submitted yet


# ---------------- Interview Stages ----------------
def interview_stage1():
    """Voice interview: Personal info + skills"""
    answers_raw = {}
    answers_clean = {}
    qfile = "data/interview_questions.json"
    if not os.path.exists(qfile):
        raise FileNotFoundError(f"{qfile} not found!")

    with open(qfile, "r", encoding="utf-8") as f:
        questions = json.load(f)
    
    for field in ["name", "email", "phone", "education"]:
        speak(questions.get(field, f"Please provide {field}"))
        raw_ans = listen()
        answers_raw[field] = raw_ans
        answers_clean[field] = clean_answer(field, raw_ans)
        
    speak(questions.get("skills", "What are your key technical skills?"))
    raw_skills = listen()
    answers_raw["skills"] = raw_skills
    answers_clean["skills"] = clean_answer("skills", raw_skills)
    return answers_raw, answers_clean, questions

def interview_stage2(answers_raw, answers_clean, questions, matched_skills):
    if not matched_skills:
        return answers_raw, answers_clean

    idx = st.session_state.current_skill_index
    if idx >= len(matched_skills):
        return answers_raw, answers_clean

    skill = matched_skills[idx]    #single skill
    st.markdown(f"### 📝 {skill} Test")

    with open("data/skills_questions.json") as f:
        skill_bank = json.load(f)
    mcqs = skill_bank.get(skill, [])[:20]   # sirf pehle 20 questions

    # mcqs = skill_bank.get(skill, [])#mcqs:ques
    # easy_questions = [q for q in mcqs if q["id"] <= 20]
    # medium_questions = [q for q in mcqs if( q["id"] <=40 and  q["id"] >20)]
    # hard_questions =  [q for q in mcqs if q["id"] >40]
    

    # run_mcq_form returns True only when user clicked Next Skill
    move_next = run_mcq_form(mcqs, form_key=f"mcq_form_{skill}")
    # move_next = run_mcq_form(easy_questions, form_key=f"mcq_form_{skill}")
    

    # Only save the result when user clicks Next Skill
    if move_next:
        mcq_results = st.session_state.mcq_answers[f"mcq_form_{skill}"]
        answers_clean.setdefault("skill_test", {})[skill] = {
            "score": mcq_results["score"],
            "total": len(mcqs)
        }
        answers_raw["skill_test"] = answers_clean["skill_test"]

        st.session_state.current_skill_index += 1
        st.rerun()

    return answers_raw, answers_clean


def interview_stage3(answers_raw, answers_clean, questions):
    speak(questions.get("experience", "Do you have any previous work experience?"))
    exp_ans = listen()
    answers_raw["experience"] = exp_ans
    answers_clean["experience"] = clean_answer("experience", exp_ans)

    if any(w in exp_ans.lower() for w in ["no", "fresher", "none"]):
        answers_raw["projects"] = ""
        answers_clean["projects"] = ""
    else:
        speak(questions.get("projects", "Can you describe one project you have worked on?"))
        proj_ans = listen()
        answers_raw["projects"] = proj_ans
        answers_clean["projects"] = clean_answer("projects", proj_ans)

    speak(questions.get("achievements", "Any achievements or certifications?"))
    ach = listen()
    answers_raw["achievements"] = ach
    answers_clean["achievements"] = clean_answer("achievements", ach if ach.strip() else "Not mentioned")

    return answers_raw, answers_clean