import requests
import xml.etree.ElementTree as ET
from datetime import datetime

def fetch_rss_jobs(role, stack):
    """
    Fetches jobs from WeWorkRemotely AND RemoteOK.
    Broad mode: Searches for ANY Junior/Intern/Entry Level role in Tech.
    """
    jobs = []
    
    # Keywords for "Freshers/Entry Level"
    junior_keywords = [
        "junior", "entry level", "entry-level", "intern", "internship", 
        "fresher", "graduate", "trainee", "associate", "early career", "jr", "new grad"
    ]
    
    # Keywords to ensure it's a "Computer Science" / Tech job (for RemoteOK which has everything)
    tech_keywords = [
        "software", "developer", "engineer", "programmer", "data", 
        "web", "backend", "frontend", "full stack", "fullstack", "computer"
    ]

    def is_relevant(text):
        text = text.lower()
        # Must be a Tech job AND match a Junior/Intern keyword
        is_tech = any(k in text for k in tech_keywords)
        is_junior = any(k in text for k in junior_keywords)
        return is_tech and is_junior
    
    # 1. WeWorkRemotely (Already Tech Category)
    print(f"  ... contacting WeWorkRemotely RSS")
    try:
        url = "https://weworkremotely.com/categories/remote-programming-jobs.rss"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            for item in root.findall('./channel/item'):
                title = item.find('title').text
                description = item.find('description').text
                link = item.find('link').text
                guid = item.find('guid').text
                
                text_blob = (title + " " + description).lower()
                
                # Check for Junior Keywords
                if any(k in text_blob for k in junior_keywords):
                    jobs.append({
                        "id": f"wwr_{abs(hash(guid))}",
                        "source": "WeWorkRemotely",
                        "title": title,
                        "url": link,
                        "description": description,
                        "found_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })
    except Exception as e:
        print(f"  [!] WWR Error: {e}")

    # 2. RemoteOK (All Categories -> Needs Tech Filter)
    print(f"  ... contacting RemoteOK RSS")
    try:
        url = "https://remoteok.com/rss"
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        # Filter for 'junior' tag in URL to pre-filter? No, RSS is full feed.
        response = requests.get(url, headers=headers, timeout=10)
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            for item in root.findall('./channel/item'):
                title = item.find('title').text
                description = item.find('description').text
                link = item.find('link').text
                guid = item.find('guid').text
                
                text_blob = (title + " " + description).lower()
                
                # Must be Tech AND Junior
                if is_relevant(text_blob):
                    jobs.append({
                        "id": f"rok_{abs(hash(guid))}",
                        "source": "RemoteOK",
                        "title": title,
                        "url": link,
                        "description": description,
                        "found_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })
    except Exception as e:
        print(f"  [!] RemoteOK Error: {e}")

    return jobs
