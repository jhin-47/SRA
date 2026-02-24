import urllib.request
import json
import ssl

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

import os
from dotenv import load_dotenv
load_dotenv()

headers = {
    "Authorization": f"Bearer {os.getenv('NOTION_TOKEN')}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json"
}

db_id = "311db827-8002-81d1-9b62-fea6745364f9"
page_ids = [
    # CNN
    "311db827-8002-81ca-9fc6-c8c126f51d92",
    "311db827-8002-81c0-9eb1-c66c3a37e095",
    "311db827-8002-814b-90e7-cd307d2205dd",
    "311db827-8002-81aa-98f0-fb3c900b7c96",
    # RNN
    "311db827-8002-8126-9e6f-d28ab59854b6",
    "311db827-8002-81de-ba8e-f35f2864f217",
    "311db827-8002-8104-9035-ffc90bcf695c"
]

def request(url, method="GET", data=None):
    bdata = json.dumps(data).encode('utf-8') if data else None
    req = urllib.request.Request(url, data=bdata, headers=headers, method=method)
    with urllib.request.urlopen(req, context=ctx) as response:
        return json.loads(response.read().decode('utf-8'))

for pid in page_ids:
    print(f"Moving page {pid}...")
    page_info = request(f"https://api.notion.com/v1/pages/{pid}")
    
    title_text = "Untitled"
    if "title" in page_info["properties"]:
        title_arr = page_info["properties"]["title"]["title"]
        if title_arr:
            title_text = "".join(t["plain_text"] for t in title_arr)
            
    blocks_res = request(f"https://api.notion.com/v1/blocks/{pid}/children?page_size=100")
    blocks = blocks_res["results"]
    
    clean_blocks = []
    for b in blocks:
        t = b["type"]
        if t in ["child_page", "child_database"]:
            continue
        clean_blocks.append({
            "object": "block",
            "type": t,
            t: b[t]
        })
            
    new_page_data = {
        "parent": {"type": "database_id", "database_id": db_id},
        "properties": {
            "이름": {
                "title": [{"text": {"content": title_text}}]
            }
        },
        "children": clean_blocks
    }
    
    try:
        new_page = request("https://api.notion.com/v1/pages", method="POST", data=new_page_data)
        print(f"Created {new_page['id']}")
        request(f"https://api.notion.com/v1/pages/{pid}", method="PATCH", data={"archived": True})
        print(f"Archived old page")
    except Exception as e:
        print(f"Error for {pid}: {e}")
        if hasattr(e, 'read'):
            print(e.read().decode('utf-8'))

print("Done")
