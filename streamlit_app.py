import os
import tempfile

import streamlit as st

from app.pipeline import generate_email, get_job_text

st.set_page_config(page_title="Cold Mail Generator", page_icon="✉️")
st.title("Cold Mail Generator")
st.write("Upload your resume, add a job, and get a personalized cold email.")

# ---- Inputs ----
resume_file = st.file_uploader(
    "Resume (PDF or image)", type=["pdf", "png", "jpg", "jpeg", "webp"]
)
mode = st.radio("Job description source", ["Paste text", "Job link"], horizontal=True)
if mode == "Paste text":
    job_input = st.text_area("Paste the job description", height=200)
else:
    job_input = st.text_input("Job posting URL")

# ---- Run ----
if st.button("Generate email", type="primary"):
    if resume_file is None or not job_input.strip():
        st.warning("Please upload a resume and provide a job description or link.")
        st.stop()

    # The uploaded file lives in memory, so save it to a temporary file on disk.
    suffix = os.path.splitext(resume_file.name)[1]
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(resume_file.getvalue())
        tmp_path = tmp.name

    try:
        with st.spinner("Reading your resume and writing the email..."):
            if mode == "Job link":
                job_text = get_job_text(job_input.strip())
            else:
                job_text = job_input
            result = generate_email(tmp_path, job_text)
    except Exception as error:
        st.error(f"Something went wrong: {error}")
    else:
        st.subheader("Your email")
        st.text_area("You can edit it here", result["email"], height=320)
        st.download_button(
            "Download as .txt", result["email"], file_name="cold_email.txt"
        )

        with st.expander("What the AI extracted"):
            st.write("**Candidate:**", result["candidate"].get("name"))
            st.write("**Your skills:**", ", ".join(result["candidate"].get("skills", [])))
            st.write("**Job role:**", result["job"].get("role"))
            st.write("**Job skills:**", ", ".join(result["job"].get("skills", [])))
            st.write("**Projects chosen:**")
            for project in result["projects"]:
                st.write("-", project)
    finally:
        os.remove(tmp_path)