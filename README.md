# Avsar

**An AI-powered job application assistant.**

Avsar aims to simplify and streamline the job application process by understanding a user's resume, maintaining a structured master profile, and eventually helping tailor applications to specific job descriptions.

The goal is to reduce repetitive work while ensuring that every application accurately represents the user's actual skills, experience, and achievements.

> **Project status:** In active development. Resume parsing and profile management are implemented. Job description analysis and application automation are planned.

## Current Features

### 1. Resume Parsing
- Extracts text from PDF resumes using PyMuPDF.
- Extracts hyperlinks from resumes, including online profiles and project links.
- Uses Google's Gemini API to convert unstructured resume content into structured data.
- Validates extracted information using Pydantic models.

### 2. Master Profile Management
- Maintains a structured master profile in JSON format.
- Organises information into sections such as:
  - Personal information
  - Education
  - Coursework
  - Skills
  - Projects
  - Experience
  - Achievements
  - Positions of responsibility
  - Extracurricular activities
  - Online profiles

### 3. Profile Comparison and Updates
- Compares newly extracted resume information with the existing master profile.
- Identifies new and modified information.
- Generates a review of proposed changes.
- Allows users to approve or reject individual changes.
- Applies only approved changes, preserving existing information.

### 4. Profile Management and Backups
- Delete complete profile entries.
- Delete individual details within entries.
- View backup history.
- Restore previous profile versions.
- Automatically create backups before modifying an existing master profile.
- Retain the latest 20 backups.

## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Pydantic | Data modelling and validation |
| PyMuPDF | PDF text and hyperlink extraction |
| Google Gemini API | AI-powered resume information extraction |
| JSON | Master profile storage |
| Pytest | Automated testing |
| python-dotenv | Environment variable management |

## Project Structure

```text
Avsar/
│
├── app/
│   ├── main.py
│   ├── models.py
│   ├── parser.py
│   ├── gemini_client.py
│   ├── compare.py
│   ├── normalization.py
│   ├── review.py
│   ├── profile_updater.py
│   ├── profile_manager.py
│   └── profile_store.py
│
├── data/
│   └── sample_profile.json
│
├── tests/
│   ├── test_main.py
│   ├── test_compare.py
│   ├── test_gemini.py
│   ├── test_parser.py
│   ├── test_profile.py
│   ├── test_profile_manager.py
│   ├── test_profile_store.py
│   ├── test_profile_updater.py
│   └── test_review.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python installed on your system.
- A Google Gemini API key.

### 1. Clone the repository

```bash
git clone https://github.com/Cipher-bug/Avsar.git
cd Avsar
```

### 2. Create a virtual environment

**Windows (CMD):**

```cmd
python -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Use `.env.example` as a reference:

```env
GEMINI_API_KEY=your_api_key_here
```

Replace the placeholder with your actual Gemini API key.

**Important:** Never commit your `.env` file or expose your API key publicly.

### 5. Run Avsar

```bash
python -m app.main
```

## Using Avsar

The application currently provides two main options:

**1. Create / Update Profile**
- On first use, place your resume at `data/my_resume.pdf`.
- Avsar extracts the resume information and asks for confirmation before creating the master profile.
- For subsequent updates, place your updated resume at `data/updated_resume.pdf`.
- Review each proposed change and approve or reject it.

**2. Manage Master Profile**

Manage your existing profile through the CLI:
- Delete complete entries.
- Delete individual details.
- View backup history.
- Restore a previous backup.

## Running Tests

Avsar uses Pytest for automated testing.

Run the complete test suite:

```bash
python -m pytest -v
```

The tests cover resume parsing, profile validation, comparison, review decisions, profile updates, backup management, and restoration.

## Roadmap

The following features are planned for future development:

- [ ] Job Description (JD) parsing and analysis.
- [ ] Extraction of required and preferred skills from job descriptions.
- [ ] Matching job requirements against the master profile.
- [ ] Identification of missing skills and qualification gaps.
- [ ] JD-specific resume customisation.
- [ ] Customised application email generation.
- [ ] Job discovery and application assistance.
- [ ] Automated application workflows with user approval.

## Core Principles

Avsar is being developed around a few important principles:

- **Accuracy over exaggeration:** Never invent skills, qualifications, or experience.
- **User control:** Users review and approve profile changes.
- **Data preservation:** Existing verified information should not disappear simply because it is absent from a newer resume.
- **Transparency:** Users should be able to understand and control changes made to their profiles.

---

**Avsar — Making every job application more personal, accurate, and efficient.**