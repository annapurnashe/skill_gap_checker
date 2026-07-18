Skill Gap Checker

A web application that uses AI to compare your resume skills with job description requirements.

Features

- Upload Resume (PDF or TXT)
- AI extracts skills automatically
- Shows matched skills
- Shows missing skills
- Shows match percentage
- Clean and responsive design


Project Structure
text
skill_gap_checker/
├── app.py
├── requirements.txt
├── templates/
│   └── index.html
└── README.md



Tech Stack

- Python 3.10
- Flask
- Groq AI API
- PyPDF2
- HTML, CSS, JavaScript

How to Run
1. Install Dependencies
pip install -r requirements.txt

2. Create .env File
GROQ_API_KEY=your_api_key_here
FLASK_ENV=development

3. Run the App
python app.py

