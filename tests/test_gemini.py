from app.gemini_client import extract_profile
import json
from app.parser import extract_text, extract_links

pdf_path = r"D:\DTU\RESUME\Agrim_Kansal_INTV.pdf"

resume_text = extract_text(pdf_path)
resume_links = extract_links(pdf_path)
profile = extract_profile(resume_text, resume_links)
print(json.dumps(profile.model_dump(), indent=4,ensure_ascii=False))