import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.models import UserProfile


def create_gemini_client():
    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env file")

    return genai.Client(api_key=api_key)


def extract_profile(
    resume_text: str,
    resume_links: list[dict],
    client=None
) -> UserProfile:

    if client is None:
        client = create_gemini_client()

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
    7. Match hyperlinks using their anchor text and surrounding context.
    8. Never invent, reconstruct, or guess URLs.
    9. If a project has no GitHub repository link, leave github as None.
    10. If a URL cannot be confidently associated with a section,
        do not assign it.

    Hyperlink and Online Profile Extraction:

    Each hyperlink contains:
    - page: PDF page number.
    - text: Best-effort visible anchor text.
    - context: Surrounding text from the same horizontal row.
    - url: Actual hyperlink destination extracted from the PDF.
    - position: Coordinates of the hyperlink on the page.

    Follow these rules:
    1. Use the URL as the authoritative source.
    2. Use anchor text as the primary identification clue.
    3. Use context to understand the link's purpose.
    4. Context may contain unrelated text, especially in two-column resumes.
    5. Distinguish personal profiles from project demonstrations.
    6. Recognize GitHub, LinkedIn, LeetCode, Codeforces and other platforms.
    7. Do not discard valid links merely because they appear more than once.
    8. If a link cannot be confidently classified, leave it unresolved.
    9. Never treat meaningless icon glyphs as reliable anchor text.
    10. Never modify or manufacture URLs.

    Resume:
    {resume_text}

    PDF hyperlinks:
    {resume_links}
    """

    response = client.models.generate_content(
        model="gemini-3.8-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=UserProfile,
        ),
    )

    if response.parsed is None:
        raise ValueError("Gemini could not generate a valid profile")

    return response.parsed
