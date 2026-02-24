import json
import urllib.request
import ssl
import os

import os
from dotenv import load_dotenv
load_dotenv()

token = os.getenv("NOTION_TOKEN")
database_id = "311db827-8002-81d1-9b62-fea6745364f9"
file_path = r"C:\Users\echin\.gemini\antigravity\brain\5a4928f9-92d7-4f88-8417-6f6f8736a1c3\.system_generated\steps\766\output.txt"

with open(file_path, "r", encoding="utf-8") as f:
    raw_data = json.load(f)

md_text = raw_data["answer"]
papers_md = md_text.split("***")

def parse_blocks(md):
    blocks = []
    lines = md.strip().split("\n")
    for line in lines:
        line = line.strip()
        if not line: continue
        if line.startswith("# "):
            continue
        elif line.startswith("## "):
            blocks.append({"object": "block", "type": "heading_2", "heading_2": {"rich_text": [{"type": "text", "text": {"content": line[3:]}}]}})
        elif line.startswith("- ") or line.startswith("* "):
            blocks.append({"object": "block", "type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": line[2:]}}]}})
        else:
            if len(line) > 2000:
                line = line[:1996] + "..."
            blocks.append({"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": line}}]}})
    return blocks

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

for p_md in papers_md:
    p_md = p_md.strip()
    if not p_md: continue
    
    lines = [L.strip() for L in p_md.split("\n") if L.strip()]
    if not lines: continue
    
    title_raw = lines[0].replace("# ", "").strip()
    title = f"[{'생성형 AI'}] {title_raw}"
    
    blocks = parse_blocks(p_md)
    
    # PDF Link detection
    pdf_link = ""
    if "AGENTOPTICS" in title.upper():
        pdf_link = "https://drive.google.com/file/d/15aQ6Ku9kqCXQ3w38Sjaof0Q7sbadFR-h/view"
    elif "LAD" in title.upper():
        pdf_link = "https://drive.google.com/file/d/17ON-m6Pn8f2o-H6vKmhcufHHvbDxvjPb/view"
    elif "BARRIERSTEER" in title.upper():
        pdf_link = "https://drive.google.com/file/d/1oY7Fgy-OrZvt6yEmhTzHrK2SpHRwuF-p/view"
        
    if pdf_link:
        blocks.insert(0, {"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": f"📄 Google Drive PDF: {pdf_link}", "link": {"url": pdf_link}}}]}})
    
    payload = {
        "parent": {"database_id": database_id},
        "properties": {
            "이름": {
                "title": [{"text": {"content": title}}]
            }
        },
        "children": blocks
    }
    
    req = urllib.request.Request(
        "https://api.notion.com/v1/pages",
        data=json.dumps(payload).encode('utf-8'),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "Notion-Version": "2022-06-28"
        },
        method="POST"
    )
    
    try:
        res = urllib.request.urlopen(req, context=ctx)
        d = json.loads(res.read())
        print(f"Created: {d['id']} for {title}")
    except Exception as e:
        print(f"Error for {title}: {e}")
        if hasattr(e, 'read'):
            print(e.read().decode())
