# ResumeIQ – Resume Analyzer

A Flask college project that reads text-based PDF resumes, extracts contact details and technical skills, compares the resume against a job description, and provides an explainable match estimate.

## Features
- PDF upload (5 MB limit)
- PDF text extraction with PyMuPDF
- Basic name, email and phone detection
- Technical skill extraction from a curated dictionary
- TF-IDF + cosine similarity comparison
- Matched and missing skills
- Resume section checklist and improvement suggestions
- Responsive results dashboard
- Uploaded PDF is deleted after analysis
- No paid AI API required

## Setup on Windows
1. Install Python 3.10 or newer.
2. Extract this ZIP and open the `ResumeIQ` folder in VS Code.
3. In terminal run:
   `py -m venv venv`
4. Activate:
   `venv\\Scripts\\activate`
5. Install:
   `python -m pip install --upgrade pip`
   `pip install -r requirements.txt`
6. Run:
   `python app.py`
7. Open `http://127.0.0.1:5000`

## macOS/Linux
`python3 -m venv venv`
`source venv/bin/activate`
`pip install -r requirements.txt`
`python app.py`

## Notes
- Scanned/image-only PDFs are not supported yet; OCR can be added later.
- Name and skill extraction are heuristic and may miss information.
- The score is an educational estimate, not an actual ATS score or hiring decision.
- This version processes files temporarily and deletes the uploaded PDF after analysis.
- Before public deployment, add CSRF protection, stronger secret management, rate limiting and privacy controls.

## Future enhancements
OCR, DOCX support, semantic embeddings, saved reports, user accounts, PDF export and automated tests.
