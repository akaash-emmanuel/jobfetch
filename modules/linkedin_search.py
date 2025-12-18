import hashlib
import random
import requests
from bs4 import BeautifulSoup
import time
from datetime import datetime

def fetch_linkedin_jobs(role, stack, custom_query=None):
    """
    Scrapes LinkedIn Guest Job Search.
    WARNING: This is fragile and relies on LinkedIn not blocking the IP.
    """
    print(f"  ... scraping LinkedIn Guest API")
    
    if custom_query:
        query = custom_query
    else:
        # Construct a broad query for maximum results
        search_keywords = [role]
        if stack and stack.lower() != "general":
            search_keywords.append(stack)
        
        query = " ".join(search_keywords)

    url = "https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search"
    
    params = {
        "keywords": query,
        "location": "Worldwide",
        "geoId": "92000000", # Explicit Worldwide ID
        "f_WT": 2, # Remote Only filter
        "f_E": 2, # Entry Level Only (Hardcoded)
        "start": 0
    }
    
    # Randomize User Agent to avoid easy blocking
    user_agents = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/92.0.4515.107 Safari/537.36"
    ]
    
    headers = {
        "User-Agent": random.choice(user_agents),
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.google.com/"
    }
    
    seen_jobs = set()
    jobs = []
    
    # Loop for 3 pages (start=0, 25, 50)
    for offset in range(0, 75, 25):
        print(f"  ... scraping offset {offset} (Page {int(offset/25)+1})...")
        params["start"] = offset
        
        try:
            # We'll fetch the first 25 jobs (one page)
            response = requests.get(url, params=params, headers=headers, timeout=10)
            
            if response.status_code != 200:
                print(f"  [!] LinkedIn Error: {response.status_code}")
                continue # Try next page? Or break? Break usually.
                
            soup = BeautifulSoup(response.text, 'html.parser')
            job_cards = soup.find_all('li')
            
            if not job_cards:
                print("  -> No more jobs found.")
                break
            
            for card in job_cards:
                try:
                    # Extract basic info
                    title_tag = card.find('h3', class_='base-search-card__title')
                    company_tag = card.find('h4', class_='base-search-card__subtitle')
                    link_tag = card.find('a', class_='base-card__full-link')
                    
                    if title_tag and link_tag:
                        title = title_tag.text.strip()
                        company = company_tag.text.strip() if company_tag else "Unknown"
                        link = link_tag['href']
                        
                        # Deduplication Key
                        unique_key = (title, company)
                        if unique_key in seen_jobs:
                            continue
                        seen_jobs.add(unique_key)
                        
                        # Clean ID
                        # Link usually looks like: .../view/394857...
                        job_id = ""
                        
                        # Try to get real ID
                        if 'view/' in link:
                             parts = link.split('view/')
                             if len(parts) > 1:
                                 real_id = parts[1].split('/')[0]
                                 job_id = f"li_{real_id}"
                        
                        # Fallback: Deterministic Hash of Title + Company
                        if not job_id:
                            # Normalize string to avoid capitalization dupes
                            t_norm = title.lower().strip()
                            c_norm = company.lower().strip()
                            unique_string = f"{t_norm}_{c_norm}"
                            job_hash = hashlib.md5(unique_string.encode()).hexdigest()
                            job_id = f"gen_{job_hash}"
    
                        description = f"Role: {title}\nCompany: {company}\nSource: LinkedIn\n(Full description requires login, click link to view)"
                        
                        jobs.append({
                            "id": job_id,
                            "source": "LinkedIn",
                            "title": title,
                            "company": company,
                            "url": link,
                            "description": description,
                            "found_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        })
                except Exception as e:
                    continue
            
            # Sleep gently to avoid rate limits
            time.sleep(random.uniform(2, 4))
            
        except Exception as e:
            print(f"  [!] LinkedIn Scraper Error on offset {offset}: {e}")
            continue

    print(f"  -> Found {len(jobs)} total LinkedIn jobs across pages")
    return jobs
