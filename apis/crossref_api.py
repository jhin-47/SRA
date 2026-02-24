import requests

def search_crossref(query, limit=10, sort_mode=None):
    url = "https://api.crossref.org/works"
    params = {"query": query, "rows": limit}

    if sort_mode == "latest":
        params["sort"] = "published"
        params["order"] = "desc"
    elif sort_mode == "citations":
        params["sort"] = "is-referenced-by-count"
        params["order"] = "desc"

    try:
        res = requests.get(url, params=params, timeout=10)
        data = res.json()
    except Exception:
        return []

    results = []
    for it in data.get("message", {}).get("items", []):
        title = (it.get("title") or [""])[0]
        year = (it.get("published") or {}).get("date-parts", [[None]])[0][0]
        venue = (it.get("container-title") or [None])[0]
        results.append({
            "title": title,
            "abstract": it.get("abstract"),
            "url": it.get("URL"),
            "year": year,
            "citations": it.get("is-referenced-by-count", 0),
            "doi": it.get("DOI"),
            "venue": venue,
            "source": "Crossref"
        })
    return results