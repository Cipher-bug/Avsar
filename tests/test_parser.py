from app.parser import extract_text, extract_links

pdf_path = r"D:\DTU\RESUME\Agrim_Kansal_INTV.pdf"

text = extract_text(pdf_path)
links = extract_links(pdf_path)

print("EXTRACTED TEXT:")
print(text)

print("\nEXTRACTED LINKS:")
for link in links:
    print(link)