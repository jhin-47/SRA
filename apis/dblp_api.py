import requests

def search_dblp(query, limit=10):
    url = "https://dblp.org/search/publ/api"
    params = {"q": query, "format": "json", "h": limit}
    try:
        res = requests.get(url, params=params, timeout=10)
        data = res.json()
    except Exception:
        return []

    hits = data.get("result", {}).get("hits", {}).get("hit", [])
    results = []
    for h in hits:
        info = h.get("info", {})
        results.append({
            "title": info.get("title"),
            "abstract": None,
            "url": info.get("url"),
            "year": int(info.get("year")) if info.get("year") else None,
            "citations": None,
            "doi": info.get("doi"),
            "venue": info.get("venue"),
            "source": "DBLP"
        })
    return results