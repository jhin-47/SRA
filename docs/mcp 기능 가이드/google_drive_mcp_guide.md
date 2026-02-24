# Google Drive MCP 기능 안내서

이 문서는 현재 환경에 연결된 `google-drive` MCP 서버를 통해 직접 호출하여 사용할 수 있는 기능들을 목적에 맞게 카테고리별로 분류하여 설명합니다. Google Drive의 파일 관리뿐만 아니라 Docs, Sheets, Slides 등 주요 오피스 문서들의 내용과 서식까지 세밀하게 제어할 수 있습니다.

---

## 📁 1. 드라이브 파일 및 폴더 관리 (Core Drive)
파일과 폴더를 생성하고, 이동, 이름 변경 및 삭제, 검색하는 기본 관리 기능입니다.

* **`uploadFile`**: **로컬 파일 업로드**
  * 이미지, 오디오, 비디오, PDF 등 모든 종류의 로컬 파일을 구글 드라이브(특정 폴더 지정 가능)로 업로드합니다.
* **`createFolder`**: **새 폴더 생성**
* **`listFolder`**: **폴더 내용물 목록 조회**
  * 특정 폴더 내부의 파일과 하위 폴더 목록을 가져옵니다.
* **`search`**: **드라이브 내 검색**
  * 검색어(Query)를 이용해 구글 드라이브 내의 파일들을 검색합니다.
* **`moveItem`**: **파일/폴더 이동**
  * 파일이나 폴더를 다른 목적지 폴더로 이동시킵니다.
* **`renameItem`**: **파일/폴더 이름 변경**
* **`deleteItem`**: **파일/폴더 휴지통 이동 (삭제)**

---

## 📝 2. 일반 텍스트 및 마크다운 파일 (.txt, .md)
구글 문서(Docs)가 아닌 일반 텍스트나 마크다운 파일을 제어합니다.

* **`createTextFile`**: 새로운 텍스트/마크다운 파일 생성 및 본문 쓰기
* **`updateTextFile`**: 기존 텍스트/마크다운 파일의 내용을 새로운 내용으로 완전히 덮어쓰기 및 이름 변경

---

## 📄 3. 구글 문서 (Google Docs) 제어
구글 문서를 생성, 읽기, 업데이트하고 텍스트의 서식(글꼴, 색상, 굵기 등)을 지정합니다.

* **`createGoogleDoc`**: **새 구글 문서 생성** (초기 본문 포함)
* **`updateGoogleDoc`**: **기존 문서 내용 업데이트** (새 내용 쓰기)
* **`getGoogleDocContent`**: **문서 내용 읽기** (서식을 지정할 수 있도록 텍스트 인덱스 정보 포함)
* **`formatGoogleDocText`**: **텍스트 글꼴/색상 서식 적용**
  * 굵게(Bold), 기울임(Italic), 밑줄, 취소선, 글자색 설정 등
* **`formatGoogleDocParagraph`**: **단락(문단) 서식 적용**
  * 정렬(좌/우/가운데/양쪽), 줄 간격, 문단 스타일(제목 1~6, 본문 등), 위/아래 여백 설정

---

## 📊 4. 구글 스프레드시트 (Google Sheets) 제어
스프레드시트를 생성하고 데이터를 삽입하며 셀 단위로 서식과 조건부 서식을 다룹니다.

* **`createGoogleSheet`**: **새 스프레드시트 생성**
  * 초기 데이터를 2차원 배열 형태로 주입합니다. (값 그대로 입력하는 RAW 방식, 수식(=SUM 등)을 허용하는 USER_ENTERED 방식 지원)
* **`updateGoogleSheet`**: **기존 시트 데이터 업데이트** (특정 Range 범위에 데이터 덮어쓰기)
* **`getGoogleSheetContent`**: **특정 범위(Range)의 시트 내용 읽기**
* **서식 및 구조 제어 기능**:
  * **`formatGoogleSheetCells`**: 셀 배경색, 텍스트 정렬(상하/좌우), 텍스트 줄바꿈 방식 설정
  * **`formatGoogleSheetText`**: 특정 범위 내 텍스트 글꼴, 폰트 크기, 색상, 굵기 설정
  * **`formatGoogleSheetNumbers`**: 셀 데이터의 숫자 표기 형식(날짜, 시간, 백분율, 통화 등) 패턴 설정
  * **`setGoogleSheetBorders`**: 셀의 테두리(상, 하, 좌, 우, 내부, 외부) 선 스타일(실선, 점선 등) 및 굵기, 색상 지정
  * **`mergeGoogleSheetCells`**: 여러 셀 하나로 병합 (전체, 행 기준, 열 기준)
  * **`addGoogleSheetConditionalFormat`**: **조건부 서식 추가**
    * 특정 조건(값 비교, 텍스트 포함, 수식)이 참일 때 자동으로 배경색이나 글자색이 바뀌도록 설정합니다.

---

## 🖼️ 5. 구글 프레젠테이션 (Google Slides) 제어
슬라이드를 만들고 모양(도형), 텍스트 상자 등을 배치하며 배경 및 화자 노트 등을 관리합니다.

* **`createGoogleSlides`**: **새 프레젠테이션 생성** (초기 슬라이드 및 내용 포함)
* **`updateGoogleSlides`**: **프레젠테이션 업데이트** (기존 슬라이드들의 내용을 덮어씀)
* **`getGoogleSlidesContent`**: **슬라이드 내용 읽기** (서식 지정을 위한 각 요소들의 인덱스/Object ID 추출 목적)
* **객체 생성 기능**:
  * **`createGoogleSlidesShape`**: 특정 모양(사각형, 원, 별, 화살표 등) 도형 생성 (크기, 좌표 지정)
  * **`createGoogleSlidesTextBox`**: 텍스트 상자 생성 및 초기 글 쓰기
* **디자인 및 서식 기능**:
  * **`setGoogleSlidesBackground`**: 슬라이드 전체의 배경색 변경
  * **`styleGoogleSlidesShape`**: 도형의 배경색깔, 테두리 색, 두께, 점선 스타일 설정
  * **`formatGoogleSlidesText`**: 도형이나 상자 안의 텍스트 글꼴, 색상, 굵기 서식 적용
  * **`formatGoogleSlidesParagraph`**: 단락 정렬 상태 설정 및 글머리 기호(화살표, 숫자 등) 스타일 적용
* **화자 노트 (Speaker Notes)**:
  * **`getGoogleSlidesSpeakerNotes`**: 특정 슬라이드의 숨겨진 발표자용 메모 읽기
  * **`updateGoogleSlidesSpeakerNotes`**: 발표자 메모 덮어쓰기/수정
