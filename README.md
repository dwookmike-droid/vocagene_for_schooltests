# English Vocab Test Generator

영어 내신 단어 데이터를 정리하고, 시험지와 워크시트를 HTML로 생성하는 내부 CLI 도구다.

현재 제품 포지셔닝은 `교사용/학원용 내부 CLI`이며, canonical CLI surface는 `vocab-review ingest ...` / `vocab-review build ...` 계열이다.

## 현재 범위

- 전처리:
  - raw text -> review CSV
  - review/source CSV directory -> normalized vocab CSV
- 생성:
  - `standard` 기본 단어시험지
  - `relations` 동의어/반의어 시험지
  - `writing` 쓰기 훈련지
- 출력:
  - 인쇄용 HTML
  - grouped CLI를 canonical path로 유지
  - legacy `vocab-to-*` 명령은 이번 릴리즈에서 compatibility shim으로만 유지

## 테스트

기본 테스트 진입점은 아래 명령이다.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py'
```

통합 테스트용 fixture는 아래 원칙을 따른다.

- 작은 synthetic fixture는 각 테스트에서 `tempfile`로 직접 생성한다.
- 현실적인 normalized vocab 기준 샘플은 `samples/vocab/ybm_lesson3_vocab.csv`를 canonical fixture로 본다.
- 재사용되는 edge case만 `tests/fixtures/` 아래에 작게 커밋한다.

## 출력군

- `build exam standard`
  - 영어->뜻, 뜻->영어, 객관식 뜻 고르기
- `build exam relations`
  - 동의어 시험, 반의어 시험, 혼합 관계어 시험
- `build worksheet writing`
  - 한글쓰기/영어쓰기 연습 및 실전 버전

## canonical CLI

### 1. Raw text를 review CSV로 변환

```bash
vocab-review ingest raw-to-review \
  samples/raw/ybm_english1_lesson3_raw.txt \
  /tmp/review.csv
```

### 2. CSV directory를 normalized vocab CSV로 변환

```bash
vocab-review ingest csv-dir-to-vocab \
  samples/source_csv \
  /tmp/vocab.csv
```

번호 누락까지 검사하려면 아래처럼 실행한다.

```bash
vocab-review ingest csv-dir-to-vocab \
  samples/source_csv \
  /tmp/vocab.csv \
  --expected-start 1 \
  --expected-end 149
```

누락이 있으면 경고를 출력하고, `--fail-on-gap`를 추가하면 파일 생성을 중단한다.

### 3. 기본 시험지 생성

```bash
vocab-review build exam standard \
  samples/vocab/ybm_lesson3_vocab_full149.csv \
  /tmp/standard \
  --title 'YBM 영어1 3과 단어시험' \
  --seed 7 \
  --word-to-meaning 10 \
  --meaning-to-word 10 \
  --multiple-choice 10
```

생성 파일:

- `student_test.html`
- `answer_sheet.html`

### 4. 관계형 시험지 생성

```bash
vocab-review build exam relations \
  samples/vocab/ybm_lesson3_vocab_full149.csv \
  /tmp/relations \
  --title 'YBM 영어1 3과 관계어 시험'
```

생성 파일:

- `synonym_test.html`
- `synonym_answers.html`
- `antonym_test.html`
- `antonym_answers.html`
- `mixed_relations_test.html`
- `mixed_relations_answers.html`

### 5. 쓰기 워크시트 생성

```bash
vocab-review build worksheet writing \
  samples/vocab/ybm_lesson3_vocab_full149.csv \
  /tmp/writing \
  --title 'YBM 영어1 3과 쓰기 훈련'
```

생성 파일:

- `korean_writing_practice.html`
- `korean_writing_test.html`
- `english_writing_practice.html`
- `english_writing_test.html`

## Legacy Compatibility

다음 legacy 명령은 이번 릴리즈 동안만 compatibility shim으로 유지한다.

- `raw-to-review`
- `csv-dir-to-vocab`
- `vocab-to-html`
- `vocab-to-relations-html`
- `vocab-to-writing-html`

새 문서와 자동화 예시는 항상 grouped CLI를 기준으로 유지한다.

## 참고 문서

- [docs/project-plan.md](docs/project-plan.md)
- [docs/mvp-checklist.md](docs/mvp-checklist.md)
