import sqlite3
import json
import os
from datetime import datetime

DB_FILE = "jobs.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS jobs
                 (id TEXT PRIMARY KEY, 
                  source TEXT, 
                  title TEXT, 
                  company TEXT,
                  url TEXT, 
                  description TEXT, 
                  found_at DATETIME, 
                  status TEXT, 
                  ai_analysis TEXT,
                  match_score INTEGER)''')
    conn.commit()
    conn.close()

def save_job(job_data):
    """
    Saves a job if it doesn't exist. Returns True if new, False if exists.
    """
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # Check existence
    c.execute("SELECT id FROM jobs WHERE id=?", (job_data['id'],))
    if c.fetchone():
        conn.close()
        return False
        
    c.execute("INSERT INTO jobs VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
              (job_data['id'], 
               job_data['source'], 
               job_data['title'],
               job_data.get('company', 'Unknown'),
               job_data['url'], 
               job_data.get('description', ''), 
               datetime.now(), 
               'new', 
               '{}', 
               0))
    conn.commit()
    conn.close()
    return True

def clear_jobs():
    """Wipes all jobs from the database for a fresh scan."""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DROP TABLE IF EXISTS jobs") # Catch-all to reset schema
    conn.commit()
    conn.close()
    return True

def update_ai_analysis(job_id, analysis_json, match_score):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE jobs SET ai_analysis=?, match_score=?, status='analyzed' WHERE id=?", 
              (json.dumps(analysis_json), match_score, job_id))
    conn.commit()
    conn.close()

def get_all_jobs(sort_by_time=True):
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    if sort_by_time:
        c.execute("SELECT * FROM jobs ORDER BY found_at DESC")
    else:
        c.execute("SELECT * FROM jobs")
    jobs = [dict(row) for row in c.fetchall()]
    conn.close()
    return jobs
