from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from groq import Groq
import os
from dotenv import load_dotenv
import json
import re
import codecs
import PyPDF2

load_dotenv()

app = Flask(__name__)
CORS(app)

client = Groq(api_key=os.getenv('GROQ_API_KEY'))

def extract_text_from_pdf(file):
    """Extract text from PDF file object"""
    try:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        return text
    except Exception as e:
        print(f"Error extracting PDF: {e}")
        return ""

def extract_skills(text, context):
    """
    Extract skills from text using Groq API
    """
    prompt = f"""
    Extract technical skills from the following {context}.
    
    Return ONLY a JSON array of skills. For example:
    ["Python", "Java", "JavaScript"]
    
    Text: {text}
    
    Return ONLY the JSON array, nothing else.
    """
    
    try:
        completion = client.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": "You are a JSON-only skill extraction engine. Return only valid JSON arrays. Example: ['Python', 'Java']"
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.0,
            max_tokens=200
        )
        
        response = completion.choices[0].message.content
        print(f"API Response: {response}")

        # Parse JSON response
        try:
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                skills = json.loads(json_match.group())
                if isinstance(skills, list):
                    return [skill.strip() for skill in skills if skill.strip()]
        except Exception as e:
            print(f"Parse error: {e}")
            
        return []
        
    except Exception as e:
        print(f"Error extracting skills: {e}")
        return []

@app.route('/')
def index():
    file_path = os.path.join(app.template_folder, 'index.html')
    with codecs.open(file_path, 'r', encoding='utf-8-sig') as f:
        content = f.read()
    return content

@app.route('/api/analyze', methods=['POST'])
def analyze_skills():
    try:
        resume_text = ""
        jd_text = ""
        
        # Check if it's a file upload (multipart/form-data)
        if 'resume_file' in request.files:
            file = request.files['resume_file']
            jd_text = request.form.get('jd', '')
            
            # Check file extension
            if file.filename.lower().endswith('.pdf'):
                # PDF process
                resume_text = extract_text_from_pdf(file)
                if not resume_text:
                    return jsonify({'error': 'Could not extract text from PDF. Please make sure it contains text.'}), 400
            else:
                # Text file
                try:
                    resume_text = file.read().decode('utf-8')
                except:
                    return jsonify({'error': 'Could not read file. Please upload a valid text file.'}), 400
        
        # Check if it's JSON request
        elif request.is_json:
            data = request.get_json()
            resume_text = data.get('resume', '')
            jd_text = data.get('jd', '')
        
        else:
            return jsonify({'error': 'Invalid request format'}), 400
        
        if not resume_text or not jd_text:
            return jsonify({'error': 'Both resume and JD are required'}), 400
        
        print(f"Resume length: {len(resume_text)} characters")
        print(f"JD length: {len(jd_text)} characters")
        
        # Extract skills
        resume_skills = extract_skills(resume_text, 'resume')
        jd_skills = extract_skills(jd_text, 'job description')
        
        print(f"Resume Skills: {resume_skills}")
        print(f"JD Skills: {jd_skills}")
        
        # Normalize for comparison
        resume_skills_lower = [skill.lower().strip() for skill in resume_skills]
        jd_skills_lower = [skill.lower().strip() for skill in jd_skills]
        
        matched_skills = []
        for skill in jd_skills:
            if skill.lower().strip() in resume_skills_lower:
                matched_skills.append(skill)
        
        missing_skills = []
        for skill in jd_skills:
            if skill.lower().strip() not in resume_skills_lower:
                missing_skills.append(skill)
        
        total_jd_skills = len(jd_skills)
        match_percentage = 0
        if total_jd_skills > 0:
            match_percentage = round((len(matched_skills) / total_jd_skills) * 100)
        
        result = {
            'resume_skills': resume_skills,
            'jd_skills': jd_skills,
            'matched_skills': matched_skills,
            'missing_skills': missing_skills,
            'match_percentage': match_percentage
        }
        
        print(f"Result: {result}")
        return jsonify(result)
        
    except Exception as e:
        print(f"Error in analyze endpoint: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001, host='0.0.0.0')