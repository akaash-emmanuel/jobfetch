import os
import webbrowser
from modules.github_search import fetch_github_jobs
from modules.devto_search import fetch_devto_jobs
from modules.smart_links import generate_smart_links

def main():
    print("--- 🌍 Hybrid Job Hunter ---")
    print("Finding the best 'hidden' jobs for you...")
    
    role = input("Enter your Role (e.g. Junior Developer): ") or "Junior Developer"
    stack = input("Enter your Stack (e.g. React): ") or "React"
    location = input("Enter preferred region (optional, e.g. Europe): ") or ""

    print(f"\n🚀 Fetching live data for {role} ({stack})...")

    # 1. Fetch from APIs
    github_jobs = fetch_github_jobs(role, stack)
    devto_jobs = fetch_devto_jobs(stack)

    # 2. Generate Smart Links
    smart_links = generate_smart_links(role, stack, location)

    # 3. Generate HTML Report
    generate_html(role, stack, github_jobs, devto_jobs, smart_links)

def generate_html(role, stack, github_jobs, devto_jobs, smart_links):
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Job Hunt: {role}</title>
        <style>
            body {{ font-family: sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; background: #f4f4f9; }}
            h1, h2 {{ color: #333; }}
            .card {{ background: white; padding: 15px; margin-bottom: 10px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            .tag {{ background: #e0e7ff; color: #4338ca; padding: 2px 8px; border-radius: 4px; font-size: 0.8em; margin-right: 5px; }}
            .btn {{ display: inline-block; padding: 10px 20px; background: #2563eb; color: white; text-decoration: none; border-radius: 5px; margin-right: 10px; }}
            .btn:hover {{ background: #1d4ed8; }}
            a {{ color: #2563eb; text-decoration: none; }}
            a:hover {{ text-decoration: underline; }}
            .source-badge {{ font-size: 0.8em; color: #666; float: right; }}
        </style>
    </head>
    <body>
        <h1>🎯 Job Hunt Report: {role}</h1>
        <p><strong>Stack:</strong> {stack}</p>

        <h2>🚀 1-Click "Smart Searches"</h2>
        <div class="card">
            <p>These buttons use advanced filters to find hidden gems on platforms that block bots.</p>
            <a href="{smart_links['linkedin']}" target="_blank" class="btn">Search LinkedIn (Advanced)</a>
            <a href="{smart_links['wellfound']}" target="_blank" class="btn">Search Wellfound</a>
            <a href="{smart_links['peerlist']}" target="_blank" class="btn">Search Peerlist</a>
        </div>

        <h2>📦 GitHub "Hidden" Jobs ({len(github_jobs)})</h2>
        <p><i>Found by searching repositories for "Hiring"</i></p>
        {"".join([f'<div class="card"><span class="source-badge">GitHub</span><h3><a href="{j["url"]}" target="_blank">{j["title"]}</a></h3><p>{j["snippet"]}</p></div>' for j in github_jobs])}

        <h2>📝 Dev.to Community Jobs ({len(devto_jobs)})</h2>
        {"".join([f'<div class="card"><span class="source-badge">Dev.to</span><h3><a href="{j["url"]}" target="_blank">{j["title"]}</a></h3><p>{j["tags"]}</p></div>' for j in devto_jobs])}
    </body>
    </html>
    """

    filename = "jobs.html"
    with open(filename, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"\n✅ Done! Report generated: {os.path.abspath(filename)}")
    webbrowser.open('file://' + os.path.realpath(filename))

if __name__ == "__main__":
    main()
