import requests

def fetch_devto_jobs(stack):
    """
    Fetches listings from Dev.to API.
    Note: Dev.to API for 'listings' is currently in beta and rate-limited.
    """
    print("  ... contacting Dev.to API")
    url = "https://dev.to/api/articles"
    
    # Strategy: Search articles with tags 'hiring' AND stack
    params = {
        "tag": "hiring",
        "per_page": 5,
        "top": 1 # Recent
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        jobs = []
        for item in data:
            if stack.lower() in item['tag_list'] or stack.lower() in item['title'].lower():
                jobs.append({
                    "id": f"devto_{item['id']}",
                    "source": "Dev.to",
                    "title": item["title"],
                    "url": item["url"],
                    "description": item.get('description', '') + "\n" + item.get('body_markdown', ''),
                    "tags": ", ".join(item["tag_list"])
                })
        return jobs
        
    except Exception as e:
        print(f"  [!] Dev.to Error: {e}")
        return []
