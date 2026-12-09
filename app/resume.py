import base64
import mimetypes
from pathlib import Path

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import JsonOutputParser

from app.chains import RESUME_INSTRUCTIONS, llm, resume_chain

IMAGE_TYPES = {".png", ".jpg", ".jpeg", ".webp", ".gif"}


def _from_pdf(path, max_chars=8000):
    pages = PyPDFLoader(path).load()
    text = " ".join(page.page_content for page in pages)
    return resume_chain.invoke({"resume_text": text[:max_chars]})


def _from_image(path):
    # Claude reads the image directly (vision), so no separate OCR library is needed.
    mime = mimetypes.guess_type(path)[0] or "image/png"
    data = base64.b64encode(Path(path).read_bytes()).decode()
    message = HumanMessage(
        content=[
            {"type": "text", "text": RESUME_INSTRUCTIONS},
            {"type": "image_url", "image_url": {"url": f"data:{mime};base64,{data}"}},
        ]
    )
    return (llm | JsonOutputParser()).invoke([message])


def load_resume(path):
    """Read a resume (PDF or image) and return {name, skills, projects}."""
    suffix = Path(path).suffix.lower()
    if suffix == ".pdf":
        return _from_pdf(path)
    if suffix in IMAGE_TYPES:
        return _from_image(path)
    raise ValueError(f"Unsupported file type: {suffix}. Use a PDF or an image.")