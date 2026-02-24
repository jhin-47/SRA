import os
import sys
import json
import subprocess
import time
from typing import List, Dict, Any

# notebooklm-mcp-cli doesn't seem to expose a clean Python API easily based on docs (it's a CLI/MCP server).
# So we will wrap the CLI commands or use its internal modules if possible.
# For stability, we will try to use the CLI commands via subprocess first, 
# as that's the guaranteed interface.
# 
# Usage: nlm [OPTIONS] COMMAND [ARGS]...

class NotebookLMClient:
    def __init__(self):
        self.cli_cmd = "nlm"
        # Windows 환경에서 서브프로세스의 인코딩 문제를 방지하기 위해 환경 변수 설정
        self.env = os.environ.copy()
        self.env["PYTHONIOENCODING"] = "utf-8"
        self.env["PYTHONUTF8"] = "1"

    def ensure_auth(self):
        """Checks if the session is valid. If not, prompts the user to login manually."""
        try:
            # Try to list notebooks to check auth.
            result = subprocess.run(
                [self.cli_cmd, "notebook", "list", "--json"], 
                capture_output=True, 
                text=True, 
                encoding='utf-8',
                env=self.env,
                errors='replace',
                check=False
            )
            
            # Combine stdout and stderr for checking
            output_lower = (result.stdout + result.stderr).lower()
            
            # Define auth error triggers
            is_unauthenticated = (
                "no authentication found" in output_lower or 
                "not logged in" in output_lower or
                "authentication expired" in output_lower or
                "profile 'default' not found" in output_lower or
                "rpc error 16" in output_lower
            )

            if is_unauthenticated:
                print("\n" + "═" * 60)
                print(" ❌ NotebookLM에 로그인되어 있지 않거나 인증이 만료되었습니다.")
                print(" 💡 해결 방법: 터미널에서 다음 명령어를 실행하여 로그인을 완료해 주세요.")
                print("\n    👉 nlm login\n")
                print(" (로그인 처리 후 다시 에이전트를 실행해 주세요.)")
                print("═" * 60 + "\n")
                sys.exit(1)
            
            # If the command failed but not due to auth (maybe a warning about update)
            # check if we actually got some JSON content
            try:
                if result.stdout.strip():
                    json.loads(result.stdout)
                    print("[Auth] Session is valid.")
                    return
            except json.JSONDecodeError:
                pass

            # Final check: if we got notebooks via fallback parse, we are good
            if self._fallback_parse_list(result.stdout):
                 print("[Auth] Session is valid (Warning: CLI reported errors but data was fetched).")
            else:
                print(f"[Auth] 연결 상태 불확실: {result.stderr.strip()}")
                
        except FileNotFoundError:
            print("[Error] 'nlm' command not found. Please install notebooklm-mcp-cli.")
            sys.exit(1)

    def get_notebooks(self) -> List[Dict[str, str]]:
        """Parses `nlm notebook list --json` output."""
        result = subprocess.run(
            [self.cli_cmd, "notebook", "list", "--json"], 
            capture_output=True, 
            text=True, 
            encoding='utf-8',
            env=self.env,
            errors='replace'
        )
        
        if result.returncode != 0:
            print(f"[Error] Failed to list notebooks: {result.stderr}")
            return []

        try:
            return json.loads(result.stdout)
        except json.JSONDecodeError:
            # Fallback parsing for non-json output or table
            print(f"[Warning] Failed to parse JSON, trying fallback...")
            return self._fallback_parse_list(result.stdout)

    def _fallback_parse_list(self, output: str) -> List[Dict[str, str]]:
        notebooks = []
        for line in output.strip().split('\n'):
            if line.startswith("[") and "]" in line:
                nb_id = line.split("]")[0].replace("[", "").strip()
                title = line.split("]", 1)[1].strip()
                notebooks.append({"id": nb_id, "title": title})
        return notebooks

    def create_notebook(self, title: str) -> str:
        """Creates a new notebook and returns its ID."""
        import re
        print(f"[NotebookLM] Creating new notebook: '{title}'...")
        result = subprocess.run(
            [self.cli_cmd, "create", "notebook", title],
            capture_output=True, text=True, encoding='utf-8', env=self.env, errors='replace'
        )
        
        output = result.stdout.strip()
        stderr = result.stderr.strip()
        combined = output + "\n" + stderr
        
        if result.returncode == 0 or 'created notebook' in combined.lower():
            # CLI 출력 형식: "✓ Created notebook: LLM Analysis\n  ID: cb0f75a9-..."
            # UUID 패턴으로 ID를 직접 추출
            uuid_match = re.search(r'[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}', combined, re.IGNORECASE)
            if uuid_match:
                nb_id = uuid_match.group(0)
                print(f"[NotebookLM] ✅ Created notebook ID: {nb_id}")
                return nb_id
            
            print(f"[NotebookLM] ID를 출력에서 직접 찾지 못했습니다. 목록에서 검색합니다...")
            print(f"  (Raw output: {combined[:200]})")
            
        # 생성은 되었을 수 있으므로 목록에서 이름으로 찾기 시도
        time.sleep(3)
        for nb in self.get_notebooks():
            if nb['title'] == title:
                print(f"[NotebookLM] ✅ Found created notebook ID in list: {nb['id']}")
                return nb['id']
                
        print(f"[NotebookLM] ❌ Failed to create notebook. stderr: {stderr}")
        return None

    def add_source(self, notebook_id: str, filepath: str) -> bool:
        """Adds a source file to an existing notebook.
        
        올바른 문법: nlm source add <NOTEBOOK_ID> --file <FILEPATH> --wait
        """
        abs_path = os.path.abspath(filepath)
        print(f"[NotebookLM] Uploading source '{os.path.basename(abs_path)}' to notebook '{notebook_id}'...")
        result = subprocess.run(
            [self.cli_cmd, "source", "add", notebook_id, "--file", abs_path, "--wait"],
            capture_output=True, text=True, encoding='utf-8', env=self.env, errors='replace'
        )
        combined = (result.stdout + result.stderr).lower()
        if result.returncode == 0 or 'added' in combined or 'success' in combined:
            print(f"[NotebookLM] ✅ Source upload complete.")
            return True
        else:
            print(f"[Error] Failed to upload source.")
            print(f"  stdout: {result.stdout.strip()}")
            print(f"  stderr: {result.stderr.strip()}")
            return False

    def get_notebook_content(self, notebook_id: str) -> Dict[str, Any]:
        """
        Since we cannot fetch full history, we 'Capture' insights by querying the notebook.
        """
        print(f" -> Extracting insights for notebook {notebook_id}...")
        
        # 1. Try to get sources (if CLI supports it)
        # Note: In 0.3.4, we use 'nlm query' to ask for a summary of sources
        source_query = "이 노트북에 포함된 모든 소스 자료의 제목과 아주 짧은 한 줄 요약을 리스트로 작성해줘."
        sources_raw = self._run_query(notebook_id, source_query)
        
        # 2. Get Recent Insights
        insight_query = "이 노트북의 최근 대화 내용을 바탕으로 핵심적인 인사이트나 중요 정보를 3가지만 요약해줘."
        insights_raw = self._run_query(notebook_id, insight_query)

        return {
            "id": notebook_id,
            "sources_summary": sources_raw,
            "chat_history": [
                {"role": "user", "content": "핵심 인사이트 요약 요청 (Auto-sync)"},
                {"role": "model", "content": insights_raw}
            ]
        }

    def _run_query(self, notebook_id: str, prompt: str) -> str:
        """Runs nlm query notebook and returns the answer string.
        
        Correct syntax: nlm query notebook <NOTEBOOK_ID> <QUESTION>
        """
        try:
            result = subprocess.run(
                [self.cli_cmd, "query", "notebook", notebook_id, prompt],
                capture_output=True,
                text=True,
                encoding='utf-8',
                env=self.env,
                errors='replace'
            )

            if result.returncode == 0 and result.stdout.strip():
                # nlm이 JSON 형태로 응답을 반환하므로 answer 필드만 추출
                try:
                    data = json.loads(result.stdout.strip())
                    # {"value": {"answer": "...", ...}} 구조
                    if isinstance(data, dict):
                        value = data.get("value", data)
                        if isinstance(value, dict):
                            return value.get("answer", str(value))
                        return str(value)
                except json.JSONDecodeError:
                    # JSON이 아닌 경우 그대로 반환
                    return result.stdout.strip()

            print(f" -> [Query Warning] {result.stderr.strip()}")
            return f"(인사이트 추출 실패: {result.stderr.strip()})"
        except Exception as e:
            return f"(Error: {str(e)})"

if __name__ == "__main__":
    client = NotebookLMClient()
    client.ensure_auth()
    nbs = client.get_notebooks()
    print(nbs)
