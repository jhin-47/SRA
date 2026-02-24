import requests, xml.etree.ElementTree as ET

def search_arxiv(query, limit=10, sort_mode=None):
    base = "http://export.arxiv.org/api/query"
    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": limit
    }
    if sort_mode == "latest":
        params["sortBy"] = "submittedDate"
        params["sortOrder"] = "descending"

    try:
        res = requests.get(base, params=params, timeout=10)
        root = ET.fromstring(res.text)
    except Exception:
        return []

    ns = {"a": "http://www.w3.org/2005/Atom"}
    results = []
    for e in root.findall("a:entry", ns):
        cats = [c.attrib.get("term") for c in e.findall("a:category", ns)]
        results.append({
            "title": e.find("a:title", ns).text.strip(),
            "abstract": e.find("a:summary", ns).text.strip(),
            "url": e.find("a:id", ns).text,
            "year": int(e.find("a:published", ns).text[:4]),
            "citations": None,
            "doi": None,
            "venue": "arXiv: " + ", ".join(cats) if cats else "arXiv",
            "source": "arXiv"
        })
    return results