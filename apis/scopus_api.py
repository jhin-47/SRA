import os, requests
from dotenv import load_dotenv
load_dotenv()

KEY = os.getenv("SCOPUS_API_KEY")

def search_scopus(query, limit=10):
    if not KEY:
        return []
    url = "https://api.elsevier.com/content/search/scopus"
    headers = {"X-ELS-APIKey": KEY, "Accept": "application/json"}
    params = {"query": query, "count": limit}
    try:
        res = requests.get(url, headers=headers, params=params, timeout=10)
        data = res.json()
    except Exception:
        return []

    results = []
    for e in data.get("search-results", {}).get("entry", []):
        results.append({
            "title": e.get("dc:title"),
            "abstract": None,
            "url": e.get("prism:url"),
            "year": int(e.get("prism:coverDate", "0000")[:4]),
            "citations": int(e.get("citedby-count", 0)),
            "doi": e.get("prism:doi"),
            "venue": None,  # Search API는 venue 제공 X
            "source": "Scopus"
        })
    return results