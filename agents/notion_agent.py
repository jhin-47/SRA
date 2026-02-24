import os
import sys
import argparse
import json
from datetime import datetime
from dotenv import load_dotenv

# 터미널 출력 시 한글 깨짐을 방지하기 위한 강제 인코딩 설정
try:
    if sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# 프로젝트 루트 경로 추가
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(PROJECT_ROOT)

from utils.uploader import NotionUploader

load_dotenv()

def create_notion_blocks(data: dict):
    """JSON 데이터를 파싱하여 풍부한 Notion 블록 배열로 변환합니다."""
    topic = data.get("topic_name", "Untitiled Topic")
    papers = data.get("papers", [])
    summary = data.get("notebooklm_summary", {})
    action = data.get("processed_action", "summarize")
    
    children = []
    
    # 1. 📖 노트북 및 주제 정보 (Callout)
    children.append({
        "object": "block",
        "type": "callout",
        "callout": {
            "rich_text": [
                {"text": {"content": f"🎯 주제: {topic}\n"}, "annotations": {"bold": True}},
                {"text": {"content": f"📓 NotebookLM ID: {data.get('notebook_id', 'N/A')}\n"}},
                {"text": {"content": f"⚙️ 적용된 Action: {action.upper()}"}}
            ],
            "icon": {"emoji": "📚"}
        }
    })
    children.append({"object": "block", "type": "divider", "divider": {}})
    
    # 2. 📝 논문 목록 (Toggle List -> Bullet List)
    children.append({
        "object": "block",
        "type": "heading_2",
        "heading_2": {"rich_text": [{"text": {"content": f"🔍 수집된 논문 목록 ({len(papers)}편)"}}]}
    })
    
    for idx, p in enumerate(papers, 1):
        paper_text = f"{idx}. {p.get('title', 'Unknown Title')} ({p.get('year', 'N/A')})"
        pdf_link = p.get('pdf_url', '')
        
        # 기본 논문 제목 리스트
        bullet_item = {
            "object": "block",
            "type": "bulleted_list_item",
            "bulleted_list_item": {
                "rich_text": [
                    {"text": {"content": paper_text, "link": {"url": p.get('url')} if p.get('url') else None}}
                ]
            }
        }
        
        # 하위 블록: PDF 링크나 저자 정보 (Notion API의 children 속성 이용)
        sub_blocks = []
        if pdf_link:
            sub_blocks.append({
                "object": "block",
                "type": "paragraph",
                "paragraph": {
                    "rich_text": [{"text": {"content": "📄 PDF 열기", "link": {"url": pdf_link}}}]
                }
            })
            
        if sub_blocks:
            bullet_item["bulleted_list_item"]["children"] = sub_blocks
            
        children.append(bullet_item)
        
    children.append({"object": "block", "type": "divider", "divider": {}})
    
    # 3. 🤖 NotebookLM AI 분석 결과
    if summary:
        children.append({
            "object": "block",
            "type": "heading_2",
            "heading_2": {"rich_text": [{"text": {"content": "🧠 NotebookLM AI 분석 결과"}}]}
        })
        
        # 3-1. Action: Summarize (소스 요약 및 인사이트)
        if "sources_summary" in summary:
            children.append({
                "object": "block", "type": "heading_3",
                "heading_3": {"rich_text": [{"text": {"content": "📌 전체 소스 기여도 요약"}}]}
            })
            text_chunks = [summary["sources_summary"][i:i+2000] for i in range(0, len(summary["sources_summary"]), 2000)]
            for chunk in text_chunks:
                children.append({
                    "object": "block", "type": "paragraph",
                    "paragraph": {"rich_text": [{"text": {"content": chunk}}]}
                })

        if "insights" in summary:
             children.append({
                "object": "block", "type": "heading_3",
                "heading_3": {"rich_text": [{"text": {"content": "💡 핵심 인사이트 3가지"}}]}
             })
             # 인사이트는 Quote 인용구 블록으로 강조
             text_chunks = [summary["insights"][i:i+2000] for i in range(0, len(summary["insights"]), 2000)]
             for chunk in text_chunks:
                children.append({
                    "object": "block", "type": "quote",
                    "quote": {"rich_text": [{"text": {"content": chunk}}]}
                })
             
        # 3-2. Action: Report (심층 보고서)
        if "report_content" in summary:
             children.append({
                "object": "block", "type": "heading_3",
                "heading_3": {"rich_text": [{"text": {"content": f"📋 심층 AI 보고서 (Query: {summary.get('report_query')})"}}, {"annotations": {"code": True}}]}
             })
             # 보고서는 길 수 있으므로 여러 단락으로 청킹
             text_chunks = [summary["report_content"][i:i+2000] for i in range(0, len(summary["report_content"]), 2000)]
             for chunk in text_chunks:
                children.append({
                    "object": "block", "type": "paragraph",
                    "paragraph": {"rich_text": [{"text": {"content": chunk}}]}
                })
                
        # 3-3. 미디어 파일 생성 결과 (Audio/Video 등)
        if "audio_status" in summary:
             children.append({
                "object": "block", "type": "callout",
                "callout": {
                    "rich_text": [{"text": {"content": f"🎧 AI 팟캐스트 (Audio Overview) 생성 상태: {summary.get('audio_status')}\nCLI 로그: {summary.get('cli_output', 'None')}"}}],
                    "icon": {"emoji": "🎙"}
                }
             })
             
    return children


def run_notion_agent(input_json: str, page_type: str = "database_item"):
    print(f"=== [Agent 3] Notion 고급 기록 에이전트 시작 ===")
    print(f"📄 대상 JSON 파일: {input_json}")
    print(f"📋 기록 형태: {page_type}")
    print("-" * 50)
    
    if not os.path.exists(input_json):
        print(f"[Error] 파일 '{input_json}'가 존재하지 않습니다.")
        return
        
    try:
        with open(input_json, 'r', encoding='utf-8') as f:
             data = json.load(f)
        print("✅ JSON 데이터 로드 성공.")
    except Exception as e:
        print(f"[Error] JSON 파싱 실패: {e}")
        return
        
    NOTION_TOKEN = os.getenv("NOTION_TOKEN")
    NOTION_DB_ID = os.getenv("NOTION_DATABASE_ID")
    if not NOTION_TOKEN or not NOTION_DB_ID:
        print("[Error] .env 내에 NOTION_TOKEN 또는 NOTION_DATABASE_ID가 없습니다.")
        return
        
    uploader = NotionUploader(NOTION_TOKEN, NOTION_DB_ID)
    notion_client = uploader.notion
    
    title_text = data.get("notebook_name", f"Research: {data.get('topic_name', 'Untitled')}")
    blocks = create_notion_blocks(data)
    
    print("⏳ Notion에 데이터를 전송하는 중입니다...")
    
    try:
        if page_type == "database_item":
            new_page = notion_client.pages.create(
                parent={"database_id": NOTION_DB_ID},
                properties={
                    "title": {"title": [{"text": {"content": title_text}}]},
                },
                children=blocks
            )
            created_url = new_page.get("url")
            print(f"🎉 성공적으로 Notion 페이지(데이터베이스 아이템)가 생성되었습니다!")
            print(f"🔗 페이지 링크: {created_url}")
        else:
            print("[Warning] 현재는 database_item 타입만 지원합니다.")
            
    except Exception as e:
         print(f"❌ Notion 페이지 생성 중 오류 발생: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Agent 3: Notion 고급 동기화 에이전트")
    parser.add_argument("--input_json", type=str, required=True, help="Agent 1 또는 2에서 생성된 결과 JSON 파일(예: notebook_insights.json)")
    parser.add_argument("--page_type", type=str, choices=["database_item"], default="database_item", help="새 페이지 생성 형태")
    
    args = parser.parse_args()
    run_notion_agent(args.input_json, args.page_type)
