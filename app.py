import json
import threading
import time
import os
import requests
from flask import Flask, render_template, redirect, url_for, request
from modules.db import init_db, save_job, get_all_jobs, update_ai_analysis, clear_jobs
from modules.linkedin_search import fetch_linkedin_jobs
from modules.ai_analyst import analyze_job, generate_custom_cv, optimize_search_query
from modules.smart_links import generate_smart_links

app = Flask(__name__)

# --- AGENT LOGIC ---
def load_config():
    with open('config.json', 'r') as f:
        return json.load(f)

import threading

is_scanning = False # Global Lock

def run_scan(custom_query=None):
    global is_scanning
    if is_scanning:
        print("⚠️ Scan already in progress. Skipping.")
        return

    is_scanning = True
    config = load_config()
    
    try:
        if custom_query:
            print(f"🕵️  Custom AI Scan requested for: {custom_query}...")
            role = ""
            stack = ""
        else:
            role = config.get("role", "Junior Developer")
            stack = config.get("stack", "React")
            print(f"🕵️  Manual Scan requested for: {role} ({stack})...")
        
        resume_path = config.get("resume_path", "resume.txt")
        
        # FRESHNESS: Wipe DB before scan
        print("🧹 Wiping old jobs to ensure freshness...")
        clear_jobs()
        # Initialize DB again to ensure clean slate
        init_db()
        
        # Fetch Jobs
        new_jobs = []
        
        try:
            # LinkedIn Only
            if custom_query:
                print("  ... scraping LinkedIn...")
                li_jobs = fetch_linkedin_jobs(role, stack, custom_query=custom_query)
            else:
                li_jobs = fetch_linkedin_jobs(role, stack)
                
            print(f"  -> Scraper returned {len(li_jobs)} jobs.")
            for job in li_jobs:
                if save_job(job):
                    new_jobs.append(job)
            print(f"  -> Saved {len(new_jobs)} unique jobs to DB.")
        except Exception as e:
            print(f"Scan Error (Scraping): {e}")

        # AI Analysis
        if new_jobs:
            print(f"🧠 AI Analyst starting on {len(new_jobs)} jobs...")
            resume_text = ""
            if os.path.exists(resume_path):
                with open(resume_path, 'r', encoding='utf-8') as f:
                    resume_text = f.read()
            
            for i, job in enumerate(new_jobs):
                print(f"    [{i+1}/{len(new_jobs)}] Analyzing: {job['title']}...")
                # Basic desc fetch if missing
                if not job['description'] and 'raw_content_url' in job:
                    try: job['description'] = requests.get(job['raw_content_url']).text
                    except: pass
                
                try:
                    analysis, score = analyze_job(job.get('description', ''), resume_text)
                    update_ai_analysis(job['id'], analysis, score)
                except Exception as e:
                    print(f"    [!] Analysis failed for {job['id']}: {e}")
                
            print("✅ AI Analysis Complete.")
            
    except Exception as e:
        print(f"CRITICAL SCAN ERROR: {e}")
    finally:
        is_scanning = False

def background_scheduler():
    """Runs the scan periodically in the background."""
    while True:
        try:
            config = load_config()
            interval = config.get("check_interval_minutes", 10) * 60
            time.sleep(interval)
            print("🕒 Auto-Scan triggering...")
            run_scan()
        except Exception as e:
            print(f"Scheduler Error: {e}")
            time.sleep(60)

# --- FLASK ROUTES ---

@app.route('/')
def dashboard():
    # Get jobs from DB
    raw_jobs = get_all_jobs(sort_by_time=True)
    
    # Process for template
    all_jobs_processed = []
    for j in raw_jobs:
        job_dict = dict(j)
        if job_dict.get('ai_analysis'):
            job_dict['analysis'] = json.loads(job_dict['ai_analysis'])
        else:
            job_dict['analysis'] = None
        all_jobs_processed.append(job_dict)

    # --- Pagination Logic ---
    PER_PAGE = 10
    total_jobs = len(all_jobs_processed)
    total_pages = (total_jobs + PER_PAGE - 1) // PER_PAGE
    
    page = request.args.get('page', 1, type=int)
    if page < 1: page = 1
    if page > total_pages and total_pages > 0: page = total_pages
    
    start = (page - 1) * PER_PAGE
    end = start + PER_PAGE
    
    jobs_on_page = all_jobs_processed[start:end]

    # Get Smart Links
    config = load_config()
    smart_links = generate_smart_links(config.get("role"), config.get("stack"), "")

    return render_template('index.html', 
                           jobs=jobs_on_page, 
                           config=config, 
                           smart_links=smart_links,
                           current_page=page,
                           total_pages=total_pages)

@app.route('/scan')
def scan():
    # Run scan in a thread so page doesn't hang
    t = threading.Thread(target=run_scan)
    t.start()
    # Wait a bit just to let it start/finish quick things
    time.sleep(1) 
    return redirect(url_for('dashboard'))

@app.route('/search', methods=['POST'])
def search_jobs():
    user_query = request.form.get('query')
    if user_query:
        # Optimize with AI
        optimized = optimize_search_query(user_query)
        print(f"🤖 User: '{user_query}' -> AI: '{optimized}'")
        
        # Trigger Scan in Thread
        t = threading.Thread(target=run_scan, args=(optimized,))
        t.start()
        time.sleep(2)
        
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    # Init DB
    init_db()
    
    # Start Scheduler
    scheduler_thread = threading.Thread(target=background_scheduler, daemon=True)
    scheduler_thread.start()
    
    # Open Browser
    print("🚀 Starting Flask Server at http://127.0.0.1:5000")
    
    # Run Server
    app.run(debug=True, use_reloader=False) 
