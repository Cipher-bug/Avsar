from app.jd.pdf_parser import extract_jd_text
from app.jd.parser import parse_job_description


def process_jd_pdf(pdf_path: str, client=None):
    jd_text = extract_jd_text(pdf_path)

    return parse_job_description(
        jd_text=jd_text,
        client=client
    )