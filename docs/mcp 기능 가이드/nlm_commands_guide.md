# NLM CLI 전체 명령어 레퍼런스 (v0.3.3)

> `nlm` (NotebookLM Tools) — Google NotebookLM을 터미널에서 제어하는 CLI 도구

---

## 📌 글로벌 옵션

| 옵션 | 약자 | 설명 |
|---|---|---|
| `--version` | `-v` | 버전 출력 |
| `--ai` | | AI용 문서 출력 |
| `--help` | | 도움말 출력 |

> 거의 모든 하위 명령어에 `--profile -p <TEXT>` 옵션이 존재하며, 멀티 프로필 전환에 사용됩니다.

---

## 1. 🔐 인증 — `nlm login`

| 명령어 | 설명 |
|---|---|
| `nlm login` | 브라우저 기반 자동 로그인 (Chrome 자동 실행) |
| `nlm login --manual` | cookies.json 파일 수동 제공 |
| `nlm login --check` | 현재 인증 유효 여부만 확인 |
| `nlm login --file <path>` | 쿠키 파일 경로 직접 지정 |
| `nlm login --provider <name>` | 인증 프로바이더 (`builtin` 또는 `openclaw`) |
| `nlm login switch` | 기본 프로필 전환 |
| `nlm login profile` | 프로필 관리 |

---

## 2. 📓 노트북 관리 — `nlm notebook`

| 명령어 | 사용법 | 설명 |
|---|---|---|
| **list** | `nlm notebook list` | 전체 노트북 목록 조회 |
| | `nlm notebook list --json` | JSON 형식 출력 |
| | `nlm notebook list --quiet` | ID만 출력 |
| | `nlm notebook list --title` | `ID: Title` 형식 |
| **create** | `nlm notebook create "제목"` | 새 노트북 생성 |
| | `nlm create notebook "제목"` | (동일 기능, 단축형) |
| **get** | `nlm notebook get <ID>` | 노트북 상세 정보 |
| **describe** | `nlm notebook describe <ID>` | AI가 생성한 노트북 요약 및 추천 주제 |
| **rename** | `nlm notebook rename <ID> "새 제목"` | 이름 변경 |
| **delete** | `nlm notebook delete <ID>` | 영구 삭제 |
| | `nlm notebook delete <ID> -y` | 확인 없이 삭제 |
| **query** | `nlm notebook query <ID> "질문"` | 노트북 소스 기반 AI 질의 |

### 🔑 `nlm query notebook` 상세 옵션

```
nlm query notebook <NOTEBOOK_ID> "질문 텍스트"
```

| 옵션 | 약자 | 설명 |
|---|---|---|
| `--conversation-id` | `-c` | 후속 질문 시 대화 ID 지정 |
| `--source-ids` | `-s` | 특정 소스만 대상으로 질의 (쉼표 구분) |

---

## 3. 📄 소스 관리 — `nlm source`

| 명령어 | 사용법 | 설명 |
|---|---|---|
| **list** | `nlm source list <NOTEBOOK_ID>` | 노트북 내 소스 목록 |
| | `nlm source list <ID> --json` | JSON 출력 |
| | `nlm source list <ID> --drive` | Drive 소스 + 최신 상태 표시 |
| **add** | `nlm source add <ID> --file doc.pdf` | 로컬 PDF 파일 업로드 |
| | `nlm source add <ID> --url https://...` | URL 소스 추가 |
| | `nlm source add <ID> --text "내용"` | 텍스트 소스 추가 |
| | `nlm source add <ID> --youtube <URL>` | YouTube 소스 추가 |
| | `nlm source add <ID> --drive <DOC_ID>` | Google Drive 문서 추가 |
| | `nlm source add <ID> --file doc.pdf --wait` | 업로드 후 처리 완료까지 대기 |
| | `nlm source add <ID> --title "제목"` | 소스 제목 지정 |
| **get** | `nlm source get <SOURCE_ID>` | 소스 상세 정보 |
| **describe** | `nlm source describe <SOURCE_ID>` | AI가 생성한 소스 요약 + 키워드 |
| **content** | `nlm source content <SOURCE_ID>` | 소스 원본 텍스트 추출 (AI 처리 없음) |
| **delete** | `nlm source delete <SOURCE_ID>` | 소스 영구 삭제 |
| **stale** | `nlm source stale <NOTEBOOK_ID>` | Drive 소스 중 동기화 필요한 것 조회 |
| **sync** | `nlm source sync <NOTEBOOK_ID>` | Drive 소스 최신 상태로 동기화 |

### ⚡ 소스 추가 단축 명령어 — `nlm add`

| 명령어 | 사용법 | 설명 |
|---|---|---|
| **url** | `nlm add url <NOTEBOOK_ID> <URL>` | URL 소스 빠른 추가 |
| **text** | `nlm add text <NOTEBOOK_ID> "내용"` | 텍스트 소스 빠른 추가 |
| **drive** | `nlm add drive <NOTEBOOK_ID> <DOC_ID>` | Drive 소스 빠른 추가 |

---

## 4. 📝 노트 관리 — `nlm note`

| 명령어 | 사용법 | 설명 |
|---|---|---|
| **list** | `nlm note list <NOTEBOOK_ID>` | 노트 목록 조회 |
| | `nlm note list <ID> --json` | JSON 출력 |
| **create** | `nlm note create <ID> --content "내용" --title "제목"` | 새 노트 생성 |
| **update** | `nlm note update <NOTEBOOK_ID> <NOTE_ID> --content "새 내용"` | 노트 내용 수정 |
| | `nlm note update <NOTEBOOK_ID> <NOTE_ID> --title "새 제목"` | 노트 제목 수정 |
| **delete** | `nlm note delete <NOTEBOOK_ID> <NOTE_ID>` | 노트 영구 삭제 |

---

## 5. 🎨 AI 콘텐츠 생성 — Studio Artifacts

노트북 소스를 기반으로 다양한 AI 생성물을 만들 수 있습니다.

| 명령어 | 사용법 | 생성물 |
|---|---|---|
| **audio** | `nlm audio create <NOTEBOOK_ID>` | 🎧 팟캐스트 오디오 오버뷰 |
| **video** | `nlm video create <NOTEBOOK_ID>` | 🎬 비디오 오버뷰 |
| **report** | `nlm report create <NOTEBOOK_ID>` | 📊 분석 보고서 |
| **quiz** | `nlm quiz create <NOTEBOOK_ID>` | ❓ 퀴즈 |
| **flashcards** | `nlm flashcards create <NOTEBOOK_ID>` | 🃏 플래시카드 |
| **mindmap** | `nlm mindmap create <NOTEBOOK_ID>` | 🧠 마인드맵 |
| **slides** | `nlm slides create <NOTEBOOK_ID>` | 📽️ 슬라이드 덱 |
| **infographic** | `nlm infographic create <NOTEBOOK_ID>` | 📈 인포그래픽 |
| **data-table** | `nlm data-table create <NOTEBOOK_ID>` | 📋 데이터 테이블 |

> 모든 콘텐츠는 `nlm create <type> <NOTEBOOK_ID>` 형태로도 사용 가능합니다.

### Studio 관리 — `nlm studio`

| 명령어 | 설명 |
|---|---|
| `nlm studio status <NOTEBOOK_ID>` | 생성된 아티팩트 목록 및 상태 확인 |
| `nlm studio delete <ARTIFACT_ID>` | 아티팩트 삭제 |
| `nlm studio rename <ARTIFACT_ID> "새 이름"` | 아티팩트 이름 변경 |

---

## 6. ⬇️ 다운로드 — `nlm download`

생성된 아티팩트를 로컬에 다운로드합니다.

| 명령어 | 다운로드 형식 |
|---|---|
| `nlm download audio <NOTEBOOK_ID>` | 오디오 파일 |
| `nlm download video <NOTEBOOK_ID>` | 비디오 파일 |
| `nlm download report <NOTEBOOK_ID>` | 보고서 (Markdown) |
| `nlm download slide-deck <NOTEBOOK_ID>` | 슬라이드 (PDF) |
| `nlm download infographic <NOTEBOOK_ID>` | 인포그래픽 (PNG) |
| `nlm download mind-map <NOTEBOOK_ID>` | 마인드맵 (JSON) |
| `nlm download data-table <NOTEBOOK_ID>` | 데이터 테이블 (CSV) |
| `nlm download quiz <NOTEBOOK_ID>` | 퀴즈 |
| `nlm download flashcards <NOTEBOOK_ID>` | 플래시카드 |

---

## 7. 📤 내보내기 — `nlm export`

| 명령어 | 설명 |
|---|---|
| `nlm export artifact <ARTIFACT_ID>` | 아티팩트를 Google Docs/Sheets로 내보내기 |
| `nlm export to-docs <ARTIFACT_ID>` | Report → Google Docs |
| `nlm export to-sheets <ARTIFACT_ID>` | Data Table → Google Sheets |

---

## 8. 🤝 공유 — `nlm share`

| 명령어 | 설명 |
|---|---|
| `nlm share status <NOTEBOOK_ID>` | 노트북 공유 상태 및 협업자 목록 |
| `nlm share public <NOTEBOOK_ID>` | 공개 링크 활성화 (링크가 있는 사람 누구나 열람 가능) |
| `nlm share private <NOTEBOOK_ID>` | 공개 링크 비활성화 (협업자만 접근) |
| `nlm share invite <NOTEBOOK_ID> <EMAIL>` | 이메일로 협업자 초대 |

---

## 9. 🔍 리서치 — `nlm research`

| 명령어 | 설명 |
|---|---|
| `nlm research start <NOTEBOOK_ID>` | 새로운 소스를 자동 탐색하는 리서치 작업 시작 |
| `nlm research status <TASK_ID>` | 리서치 진행 상태 확인 |
| `nlm research import <TASK_ID>` | 완료된 리서치에서 발견된 소스를 노트북에 가져오기 |

---

## 10. ⚙️ 설정 및 유틸리티

### 설정 — `nlm config`

| 명령어 | 설명 |
|---|---|
| `nlm config show` | 현재 설정 전체 표시 |
| `nlm config get <KEY>` | 특정 설정 값 조회 |
| `nlm config set <KEY> <VALUE>` | 설정 값 변경 |

### 별칭(Alias) — `nlm alias`

길고 복잡한 노트북/소스 ID 대신 짧은 별칭을 사용할 수 있습니다.

| 명령어 | 설명 |
|---|---|
| `nlm alias set <ALIAS> <ID>` | 별칭 생성/수정 |
| `nlm alias get <ALIAS>` | 별칭에 매핑된 ID 조회 |
| `nlm alias list` | 전체 별칭 목록 |
| `nlm alias delete <ALIAS>` | 별칭 삭제 |

### AI 도구 연동 (MCP) — `nlm setup`

| 명령어 | 설명 |
|---|---|
| `nlm setup add <TOOL>` | AI 도구에 NotebookLM MCP 서버 추가 |
| `nlm setup remove <TOOL>` | MCP 서버 제거 |
| `nlm setup list` | 지원 AI 도구 및 MCP 설정 상태 확인 |

### 상태 점검 — `nlm doctor`

| 명령어 | 설명 |
|---|---|
| `nlm doctor` | 설치 및 설정 진단 |
| `nlm doctor --verbose` | 상세 진단 |

### 기타

| 명령어 | 설명 |
|---|---|
| `nlm describe notebook <ID>` | AI 생성 노트북 요약 |
| `nlm describe source <ID>` | AI 생성 소스 요약 + 키워드 |
| `nlm content source <SOURCE_ID>` | 소스 원본 텍스트 (AI 처리 없음) |
| `nlm sync sources <NOTEBOOK_ID>` | Drive 소스 동기화 |
| `nlm stale sources <NOTEBOOK_ID>` | 업데이트 필요한 소스 목록 |
| `nlm status artifacts <NOTEBOOK_ID>` | 아티팩트 상태 확인 |
| `nlm status research <TASK_ID>` | 리서치 작업 상태 |

---

## 💡 자주 쓰는 워크플로우 예시

### 기본 워크플로우: 노트북 생성 → PDF 업로드 → 질의
```bash
# 1. 노트북 생성
nlm create notebook "My Research"

# 2. PDF 소스 추가 (처리 완료까지 대기)
nlm source add <NOTEBOOK_ID> --file paper.pdf --wait

# 3. AI 질의
nlm query notebook <NOTEBOOK_ID> "이 논문의 핵심 기여는 무엇인가?"
```

### AI 콘텐츠 생성 후 다운로드
```bash
# 보고서 생성 & 다운로드
nlm report create <NOTEBOOK_ID>
nlm download report <NOTEBOOK_ID>

# 팟캐스트 오디오 생성 & 다운로드
nlm audio create <NOTEBOOK_ID>
nlm download audio <NOTEBOOK_ID>
```

### 별칭 활용
```bash
# 긴 ID 대신 별칭 사용
nlm alias set mybook <NOTEBOOK_ID>
nlm query notebook mybook "핵심 내용 요약해줘"
```
