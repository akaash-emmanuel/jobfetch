import openai
import json
import os

def load_key():
    try:
        with open('config.json', 'r') as f:
            return json.load(f).get('openai_api_key')
    except:
        return None

def analyze_job(job_description, resume_text=""):
    """
    Uses OpenAI to extract structured data and match against resume.
    """
    api_key = load_key()
    if not api_key:
        return {"error": "No API Key"}, 0

    client = openai.OpenAI(api_key=api_key)

    prompt = f"""
    You are an Elite Tech Recruiter and Reviewer.
    Research and hallucinate (based on typical patterns for this company/role) the specific interview details for:
    
    ROLE: {resume_text.splitlines()[0] if resume_text else 'Developer'}
    JOB DESC: {job_description[:3000]}
    
    PROVIDE THESE 5 SPECIFIC LISTS (JSON):
    
    1. 'process': The likely interview rounds (e.g. "Round 1: OA (HackerRank)", "Round 2: System Design").
    2. 'dsa_topics': Specific Data Structures & Algorithms often asked by this company (e.g. "Focus on Sliding Window, DP, Trees").
    3. 'technical_questions': 3 likely technical questions they will ask (e.g. "Explain React useEffect life-cycle").
    4. 'hr_questions': 3 likely behavioral/culture questions (e.g. "Why [Company]?").
    5. 'resume_keywords': Exact keywords/skills to put in the resume to pass their ATS.
    6. 'global_hiring': Does this look like they hire globally/offer visa sponsorship? (Yes/No/Unsure).
    7. 'culture': Brief 2-3 word vibe check (e.g. "Fast-paced Startup", "Corporate Legacy", "Academic").
    8. 'growth': Growth potential rating (High/Medium/Low) + 1 sentence reason.
    9. 'red_flags': List any potential warnings (e.g. "Vague salary", "Overzealous requirements", "High turnover config").
    
    Output JSON ONLY:
    {{
        "salary": "Estimate if missing...",
        "process": ["..."],
        "dsa_topics": ["..."],
        "technical_questions": ["..."],
        "hr_questions": ["..."],
        "resume_keywords": ["..."],
        "global_hiring": "...",
        "culture": "...",
        "growth": "...",
        "red_flags": ["..."],
        "match_score": 0
    }}
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a helpful career coach. Output valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        content = response.choices[0].message.content.strip()
        
        # Robust JSON cleaning
        if content.startswith('```json'):
            content = content.replace('```json', '', 1)
        if content.startswith('```'):
            content = content.replace('```', '', 1)
        if content.endswith('```'):
            content = content.replace('```', '', 1)
            
        content = content.strip()
        
        data = json.loads(content)
        return data, data.get('match_score', 0)
    except Exception as e:
        print(f"AI Error (JSON Parse): {e} \nContent: {content[:100]}...")
        return {"error": str(e)}, 0

def optimize_search_query(user_input):
    """
    Translates natural language user input into an optimized LinkedIn search query.
    """
    # Assuming load_config() is a placeholder for loading API key,
    # using load_key() as per existing functions.
    api_key = load_key() 
    if not api_key:
        return user_input # Fallback

    client = openai.OpenAI(api_key=api_key)
    
    prompt = f"""
    Translate the following user request into a specific, short LinkedIn Search Keyword string.
    Include role and tech stack. 
    Examples:
    "find me a react job" -> "React Developer"
    "i want to be an intern in python" -> "Python Intern"
    "remote junior java" -> "Junior Java Developer Remote"
    
    USER REQUEST: "{user_input}"
    
    OUTPUT (Keywords Only, no quotes):
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=20
        )
        return response.choices[0].message.content.strip()
    except:
        return user_input

def generate_custom_cv(job_description, resume_text):
    api_key = load_key()
    if not api_key:
        return "Error: No API Key provided."

    client = openai.OpenAI(api_key=api_key)
    
    prompt = f"""
    Write a tailored CV/Resume for this job based on my existing resume.
    Highlight relevant skills for this specific role.

    JOB:
    {job_description[:2000]}

    MY RESUME:
    {resume_text[:2000]}

    Output plain text formatted as a professional CV.
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating CV: {e}"
