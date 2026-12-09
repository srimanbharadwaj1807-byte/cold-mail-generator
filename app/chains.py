from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from langchain_core.prompts import ChatPromptTemplate

from langchain_google_genai import ChatGoogleGenerativeAI
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0.5)

#from langchain_anthropic import ChatAnthropic
#llm = ChatAnthropic(model="claude-sonnet-4-5", temperature=0.5)

#this is the instruction given to the llm to extract the needed details from the resume
RESUME_INSTRUCTIONS = """Extract the candidate's profile from this resume and
return ONLY valid JSON with these keys:
- name: the candidate's full name
- skills: a list of technical and professional skills
- projects: a list of projects, each with the keys title, tech (a list of
  strings) and link (a URL if the resume gives one, otherwise an empty string)
No preamble, no explanation. Do not invent anything that is not in the resume."""
#this code sends the prompt to the llm resume_instructions + the resume itself
resume_prompt = ChatPromptTemplate.from_template(
    RESUME_INSTRUCTIONS + "\n\nRESUME:\n{resume_text}"
)
#shows the workflow 
resume_chain = resume_prompt | llm | JsonOutputParser()

#prompt given to llm to get info from url of a company's career page
extract_prompt = ChatPromptTemplate.from_template(
    """The text below was scraped from a company's careers page.
Extract the job posting and return ONLY valid JSON with these keys:
role, skills (a list of strings), description.
No preamble, no explanation.

TEXT:
{page_text}"""
)
#workflow 
extract_chain = extract_prompt | llm | JsonOutputParser()
#prompt given to generate cold email
email_prompt = ChatPromptTemplate.from_template(
    """You are {sender_name}, writing a formal cold email to a hiring team.

JOB:
{job}

YOUR SKILLS:
{candidate_skills}

YOUR RELEVANT PROJECTS:
{projects}

Write the email following these rules:
- Start with "Subject:" and a clear subject line that includes the job title and your name.
- Greet with "Dear Hiring Team,".
- Length: 120 to 150 words, in 3 short paragraphs.
- Paragraph 1: name the exact role and give one specific reason you are interested in this company, based only on the job description.
- Paragraph 2: connect two or three of YOUR SKILLS to the job's requirements. Mention the projects and include their links where given.
- Paragraph 3: say your resume is attached and ask politely for the opportunity to discuss your application.
- Close with "Kind regards," and your name.

Strict rules:
- Use only the skills and projects listed above. Never invent experience, numbers or employers.
- Never mention skills you lack or apologize for gaps. Focus only on your strengths.
- Do not use filler such as "I am passionate", "deeply inspired" or "I am writing to express my interest".
- Output only the email, with no commentary.
- Do not copy phrases from the job description. Describe the company's goals in your own words.
- Avoid vague phrases such as "modern frameworks", "structured digital tools" or "aligning with". Name the specific technology and what you built with it"""
)
#workflow of generator
email_chain = email_prompt | llm | StrOutputParser()
