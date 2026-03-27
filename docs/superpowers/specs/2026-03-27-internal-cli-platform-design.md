# Internal CLI Platform Design

작성일: 2026-03-27
프로젝트: 내신단어시험 자동생성기
상태: Approved for spec review

## 1. 목표

다음 단계의 제품 목표는 학원/교사가 내부적으로 사용하는 `CLI 중심 단어시험 생성 도구`를 명확한 제품 경계로 다시 고정하는 것이다.

이 릴리즈는 아래 3개 출력군을 모두 정식 범위에 포함한다.

- 기본 단어시험지
- 관계형 시험지
- 쓰기 훈련지

대표 플로우는 `기본 단어시험지 생성`이지만, `관계형 시험지`와 `쓰기 훈련지`는 후속 옵션이 아니라 1차 릴리즈에 함께 제공되는 필수 출력군으로 취급한다.

## 2. 제품 경계

### 포함 범위

- 교사용/학원용 내부 CLI 사용 흐름
- `normalized vocab CSV`를 기준 입력으로 하는 시험지 생성
- 아래 출력군 생성
  - 기본 단어시험지
  - 관계형 시험지
  - 쓰기 훈련지
- raw source를 review CSV로 바꾸는 전처리 흐름
- CSV 디렉토리를 normalized vocab CSV로 바꾸는 정리 흐름
- 인쇄 가능한 HTML 출력
- 출력 계약을 검증하는 테스트와 샘플 데이터 체계

### 제외 범위

- 업로드 UI, 웹 대시보드, 다운로드 페이지 같은 비개발자용 제품 경험
- OCR 내장, 스캔 PDF 직접 인식, 이미지 이해 자동화
- DOCX/PDF를 1차 산출물로 직접 생성하는 기능
- 학교별 커스텀 레이아웃 템플릿 대량 지원
- 자동 난이도 추론, 추천 엔진, 학생 개인화 기능

## 3. 사용자와 대표 사용 흐름

### 1차 사용자

- 학원 실무자
- 교사
- 내부 운영자

이 사용자는 파일 기반 작업과 CLI 실행을 감당할 수 있으며, 입력 데이터 품질을 통제할 수 있다는 전제를 둔다.

### 대표 사용 흐름

1. 사용자가 raw source를 review CSV로 정리하거나, 이미 정리된 CSV를 준비한다.
2. 사용자가 최종 `normalized vocab CSV`를 만든다.
3. 사용자가 같은 입력 파일로 원하는 출력군을 생성한다.
4. 생성된 HTML을 검토하고 인쇄하거나 PDF로 저장한다.

제품 문서와 사용 예시는 `기본 단어시험지` 흐름을 중심으로 설명한다. 관계형 시험지와 쓰기 훈련지는 같은 입력 계약을 공유하는 병렬 출력군으로 설명한다.

## 4. 출력군 정의

### 기본 단어시험지

대표 출력군이다.

- 영어 -> 뜻
- 뜻 -> 영어
- 객관식 뜻 고르기

이 출력군은 기본 제품 가치를 가장 직접적으로 보여주며, README와 예시 문서의 중심 경로가 된다.

### 관계형 시험지

심화형 출력군이다.

- 동의어 기반 문제
- 반의어 기반 문제
- 혼합 관계형 문제

기본 단어시험지와 같은 시험지 계열에 속하지만, 선택 규칙과 보기 생성 규칙이 별도로 존재한다.

### 쓰기 훈련지

연습/실전용 출력군이다.

- 한글쓰기 연습
- 영어쓰기 연습
- 한글쓰기 실전
- 영어쓰기 실전

시험지 계열과 달리 문항-정답지 분리보다 반복 훈련 레이아웃이 핵심이므로, 내부 모델도 별도 계열로 둔다.

## 5. 입력 계약

### 기준 입력

1차 릴리즈의 시험 생성 코어는 `normalized vocab CSV`만을 기준 입력으로 사용한다.

필수 컬럼은 아래와 같다.

- `item_no`
- `word`
- `meaning_ko`
- `synonym`
- `antonym`
- `example_en`
- `example_ko`
- `source_file`

### 필수 컬럼과 필수 값의 구분

1차 릴리즈에서는 컬럼 존재와 값 존재를 분리해서 본다.

- 모든 입력 파일은 위 8개 컬럼을 모두 가져야 한다.
- `item_no`, `word`, `meaning_ko`, `source_file`는 값도 필수다.
- `synonym`, `antonym`, `example_en`, `example_ko`는 컬럼은 필수지만 값은 비어 있을 수 있다.

`example_en`, `example_ko`는 1차 출력군에서 적극 활용하지 않더라도 normalized vocab CSV 스키마의 안정성을 위해 유지한다.
`source_file`는 provenance 추적과 병합 결과 검증을 위해 normalized vocab CSV에서 항상 강제한다. 따라서 build 명령도 schema validation을 먼저 통과한 입력만 받는 것을 원칙으로 하며, `source_file` 값 누락 입력은 생성 전에 실패 처리한다.

출력군별 값 요구 조건은 아래와 같다.

- 기본 단어시험지: schema validation 통과 후 `item_no`, `word`, `meaning_ko` 값이 있는 entry만 출제 후보가 된다
- 관계형 시험지: `synonym`, `antonym` 컬럼은 항상 필요하지만, 값이 없는 행은 해당 문제 유형 후보에서 제외 가능
- 쓰기 훈련지: schema validation 통과 후 `item_no`, `word`, `meaning_ko` 값이 있는 entry를 사용한다

즉, 관계어 누락은 입력 스키마 오류가 아니라 `출제 후보 축소 조건`으로 처리한다. 관계형 시험 생성은 사용 가능한 후보 수가 요청 수보다 적을 때만 실패한다.

### 전처리 파이프라인의 위치

`raw source -> review CSV -> normalized vocab CSV`는 계속 지원하지만, 제품 구조상 `시험 생성 코어`와 분리된 전처리 축으로 둔다.

즉, 설계 기준은 아래 두 축이다.

- 전처리 축: 입력을 정리해서 normalized vocab CSV를 만든다.
- 생성 축: normalized vocab CSV로 3개 출력군을 만든다.

이 분리는 제품 설명, CLI 구조, 테스트 구조에 동일하게 반영한다.

## 6. 내부 아키텍처

### 목표 구조

```text
src/vocab_test_generator/
  cli/
    main.py
    argparse_app.py

  application/
    commands/
      raw_to_review.py
      csv_dir_to_vocab.py
      build_standard_exam.py
      build_relations_exam.py
      build_writing_set.py
    options.py

  domain/
    review.py
    vocab.py
    exam.py
    worksheet.py

  ingest/
    raw_text_parser.py
    csv_directory_loader.py
    normalized_csv_loader.py

  builders/
    exams/
      standard.py
      relations.py
    worksheets/
      writing.py

  render/
    html/
      exam_paper.py
      answer_key.py
      writing_sheet.py
    export.py
```

### 경계 원칙

- `domain`: 순수 데이터 모델과 enum만 둔다.
- `ingest`: 파일을 읽고 domain 객체로 변환한다.
- `builders`: 출력 콘텐츠를 만든다. 파일 저장은 하지 않는다.
- `render`: HTML 문자열과 파일 저장을 담당한다.
- `application.commands`: 한 사용 흐름 단위의 orchestration만 담당한다.
- `cli`: argparse와 command dispatch만 담당한다.

### 출력 모델 원칙

출력 모델은 하나로 억지 통합하지 않는다.

- 기본 단어시험지 + 관계형 시험지: `ExamPaper`, `AnswerKey`
- 쓰기 훈련지: `WritingSheetSet`

이 분리는 현재처럼 쓰기 훈련지가 시험지 계열 모델을 우회하는 상태를 해소하고, 이후 HTML/PDF export 정책을 정리하기 쉽게 만든다.

## 7. CLI 구조

### 목표 명령 체계

- `vocab-review ingest raw-to-review`
- `vocab-review ingest csv-dir-to-vocab`
- `vocab-review build exam standard`
- `vocab-review build exam relations`
- `vocab-review build worksheet writing`

### 명령별 산출 계약

1차 릴리즈에서는 각 build 명령이 `출력군 전체 세트`를 한 번에 생성하는 방식으로 통일한다.

- `build exam standard`
  - 학생용 시험지 1개
  - 정답지 1개
- `build exam relations`
  - 동의어 시험지/정답지 세트
  - 반의어 시험지/정답지 세트
  - 혼합 관계형 시험지/정답지 세트
- `build worksheet writing`
  - 한글쓰기 연습
  - 영어쓰기 연습
  - 한글쓰기 실전
  - 영어쓰기 실전

즉, 1차 릴리즈의 CLI는 세부 subtype을 따로 선택하기보다, 하나의 명령이 해당 출력군의 대표 산출물을 모두 만든다. 세부 subtype 선택 옵션은 이후 확장 항목으로 둔다.

### 기본 출력 수량 계약

- `build exam standard`
  - 기본 총 30문항
  - 기본 분배: 영어 -> 뜻 10, 뜻 -> 영어 10, 객관식 10
  - deterministic seed 기본값은 `7`이며 사용자가 옵션으로 override 가능
- `build exam relations`
  - 동의어 시험 30문항
  - 반의어 시험 30문항
  - 혼합 관계형 시험 30문항
  - deterministic seed 기본값은 동의어 `11`, 반의어 `13`, 혼합 `17`
- `build worksheet writing`
  - 입력된 전체 entry를 모두 사용

기본 수량은 현재 동작과 운영 흐름을 기준으로 잡는다. 이후 옵션 추가로 조정 가능하지만, 1차 계획은 위 기본 계약을 기준으로 쪼갠다.

### 기본시험과 쓰기훈련 실패 규칙

`build exam standard`는 부분 성공을 허용하지 않는다.

- 기본 수량 30문항을 만족할 수 있는 유효 entry가 없으면 명령 전체를 실패 처리한다.
- 부족 입력을 이유로 문항 수를 자동 축소하거나 entry를 재사용하지 않는다.
- 실패 시 exit code는 non-zero다.
- 실패한 경우 부분 산출물을 남기지 않는 것을 기본 원칙으로 한다.

`build worksheet writing`은 전체 entry 기반 출력이므로 아래 규칙을 따른다.

- schema validation을 통과한 유효 entry가 1개 이상이면 생성 가능하다.
- 유효 entry가 0개면 실패 처리한다.
- 실패 시 exit code는 non-zero다.
- 실패한 경우 부분 산출물을 남기지 않는 것을 기본 원칙으로 한다.

### 관계형 전체 세트 실패 규칙

`build exam relations`는 부분 성공을 허용하지 않는다.

- 동의어 시험, 반의어 시험, 혼합 관계형 시험 3종을 모두 생성할 수 있을 때만 성공이다.
- 셋 중 하나라도 기본 수량을 만족하지 못하면 명령 전체를 실패 처리한다.
- 실패 시 exit code는 non-zero다.
- 실패한 경우 부분 산출물을 남기지 않는 것을 기본 원칙으로 한다.
- 세 개의 관계형 출력은 서로 독립된 시험지로 취급하므로, 동일 source entry가 서로 다른 출력 간에 다시 등장하는 것은 허용한다.

이 규칙은 1차 릴리즈에서 관계형 출력군을 `완성된 세트`로 취급하기 위해 둔다.

### 출력 파일명과 디렉토리 계약

각 build 명령은 사용자가 지정한 `output_dir` 아래에 아래 파일명을 생성한다.

- `build exam standard`
  - `student_test.html`
  - `answer_sheet.html`
- `build exam relations`
  - `synonym_test.html`
  - `synonym_answers.html`
  - `antonym_test.html`
  - `antonym_answers.html`
  - `mixed_relations_test.html`
  - `mixed_relations_answers.html`
- `build worksheet writing`
  - `korean_writing_practice.html`
  - `english_writing_practice.html`
  - `korean_writing_test.html`
  - `english_writing_test.html`

1차 릴리즈에서는 기존 파일이 있으면 같은 파일명을 덮어쓴다. 버전 suffix 자동 생성은 범위에서 제외한다.

### 이유

- 입력 준비와 출력 생성을 명확히 분리할 수 있다.
- 대표 플로우인 기본 단어시험지를 `build exam standard`로 직관적으로 드러낼 수 있다.
- 관계형 시험지와 쓰기 훈련지를 같은 제품 안의 정식 출력군으로 자연스럽게 배치할 수 있다.
- CLI가 모든 구현 세부사항을 직접 아는 구조를 줄일 수 있다.

## 8. 품질 전략

품질 검증은 4층으로 나눈다.

### 1. 생성 로직 테스트

확인할 계약은 아래와 같다.

- 문항 수 배분
- deterministic seed
- source entry 중복 방지
- 객관식 보기 중복 방지
- 정답이 보기 안에 존재하는지
- 입력 수 부족 시 에러 처리

기본 단어시험지의 객관식은 4지선다를 기본으로 하며, 정답 1개와 distractor 3개를 사용한다.

### 2. 렌더링 테스트

HTML은 스크린샷 비교보다 계약 검증 중심으로 본다.

- 제목
- 섹션 순서
- 문항 번호
- 섹션별 문항 수
- 보기/답안 영역 존재
- 출력 파일명
- print CSS 존재

### 3. CLI 통합 테스트

대표 fixture 하나로 아래 명령을 모두 검증한다.

- `raw-to-review`
- `csv-dir-to-vocab`
- 기본 단어시험지 생성
- 관계형 시험지 생성
- 쓰기 훈련지 생성

CLI 통합 테스트는 각 명령의 기본 출력 수량, 파일명, exit code 계약도 함께 검증한다.

### 4. 샘플 산출물 검증

fixture는 3종으로 운영한다.

- 작은 synthetic fixture
- 대표 실제 CSV fixture
- 병적 케이스 fixture

병적 케이스는 아래 유형을 포함한다.

- 동의어/반의어 중복 가능성
- 보기 후보가 적은 경우
- 관계어 누락
- 경계 조건의 item 수

## 9. 테스트 실행 기준

기본 테스트 명령은 하나로 고정한다.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py'
```

현재 `PYTHONPATH=src python3 -m unittest`가 테스트를 0개 찾는 문제는 1차 개선 항목에 포함한다. 테스트 실행 UX는 문서, 예시, 프로젝트 메타데이터에 같은 방식으로 반영한다.

## 10. 전처리 명령의 acceptance criteria

전처리 흐름도 1차 릴리즈 범위이므로 아래 조건을 최소 기준으로 검증한다.

- `raw-to-review`는 review CSV를 생성하고, 파싱 실패 행을 버리지 않고 보존해야 한다.
- `csv-dir-to-vocab`는 여러 CSV를 병합해 normalized vocab CSV를 생성해야 한다.
- 번호 누락 탐지와 필수 컬럼 누락은 명확한 실패/경고 계약을 가져야 한다.
- 전처리 명령도 fixture 기반 CLI 테스트를 가져야 한다.

### 전처리 진단 계약

| 조건 | 처리 | exit code | 출력 파일 생성 |
| --- | --- | --- | --- |
| raw line 일부가 정상 파싱되지 않음 | 경고가 아니라 review row로 보존 | 0 | 생성 |
| 번호 누락 감지, `--fail-on-gap` 미사용 | stderr 경고 | 0 | 생성 |
| 번호 누락 감지, `--fail-on-gap` 사용 | 실패 | non-zero | 생성 안 함 |
| 필수 컬럼 누락 | 실패 | non-zero | 생성 안 함 |
| 입력 파일/디렉토리 없음 | 실패 | non-zero | 생성 안 함 |

## 11. 마이그레이션 우선순위

1. 현재 동작을 golden/CLI 테스트로 먼저 고정한다.
2. 전처리 명령과 생성 명령 모두에 대한 기본 테스트 엔트리포인트를 정리한다.
3. CLI orchestration을 `application.commands`로 분리한다.
4. 쓰기 훈련지 로직을 `builders/worksheets`와 `render/html/writing_sheet`로 분리한다.
5. 기본시험/관계형시험을 공통 `builders/exams` 계열 아래로 재배치한다.
6. README, 체크리스트, `pyproject.toml` 설명을 실제 제품 범위와 동기화한다.

## 12. 리스크와 대응

### 리스크 1. 현재 구조를 유지한 채 기능만 추가할 가능성

영향:

- CLI switchboard가 계속 비대해진다.
- 출력군마다 orchestration이 중복된다.
- 문서와 실제 동작이 더 빠르게 어긋난다.

대응:

- 구조 정리와 테스트 고정을 먼저 한다.

### 리스크 2. 쓰기 훈련지가 시험지 계열과 따로 진화하는 문제

영향:

- 파일명 정책
- export 정책
- 메타데이터 관리
- 향후 PDF/DOCX 대응

이 네 가지가 쉽게 갈라진다.

대응:

- 출력 모델은 분리하되 application과 render 계약은 같은 패턴으로 맞춘다.

### 리스크 3. 품질 검증이 출력 계약을 충분히 고정하지 못하는 문제

영향:

- 섹션 순서
- source 중복
- 보기 중복
- 파일명 회귀

같은 문제가 다시 발생할 수 있다.

대응:

- generator invariants
- renderer contracts
- CLI integration

이 세 층을 모두 유지한다.

## 13. 구현 계획으로 넘길 기준

이 spec 기준으로 다음 계획 단계는 아래를 반드시 포함해야 한다.

- 전처리 명령의 최소 acceptance criteria
- 3개 출력군을 동시에 지원하는 목표 구조
- 공통 시험지 코어와 쓰기 훈련지 분리 전략
- 테스트 체계 정리
- CLI 구조 개편
- 문서 동기화 작업

이 문서는 구현 세부 코드보다 `제품 경계`, `구조 분리`, `품질 기준`, `마이그레이션 순서`를 먼저 고정하는 데 목적이 있다.
