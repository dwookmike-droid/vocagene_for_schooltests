# Project Plan

# 현재 제품 방향

이 저장소는 영어 내신 단어 데이터를 정리하고 시험지를 생성하는 `교사용/학원용 내부 CLI`를 목표로 한다. 현재 canonical 인터페이스는 grouped CLI인 `vocab-review ingest ...` / `vocab-review build ...` 이다.

## 1. 제품 경계

### 포함

- raw text -> review CSV 전처리
- source CSV directory -> normalized vocab CSV 변환
- 세 가지 1차 출력군
  - `standard` 기본 단어시험지
  - `relations` 동의어/반의어 시험지
  - `writing` 쓰기 훈련지
- 인쇄용 HTML 출력
- legacy `vocab-to-*` 명령의 compatibility shim 유지

### 제외

- OCR / 이미지 / PDF 스캔 직접 인식
- GUI / 웹 제품화
- DOCX / PDF 직접 export
- 학교별 템플릿 대량 지원

## 2. 입력 계약

생성 파이프라인은 두 단계 입력을 기준으로 한다.

1. `raw source`
   - 교재/수업 자료에서 복붙한 원문 텍스트
   - 헤더, 번호, 단어, 뜻이 섞여 있음
   - 줄 깨짐, 번호 누락, 문자 깨짐 가능
2. `normalized vocab CSV`
   - 생성 명령이 직접 소비하는 정규화된 표 형식 데이터

현재 normalized vocab의 핵심 컬럼은 아래와 같다.

- `item_no`
- `word`
- `meaning_ko`
- `synonym`
- `antonym`
- `example_en`
- `example_ko`
- `source_file`

## 3. canonical CLI

### ingest

- `vocab-review ingest raw-to-review <raw.txt> <review.csv>`
- `vocab-review ingest csv-dir-to-vocab <csv-dir> <vocab.csv>`

### build

- `vocab-review build exam standard <vocab.csv> <output-dir> --title ...`
- `vocab-review build exam relations <vocab.csv> <output-dir> --title ...`
- `vocab-review build worksheet writing <vocab.csv> <output-dir> --title ...`

Legacy 명령은 이번 릴리즈에서 compatibility-only 경로다.

- `raw-to-review`
- `csv-dir-to-vocab`
- `vocab-to-html`
- `vocab-to-relations-html`
- `vocab-to-writing-html`

## 4. 생성 파이프라인

현재 구조는 아래 단계를 기준으로 유지한다.

1. `ingest`
   - raw parser
   - csv directory loader
   - normalized CSV loader
2. `build`
   - standard exam builder
   - relation exam builder
   - writing worksheet builder
3. `render`
   - exam paper HTML
   - answer key HTML
   - writing sheet HTML
4. `export`
   - bundle write with no-partial-output contract

## 5. 출력 계약

### standard

- 기본 문항 수 `30`
- 기본 분배 `10 / 10 / 10`
- 기본 seed `7`
- 출력 파일
  - `student_test.html`
  - `answer_sheet.html`

### relations

- 기본 seed
  - synonym `11`
  - antonym `13`
  - mixed `17`
- 출력 파일
  - `synonym_test.html`
  - `synonym_answers.html`
  - `antonym_test.html`
  - `antonym_answers.html`
  - `mixed_relations_test.html`
  - `mixed_relations_answers.html`

### writing

- 모든 valid entry 포함
- zero valid entry면 실패
- 출력 파일
  - `korean_writing_practice.html`
  - `korean_writing_test.html`
  - `english_writing_practice.html`
  - `english_writing_test.html`

## 6. 품질 기준

- 입력 검증 실패 시 구체적인 에러 메시지
- raw parser는 실패 줄을 버리지 않고 review row로 보존
- grouped build 명령은 failure 시 partial output을 남기지 않음
- 기본/관계형 객관식은 중복 보기 없이 4-choice 유지
- 학생용/정답지 문항 번호 일치
- 동일 seed에서 재현 가능한 결과
- 인쇄용 CSS 포함

## 7. 현재 코드 구조

```text
src/vocab_test_generator/
  application/commands/
  builders/
    exams/
    worksheets/
  cli/
  domain/
  ingest/
  render/
    html/
```

## 8. 다음 유지 원칙

- grouped CLI를 항상 canonical interface로 유지
- compatibility wrapper는 public CLI를 보호하는 범위에서만 유지
- 새로운 출력군이나 UI 계층은 현재 범위에 추가하지 않음
- contract test와 integration test를 먼저 보강한 뒤 동작을 바꾼다
