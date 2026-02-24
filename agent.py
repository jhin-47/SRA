import os
import sys
import argparse
import glob
from dotenv import load_dotenv

# Add 'collect paper' to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), "collect paper"))

from apis.openalex_api import search_openalex
from apis.arxiv_api import search_arxiv
from apis.semantic_scholar_api import search_semantic_scholar
from apis.crossref_api import search_crossref
from apis.unpaywall_api import get_oa_pdf
from services.query_parser import parse_query
from services.paper_aggregator import merge_and_dedup
from services.ranking import filter_and_sort_papers

from utils.downloader import download_pdf
from services.notebook_client import NotebookLMClient
from utils.uploader import NotionUploader

load_dotenv()

def run_search_only(topic: str, top_n: int = 5):
    print(f"=== [Mode 2] 논문 검색 전용 ===")
    print(f"주제: {topic}")
    queries = parse_query(topic)
    
    res = []
    for q in queries:
        res += search_openalex(q, 5, sort_mode="citations")
        res += search_semantic_scholar(q, 5)
        res += search_crossref(q, 5, sort_mode="citations")
        res += search_arxiv(q, 5, sort_mode="recent")

    papers = merge_and_dedup(res)
    papers = filter_and_sort_papers(papers, mode="citations", year_from=1990, year_to=2026)
    papers = papers[:top_n]

    print(f"\n총 {len(papers)}편의 주요 논문 수집 완료:\n")
    for idx, p in enumerate(papers, 1):
        print(f"{idx}. {p['title']}")
        print(f"   - 저널: {', '.join(p.get('venues', []))}")
        print(f"   - 연도: {p.get('year')} | 인용수: {p.get('citations')}")
        if p.get('url'):
            print(f"   - 링크: {p['url']}")
        pdf = get_oa_pdf(p.get("doi"))
        if pdf:
            print(f"   - OA PDF: {pdf}")
            p['pdf_url'] = pdf
        print("-" * 40)
        
    return papers

def run_sync_only(pdf_dir: str):
    print(f"=== [Mode 3] PDF 요약 및 동기화 전용 ===")
    print(f"대상 폴더: {pdf_dir}")
    
    if not os.path.exists(pdf_dir):
        print(f"[Error] 폴더 '{pdf_dir}'가 존재하지 않습니다.")
        return
        
    pdf_files = glob.glob(os.path.join(pdf_dir, "*.pdf"))
    if not pdf_files:
        print(f"[Error] '{pdf_dir}'에 PDF 파일이 없습니다.")
        return
        
    print(f"총 {len(pdf_files)}개의 PDF를 발견했습니다.")
    
    # 1. NotebookLM 접속 및 노트북 생성
    client = NotebookLMClient()
    client.ensure_auth()
    
    folder_name = os.path.basename(os.path.normpath(pdf_dir))
    nb_title = f"{folder_name} (Auto-sync 논문 리뷰)"
    nb_id = client.create_notebook(nb_title)
    
    if not nb_id:
        print("[Error] 노트북 생성 실패. 기존 노트북을 사용하거나 재시도하세요.")
        return
        
    # 2. PDF 업로드
    for filepath in pdf_files:
        client.add_source(nb_id, filepath)
        # Give some time to process
        
    # 3. 요약 추출
    print("AI 요약 정보 추출 중...")
    full_data = client.get_notebook_content(nb_id)
    full_data['title'] = nb_title
    full_data['id'] = nb_id
    
    # 4. Notion 동기화
    print("Notion에 동기화 중...")
    NOTION_TOKEN = os.getenv("NOTION_TOKEN")
    NOTION_DB_ID = os.getenv("NOTION_DATABASE_ID")
    if NOTION_TOKEN and NOTION_DB_ID:
        uploader = NotionUploader(NOTION_TOKEN, NOTION_DB_ID)
        uploader.sync_notebook(full_data)
        print("동기화 완료!")
    else:
        print("[Warning] Notion 환경변수가 없어 동기화 생략.")


def run_e2e(topic: str, top_n: int = 3):
    print(f"=== [Mode 1] 전체 과정 자동화 (E2E) ===")
    
    # 1. Search
    papers = run_search_only(topic, top_n)
    
    # 2. Download
    safe_topic = "".join(c for c in topic if c.isalnum() or c in " _-")
    pdf_dir = os.path.abspath(f"papers_{safe_topic.replace(' ', '_')}")
    os.makedirs(pdf_dir, exist_ok=True)
    
    downloaded = 0
    for p in papers:
        pdf_url = p.get('pdf_url')
        if not pdf_url and p.get('url', '').startswith("http://arxiv.org/abs/"):
            pdf_url = p['url'].replace('/abs/', '/pdf/') + ".pdf"
            
        if pdf_url:
            print(f"Downloading: {p['title'][:30]}...")
            filename = "".join(c for c in p['title'][:30] if c.isalnum() or c in " _-")
            success = download_pdf(pdf_url, pdf_dir, filename_prefix=filename)
            if success:
                downloaded += 1
                
    if downloaded == 0:
        print("[Error] 다운로드 할 수 있는 PDF(Open Access/arXiv)가 없어 중단합니다.")
        return
        
    # 3. Sync
    run_sync_only(pdf_dir)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Paper Agent")
    parser.add_argument("--mode", choices=["e2e", "search", "sync"], required=True, 
                        help="실행 모드 (e2e: 전체, search: 검색만, sync: 요약/동기화만)")
    parser.add_argument("--topic", type=str, help="검색할 주제 (e2e, search 모드에서 필요)")
    parser.add_argument("--pdf_dir", type=str, help="PDF가 있는 폴더 경로 (sync 모드에서 필요)")
    parser.add_argument("--top_n", type=int, default=3, help="수집할 핵심 논문 수")
    
    args = parser.parse_args()
    
    if args.mode == "e2e":
        if not args.topic:
            print("--topic 입력이 필요합니다.")
            sys.exit(1)
        run_e2e(args.topic, args.top_n)
    elif args.mode == "search":
        if not args.topic:
            print("--topic 입력이 필요합니다.")
            sys.exit(1)
        run_search_only(args.topic, args.top_n)
    elif args.mode == "sync":
        if not args.pdf_dir:
            print("--pdf_dir 입력이 필요합니다.")
            sys.exit(1)
        run_sync_only(args.pdf_dir)
