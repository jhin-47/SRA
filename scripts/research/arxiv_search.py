import urllib.request
import xml.etree.ElementTree as ET
import json
import urllib.parse
import ssl
import sys

def search_arxiv(query, max_results=10):
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    q = urllib.parse.quote(query)
    url = f"http://export.arxiv.org/api/query?search_query={q}&start=0&max_results={max_results}&sortBy=submittedDate&sortOrder=descending"

    req = urllib.request.Request(url)
    try:
        response = urllib.request.urlopen(req, context=ctx)
        xml_data = response.read()
    except Exception as e:
        print(f"Error fetching data: {e}")
        return []

    root = ET.fromstring(xml_data)
    namespace = {'atom': 'http://www.w3.org/2005/Atom'}
    
    results = []
    for entry in root.findall('atom:entry', namespace):
        title = entry.find('atom:title', namespace).text.strip().replace('\n', ' ')
        summary = entry.find('atom:summary', namespace).text.strip().replace('\n', ' ')
        
        pdf_url = ""
        for link in entry.findall('atom:link', namespace):
            if link.attrib.get('title') == 'pdf':
                pdf_url = link.attrib.get('href')
                break
        
        if pdf_url:
            results.append({
                "title": title,
                "summary": summary,
                "pdf_url": pdf_url
            })
            
    return results

if __name__ == "__main__":
    papers = search_arxiv('all:"Generative AI" OR all:"LLM" OR all:"Large Language Model"', max_results=10)
    with open("workspace/생성형 AI/temp_search.json", "w", encoding="utf-8") as f:
        json.dump(papers, f, ensure_ascii=False, indent=2)
    print("Saved 10 papers to temp_search.json")
