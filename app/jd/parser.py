from app.gemini_client import create_gemini_client, MODEL_NAME
from app.jd.models import JobDescription
from google.genai import types


def parse_job_description(jd_text: str, client=None) -> JobDescription:

    if not jd_text.strip():
        raise ValueError("Job description cannot be empty")

    if client is None:
        client = create_gemini_client()

    
    prompt = f"""
    You are Avsar, an AI job description parser.

    Extract structured information from the job description below.

    GENERAL RULES:
    1. Extract only information supported by the JD.
    2. Never invent skills, qualifications, experience or details.
    3. If information is unavailable, use None or an empty list.
    4. Preserve the original meaning and important conditions.
    5. Do not assume a requirement is mandatory unless the JD says so.
    6. Do not discard relevant information just because it does not fit
       neatly into one field.

    JOB TITLE AND DESCRIPTION:
    1. Extract the advertised designation as job_title.
    2. Do not invent a more specific title.
    3. Use role_summary for a concise explanation of the actual role.
    4. Use description for a concise overview of the opportunity,
       not merely the company's introduction.

    SKILL CLASSIFICATION:
    1. required_skills:
       Technical skills explicitly stated as mandatory or essential.
    2. preferred_skills:
       Technical skills explicitly described as preferred, desirable,
       helpful or good to have.
    3. candidate_qualities:
       Personal attributes and soft skills expected from candidates,
       such as communication, leadership, teamwork, curiosity,
       ownership and adaptability.
    4. Keep individual skills separate wherever possible.
       For example, extract distributed systems, concurrency and
       multithreading as separate skills when explicitly mentioned.
    5. A skill may appear in both required_skills and preferred_skills
       if the JD explicitly mentions it in both categories.
    6. Do not treat company values or general culture descriptions
       as candidate requirements unless the JD connects them to
       the candidate or role.
    7. Preserve qualifiers and conditions exactly.
       Words such as "preferably", "ideally", "one or more",
       "either/or" and "such as" must not be ignored.
    8. Do not classify a preferred skill as required.
    9. When a requirement allows alternatives, preserve the
       alternative structure instead of treating every option
       as individually mandatory.

    QUALIFICATIONS AND ELIGIBILITY:
    1. required_qualifications:
       Extract formal educational requirements, degrees and
       certifications explicitly required by the JD.
    2. eligibility_criteria:
       Extract conditions concerning graduation year, current
       academic year, availability, work authorization, relocation
       and other conditions for being eligible to apply.
    3. Do not put soft skills or ordinary technical skills in
       required_qualifications.
    4. Preserve important eligibility conditions and dates.
    5. Do not infer eligibility requirements.
    6. Do not duplicate the same requirement across
       required_qualifications and eligibility_criteria.
    7. Keep professional experience requirements in
       experience_required, not eligibility_criteria.

    EXPERIENCE:
    1. experience_required:
       Extract explicitly stated mandatory experience requirements,
       including minimum or maximum years and relevant experience.
    2. preferred_experience:
       Extract experience or technical competencies explicitly
       described as preferred or desirable.
    3. Do not put ordinary technical skills into preferred_experience
       when they are already clearly described as skills.
    4. Do not confuse a skill requirement with a years-of-experience
       requirement.
    5. experience_required should contain only explicit
       professional experience requirements.
    6. Do not copy general technical skill requirements
       into experience_required.

    RESPONSIBILITIES:
    1. Extract actual duties and responsibilities of the role.
    2. Preserve their original meaning.
    3. Keep responsibilities separate from skills and qualifications.
    4. Do not include company benefits, application instructions
       or general internship programme activities as job responsibilities.

    ADDITIONAL INFORMATION:
    1. Extract company, location, duration and industry when available.
    2. Preserve multiple possible locations.
    3. Do not infer missing locations, durations or industries.
    4. Use the industry only when supported by the JD.

    JOB DESCRIPTION:
    {jd_text}
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=JobDescription,
        ),
    )

    if response.parsed is None:
        raise ValueError("Gemini could not generate a valid job description")

    return response.parsed