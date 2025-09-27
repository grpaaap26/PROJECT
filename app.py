import streamlit as st
import json
from interview import interview_stage1, interview_stage2, interview_stage3
from nlp_processor import process_answers
from resume_generator import generate_resume
import os

st.title("🤖 AI Virtual Interviewer With Real-Time Candidate Evaluation ")

st.markdown(
   """
**Interview Flow:**
1. Voice Q&A (personal info + skills)  
2. Skill Test (MCQs, one skill at a time) → Pauses until submitted  
3. Voice Q&A continues (experience, projects, achievements)  
4. Resume generation with passed skills  
"""
)

# ---------------- Session State ----------------
if "stage" not in st.session_state:
    st.session_state.stage = 0
if "answers_raw" not in st.session_state:
    st.session_state.answers_raw = {}
if "answers_clean" not in st.session_state:
    st.session_state.answers_clean = {}
if "questions" not in st.session_state:
    st.session_state.questions = {}
if "matched_skills" not in st.session_state:
    st.session_state.matched_skills = []
if "current_skill_index" not in st.session_state:
    st.session_state.current_skill_index = 0

# ---------------- Stage 0: Start Interview ----------------
if st.session_state.stage == 0:
    if st.button("▶️ Start Interview"):
        answers_raw, answers_clean, questions = interview_stage1()
        st.session_state.answers_raw = answers_raw
        st.session_state.answers_clean = answers_clean
        st.session_state.questions = questions

        # Determine matched skills from clean data
        candidate_input = answers_clean.get("skills", "").lower()
        candidate_words = [w.strip() for w in candidate_input.replace(",", " ").split()]
        matched_skills = []
        with open("data/skills_questions.json", "r") as f:
            skill_bank = json.load(f)
        for skill_name in skill_bank.keys():
            skill_lower = skill_name.lower() 
            if any(word in skill_lower for word in candidate_words):
                matched_skills.append(skill_name)
        st.session_state.matched_skills = matched_skills

        st.session_state.stage = 1
        st.rerun()

# ---------------- Stage 1: MCQ Tests ----------------
# ---------------- Stage 1: MCQ Tests ----------------
elif st.session_state.stage == 1:
    if st.session_state.current_skill_index < len(st.session_state.matched_skills):
        answers_raw, answers_clean = interview_stage2(
            st.session_state.answers_raw,
            st.session_state.answers_clean,
            st.session_state.questions,
            st.session_state.matched_skills
        )
        st.session_state.answers_raw = answers_raw
        st.session_state.answers_clean = answers_clean
    else:
        st.session_state.stage = 2
        st.rerun()

# elif st.session_state.stage == 1:
#     if st.session_state.current_skill_index < len(st.session_state.matched_skills):
#         answers_clean = st.session_state.answers_clean
#         answers_raw = st.session_state.answers_raw

#         answers_clean = interview_stage2(
#             answers_clean,
#             st.session_state.questions,
#             st.session_state.matched_skills
#         )

#         # copy skill test results to raw as well
#         answers_raw["skill_test"] = answers_clean.get("skill_test", {})

#         st.session_state.answers_raw = answers_raw
#         st.session_state.answers_clean = answers_clean
#     else:
#         st.session_state.stage = 2
#         st.rerun()

# ---------------- Stage 2: Voice Interview Continuation ----------------
elif st.session_state.stage == 2:
    answers_raw, answers_clean = interview_stage3(
        st.session_state.answers_raw,
        st.session_state.answers_clean,
        st.session_state.questions
    )
    st.session_state.answers_raw = answers_raw
    st.session_state.answers_clean = answers_clean
    st.session_state.stage = 3
    st.rerun()

# ---------------- Stage 3: Show Results + Resume ----------------
elif st.session_state.stage == 3:
    answers_raw = st.session_state.answers_raw
    answers_clean = st.session_state.answers_clean

    # ---------------- Show Interview Responses (raw but email/phone cleaned) ----------------
    st.subheader("🎤 Interview Responses")
    raw_display = answers_raw.copy()
    raw_display["phone"] = answers_clean.get("phone", raw_display.get("phone", ""))
    raw_display["email"] = answers_clean.get("email", raw_display.get("email", ""))
    st.json(raw_display)

    # ---------------- Skill Test Results ----------------
    skill_results = answers_clean.get("skill_test", {})
    passed_skills = []
    if skill_results:
        st.subheader("📝 Skill Test Results")
        for skill, result in skill_results.items():
            st.info(f"{skill}: {result['score']} / {result['total']}")
            if result["score"] >= int(0.6 * result["total"]):
                passed_skills.append(skill)

    # ---------------- Final Resume Data ----------------
    resume_data = process_answers(answers_clean)
    resume_data["skills"] = passed_skills
    st.subheader("📄 Extracted Resume Data")
    st.json(resume_data)

    file = generate_resume(resume_data)
    with open(file, "rb") as f:
        st.download_button("📥 Download Resume", f, file_name=os.path.basename(file))
# ---------------- Stop Button (always visible) ----------------
st.markdown("---")
# ---------------- Stop Button (show only after interview started) ----------------
if st.session_state.stage in [1, 2, 3]:
    st.markdown("---")
    if st.button("⏹️ Stop"):
        # Reset all session state variables
        st.session_state.stage = 0
        st.session_state.answers_raw = {}
        st.session_state.answers_clean = {}
        st.session_state.questions = {}
        st.session_state.matched_skills = []
        st.session_state.current_skill_index = 0
        st.rerun()



# """
# if st.button("Start Interview (Voice)"):
#     st.write("🎤 Interview Started... Please Speak.")
#     answers = start_interview()
#     st.success("✅ Interview Completed")

#     st.subheader("Interview Responses")
#     st.json(answers)

#     mcq_score = answers.get("skill_test", {}).get("score", 0)
#     if mcq_score > 0:
#         st.info(f"MCQ Score: {mcq_score}/{len(answers['skill_test'].get('answers', []))}")

#     resume_data = process_answers(answers)
#     st.subheader("Extracted Resume Data")
#     st.json(resume_data)

#     file = generate_resume(resume_data)
#     with open(file, "rb") as f:
#         st.download_button("📥 Download Resume", f, file_name=os.path.basename(file))

#  """

# st.markdown("---")
# st.write("Other tools:")
# if st.button("Run Video Analysis (Open Webcam)"):
#     st.write("▶️ Run `python video_analysis.py` in terminal (webcam access needed).")
#     st.info("Streamlit can't open local webcam reliably; run video_analysis.py directly.")


# import streamlit as st
# import json
# from interview import start_interview
# from nlp_processor import process_answers
# from resume_generator import generate_resume




# st.title("🤖 AI Interview Bot & Resume Generator")

# if st.button("Start Interview"):
#     st.write("🎤 Interview Started... Please Speak!")
#     answers = start_interview()
#     st.success("✅ Interview Completed")

#     st.subheader("Interview Responses")
#     st.json(answers)

#     resume_data = process_answers(answers)
#     st.subheader("Extracted Resume Data")
#     st.json(resume_data)

#     file = generate_resume(resume_data)
#     with open(file, "rb") as f:
#         st.download_button("📥 Download Resume", f, file_name="resume.docx")













# import streamlit as st
# from interview import start_interview
# from resume_builder import generate_resume
# from skill_test_ui import skill_test
# from video_analysis import analyze_video

# st.set_page_config(page_title="AI Interview Bot", layout="wide")

# st.title("🤖 AI Interview Assistant")

# if "answers" not in st.session_state:
#     st.session_state["answers"] = {}
# if "skills_result" not in st.session_state:
#     st.session_state["skills_result"] = {}

# menu = st.sidebar.radio("Navigation", ["Interview", "Skill Test", "Video Analysis", "Resume"])

# # 1. Conduct Interview (Voice Q&A)
# if menu == "Interview":
#     st.header("🎤 Interview Q/A")
#     if st.button("Start Interview"):
#         answers = start_interview()
#         st.session_state["answers"] = answers
#         st.success("Interview completed! Now go to Skill Test.")

# # 2. Skill Test
# elif menu == "Skill Test":
#     st.header("📝 Skill Assessment")
#     if "skills" in st.session_state["answers"]:
#         skills = st.session_state["answers"]["skills"].split(",")
#         for skill in skills:
#             skill = skill.strip()
#             result = skill_test(skill)
#             if result:
#                 st.session_state["skills_result"][skill] = result
#     else:
#         st.warning("Please complete the interview first (mention your skills).")

# # 3. Video Analysis
# elif menu == "Video Analysis":
#     st.header("🎥 Video Confidence Analysis")
#     if st.button("Start Video Analysis"):
#         report = analyze_video()
#         st.json(report)

# # 4. Resume Generation
# elif menu == "Resume":
#     st.header("📄 Resume Builder")
#     resume = generate_resume(
#         st.session_state["answers"],
#         st.session_state["skills_result"]
#     )
#     st.json(resume)
#     st.success("Resume generated successfully!")


