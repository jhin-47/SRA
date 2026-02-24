import os
from notion_client import Client
from dotenv import load_dotenv

load_dotenv()
token = os.environ.get("NOTION_TOKEN")
notion = Client(auth=token)

parent_page_id = "30ddb827-8002-80bd-b30d-df7d91ae3026"  # ID of "temp test"

db_data = {
    "parent": {"type": "page_id", "page_id": parent_page_id},
    "title": [{"type": "text", "text": {"content": "RNN Research Database"}}],
    "properties": {
        "Name": {"title": {}},
        "Year": {"number": {"format": "number"}},
        "Method": {"rich_text": {}},
        "Dataset": {"rich_text": {}},
        "Main Metric": {"rich_text": {}},
        "Main Result": {"rich_text": {}},
        "Limitations": {"rich_text": {}},
        "Lab Fit": {"select": {"options": [{"name": "high"}, {"name": "medium"}, {"name": "low"}]}},
        "Recommendation": {"select": {"options": [{"name": "adopt"}, {"name": "partial"}, {"name": "reject"}]}},
        "Confidence": {"rich_text": {}},
        "PDF_Link": {"url": {}},
        "Drive_Link": {"url": {}},
    }
}

try:
    new_db = notion.databases.create(**db_data)
    print("CREATED_DB_ID:", new_db["id"])
except Exception as e:
    print("Error:", e)
