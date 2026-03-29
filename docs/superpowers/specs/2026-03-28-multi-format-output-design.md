# Multi-Format Output Design

작성일: 2026-03-28
프로젝트: 내신단어시험 자동생성기
상태: Draft for user review

## 1. 목표

이번 변경의 목표는 build 결과물을 `html`만 저장하는 현재 구조를 `html / md / pdf` 다중 산출 계약으로 확장하는 것이다.

핵심 요구는 아래와 같다.

- 모든 학생용 출력물과 정답지 출력물에 대해 `html`과 대응되는 `md`를 함께 저장한다.
- PDF가 활성화된 흐름에서는 같은 출력물 세트에 대해 `pdf`도 함께 저장한다.
- `md`는 단순 텍스트 덤프가 아니라, 다른 에이전트가 같은 시험지를 다시 렌더링할 수 있을 정도의 구조 정보를 유지한다.
- 기존 grouped CLI와 auto-ingest 흐름에서 출력 파일명 규약을 깨지 않는다.

## 2. 결정 고정

이 설계는 아래 결정을 고정한다.

- `md`는 요약본이 아니라 `재생산 가능한 중간 산출물`이다.
- `md`는 `학생용 출력물만`이 아니라 `정답지 포함 모든 html 출력물`에 대해 생성한다.
- `pdf`는 계속 최종 파생 산출물이다. 즉, 정답 소스는 `domain object`와 `html/md`이며, `pdf`는 이를 인쇄용으로 변환한 결과물로 본다.
- 기존 `.html` 파일명은 유지한다. `md`와 `pdf`는 같은 basename에 확장자만 바꿔 저장한다.

예:

- `student_test.html`
- `student_test.md`
- `student_test.pdf`

## 3. 현재 구조 문제

현재 구조는 각 build command가 다음 일을 직접 수행한다.

1. domain object 생성
2. HTML 렌더러 호출
3. 파일명 결정
4. HTML bundle write

이 구조의 문제는 다음과 같다.

- 출력 포맷이 늘어날수록 `standard / relations / writing` 명령마다 중복 분기가 생긴다.
- `md`를 도입하면 같은 문서를 서로 다른 방식으로 여러 곳에서 조합하게 된다.
- auto-ingest의 PDF 생성은 `html` 파일 스캔 후 별도 후처리로 붙어 있어, 출력 계약이 계층적으로 분리되어 있다.

즉, 지금 구조는 `html only`에는 충분하지만 `멀티 포맷 아티팩트 계약`에는 맞지 않는다.

## 4. 선택한 접근

채택한 접근은 `출력 아티팩트 계층 도입`이다.

build 단계는 더 이상 "어떤 파일을 직접 쓸지"만 아는 구조로 두지 않는다. 대신 "어떤 문서가 생성되었는지"를 나타내는 아티팩트 목록을 만들고, export 계층이 이 목록을 기준으로 `html / md / pdf`를 일관되게 저장한다.

이 접근을 선택한 이유는 다음과 같다.

- 출력 포맷 확장 지점을 export 계층 하나로 모을 수 있다.
- `md`를 문서 구조 기반으로 안정적으로 생성할 수 있다.
- CLI build와 auto-ingest가 같은 저장 계약을 공유할 수 있다.
- 향후 JSON, DOCX, LLM prompt pack 같은 파생 포맷 추가 시에도 build 코드를 다시 흔들 필요가 줄어든다.

## 5. 아티팩트 모델

export 계층에 아래 개념을 도입한다.

### RenderedArtifact

한 개의 최종 문서를 나타내는 값 객체다.

필수 정보:

- `basename`
- `html`
- `markdown`
- `kind`

선택 정보:

- `title`
- `source_type`

여기서 `basename`은 확장자를 제외한 파일명이다.

예:

- `student_test`
- `answer_sheet`
- `synonym_test`
- `english_writing_practice`

`kind`는 문서 종류를 구분하기 위한 내부 태그다.

예:

- `exam_paper`
- `answer_key`
- `writing_sheet`

### ArtifactBundle

하나의 build command가 만들어내는 문서 집합이다.

예:

- standard: `student_test`, `answer_sheet`
- relations: `synonym_test`, `synonym_answers`, `antonym_test`, `antonym_answers`, `mixed_relations_test`, `mixed_relations_answers`
- writing: 4개 writing sheet

## 6. Markdown 계약

`md`는 사람이 읽을 수 있으면서도 다른 에이전트가 재구성할 수 있어야 한다. 따라서 자유 형식 prose보다 `구조 고정형 markdown`으로 간다.

문서 기본 형식은 아래 원칙을 따른다.

- 제목
- 문서 메타데이터
- 섹션 단위 헤더
- 문항 번호 보존
- 문제 유형 보존
- prompt/choice/answer/hint를 명시 라벨로 구분

### Exam Paper Markdown

시험지 계열은 아래 정보를 반드시 포함한다.

- 문서 제목
- 문서 종류 (`student test`)
- 총 문항 수
- 섹션 이름과 표시 순서
- 각 문항의 번호
- 각 문항의 문제 유형
- prompt
- choices가 있으면 A-D 순서로 유지
- 답란이 있음을 나타내는 marker

예시 골격:

```md
# Grouped Standard 시험지

- document_kind: exam_paper
- variant: student_test
- total_questions: 30

## Section 1 | 영어를 보고 뜻 쓰기

### Question 1
- type: word_to_meaning
- prompt: win
- answer_line: true

### Question 2
...
```

### Answer Key Markdown

정답지는 표 대신 row-oriented markdown으로 고정한다.

- 문서 제목
- 문서 종류 (`answer_key`)
- 각 정답 row의 번호
- prompt
- answer

예시 골격:

```md
# Grouped Standard 정답지

- document_kind: answer_key
- total_answers: 30

## Answers

### 1
- prompt: win
- answer: 이기다
```

### Writing Sheet Markdown

쓰기 시트는 practice/test 차이와 방향성을 보존해야 한다.

- 문서 제목
- 문서 종류 (`writing_sheet`)
- mode (`practice` or `test`)
- direction (`english_to_korean`, `korean_to_english`)
- 각 item 번호
- prompt
- hint가 있으면 relation/hint 정보
- answer_line 존재 여부

## 7. 렌더링 경계

렌더링 책임은 아래처럼 나눈다.

- existing HTML renderer:
  - 계속 최종 인쇄용 HTML 생성 담당
- new Markdown renderer:
  - 같은 domain object에서 구조형 markdown 생성 담당
- export:
  - 동일 basename 기준으로 `html`과 `md`를 atomic write
  - 선택적으로 `pdf` 생성 호출

중요한 점은 `markdown`이 `html`에서 역변환되지 않는다는 것이다.
`markdown`은 항상 원래의 domain object나 rendered artifact에서 직접 생성한다.

즉, `html -> md` 파이프라인은 채택하지 않는다.

## 8. 파일 저장 계약

### CLI build

각 build command는 output directory 내부에 아래를 남긴다.

- 기존 `.html` 파일들
- 동일 basename의 `.md` 파일들

예:

```text
standard/
  student_test.html
  student_test.md
  answer_sheet.html
  answer_sheet.md
```

### PDF enabled flow

PDF가 활성화된 흐름에서는 아래도 함께 생성한다.

- 동일 basename의 `.pdf`

저장 위치는 기존 정책을 유지한다.

- CLI의 개별 build command:
  - 기본 설계 범위에서는 `html/md`까지 우선 지원
- auto-ingest:
  - 현재처럼 `output_root/PDFs/...` 하위에 PDF를 생성

이번 변경에서 우선 고정할 것은 `모든 출력물에 대해 html/md를 생산`하는 계약이다. PDF는 기존 auto-ingest 경로를 유지하면서 같은 basename 규약만 맞춘다.

## 9. 테스트 전략

테스트는 아래 순서로 고정한다.

### 1. 출력 계약 테스트

`tests/integration/test_cli_output_contracts.py`

- standard build가 `.html` + `.md` 세트를 모두 생성하는지
- relations build가 6개 문서 각각에 대해 `.html` + `.md`를 생성하는지
- writing build가 4개 문서 각각에 대해 `.html` + `.md`를 생성하는지

### 2. markdown 내용 계약 테스트

새 테스트 또는 기존 renderer 테스트에 아래를 추가한다.

- exam markdown이 section/title/question numbering을 보존하는지
- answer markdown이 answer rows를 보존하는지
- writing markdown이 mode/direction/hint presence를 보존하는지

### 3. auto-ingest integration test

- `--no-pdf`일 때 html/md만 생성하는지
- PDF 활성화 시 pdf basename이 html basename과 일치하는지

## 10. 구현 순서

권장 구현 순서는 아래와 같다.

1. export 계층을 `html only`에서 `artifact bundle` 저장 구조로 확장
2. standard build를 새 아티팩트 구조로 전환
3. relations build를 같은 구조로 전환
4. writing build를 같은 구조로 전환
5. markdown renderer 및 테스트 고정
6. auto-ingest PDF 후처리를 새 basename 계약에 맞게 검증

## 11. 비목표

이번 변경에서 하지 않는 일은 아래와 같다.

- markdown을 다시 domain object로 파싱하는 importer 구현
- PDF를 CLI build 기본 출력으로 강제
- 레이아웃이나 문제 생성 규칙 변경
- JSON export 추가

## 12. 위험과 대응

### 위험 1. Markdown이 보기에는 읽히지만 재생산 정보가 부족할 수 있음

대응:

- 테스트에서 question type, numbering, section order, choice order를 직접 고정한다.

### 위험 2. Export 리팩터링이 기존 no-partial-output 계약을 깨뜨릴 수 있음

대응:

- 기존 atomic write 전략을 유지하고, html/md를 하나의 번들로 함께 stage 후 move 한다.

### 위험 3. Writing sheet는 exam 계열과 모델이 달라 추상화가 어색할 수 있음

대응:

- 공통 추상화는 `RenderedArtifact`까지만 두고, markdown 생성은 문서 종류별 함수로 분리한다.

## 13. 승인 기준

이 설계는 아래가 만족되면 구현 단계로 넘어간다.

- 사용자와 정답지 전체에 대해 `.md` 생성 범위가 고정된다.
- `md`가 구조형 중간 산출물이라는 점이 고정된다.
- build command가 포맷별 파일 쓰기 로직을 직접 중복하지 않고 export 계층을 공유한다.
