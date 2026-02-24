import requests

def search_semantic_scholar(query, limit=10):
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {"query": query, "limit": limit, "fields": "title,abstract,year,citationCount,url,externalIds,venue"}
    try:
        res = requests.get(url, params=params, timeout=10)
        data = res.json()
    except Exception:
        return []

    results = []
    for p in data.get("data", []):
        doi = (p.get("externalIds") or {}).get("DOI")
        results.append({
            "title": p.get("title"),
            "abstract": p.get("abstract"),
            "url": p.get("url"),
            "year": p.get("year"),
            "citations": p.get("citationCount", 0),
            "doi": doi,
            "venue": p.get("venue"),
            "source": "SemanticScholar"
        })
    return results