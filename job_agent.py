import time
import json
import requests
from modules.db import init_db, save_job, get_all_jobs, update_ai_analysis
from modules.github_search import fetch_github_jobs
from modules.devto_search import fetch_devto_jobs
from modules.ai_analyst import analyze_job, generate_custom_cv
from modules.smart_links import generate_smart_links
import webbrowser
import os

def load_config():
    with open('config.json', 'r') as f:
        return json.load(f)

def fetch_and_process():
    config = load_config()
    role = config.get("role", "Junior Developer")
    stack = config.get("stack", "React")
    resume_path = config.get("resume_path", "resume.txt")
    
    print(f"\n[{time.strftime('%H:%M')}] 🕵️  Agent scanning for: {role} ({stack})...")
    
    # Fetch Jobs
    new_jobs = []
    
    # GitHub
    gh_jobs = fetch_github_jobs(role, stack)
    for job in gh_jobs:
        if save_job(job):
            print(f"  ✨ NEW GitHub: {job['title']}")
            new_jobs.append(job)

    # Dev.to
    dt_jobs = fetch_devto_jobs(stack)
    for job in dt_jobs:
        if save_job(job):
            print(f"  ✨ NEW Dev.to: {job['title']}")
            new_jobs.append(job)

    # AI Analysis for New Jobs
    if new_jobs:
        print(f"  🤖 Analyzing {len(new_jobs)} new jobs with AI...")
        
        resume_text = ""
        if os.path.exists(resume_path):
            with open(resume_path, 'r', encoding='utf-8') as f:
                resume_text = f.read()
        
        for job in new_jobs:
            if not job['description']:
                # Attempt to fetch description if missing (e.g. from raw url for GitHub)
                if 'raw_content_url' in job:
                    try:
                        job['description'] = requests.get(job['raw_content_url']).text
                    except:
                        pass
            
            # Analyze
            analysis, score = analyze_job(job.get('description', ''), resume_text)
            update_ai_analysis(job['id'], analysis, score)
            
            # Generate CV if match > 70
            if score > 70:
                print(f"  🔥 Hot Match ({score}%): {job['title']} - Generating CV...")
                cv_text = generate_custom_cv(job.get('description',''), resume_text)
                cv_filename = f"cv_{job['id']}.txt"
                with open(cv_filename, "w", encoding='utf-8') as f:
                    f.write(cv_text)

    # Generate Dashboard
    generate_dashboard()

def generate_dashboard():
    jobs = get_all_jobs(sort_by_time=True)
    
    # Generate Smart Links
    config = load_config()
    smart_links = generate_smart_links(config.get("role"), config.get("stack"), "")

    html_items = ""
    for job in jobs:
        analysis = json.loads(job['ai_analysis']) if job['ai_analysis'] else {}
        match_score = job['match_score']
        
        # Aesthetic Badges
        score_class = "score-low"
        if match_score > 75: score_class = "score-high"
        elif match_score > 50: score_class = "score-mid"
        
        ai_details = ""
        if analysis:
            ai_details = f"""
            <div class="ai-insight">
                <div class="insight-grid">
                    <div class="insight-box">
                        <span class="icon">💰</span>
                        <span class="label">Salary</span>
                        <span class="value">{analysis.get('salary', 'Not listed')}</span>
                    </div>
                    <div class="insight-box">
                        <span class="icon">📍</span>
                        <span class="label">Location</span>
                        <span class="value">{analysis.get('location', 'Remote')}</span>
                    </div>
                </div>
                
                <div class="insight-section">
                    <h4>🔑 Key Requirements</h4>
                    <div class="tags">
                        {''.join([f'<span class="pill">{req}</span>' for req in analysis.get('requirements', [])])}
                    </div>
                </div>

                <div class="insight-section">
                    <h4>📝 Resume Preparation</h4>
                    <p class="tip-text">{analysis.get('resume_tips', 'Ensure your resume highlights relevant projects.')}</p>
                </div>
                
                <div class="insight-section">
                     <h4>⚖️ Selection Process</h4>
                     <p class="text-muted">{analysis.get('selection_process', 'Standard application process.')}</p>
                </div>
            </div>
            """
        else:
            ai_details = '<div class="ai-pending">✨ AI is analyzing this job...</div>'
            
        html_items += f"""
        <div class="job-card">
            <div class="card-header">
                <div class="meta-left">
                    <span class="source-tag">{job['source']}</span>
                    <span class="time-tag">Found: {job['found_at'][:16]}</span>
                </div>
                <div class="match-badge {score_class}">{match_score}% Match</div>
            </div>
            
            <h3 class="job-title"><a href="{job['url']}" target="_blank">{job['title']}</a></h3>
            
            {ai_details}
            
            <div class="card-actions">
                <a href="{job['url']}" target="_blank" class="action-btn">Apply Now &rarr;</a>
                <span style="font-size: 0.85em; color: #889; margin-left: 15px;">Check generated CV in folder if match > 70%</span>
            </div>
        </div>
        """

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <title>Zen Job Hunter</title>
        <meta charset="UTF-8">
        <meta http-equiv="refresh" content="600">
        <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600&display=swap" rel="stylesheet">
        <style>
            :root {{
                --bg: #faf9f6; /* Off-white / Cream */
                --card-bg: #ffffff;
                --text-main: #2d3748;
                --text-muted: #718096;
                --accent-primary: #81a1c1; /* Soft Nordic Blue */
                --accent-secondary: #a3be8c; /* Soft Green */
                --accent-warm: #ebcb8b; /* Soft Yellow */
                --border-color: #e2e8f0;
                --shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
            }}

            body {{
                font-family: 'Outfit', sans-serif;
                background-color: var(--bg);
                color: var(--text-main);
                margin: 0;
                padding: 40px 20px;
                line-height: 1.6;
            }}

            .container {{
                max-width: 900px;
                margin: 0 auto;
            }}

            h1, h2, h3, h4 {{ font-weight: 500; margin-top: 0; }}
            
            .header-section {{
                text-align: center;
                margin-bottom: 50px;
            }}
            .header-section h1 {{
                font-size: 2.5em;
                color: #2c3e50;
                margin-bottom: 10px;
            }}
            .header-section p {{
                color: var(--text-muted);
                font-size: 1.1em;
            }}

            /* Smart Links Section */
            .smart-links-container {{
                background: linear-gradient(135deg, #fff 0%, #f3f7fa 100%);
                border: 1px solid #dbeafe;
                border-radius: 16px;
                padding: 25px;
                margin-bottom: 40px;
                box-shadow: var(--shadow);
                text-align: center;
            }}
            
            .smart-btn {{
                display: inline-block;
                background: white;
                color: #4a5568;
                border: 1px solid var(--border-color);
                padding: 12px 24px;
                border-radius: 50px;
                text-decoration: none;
                font-weight: 500;
                margin: 0 8px;
                transition: all 0.2s ease;
                box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            }}
            .smart-btn:hover {{
                transform: translateY(-2px);
                box-shadow: 0 4px 8px rgba(0,0,0,0.1);
                color: var(--accent-primary);
                border-color: var(--accent-primary);
            }}

            /* Job Card Design */
            .job-card {{
                background: var(--card-bg);
                border-radius: 16px;
                padding: 25px;
                margin-bottom: 25px;
                border: 1px solid var(--border-color);
                box-shadow: var(--shadow);
                transition: transform 0.2s;
            }}
            .job-card:hover {{ transform: translateY(-2px); }}

            .card-header {{
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 15px;
            }}

            .source-tag {{
                font-size: 0.75rem;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                font-weight: 600;
                color: var(--text-muted);
                background: #f1f5f9;
                padding: 4px 8px;
                border-radius: 4px;
                margin-right: 10px;
            }}
            
            .time-tag {{ font-size: 0.8em; color: #cbd5e0; }}

            .match-badge {{
                padding: 6px 12px;
                border-radius: 20px;
                font-size: 0.85em;
                font-weight: 600;
            }}
            .score-high {{ background: #def7ec; color: #03543f; }}
            .score-mid {{ background: #fef3c7; color: #92400e; }}
            .score-low {{ background: #f3f4f6; color: #1f2937; }}

            .job-title {{
                font-size: 1.4em;
                margin-bottom: 20px;
            }}
            .job-title a {{
                color: #2d3748;
                text-decoration: none;
                transition: color 0.2s;
            }}
            .job-title a:hover {{ color: var(--accent-primary); }}

            /* AI Insight Section */
            .ai-insight {{
                background: #fafaf9; /* Very transparent warm grey */
                border-radius: 12px;
                padding: 20px;
                margin-bottom: 20px;
            }}

            .insight-grid {{
                display: flex;
                gap: 20px;
                margin-bottom: 15px;
            }}
            
            .insight-box {{
                display: flex;
                align-items: center;
                gap: 8px;
                font-size: 0.9em;
                color: var(--text-main);
            }}
            .insight-box .label {{ color: var(--text-muted); font-size: 0.85em; }}

            .insight-section h4 {{
                font-size: 0.9em;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                color: #a0aec0;
                margin-bottom: 8px;
                margin-top: 15px;
            }}

            .pill {{
                display: inline-block;
                background: #edf2f7;
                color: #4a5568;
                font-size: 0.85em;
                padding: 4px 10px;
                border-radius: 6px;
                margin-right: 6px;
                margin-bottom: 6px;
            }}

            .tip-text {{
                font-style: italic;
                color: #4a5568;
                background: #fff;
                padding: 10px;
                border-left: 3px solid var(--accent-warm);
                font-size: 0.95em;
            }}
            
            .text-muted {{ color: var(--text-muted); font-size: 0.9em; }}
            
            .ai-pending {{
                color: var(--accent-primary);
                font-style: italic;
                padding: 10px;
                text-align: center;
            }}

            .action-btn {{
                background: var(--text-main);
                color: white;
                text-decoration: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-weight: 500;
                display: inline-block;
                transition: background 0.2s;
            }}
            .action-btn:hover {{ background: black; }}

        </style>
    </head>
    <body>
        <div class="container">
            <div class="header-section">
                <h1>Zen Job Hunter</h1>
                <p>Your peaceful, AI-powered path to a new role.</p>
                <div style="margin-top: 10px; font-size: 0.9em; color: #a0aec0;">
                    Running every {config.get('check_interval_minutes', 10)} mins • Updated: {time.strftime('%H:%M')}
                </div>
            </div>

            <div class="smart-links-container">
                <h3 style="color: #4a5568; margin-bottom: 15px;">Targeted Search Portals</h3>
                <a href="{smart_links['linkedin']}" target="_blank" class="smart-btn">LinkedIn</a>
                <a href="{smart_links['wellfound']}" target="_blank" class="smart-btn">Wellfound</a>
                <a href="{smart_links['peerlist']}" target="_blank" class="smart-btn">Peerlist</a>
            </div>

            {html_items}
            
            <div style="text-align:center; color: #cbd5e0; margin-top: 50px;">
                Generated by Antigravity Agent
            </div>
        </div>
    </body>
    </html>
    """

def main():
    print("--- 🤖 Autonomous AI Job Agent ---")
    
    # Init DB
    init_db()
    
    # 1. First Run
    fetch_and_process()
    print("\n✅ Initial scan done. Dashboard updated: job_agent_dashboard.html")
    
    config = load_config()
    interval_min = config.get("check_interval_minutes", 60)
    print(f"⏳ Agent goes to sleep. Will wake up in {interval_min} minutes...")
    
    # 2. Loop
    while True:
        try:
            config = load_config()
            interval = config.get("check_interval_minutes", 60) * 60
            time.sleep(interval)
            fetch_and_process()
            print("⏳ Sleeping...")
        except KeyboardInterrupt:
            print("Agent Stopped.")
            break
        except Exception as e:
            print(f"Error in main loop: {e}")
            time.sleep(60)

if __name__ == "__main__":
    main()
