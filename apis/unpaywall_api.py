import os, requests
from dotenv import load_dotenv
load_dotenv()

EMAIL = os.getenv("UNPAYWALL_EMAIL")

def normalize_doi(doi):
    if not doi:
        return None
    doi = doi.strip()
    if doi.startswith("http"):
        doi = doi.replace("https://doi.org/", "").replace("http://doi.org/", "")
    return doi

def get_oa_pdf(doi):
    doi = normalize_doi(doi)
    if not doi or not EMAIL:
        return None
    url = f"https://api.unpaywall.org/v2/{doi}"
    try:
        res = requests.get(url, params={"email": EMAIL}, timeout=10)
        if res.status_code != 200:
            return None
        try:
            data = res.json()
        except Exception:
            return None
        loc = data.get("best_oa_location")
        if loc and loc.get("url_for_pdf"):
            return loc["url_for_pdf"]
    except Exception:
        return None
    return None