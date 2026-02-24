import json
import urllib.request
import ssl
import os

import os
from dotenv import load_dotenv
load_dotenv()

token = os.getenv("NOTION_TOKEN")
database_id = "311db827-8002-81d1-9b62-fea6745364f9"
file_path = r"C:\Users\echin\.gemini\antigravity\brain\5a4928f9-92d7-4f88-8417-6f6f8736a1c3\.system_generated\steps\790\output.txt"

with open(file_path, "r", encoding="utf-8") as f:
    raw_data = json.load(f)

md_text = raw_data["answer"]

def parse_blocks(md):
    blocks = []
    lines = md.strip().split("\n")
    for line in lines:
        line = line.strip()
        if not line: continue
        if line.startswith("# "):
            # We use this as the title, so skip here if it's the very first line
            continue
        elif line.startswith("### "):
            blocks.append({"object": "block", "type": "heading_3", "heading_3": {"rich_text": [{"type": "text", "text": {"content": line[4:]}}]}})
        elif line.startswith("## "):
            blocks.append({"object": "block", "type": "heading_2", "heading_2": {"rich_text": [{"type": "text", "text": {"content": line[3:]}}]}})
        elif line.startswith("- ") or line.startswith("* "):
             # Simple bullet detection
            content = line[2:]
            blocks.append({"object": "block", "type": "bulleted_list_item", "bulleted_list_item": {"rich_text": [{"type": "text", "text": {"content": content}}]}})
        elif line.startswith("1. ") or line.startswith("2. ") or line.startswith("3. ") or line.startswith("4. "):
            content = line[3:]
            blocks.append({"object": "block", "type": "numbered_list_item", "numbered_list_item": {"rich_text": [{"type": "text", "text": {"content": content}}]}})
        elif line == "---":
            blocks.append({"object": "block", "type": "divider", "divider": {}})
        else:
            if len(line) > 2000:
                line = line[:1996] + "..."
            blocks.append({"object": "block", "type": "paragraph", "paragraph": {"rich_text": [{"type": "text", "text": {"content": line}}]}})
    return blocks

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

title = "[생성형 AI] 논문 간 연관성 및 에이전트 발전 방향 분석"
blocks = parse_blocks(md_text)

payload = {
    "parent": {"database_id": database_id},
    "properties": {
        "이름": {
            "title": [{"text": {"content": title}}]
        }
    },
    "children": blocks[:100] # Notion limit is 100 blocks per request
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
