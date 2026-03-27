# English Vocab Test Generator

영어 내신용 단어시험지를 자동 생성하는 도구 프로젝트다.

현재 단계는 구현 전 설계 확정 단계이며, 아래 문서를 기준으로 개발을 진행한다.

현재는 `raw source -> review CSV` 단계까지 구현되어 있다.

## 테스트

기본 테스트 진입점은 아래 명령이다.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py'
```

통합 테스트용 fixture는 아래 원칙을 따른다.

- 작은 synthetic fixture는 각 테스트에서 `tempfile`로 직접 생성한다.
- 현실적인 normalized vocab 기준 샘플은 `samples/vocab/ybm_lesson3_vocab.csv`를 canonical fixture로 본다.
- 재사용되는 edge case만 `tests/fixtures/` 아래에 작게 커밋한다.

## 목표

사용자가 제공한 영어 학습 소스에서 단어 목록을 추출하거나 정제하고, 학교 내신형 단어시험지를 자동 생성한다.

## 핵심 산출물

- 학생용 시험지
- 교사용 정답지
- 필요 시 단어 리스트 원본/정제본

## 우선 개발 범위

1. 사용자가 직접 정리한 단어 목록 파일을 입력받는다.
2. 시험지 유형별로 문제를 자동 생성한다.
3. 출력 파일을 바로 인쇄 가능한 형태로 만든다.

세부 설계는 [docs/project-plan.md](/Users/dongwookkang/Desktop/내신단어시험 자동생성기/docs/project-plan.md)를 따른다.

## 현재 구현

- YBM 형식 원본 텍스트 파싱
- 섹션 헤더 인식
- 번호 누락 구간 감지
- 깨진 문자열 감지
- 검수용 CSV 생성 CLI
- 구조화된 CSV 여러 개 병합
- 정규화 단어 CSV 생성 CLI
- 학생용 시험지 HTML 생성
- 정답지 HTML 생성

## 실행 예시

```bash
PYTHONPATH=src python3 -m vocab_test_generator.cli \
  raw-to-review \
  samples/raw/ybm_english1_lesson3_raw.txt \
  samples/review/generated_review_output.csv
```

생성 결과 예시는 [samples/review/generated_review_output.csv](/Users/dongwookkang/Desktop/내신단어시험 자동생성기/samples/review/generated_review_output.csv)에 있다.

## CSV 병합 예시

```bash
PYTHONPATH=src python3 -m vocab_test_generator.cli \
  csv-dir-to-vocab \
  '/Users/dongwookkang/Desktop/3과 단어' \
  samples/vocab/ybm_lesson3_vocab.csv
```

이 결과물은 [samples/vocab/ybm_lesson3_vocab.csv](/Users/dongwookkang/Desktop/내신단어시험 자동생성기/samples/vocab/ybm_lesson3_vocab.csv)에 생성해 두었다.

번호 누락까지 검사하려면 아래처럼 실행한다.

```bash
PYTHONPATH=src python3 -m vocab_test_generator.cli \
  csv-dir-to-vocab \
  '/Users/dongwookkang/Desktop/3과 단어' \
  samples/vocab/ybm_lesson3_vocab.csv \
  --expected-start 1 \
  --expected-end 149
```

누락이 있으면 경고를 출력하고, `--fail-on-gap`를 추가하면 파일 생성을 중단한다.

## 시험지 생성 예시

```bash
PYTHONPATH=src python3 -m vocab_test_generator.cli \
  vocab-to-html \
  samples/vocab/ybm_lesson3_vocab.csv \
  outputs/ybm_lesson3_exam \
  --title 'YBM 영어1 3과 단어시험' \
  --seed 7 \
  --word-to-meaning 10 \
  --meaning-to-word 10 \
  --multiple-choice 10
```

생성 결과는 아래 파일이다.

- [student_test.html](/Users/dongwookkang/Desktop/내신단어시험 자동생성기/outputs/ybm_lesson3_exam/student_test.html)
- [answer_sheet.html](/Users/dongwookkang/Desktop/내신단어시험 자동생성기/outputs/ybm_lesson3_exam/answer_sheet.html)
