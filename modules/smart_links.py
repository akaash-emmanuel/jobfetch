import urllib.parse

def generate_smart_links(role, stack, location=""):
    """
    Generates URLS for platforms that don't have public search APIs.
    """
    
    # 1. LinkedIn Smart Link
    # Boolean Search: (Role) AND (Stack) AND (Remote)
    li_query = f'("{role}") AND ("{stack}") AND ("Remote")'
    if location:
         li_query += f' AND ("{location}")'
         
    linkedin_url = f"https://www.linkedin.com/jobs/search/?keywords={urllib.parse.quote(li_query)}&f_WT=2" # f_WT=2 means Remote

    # 2. Wellfound Smart Link
    # Wellfound uses path parameters mostly, simplified here to search query
    wf_query = f"{role} {stack}"
    wellfound_url = f"https://wellfound.com/jobs?q={urllib.parse.quote(wf_query)}&l=Remote"

    # 3. Peerlist Smart Link
    # Peerlist search
    pl_query = f"{role} {stack}"
    peerlist_url = f"https://peerlist.io/search/opportunities?q={urllib.parse.quote(pl_query)}"

    return {
        "linkedin": linkedin_url,
        "wellfound": wellfound_url,
        "peerlist": peerlist_url
    }
