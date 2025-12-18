import requests

def fetch_github_jobs(role, stack):
    """
    Searches GitHub repositories for READMEs containing "hiring" and the user's keywords.
    """
    print("  ... contacting GitHub API")
    url = "https://api.github.com/search/code"
    
    # Query: Look for "hiring" AND (role OR stack) in README.md files
    # We add "filename:README.md" to filter for project descriptions primarily.
    query = f'filename:README.md "hiring" {stack}'
    
    params = {
        "q": query,
        "per_page": 5, # Limit to top 5 to avoid rate limits/noise
        "sort": "indexed",
        "order": "desc"
    }
    
    headers = {"Accept": "application/vnd.github.v3+json"}
    
    try:
        # Request without headers first if auth fails often for anonymous
        response = requests.get(url, params=params) 
        
        if response.status_code == 401:
            print("  [!] GitHub 401 Unauthorized. Rate limit or bad token. Skipping GitHub.")
            return []
            
        response.raise_for_status()
        data = response.json()
        
        jobs = []
        for item in data.get("items", []):
            repo_name = item["repository"]["full_name"]
            snippet = "Found within README.md"
            
            # Attempt to fetch full README content for AI
            # This is expensive, so we only do it if agent asks (not implemented in this stub yet)
            # Use raw_url to get content
            description_text = snippet
            # Construct a raw url guess
            raw_url = f"https://raw.githubusercontent.com/{repo_name}/master/README.md"
            
            jobs.append({
                "id": f"gh_{item['repository']['id']}",
                "source": "GitHub",
                "title": f"Hiring @ {repo_name}",
                "url": item["html_url"],
                "raw_content_url": raw_url,
                "description": description_text # Placeholder
            })
        return jobs
        
    except Exception as e:
        print(f"  [!] GitHub Error: {e}")
        return []
