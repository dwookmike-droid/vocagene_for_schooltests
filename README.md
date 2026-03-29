# English Vocab Test Generator

영어 내신 단어 데이터를 정리하고, 시험지와 워크시트를 `HTML/Markdown`으로 생성하는 내부 CLI 도구다.

현재 제품 포지셔닝은 `교사용/학원용 내부 CLI`이며, canonical CLI surface는 `vocab-review ingest ...` / `vocab-review build ...` 계열이다.

## 워크스페이스 구조

- `src/`: 애플리케이션 코드
- `tests/`: 단위/통합 테스트
- `docs/`: 설계 메모, 작업 기록
- `data/`: 입력 데이터와 샘플
  - `data/samples/`: CLI 예제와 테스트용 fixture
  - `data/sources/`: 원본 교재/CSV/PDF
  - `data/processed/`: 원본에서 가공한 중간 산출물
- `output/`: 생성 결과물
  - `output/reference/`: 커밋된 기준 예시 출력
  - 그 외 날짜별/배치별 디렉터리는 로컬 실행 산출물로 본다

## 현재 범위

- 전처리:
  - raw text -> review CSV
  - source CSV directory -> normalized vocab CSV
- 생성:
  - `standard` 기본 단어시험지
  - `relations` 동의어/반의어 시험지
  - `writing` 쓰기 훈련지
  - `delivery` 지문 단위 묶음 산출
- 출력:
  - 인쇄용 HTML
  - 구조형 Markdown 중간 산출물
  - grouped CLI를 canonical path로 유지
  - legacy `vocab-to-*` 명령은 이번 릴리즈에서 compatibility shim으로만 유지

## 테스트

기본 테스트 진입점은 아래 명령이다.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py'
```

통합 테스트용 fixture는 아래 원칙을 따른다.

- 작은 synthetic fixture는 각 테스트에서 `tempfile`로 직접 생성한다.
- 현실적인 normalized vocab 기준 샘플은 `data/samples/vocab/ybm_lesson3_vocab.csv`를 canonical fixture로 본다.
- 재사용되는 edge case만 `tests/fixtures/` 아래에 작게 커밋한다.

## 출력군

- `build exam standard`
  - 영어->뜻, 뜻->영어, 객관식 뜻 고르기
- `build exam relations`
  - 동의어 시험, 반의어 시험, 혼합 관계어 시험
- `build worksheet writing`
  - 한글쓰기/영어쓰기 연습 및 실전 버전
- `build delivery midterm-passage-pack`
  - 승인된 시험범위를 지문 단위 `writing/`, `relations/`, `대표/`, `시험범위.md`까지 한 번에 생성

## canonical CLI

### 1. Raw text를 review CSV로 변환

```bash
vocab-review ingest raw-to-review \
  data/samples/raw/ybm_english1_lesson3_raw.txt \
  /tmp/review.csv
```

### 2. CSV directory를 normalized vocab CSV로 변환

```bash
vocab-review ingest csv-dir-to-vocab \
  data/samples/source_csv \
  /tmp/vocab.csv
```

번호 누락까지 검사하려면 아래처럼 실행한다.

```bash
vocab-review ingest csv-dir-to-vocab \
  data/samples/source_csv \
  /tmp/vocab.csv \
  --expected-start 1 \
  --expected-end 149
```

누락이 있으면 경고를 출력하고, `--fail-on-gap`를 추가하면 파일 생성을 중단한다.

### 3. 기본 시험지 생성

```bash
vocab-review build exam standard \
  data/samples/vocab/ybm_lesson3_vocab_full149.csv \
  /tmp/standard \
  --title 'YBM 영어1 3과 단어시험' \
  --seed 7 \
  --word-to-meaning 10 \
  --meaning-to-word 10 \
  --multiple-choice 10
```

생성 파일:

- `student_test.html`
- `student_test.md`
- `answer_sheet.html`
- `answer_sheet.md`

### 4. 관계형 시험지 생성

```bash
vocab-review build exam relations \
  data/samples/vocab/ybm_lesson3_vocab_full149.csv \
  /tmp/relations \
  --title 'YBM 영어1 3과 관계어 시험'
```

생성 파일:

- `synonym_test.html`
- `synonym_test.md`
- `synonym_answers.html`
- `synonym_answers.md`
- `antonym_test.html`
- `antonym_test.md`
- `antonym_answers.html`
- `antonym_answers.md`
- `mixed_relations_test.html`
- `mixed_relations_test.md`
- `mixed_relations_answers.html`
- `mixed_relations_answers.md`

### 5. 쓰기 워크시트 생성

```bash
vocab-review build worksheet writing \
  data/samples/vocab/ybm_lesson3_vocab_full149.csv \
  /tmp/writing \
  --title 'YBM 영어1 3과 쓰기 훈련'
```

생성 파일:

- `korean_writing_practice.html`
- `korean_writing_practice.md`
- `korean_writing_test.html`
- `korean_writing_test.md`
- `english_writing_practice.html`
- `english_writing_practice.md`
- `english_writing_test.html`
- `english_writing_test.md`

### 6. 중간고사 지문 묶음 생성

```bash
vocab-review build delivery midterm-passage-pack \
  --output-root /tmp/delivery
```

기본 manifest는 `data/delivery/dongdaejeon_g2_midterm_2026_1.json` 이다.

생성 루트:

- `동대전고2-2026-1학기-중간고사-단어시험/README.md`
- `동대전고2-2026-1학기-중간고사-단어시험/시험범위.md`
- 각 지문 폴더의 `writing/`
- 각 지문 폴더의 `relations/`
- 각 지문 폴더의 `대표/`

이 명령은 Lexie 외부 원천 경로를 fail-fast로 검증하고, rerun 시 같은 delivery root를 통째로 교체한다.

### 7. 자동 감시 워크플로우

`input/inbox`에 `txt`, `md`, `csv`, `pdf`를 넣고 자동 처리하려면 아래 명령을 사용한다.

```bash
vocab-review watch input --output-root output
```

한 번만 처리하고 종료하려면:

```bash
vocab-review watch input --once --no-pdf --output-root output
```

자동 워크플로우 규칙:

- 성공한 원본은 `input/archive/`로 이동한다.
- 파싱이 애매하거나 구조 신뢰도가 낮으면 `input/review_queue/`로 이동한다.
- 처리 실패 원본은 `input/failed/`로 이동한다.
- 상태 기록은 `input/state/manifest.json`, `input/state/processing.log`에 남긴다.
- 생성 결과는 `output/<YYYY-MM-DD>-auto/<세트명>/...`에 저장한다.
- build 결과물은 기본적으로 같은 basename의 `.html`과 `.md`를 함께 저장한다.
- PDF를 활성화한 자동 워크플로우는 `output/PDFs/...` 아래에 같은 basename의 `.pdf`를 추가로 저장한다.

## Legacy Compatibility

다음 legacy 명령은 이번 릴리즈 동안만 compatibility shim으로 유지한다.

- `raw-to-review`
- `csv-dir-to-vocab`
- `vocab-to-html`
- `vocab-to-relations-html`
- `vocab-to-writing-html`

legacy `vocab-to-*-html` 명령은 이름대로 `html`만 생성한다.
새 `html + md` 계약은 grouped CLI(`vocab-review build ...`)와 auto workflow에 적용한다.
새 문서와 자동화 예시는 항상 grouped CLI를 기준으로 유지한다.

## 참고 문서

- [docs/project-plan.md](docs/project-plan.md)
- [docs/mvp-checklist.md](docs/mvp-checklist.md)
