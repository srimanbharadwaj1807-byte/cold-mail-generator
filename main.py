import sys
from app.pipeline import generate_email, get_job_text
def main(resume_path, job_source):
    try:
        result = generate_email(resume_path, get_job_text(job_source))
    except ValueError as error:
        print(error)
        sys.exit(1)
        
    print("Candidate:", result["candidate"].get("name"), "\n")
    print("Extracted job:", result["job"], "\n")
    print(result["email"])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python main.py <resume.pdf or image> <job-posting-url>")
        sys.exit(1)
    main(sys.argv[1], sys.argv[2])