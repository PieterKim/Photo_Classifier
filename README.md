# Photo Classifier

## 1. 프로젝트 소개

| 항목 | 내용 |
| --- | --- |
| 한 줄 소개 | 로컬 폴더의 사진을 LLM API로 분석해 카테고리별 폴더로 정리하고 날짜+특성 기반 파일명으로 복사 저장하는 CLI 프로그램 |
| 해결하고자 하는 문제 | 한 폴더에 섞여 있는 많은 사진을 수작업으로 열어보고 분류해야 하는 불편을 줄입니다. |
| 대상 사용자 | 사진 정리를 자동화하고 싶은 개인 사용자와 로컬 CLI/LLM 프로젝트를 학습하는 초보 개발자 |
| MVP 목표 | 사용자가 입력 폴더, 출력 폴더, 카테고리 목록을 넣으면 사진을 분석하고 정리 결과를 로컬에서 바로 확인할 수 있게 합니다. |

## 2. 주요 기능

| 기능 | 설명 | 구현 여부 |
| --- | --- | --- |
| CLI 실행 인자 입력 | `--input`, `--output`, `--categories` 인자를 받아 정리 작업을 시작합니다. | 완료 |
| 입력값 검증 | 입력 폴더 존재 여부와 카테고리 목록 유효성을 확인합니다. | 완료 |
| 이미지 파일 탐색 | `.jpg`, `.jpeg`, `.png`, `.webp` 파일만 찾아 처리합니다. | 완료 |
| 날짜 정보 확인 | JPEG는 EXIF 촬영일을 우선 읽고, 없으면 파일 수정일을 사용합니다. | 완료 |
| 카테고리 폴더 생성 | 사용자가 입력한 카테고리와 `uncategorized` 폴더를 자동 생성합니다. | 완료 |
| LLM 이미지 분석 | 비전 지원 LLM API로 카테고리와 사진 특성 문구를 생성합니다. | 완료 |
| 파일명 생성 | `YYYY-MM-DD-사진특성.jpg` 형식으로 파일명을 생성합니다. | 완료 |
| 중복 파일명 방지 | 같은 이름이 있으면 `-1`, `-2` 번호를 붙입니다. | 완료 |
| 원본 보존 복사 저장 | 원본 파일은 그대로 두고 결과 폴더에 복사본을 저장합니다. | 완료 |
| 결과 요약 출력 | 전체 파일 수, 성공 수, 실패 수를 CLI에 출력합니다. | 완료 |

## 3. 기술 스택

| 구분 | 기술 | 설명 |
| --- | --- | --- |
| Backend | Python 3 | CLI 실행, 파일 처리, 날짜 추출, 결과 정리 로직을 구현합니다. |
| AI API | OpenAI 호환 Chat Completions API | 이미지 분석으로 카테고리와 파일명용 특성 문구를 생성합니다. |
| Agent Workflow | 해당 없음 | 현재 MVP는 단일 요청 기반 이미지 분석만 사용합니다. |
| Vector DB | 해당 없음 | 현재 MVP는 벡터 검색이나 RAG를 사용하지 않습니다. |
| Frontend | 해당 없음 | 1차 버전은 GUI 없이 CLI 방식으로 실행합니다. |

## 4. 프로젝트 구조

```text
Photo_Classifier/
├── Docs/
│   ├── requirements.md
│   ├── function-breakdown.md
│   └── mvp-plan.md
├── src/
│   └── photo_classifier/
│       ├── cli.py
│       ├── config.py
│       ├── errors.py
│       ├── filename_builder.py
│       ├── file_scanner.py
│       ├── llm_client.py
│       ├── metadata.py
│       ├── organizer.py
│       └── result_reporter.py
├── tests/
│   ├── test_cli.py
│   ├── test_file_scanner.py
│   ├── test_metadata.py
│   ├── test_filename_builder.py
│   ├── test_organizer.py
│   └── test_llm_client.py
├── sample_photos/
├── output/
├── .env.example
├── .gitignore
└── README.md
```

| 경로 | 설명 |
| --- | --- |
| `Docs/requirements.md` | 요구사항 정의 문서입니다. |
| `Docs/function-breakdown.md` | 기능 분해 문서입니다. |
| `Docs/mvp-plan.md` | MVP 범위와 구현 순서를 정리한 문서입니다. |
| `src/photo_classifier/cli.py` | CLI 진입점과 인자 파싱을 담당합니다. |
| `src/photo_classifier/config.py` | `.env` 파일과 LLM 실행 설정을 불러옵니다. |
| `src/photo_classifier/llm_client.py` | 이미지 분석용 LLM API 요청과 응답 파싱을 담당합니다. |
| `src/photo_classifier/organizer.py` | 사진 정리 전체 흐름을 조합합니다. |
| `src/photo_classifier/file_scanner.py` | 지원 이미지 파일 목록을 찾습니다. |
| `src/photo_classifier/metadata.py` | 촬영일 또는 수정일을 추출합니다. |
| `src/photo_classifier/filename_builder.py` | 안전한 파일명 생성과 중복 방지를 담당합니다. |
| `src/photo_classifier/result_reporter.py` | 처리 결과 요약 출력을 담당합니다. |
| `tests/` | 단위 테스트 코드가 들어 있습니다. |

## 5. 설치 방법

```bash
cd Photo_Classifier
python -m venv .venv
.venv\Scripts\activate
```

현재 구현은 표준 라이브러리 기반으로 작성되어 있어 별도 패키지 설치 없이도 실행할 수 있습니다. 추후 외부 SDK를 추가하면 `requirements.txt`를 갱신하면 됩니다.

## 6. 환경 변수 설정

`.env.example`을 참고해 `.env` 파일을 생성합니다.

| 변수명 | 설명 | 예시 |
| --- | --- | --- |
| `LLM_API_KEY` | 이미지 분석에 사용할 LLM API Key | `your_api_key_here` |
| `LLM_MODEL` | 이미지 입력을 지원하는 모델 이름 | `your_vision_model_here` |
| `LLM_API_BASE_URL` | OpenAI 호환 Chat Completions Endpoint | `https://api.openai.com/v1/chat/completions` |

## 7. 실행 방법

```bash
# PowerShell
$env:PYTHONPATH = "src"
python -m photo_classifier.cli run --input "C:\Users\soon1\Downloads\SNS사진" --output ./output --categories 여행,음식,영수증,취미,기타
```

실행 결과:
- `output/` 아래에 입력한 카테고리 폴더와 `uncategorized` 폴더가 생성됩니다.
- 사진은 분류 결과에 따라 해당 폴더로 복사됩니다.
- 파일명은 `YYYY-MM-DD-사진특성.확장자` 형식으로 저장됩니다.

## 8. API 사용 방법

| Method | Endpoint | 설명 |
| --- | --- | --- |
| 해당 없음 | 해당 없음 | 현재 프로젝트는 HTTP API가 아니라 로컬 CLI 프로그램입니다. |

### Request 예시

```json
{
  "input": "CLI command arguments only",
  "note": "이 프로젝트는 현재 HTTP Request Body를 사용하지 않습니다."
}
```

### Response 예시

```json
{
  "result": "CLI summary output only",
  "note": "이 프로젝트는 현재 HTTP JSON 응답을 반환하지 않습니다."
}
```

## 9. 테스트 방법

| 테스트 항목 | 실행 방법 | 기대 결과 |
| --- | --- | --- |
| 전체 단위 테스트 | `$env:PYTHONPATH = "src"` 후 `python -m unittest discover tests` | `Ran 17 tests` 와 `OK`가 출력됩니다. |
| CLI 수동 실행 | `$env:PYTHONPATH = "src"` 후 `python -m photo_classifier.cli run ...` | 결과 폴더가 생성되고 사진이 복사되며 요약이 출력됩니다. |
| 입력값 오류 확인 | 존재하지 않는 `--input` 경로로 실행 | 오류 메시지를 출력하고 종료합니다. |
| 이미지 없음 확인 | 빈 폴더를 `--input`으로 실행 | 지원 이미지가 없다는 오류 메시지를 출력합니다. |

## 10. 주의사항

- 실제 API Key, token, password, `.env` 값은 GitHub에 올리지 않습니다.
- `.env` 파일은 직접 생성해야 하며 예시 값만 `.env.example`에 제공합니다.
- 사용 모델은 반드시 이미지 입력을 지원해야 합니다.
- 현재 버전은 원본 폴더의 바로 아래 이미지 파일만 처리합니다.
- 원본 파일은 이동하지 않고 복사만 수행합니다.

## 11. 향후 개선 사항

| 개선 항목 | 설명 | 우선순위 |
| --- | --- | --- |
| 하위 폴더 재귀 처리 | `--recursive` 옵션을 추가해 하위 폴더까지 탐색할 수 있게 확장합니다. | 높음 |
| 실패 파일 별도 정리 | 실패한 파일을 별도 폴더로 복사하거나 로그 파일로 저장합니다. | 중간 |
| GUI 추가 | CLI가 안정화되면 초보 사용자용 데스크톱 또는 웹 UI를 추가합니다. | 중간 |
| 로컬/클라우드 모델 선택 | OpenAI 호환 API 외 다른 이미지 분석 모델도 선택 가능하게 확장합니다. | 중간 |
| 처리 이력 저장 | 결과 기록과 재실행 관리를 위해 SQLite 같은 로컬 저장소를 추가합니다. | 낮음 |
