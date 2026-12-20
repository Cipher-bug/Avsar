import os
import time
from dotenv import load_dotenv
from google import genai
from app.models import UserProfile
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)

def extract_profile( resume_text: str, resume_links: list[dict]) -> UserProfile:

    prompt = f"""
    You are Avsar, an AI resume parser.

    Extract the candidate's information from the resume below.

    Rules:
    1. Only extract information explicitly present in the resume.
    2. Never invent skills, projects, achievements, or qualifications.
    3. If information is unavailable, use None or an empty list.
    4. Preserve the meaning of project and experience descriptions.
    5. Categorise skills according to the resume.
    6. Use the PDF hyperlinks to identify actual URLs.
    7. Match hyperlinks to personal profiles or projects using their
    position and surrounding resume content.
    8. Never invent, reconstruct, or guess URLs.
    9. If a project has no GitHub repository link, leave github as None.
    10. If a URL cannot be confidently associated with a section,
        do not assign it.
    Resume:
    {resume_text}
    PDF hyperlinks:
    {resume_links}
    """
    start_time = time.time()
    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=UserProfile,
        ),
    )
    print(f"Gemini API time: {time.time() - start_time:.2f} seconds")
    if response.parsed is None:
        raise ValueError("Gemini could not generate a valid profile")

    return response.parsed
    