import re
import sys

from langchain_community.document_loaders import WebBaseLoader

from app.chains import email_chain, extract_chain
from app.portfolio import Portfolio
from app.resume import load_resume


def clean_text(text, max_chars=6000):
    text = re.sub(r"<[^>]*?>", " ", text)   # strip leftover HTML tags
    text = re.sub(r"http\S+", " ", text)    # strip URLs
    text = re.sub(r"\s+", " ", text)        # collapse whitespace
    return text.strip()[:max_chars]  

def get_job_text(source):
    # A link is scraped from the web; anything else is treated as a text file.
    if source.startswith("http"):
        return WebBaseLoader(source).load()[0].page_content
    with open(source, encoding="utf-8") as f:
        return f.read()

def generate_email(resume_path, job_text):
    """Run the whole pipeline and return everything as a dictionary."""
    # 1. Read the resume
    candidate = load_resume(resume_path)

    # 2. Extract the job info
    job = extract_chain.invoke({"page_text": clean_text(job_text)})
    if isinstance(job, list):  # model sometimes returns several jobs
        job = job[0]
    if not job.get("skills"):
        raise ValueError(
            "No job skills were found in that text. Try pasting the job description directly."
        )

    # 3. Match the candidate's projects to the job
    portfolio = Portfolio()
    portfolio.load_projects(candidate.get("projects", []))
    projects = portfolio.find_projects(job["skills"])

    # 4. Write the email
    email = email_chain.invoke(
        {
            "sender_name": candidate.get("name", "Your Name"),
            "job": job,
            "candidate_skills": ", ".join(candidate.get("skills", [])),
            "projects": projects,
        }
    )
    return {"candidate": candidate, "job": job, "projects": projects, "email": email}