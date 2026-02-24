import os
import sys
import argparse
import json
from datetime import datetime
from dotenv import load_dotenv

import sys
import codecs

# 터미널 출력 시 한글 깨짐을 방지하기 위한 강제 인코딩 설정 (선택사항)
try:
    if sys.stdout.encoding.lower() != 'utf-8':
        sys.stdout.reconfigure(encoding='utf-8')
except AttributeError:
    pass

# 프로젝트 루트 경로를 sys.path에 추가하여 모듈을 임포트할 수 있게 함
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.append(PROJECT_ROOT)
sys.path.append(os.path.join(PROJECT_ROOT, "collect paper"))

from apis.openalex_api import search_openalex
from apis.arxiv_api import search_arxiv
from apis.semantic_scholar_api import search_semantic_scholar
from apis.crossref_api import search_crossref
from apis.unpaywall_api import get_oa_pdf
from services.query_parser import parse_query
from services.paper_aggregator import merge_and_dedup
from services.ranking import filter_and_sort_papers
from utils.downloader import download_pdf

load_dotenv()

def run_search_agent(topic: str, top_n: int, output_dir: str):
    print(f"=== [Agent 1] 논문 검색 및 수집 에이전트 시작 ===")
    print(f"🔍 검색 주제: {topic}")
    print(f"📁 출력 폴더: {output_dir}")
    print("-" * 50)
    
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. 자연어를 검색 쿼리로 파싱
    queries = parse_query(topic)
    
    # 2. 다중 API 검색 및 수집
    res = []
    print("⏳ API를 통해 논문을 검색하는 중입니다...")
    for q in queries:
        try:
            res += search_openalex(q, 5, sort_mode="citations")
            res += search_semantic_scholar(q, 5)
            res += search_crossref(q, 5, sort_mode="citations")
            res += search_arxiv(q, 5, sort_mode="recent")
        except Exception as e:
            print(f"[Warning] API 검색 중 오류 발생 ({q}): {e}")

    # 3. 중복 제거 및 랭킹 정렬
    papers = merge_and_dedup(res)
    papers = filter_and_sort_papers(papers, mode="citations", year_from=1990, year_to=2026)
    papers = papers[:top_n]

    print(f"\n✅ 총 {len(papers)}편의 핵심 논문 필터링 완료.\n")
    
    # 4. Open Access / arXiv PDF 링크 찾기 및 다운로드
    results_data = {
        "topic_name": topic,
        "created_at": datetime.now().isoformat(),
        "papers": []
    }
    
    downloaded_count = 0
    for idx, p in enumerate(papers, 1):
        print(f"[{idx}/{len(papers)}] {p['title']}")
        paper_info = {
            "title": p.get("title", "Untitled"),
            "authors": p.get("authors", []),
            "year": p.get("year", ""),
            "citations": p.get("citations", 0),
            "url": p.get("url", ""),
            "abstract": p.get("abstract", ""),
            "pdf_url": "",
            "local_pdf": ""
        }
        
        # PDF URL 추출
        pdf_url = None
        if p.get("doi"):
            pdf_url = get_oa_pdf(p.get("doi"))
            
        if not pdf_url and p.get('url', '').startswith("http://arxiv.org/abs/"):
            pdf_url = p['url'].replace('/abs/', '/pdf/') + ".pdf"
            
        if pdf_url:
            p['pdf_url'] = pdf_url
            paper_info['pdf_url'] = pdf_url
            
            # 파일 다운로드
            print(f"   -> ⬇️ PDF 다운로드 시도 중... ({pdf_url})")
            filename_prefix = f"paper_{idx}_" + "".join(c for c in p['title'][:20] if c.isalnum() or c in " _-")
            filepath = download_pdf(pdf_url, output_dir, filename_prefix=filename_prefix)
            
            if filepath:
                paper_info['local_pdf'] = os.path.basename(filepath)
                print(f"   -> ✅ 성공: {os.path.basename(filepath)}")
                downloaded_count += 1
            else:
                print("   -> ❌ 실패")
        else:
            print("   -> ⚠️ Open Access PDF를 찾을 수 없습니다.")
            
        results_data["papers"].append(paper_info)
        print("-" * 50)
        
    # 5. 메타데이터 JSON 저장
    json_path = os.path.join(output_dir, "search_results.json")
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(results_data, f, ensure_ascii=False, indent=2)
        
    print(f"\n🎉 [Agent 1 작업 완료]")
    print(f" - 총 다운로드 된 PDF 수: {downloaded_count}개")
    print(f" - 논문 정보 저장 완료: {json_path}")
    print(f"➡️ 다음 단계: 'notebook_agent.py'에 '{output_dir}' 폴더를 전달하세요.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Agent 1: 논문 검색 및 수집")
    parser.add_argument("--topic", type=str, required=True, help="검색할 주제 (예: 'mask R-CNN')")
    parser.add_argument("--top_n", type=int, default=3, help="수집할 핵심 논문 수")
    parser.add_argument("--output_dir", type=str, default="./workspace/papers", help="PDF 및 메타데이터를 저장할 폴더")
    
    args = parser.parse_args()
    run_search_agent(args.topic, args.top_n, args.output_dir)
