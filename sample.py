import openai
import json
import re
from PyPDF2 import PdfReader

# ------------------ CONFIG ------------------
openai.api_key = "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"  # Replace with your API key

# Hardcoded Gyannidhi courses
# Gyannidhi 8 top-level courses with core skills
gyannidhi_courses_data = [
    {"job_role": "Product Designer", "core_skills": ["Design principles", "UI/UX", "Prototyping"]},
    {"job_role": "Domain Expert and V&V Engineer", "core_skills": ["Verification", "Validation", "Testing"]},
    {"job_role": "PCB Design Engineer Job Role", "core_skills": ["PCB layout", "Signal integrity", "Footprints"]},
    {"job_role": "Electronic Product Integration Job Role", "core_skills": ["Voltage", "Current", "Connectors", "Cables", "Electro-mechanical assembly"]},
    {"job_role": "Procurement Specialist for Electronic Product Development", "core_skills": ["Vendor management", "Component sourcing"]},
    {"job_role": "Mechanical Design Engineer Job Role", "core_skills": ["CAD", "Mechanical assembly", "Thermal analysis"]},
    {"job_role": "Techno-Managerial Product Manager Job Role", "core_skills": ["Project management", "Coordination", "Documentation"]},
    {"job_role": "Firmware / Software Developer", "core_skills": ["C/C++", "Matlab", "Simulink", "PLC", "Software development"]}
]


# Example mapping of JD keywords to Gyannidhi courses


# ------------------ FUNCTIONS ------------------

def extract_text_from_pdf(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""
    for page in reader.pages:
        text += page.extract_text() + "\n"
    return text

def call_openai(prompt):
    """Call OpenAI Responses API to extract JSON info"""
    response = openai.responses.create(
        model="gpt-4.1-mini",
        input=prompt
    )
    # Extract text properly
    texts = []
    for msg in response.output:
        if msg.type == "message" and msg.content:
            for c in msg.content:
                if c.type == "output_text":
                    texts.append(c.text)
    return "\n".join(texts)

def parse_json_response(response_text):
    # Remove ```json ... ``` if present
    cleaned_text = re.sub(r"```json|```", "", response_text).strip()
    return json.loads(cleaned_text)

def extract_resume_details(resume_text):
    prompt = f"""
You are an expert resume parser. Extract the following from the resume text below in JSON format:
- name
- email
- phone
- dob (if available)
- skills (list all technical skills)
Return only valid JSON.

Resume Text:
{resume_text}
"""
    response_text = call_openai(prompt)
    try:
        student_data = parse_json_response(response_text)
    except Exception as e:
        raise ValueError(f"Failed to parse JSON from model. Response was:\n{response_text}") from e
    return student_data

def extract_jd_skills(jd_text):
    prompt = f"""
You are an expert job analyst. Extract all required skills, keywords and technical expertise from the following JD in JSON array format. Example:
["Python", "SQL", "React JS"]

JD Text:
{jd_text}
"""
    response_text = call_openai(prompt)
    try:
        jd_skills = parse_json_response(response_text)
    except:
        # fallback: simple keyword split
        jd_skills = [word.strip() for word in jd_text.split(",") if word.strip()]
    return jd_skills

def map_courses(missing_skills):
    """
    Map missing skills to top-level Gyannidhi courses dynamically.
    """
    courses_to_take = set()
    for skill in missing_skills:
        for course in gyannidhi_courses_data:
            # Check if any core skill in the course matches the missing skill
            for core_skill in course["core_skills"]:
                if skill.lower() in core_skill.lower() or core_skill.lower() in skill.lower():
                    courses_to_take.add(course["job_role"])
    return list(courses_to_take)


# ------------------ MAIN ------------------

def main():
    resume_path = input("Enter Resume PDF path: ").strip()
    jd_path = input("Enter JD text file path: ").strip()

    # Extract text
    resume_text = extract_text_from_pdf(resume_path)
    with open(jd_path, "r", encoding="utf-8") as f:
        jd_text = f.read()

    # Extract student info
    student_info = extract_resume_details(resume_text)

    # Extract JD skills
    jd_skills = extract_jd_skills(jd_text)

    # Compare skills
    resume_skills = [s.lower() for s in student_info.get("skills", [])]
    missing_skills = [s for s in jd_skills if s.lower() not in resume_skills]

    # Map missing skills to Gyannidhi courses
    courses_to_take = map_courses(missing_skills)

    # Final output
    output = {
        "student_details": student_info,
        "resume_skills": student_info.get("skills", []),
        "jd_skills": jd_skills,
        "missing_skills": missing_skills,
        "recommended_courses": courses_to_take
    }

    print("\n--- Dashboard JSON Output ---")
    print(json.dumps(output, indent=4))

if __name__ == "__main__":
    main()
