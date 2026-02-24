import requests

def search_openalex(query, limit=10, sort_mode=None):
    url = "https://api.openalex.org/works"
    params = {"search": query, "per-page": limit}
    if sort_mode == "latest":
        params["sort"] = "publication_year:desc"
    elif sort_mode == "citations":
        params["sort"] = "cited_by_count:desc"

    try:
        res = requests.get(url, params=params, timeout=10)
        res.raise_for_status()
        data = res.json()
    except Exception:
        return []

    results = []
    for it in data.get("results", []):
        venue = (it.get("host_venue") or {}).get("display_name")
        results.append({
            "title": it.get("display_name"),
            "abstract": it.get("abstract_inverted_index"),
            "url": it.get("id"),
            "year": it.get("publication_year"),
            "citations": it.get("cited_by_count", 0),
            "doi": it.get("doi"),
            "venue": venue,
            "source": "OpenAlex"
        })
    return results