import os
import sys
from datetime import datetime
from dotenv import load_dotenv
from services.notebook_client import NotebookLMClient
from utils.uploader import NotionUploader

# Load environment variables
load_dotenv()

import time

def main():
    print("=== NotebookLM to Notion Sync Service (Automated Mode) ===")
    
    # 1. Config Check
    NOTION_TOKEN = os.getenv("NOTION_TOKEN")
    NOTION_DB_ID = os.getenv("NOTION_DATABASE_ID")
    SYNC_INTERVAL = int(os.getenv("SYNC_INTERVAL_MINUTES", "60")) # Default 1 hour
    
    if not NOTION_TOKEN or not NOTION_DB_ID:
        print("[Error] .env file is missing NOTION_TOKEN or NOTION_DATABASE_ID.")
        sys.exit(1)

    client = NotebookLMClient()
    uploader = NotionUploader(NOTION_TOKEN, NOTION_DB_ID)

    while True:
        print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Starting Sync Cycle...")
        
        # 2. Auth Check
        client.ensure_auth()

        # 3. Fetch Notebooks
        notebooks = client.get_notebooks()
        print(f" -> Found {len(notebooks)} notebooks.")

        # 4. Sync
        for idx, nb in enumerate(notebooks, 1):
            print(f"Processing ({idx}/{len(notebooks)}): {nb['title']} (ID: {nb['id']})")
            full_data = client.get_notebook_content(nb['id'])
            full_data['title'] = nb['title']
            full_data['id'] = nb['id']
            
            try:
                uploader.sync_notebook(full_data)
            except Exception as e:
                print(f" -> [Error] Failed to sync '{nb['title']}': {e}")
                
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Sync Cycle Complete.")
        print(f"Next sync in {SYNC_INTERVAL} minutes... (Ctrl+C to stop)")
        time.sleep(SYNC_INTERVAL * 60)

if __name__ == "__main__":
    main()
