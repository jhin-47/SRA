import urllib.request
import json

url = "https://api.notion.com/v1/databases"
import os
from dotenv import load_dotenv
load_dotenv()

headers = {
    "Authorization": f"Bearer {os.getenv('NOTION_TOKEN')}",
    "Notion-Version": "2022-06-28",
    "Content-Type": "application/json"
}
data = {
  "parent": {
    "type": "page_id",
    "page_id": "30ddb827-8002-80bd-b30d-df7d91ae3026"
  },
  "title": [
    {
      "type": "text",
      "text": {
        "content": "SRA 논문 종합 데이터베이스"
      }
    }
  ],
  "properties": {
    "이름": {
      "title": {}
    }
  }
}

req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers, method='POST')
try:
    with urllib.request.urlopen(req) as response:
        print(response.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print(f"HTTPError: {e.code}")
    print(e.read().decode('utf-8'))
