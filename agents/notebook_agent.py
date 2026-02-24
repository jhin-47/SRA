import os
import sys
import argparse
import json
import glob
import subprocess
import time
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

from client import NotebookLMClient

load_dotenv()

def run_notebook_agent(input_dir: str, notebook_name: str, action: str, query: str = None):
    print(f"=== [Agent 2] NotebookLM 관리 에이전트 시작 ===")
    print(f"📁 대상 폴더: {input_dir}")
    print(f"📖 노트북 이름: {notebook_name}")
    print(f"⚙️ 실행 액션: {action}")
    print("-" * 50)
    
    if not os.path.exists(input_dir):
        print(f"[Error] 폴더 '{input_dir}'가 존재하지 않습니다.")
        return
        
    pdf_files = glob.glob(os.path.join(input_dir, "*.pdf"))
    if not pdf_files:
        print(f"[Error] 지정한 폴더에 PDF 파일이 없습니다.")
        return
        
    print(f"✅ 총 {len(pdf_files)}개의 PDF를 발견했습니다.")
    
    # 기존 메타데이터 로드 (존재할 경우)
    metadata_path = os.path.join(input_dir, "search_results.json")
    results_data = {}
    if os.path.exists(metadata_path):
        try:
            with open(metadata_path, 'r', encoding='utf-8') as f:
                results_data = json.load(f)
            print("✅ 기존 논문 메타데이터(search_results.json)를 로드했습니다.")
        except Exception as e:
            print(f"[Warning] 메타데이터 로드 실패: {e}")
            
    # 1. NotebookLM 접속 및 노트북 생성
    client = NotebookLMClient()
    client.ensure_auth()
    
    nb_id = client.create_notebook(notebook_name)
    if not nb_id:
        print("[Error] 노트북 생성 실패.")
        return
        
    results_data["notebook_id"] = nb_id
    results_data["notebook_name"] = notebook_name
    results_data["processed_action"] = action
    results_data["notebooklm_summary"] = {}

    # 2. PDF 소스 업로드
    print("\n⏳ PDF 문서를 NotebookLM으로 업로드합니다...")
    for filepath in pdf_files:
        client.add_source(nb_id, filepath)
        
    # 소스 반영 대기
    print("⏳ 파일 처리를 위해 잠시 대기합니다 (10초)...")
    time.sleep(10)
    print("-" * 50)
    
    # 3. 액션(추출) 실행
    print(f"🤖 AI 분석을 시작합니다 (Action: {action})...")
    
    if action == "summarize":
        sources_q = "이 노트북에 포함된 모든 소스 자료의 주요 기여(Contributions)들을 리스트로 작성해줘."
        insights_q = "이 노트북의 전체 내용에서 가장 핵심이 되는 인사이트나 발견점 3가지를 요약해줘."
        
        print("  📌 소스 기여도 요약 요청 중...")
        sources_result = client._run_query(nb_id, sources_q)
        results_data["notebooklm_summary"]["sources_summary"] = sources_result
        if sources_result and sources_result.strip():
            print(f"  ✅ 소스 요약 수신 완료 ({len(sources_result)}자)")
        else:
            print("  ⚠️ 소스 요약이 비어 있습니다. 소스 업로드 여부를 확인하세요.")
        
        print("  💡 핵심 인사이트 요청 중...")
        insights_result = client._run_query(nb_id, insights_q)
        results_data["notebooklm_summary"]["insights"] = insights_result
        if insights_result and insights_result.strip():
            print(f"  ✅ 인사이트 수신 완료 ({len(insights_result)}자)")
        else:
            print("  ⚠️ 인사이트가 비어 있습니다. 소스 업로드 여부를 확인하세요.")
        
        print("✅ 텍스트 요약 정보 추출 완료.")
        
    elif action == "report":
        user_query = query if query else "이 논문들의 기술적 한계점과 향후 연구 방향에 대해 심층적인 보고서를 작성해줘."
        results_data["notebooklm_summary"]["report_query"] = user_query
        results_data["notebooklm_summary"]["report_content"] = client._run_query(nb_id, user_query)
        print("✅ 심층 보고서 추출 완료.")
        
    elif action in ["audio", "video"]:
        # nlm CLI의 고급 기능을 subprocess로 다이렉트 호출합니다.
        print(f"🎧 미디어(팟캐스트/비디오) 생성을 시작합니다. 시간이 다소 걸릴 수 있습니다...")
        cmd = [client.cli_cmd, action, nb_id]
        try:
            # For media, it usually downloads a file. Run in sync.
            result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')
            if result.returncode == 0:
                print(f"✅ {action.capitalize()} 생성 완료!")
                results_data["notebooklm_summary"][f"{action}_status"] = "Success"
                # Save the output logs for the user to find the file
                results_data["notebooklm_summary"]["cli_output"] = result.stdout.strip()
            else:
                print(f"❌ 생성 실패: {result.stderr}")
                results_data["notebooklm_summary"][f"{action}_status"] = "Failed"
        except Exception as e:
            print(f"❌ 오류 발생: {e}")
            
    elif action == "mindmap":
        results_data["notebooklm_summary"]["mindmap_content"] = "Mindmap feature directly via CLI generates markdown/json. Check raw outputs."
        # Not implementing raw mindmap parsing here to keep it simple, but framework is ready
        
    # 4. 종합 결과 저장
    output_path = os.path.join(input_dir, "notebook_insights.json")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(results_data, f, ensure_ascii=False, indent=2)
        
    print(f"\n🎉 [Agent 2 작업 완료]")
    print(f" - 분석 결과가 다음 경로에 저장되었습니다: {output_path}")
    print(f"➡️ 다음 단계: 'notion_agent.py'에 위 JSON 파일을 전달하세요.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Agent 2: NotebookLM 업로드 및 정보 추출")
    parser.add_argument("--input_dir", type=str, required=True, help="PDF 파일 및 메타데이터가 있는 대상 폴더 경로")
    parser.add_argument("--notebook_name", type=str, required=True, help="생성할 NotebookLM의 노트북 이름")
    parser.add_argument("--action", type=str, choices=["summarize", "report", "audio", "video", "mindmap"], 
                        default="summarize", help="수행할 액션 (요약, 심층보고서, 팟캐스트오디오, 비디오, 시각화)")
    parser.add_argument("--query", type=str, help="report 액션 시 사용할 커스텀 프롬프트/질문")
    
    args = parser.parse_args()
    run_notebook_agent(args.input_dir, args.notebook_name, args.action, args.query)
