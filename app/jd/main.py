
from app.jd.parser import parse_job_description
from app.jd.service import process_jd_pdf


def display_jd(jd):
    print("\n========== EXTRACTED JOB DESCRIPTION ==========")
    print(jd.model_dump_json(indent=4))


def main():

    while True:
        print("\n========== AVSAR: JD ANALYSER ==========")
        print("1. Analyse pasted job description")
        print("2. Analyse JD from PDF")
        print("3. Exit")

        choice = input("\nEnter your choice: ").strip()

        if choice == "1":
            print("\nPaste your Job Description.")
            print("Enter END on a new line when finished.\n")

            lines = []

            while True:
                line = input()

                if line.strip() == "END":
                    break

                lines.append(line)

            jd_text = "\n".join(lines)

            print("\n[Avsar] Job description received.")
            print("[Avsar] Sending JD to Gemini for parsing...")
            print("[Avsar] Please wait...\n")

            try:
                jd = parse_job_description(jd_text)
                display_jd(jd)

            except Exception as e:
                print(f"\nError analysing JD: {e}")

        elif choice == "2":
            pdf_path = input("\nEnter the JD PDF path: ").strip().strip('"')

            print("\n[Avsar] PDF received.")
            print("[Avsar] Extracting text and sending JD to Gemini...")
            print("[Avsar] Please wait...\n")
            
            try:
                jd = process_jd_pdf(pdf_path)
                display_jd(jd)

            except Exception as e:
                print(f"\nError analysing JD PDF: {e}")

        elif choice == "3":
            print("\nExiting JD Analyser.")
            break

        else:
            print("\nInvalid choice. Try again.")


if __name__ == "__main__":
    main()
