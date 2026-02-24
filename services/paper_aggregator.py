from services.text_utils import normalize_abstract
from services.top_venues import is_top_venue

def merge_and_dedup(*lists):
    index = {}
    for lst in lists:
        for p in lst:
            title = (p.get("title") or "").strip()
            if not title:
                continue
            key = title.lower()

            if key not in index:
                index[key] = {
                    "title": title,
                    "abstract": normalize_abstract(p.get("abstract")),
                    "url": p.get("url"),
                    "year": p.get("year"),
                    "citations": p.get("citations"),
                    "doi": p.get("doi"),
                    "sources": set([p.get("source")]),
                    "venues": set([p.get("venue")]) if p.get("venue") else set(),
                }
            else:
                index[key]["sources"].add(p.get("source"))
                if p.get("venue"):
                    index[key]["venues"].add(p.get("venue"))
                if not index[key].get("doi") and p.get("doi"):
                    index[key]["doi"] = p.get("doi")
                if not index[key].get("citations") and p.get("citations") is not None:
                    index[key]["citations"] = p.get("citations")
                if not index[key].get("year") and p.get("year"):
                    index[key]["year"] = p.get("year")
                if not index[key].get("url") and p.get("url"):
                    index[key]["url"] = p.get("url")

    results = []
    for v in index.values():
        v["sources"] = sorted(list(v["sources"]))
        v["venues"] = sorted([x for x in v["venues"] if x])
        v["is_top_venue"] = is_top_venue(v["venues"])
        results.append(v)

    return results