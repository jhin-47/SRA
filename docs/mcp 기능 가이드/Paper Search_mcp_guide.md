# Paper Search MCP 사용 가이드

**Paper Search MCP**는 AI 에이전트(Antigravity, Claude Desktop 등)가 arXiv, PubMed, bioRxiv, medRxiv, Google Scholar 등 다양한 주요 학술 데이터베이스에 접근하여 논문을 검색하고, 다운로드하며, 내용을 읽을 수 있게 해주는 강력한 확장 도구입니다.

---

## 🚀 주요 기능 (지원하는 도구 목록)

이 MCP가 연결되면 AI는 다음과 같은 전문적인 학술 도구를 사용할 수 있습니다.

### 1. 논문 검색 (Search)
키워드를 기반으로 원하는 논문의 메타데이터(제목, 저자, 요약, 출판일 등)를 검색합니다.
* `search_arxiv`: arXiv 논문 검색 (주로 컴퓨터 과학, 물리, 수학 등)
* `search_pubmed`: PubMed 논문 검색 (생명과학, 의학)
* `search_biorxiv`: bioRxiv 논문 검색 (생물학 프리프린트)
* `search_medrxiv`: medRxiv 논문 검색 (의학/임상 프리프린트)
* `search_google_scholar`: Google Scholar를 통한 논문 검색

### 2. 논문 원문 읽기 (Read & Extract)
PDF 파일 등에 접근하여 논문의 전체 텍스트를 추출하여 AI가 읽고 요약하거나 분석할 수 있게 합니다.
* `read_arxiv_paper`
* `read_biorxiv_paper`
* `read_medrxiv_paper`
* `read_pubmed_paper` (직접적인 본문 읽기의 경우 플랫폼에 따라 지원이 제한될 수 있음)

### 3. 논문 PDF 다운로드 (Download)
원하는 논문의 PDF 파일을 로컬 컴퓨터(기본: `./downloads` 폴더)에 바로 다운로드합니다.
* `download_arxiv`
* `download_biorxiv`
* `download_medrxiv`
* `download_pubmed` (직접 다운로드 기능은 환경에 따라 지원 제한)

---

## 🗣️ AI에게 명령하는 방법 (사용 예시)

사용자는 복잡한 도구 이름을 직접 알 필요 없이, 자연어(한국어)로 AI에게 요청하기만 하면 AI가 알아서 알맞은 플랫폼과 도구를 선택하여 작동합니다.

**✅ 검색 요청하기**
> "최신 Convolutional Neural Network(CNN) 관련 논문을 arXiv에서 3개만 찾아줘."
> "생명과학 분야에서 CRISPR 관련 최신 논문을 검색해 줄래?"

**✅ 내용 요약 요청하기**
> "방금 찾은 'Attention Is All You Need' 논문의 원문을 읽고, 핵심 알고리즘 3가지를 요약해줘."
> "아이디가 '2106.12345'인 arXiv 논문 본문을 분석해서 한국어로 다시 설명해줘."

**✅ 원문 다운로드 요청하기**
> "방금 검색된 논문 중에 첫 번째 논문 PDF를 내 PC에 다운로드 받아줘."

---

## ⚙️ 시스템 설정 및 설치 방법 (참고용)

설정은 이미 완료되어 있으나, 새로운 환경에 연동할 때 사용하는 `mcp_config.json` 예시입니다. 
복잡한 Python 의존성 설치 없이 [Smithery](https://smithery.ai)와 `npx`를 통해 자동으로 실행되도록 구성되어 있습니다.

```json
{
  "mcpServers": {
    "paper-search-mcp": {
      "command": "npx",
      "args": [
        "-y",
        "@smithery/cli@latest",
        "run",
        "@openags/paper-search-mcp",
        "--config",
        "\"{}\""
      ]
    }
  }
}
```

* **참고:** Semantic Scholar 등 향상된 기능이 필요한 경우, 환경변수(`env`) 설정 부분에 `"SEMANTIC_SCHOLAR_API_KEY": "키값"`을 추가하여 사용할 수 있습니다.
