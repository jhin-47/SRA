import os
from notion_client import Client
from datetime import datetime

class NotionUploader:
    def __init__(self, token, database_id):
        self.notion = Client(auth=token)
        self.database_id = database_id

    def sync_notebook(self, notebook_data):
        """
        Syncs a single notebook's data to Notion.
        notebook_data format:
        {
            "id": "...",
            "title": "...",
            "url": "...",
            "sources": [{"title": "...", "url": "..."}],
            "chat_history": [{"role": "user", "content": "..."}, {"role": "model", "content": "..."}]
        }
        """
        title = notebook_data['title']
        nb_id = notebook_data['id']
        
        # 1. Check if page exists
        existing_page = self._find_page_by_id(nb_id)
        
        if existing_page:
            print(f"[Notion] Updating existing page: {title}")
            page_id = existing_page['id']
            # We might want to append new blocks or replace. 
            # For simplicity, let's just update the 'Last Synced' property for now
            # and append new chats.
            self.notion.pages.update(
                page_id=page_id,
                properties={
                    "Last Synced": {"date": {"start": datetime.now().isoformat()}}
                }
            )
        else:
            print(f"[Notion] Creating new page: {title}")
            # 데이터베이스에 존재하는 기본값 'title' 속성만 사용합니다.
            # (ID, Last Synced, Source Count가 없는 경우를 대비)
            new_page = self.notion.pages.create(
                parent={"database_id": self.database_id},
                properties={
                    "title": {"title": [{"text": {"content": title}}]},
                },
                children=self._create_content_blocks(notebook_data)
            )
            print(f"[Notion] Created: {new_page.get('url', '(no url)')}")

    def _find_page_by_id(self, nb_id):
        try:
            # First attempt: search by ID property
            # notion-client 3.0.0 should have databases.query
            if hasattr(self.notion.databases, "query"):
                results = self.notion.databases.query(
                    database_id=self.database_id,
                    filter={
                        "property": "ID",
                        "rich_text": {
                            "equals": nb_id
                        }
                    }
                ).get("results")
                if results:
                    return results[0]
            
            # Second attempt: search by title query (more general fallback)
            results = self.notion.search(
                query=nb_id,
                filter={"value": "page", "property": "object"}
            ).get("results")
            return results[0] if results else None
        except Exception as e:
            print(f" -> [Search Warning] {e}")
            return None

    def _split_text(self, text: str, limit: int = 1900) -> list:
        """텍스트를 Notion 제한(2000자)에 맞게 청크로 분할합니다."""
        if not text:
            return [""]
        chunks = []
        while text:
            chunks.append(text[:limit])
            text = text[limit:]
        return chunks

    def _create_content_blocks(self, data):
        children = []
        
        # Sources Section
        children.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {"rich_text": [{"text": {"content": "📂 Sources Summary"}}] }
        })
        
        sources_text = data.get('sources_summary', 'No sources information available.')
        # Split into paragraphs if long
        for chunk in sources_text.split('\n\n'):
            if chunk.strip():
                children.append({
                    "object": "block",
                    "type": "paragraph",
                    "paragraph": {
                        "rich_text": [{"text": {"content": chunk[:2000]}}] # Notion limit
                    }
                })

        # Chat Section
        children.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {"rich_text": [{"text": {"content": "💬 Chat History"}}]}
        })

        for chat in data.get('chat_history', []):
            content_chunks = self._split_text(chat.get('content', ''))
            if chat['role'] == 'user':
                # 첫 번째 청크는 callout으로
                children.append({
                    "object": "block",
                    "type": "callout",
                    "callout": {
                        "rich_text": [{"text": {"content": content_chunks[0]}}],
                        "icon": {"emoji": "💡"}
                    }
                })
                # 이후 청크는 paragraph로 이어서
                for chunk in content_chunks[1:]:
                    children.append({
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {"rich_text": [{"text": {"content": chunk}}]}
                    })
            else:
                for chunk in content_chunks:
                    children.append({
                        "object": "block",
                        "type": "paragraph",
                        "paragraph": {
                            "rich_text": [{"text": {"content": chunk}}]
                        }
                    })
        
        return children
