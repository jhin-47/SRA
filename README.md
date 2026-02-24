# SRA: Scholarly Research Assistant - AI Research Automation Pipeline

**SRA (Scholarly Research Assistant)**는 AI 에이전트 기반의 개인화된 학술 연구 자동화 시스템입니다.
슬래시 명령어 하나로 원하는 논문 주제를 검색하고, Google Drive에 업로드 후 NotebookLM으로 심층 분석하고, 결과를 Notion 데이터베이스에 자동으로 기록하는 End-to-End 파이프라인을 제공합니다.

---

## 🚀 Key Features (주요 기능)

1. **원클릭 리서치 파이프라인 (`/research [주제]`)**
   - 사용자 주제에 맞는 논문을 검색 (arxiv 등) 후 다운로드
   - 구글 드라이브 지정 폴더에 자동 업로드
   - NotebookLM에 소스로 연결하여 논문 심층 분석 (방법론, 결과, 한계점, 적합도 판별 등)
   - 분석된 구조화 데이터(JSON)를 Notion 데이터베이스의 속성 및 본문으로 완벽하게 매핑 및 기록

2. **기존/수집된 논문 대량 분석 (`/ingest_papers`)**
   - 로컬 폴더, 단일 파일, 구글 드라이브 폴더, 구글 단일 파일 등 다양한 Source 지원
   - 지정된 문서를 NotebookLM으로 가져와 동일한 학술 프롬프트 템플릿으로 분석 후 노션에 아카이빙
   - 타겟 노션 데이터베이스가 없을 경우, 시스템이 자동으로 생성 및 스키마 구성

3. **관련 연구 검색 및 지식 연결 (`/find_similar_papers`)**
   - 새로운 논문이나 주제가 주어졌을 때, 이미 구축된 사용자의 Notion 데이터베이스 내에서 가장 유사한 논문들을 검색
   - 검색된 논문들 간의 맥락적 비교 분석 제공

---

## 🛠️ Prerequisites (사전 준비)

시스템이 완벽하게 동작하기 위해서는 몇 가지 외부 서비스 접근 권한과 MCP(Model Context Protocol) 서버 구성이 필요합니다.

MCP 사용법 가이드 문서 확인

- **Python 3.8+**
- **Notion API Key**: 노션 데이터베이스 생성 및 페이지 작성을 위한 통합(Integration) 토큰
- **Google Drive OAuth Credentials**: 구글 드라이브 폴더 탐색, 파일 업로드 권한 (`gcp-oauth.keys.json`)
- **[MCP] Google Drive Server**: 구글 드라이브 상호 작용용
- **[MCP] Google NotebookLM Server**: 노트북 생성, 소스 추가, AI 쿼리 처리용
- **[MCP] Notion API Server**: 노션 조회 및 쓰기용

---

## 📁 Directory Structure (폴더 구조)

```text
SRA/
├── .agents/
│   └── workflows/                    # AI 에이전트 오케스트레이션 워크플로우 정의 파일
│       ├── research_pipeline.md      # 전체 파이프라인 (/research)
│       ├── ingest_papers.md          # 논문 대량 분석 아카이빙
│       └── find_similar_papers.md    # 유사 논문 탐색
│
├── apis/                             # 논문 검색 API 클라이언트 모음
│   ├── arxiv_api.py                  # arXiv 검색
│   ├── openalex_api.py               # OpenAlex 검색
│   ├── semantic_scholar_api.py       # Semantic Scholar 검색
│   ├── crossref_api.py               # Crossref 검색
│   └── ...
│
├── services/                         # 핵심 비즈니스 로직 및 서비스 레이어
│   ├── notebook_client.py            # NotebookLM CLI 래퍼 (nlm 명령어)
│   ├── llm_summarizer.py             # LLM 기반 논문 요약
│   ├── paper_aggregator.py           # 다중 API 결과 병합 및 중복 제거
│   ├── query_parser.py               # 검색 쿼리 파싱 및 생성
│   ├── ranking.py                    # 논문 관련성 랭킹
│   └── ...
│
├── utils/                            # 공통 유틸리티
│   ├── downloader.py                 # PDF 다운로더
│   └── uploader.py                   # Notion 업로더
│
├── scripts/                          # 독립 실행형 스크립트 모음
│   ├── research/                     # 논문 수집 및 노션 업로드 스크립트
│   │   ├── arxiv_search.py
│   │   ├── upload_notion.py
│   │   └── upload_relationship_notion.py
│   ├── notion/                       # Notion DB 관리 유틸리티
│   │   ├── create_db.py
│   │   └── move_pages.py
│   └── test/                         # 테스트 스크립트
│       └── mcp_test.js
│
├── workspace/                        # 연구 진행 데이터 (PDF, JSON 등)
│   └── [주제]/
│       ├── *.pdf                     # 다운로드된 논문 PDF
│       └── search_results.json       # 검색 및 분석 결과 메타데이터
│
├── docs/                             # 가이드 문서
├── agent.py                          # 통합 에이전트 엔트리 포인트 (검색/동기화 모드)
├── main.py                           # 자동 주기 동기화 서비스
├── .env.example                      # 환경 변수 템플릿
└── requirements.txt                  # Python 의존성 목록
```

---

## ⚙️ Setup & Installation (설치 및 설정)

**1. 패키지 설치**
```bash
pip install -r requirements.txt
```

**2. 환경 변수 설정**
`.env.example` 파일을 복사하여 `.env` 파일을 생성하고 본인의 키를 입력합니다.
```bash
cp .env.example .env
```
```env
NOTION_TOKEN="your_notion_integration_token"
NOTION_DATABASE_ID="your_target_database_id"  # 없으면 비워도 자동 생성됨
```

**3. MCP 서버 인증**
AI 에이전트가 Google Drive, NotebookLM, Notion에 접근할 수 있도록 각 MCP 서버를 인증합니다.
```bash
# NotebookLM 인증
nlm login

# Google Drive 인증 (gcp-oauth.keys.json 필요)
npx @piotr-agier/google-drive-mcp auth
```

---

## 💡 How to Use (사용 방법)

이 프로그램은 AI 에이전트(예: Windsurf, Cursor, Cline 등)의 **명령 기반 오케스트레이션**을 통해 실행됩니다. AI 채팅창에 다음 슬래시 명령어 중 하나를 입력하세요.

1. **`/research_pipeline [주름 개선을 위한 펩타이드 화합물]`**
   - 논문 검색부터 노션 기록까지 전체 파이프라인을 실행합니다.

2. **`/ingest_papers`**
   - 타겟 경로(예: `C:\Users\Downloads\Papers` 또는 구글 드라이브 폴더)를 지정하여 해당 파일들의 분석 및 요약을 지시합니다.

3. **`/find_similar_papers`**
   - 분석하고 싶은 새로운 논문 파일(PDF)를 제공하거나 초록을 주며 기존 노션 데이터 베이스에서 유사 논문을 찾아 비교해달라고 지시합니다.

---

## ⚠️ Notes 
- NotebookLM 쿼리는 시간이 약간 소요될 수 있습니다. 
- 대량의 파일 병렬 처리 시 구글 드라이브 API Rate Limit에 유의해야 합니다.
