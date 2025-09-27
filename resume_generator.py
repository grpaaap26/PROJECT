
from docx import Document
import os

def generate_resume(data, outdir="resumes"):
    os.makedirs(outdir, exist_ok=True)
    filename = os.path.join(outdir, f"{data.get('Name','Candidate')}_Resume.docx")

    doc = Document()

    # Title - Candidate Name
    doc.add_heading(data.get("Name", "Candidate"), level=0)

    # Contact Info
    doc.add_paragraph(f"📧 Email: {data.get('Email', '')}")
    doc.add_paragraph(f"📞 Phone: {data.get('Phone', '')}")

    # Education
    doc.add_heading("Education", level=1)
    doc.add_paragraph(data.get("Education", ""))

    # Skills
    doc.add_heading("Skills", level=1)
    skills = data.get("Skills", [])
    if isinstance(skills, list):
        for skill in skills:
            doc.add_paragraph(f" {skill}", style="List Bullet")
    else:
        doc.add_paragraph(str(skills))

    # Experience
    doc.add_heading("Experience", level=1)
    exp = data.get("Experience", "")
    doc.add_paragraph(exp if exp else "Not mentioned")

    # Projects
    doc.add_heading("Projects", level=1)
    proj = data.get("Projects", "")
    doc.add_paragraph(proj if proj else "Not mentioned")

    # Achievements
    doc.add_heading("Achievements", level=1)
    ach = data.get("Achievements", "")
    doc.add_paragraph(ach if ach else "Not mentioned")

    # Save file
    doc.save(filename)
    return filename

# from docx import Document
# import os
# import datetime

# def generate_resume(answers):
#     doc = Document()

#     # Title
#     doc.add_heading("Candidate Resume", 0)

#     # Add each field as paragraph
#     for field, ans in answers.items():
#         doc.add_paragraph(f"{field.capitalize()}: {ans}")

#     # 🔹 Ensure 'resumes' folder exists
#     if not os.path.exists("resumes"):
#         os.makedirs("resumes")

#     # 🔹 Unique filename using timestamp
#     timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
#     filename = f"resumes/resume_{timestamp}.docx"

#     doc.save(filename)
#     return filename



# from docx import Document
# import os

# def create_resume(data, filename="resumes/generated_resume.docx"):
#     os.makedirs("resumes", exist_ok=True)
#     doc = Document()
#     doc.add_heading(data["Name"], 0)

#     doc.add_heading("Education", level=1)
#     doc.add_paragraph(data["Education"])

#     doc.add_heading("Skills", level=1)
#     doc.add_paragraph(", ".join(data["Skills"]))

#     doc.add_heading("Experience", level=1)
#     doc.add_paragraph(data["Experience"])

#     doc.add_heading("Projects", level=1)
#     for proj in data["Projects"]:
#         doc.add_paragraph(proj, style='ListBullet')

#     doc.save(filename)
#     return filename