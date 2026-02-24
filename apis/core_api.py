import os, requests
from dotenv import load_dotenv
load_dotenv()

CORE_API_KEY = os.getenv("CORE_API_KEY")

def search_core(query, limit=10):
    if not CORE_API_KEY:
        return []
    url = "https://api.core.ac.uk/v3/search/works"
    headers = {"Authorization": f"Bearer {CORE_API_KEY}"}
    params = {"q": query, "limit": limit}
    try:
        res = requests.get(url, headers=headers, params=params, timeout=10)
        data = res.json()
    except Exception:
        return []

    results = []
    for it in data.get("results", []):
        results.append({
            "title": it.get("title"),
            "abstract": it.get("abstract"),
            "url": it.get("downloadUrl") or (it.get("sourceFulltextUrls") or [None])[0],
            "year": it.get("yearPublished"),
            "citations": it.get("citationCount"),
            "doi": it.get("doi"),
            "venue": it.get("journalTitle"),
            "source": "CORE"
        })
    return results