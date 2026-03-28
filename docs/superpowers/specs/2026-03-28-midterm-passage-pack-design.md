# Midterm Passage Pack Design

작성일: 2026-03-28
프로젝트: 내신단어시험 자동생성기
상태: Draft for user review

## 1. 목표

이번 작업의 목표는 `동대전고2 2026 1학기 중간고사` 시험범위를 이 저장소 안에서 재생산 가능한 방식으로 고정하고, 해당 범위만 대상으로 `지문 단위 단어시험지 묶음`을 생성할 수 있는 운영 규칙을 정의하는 것이다.

여기서 "이 저장소 안에서 고정"의 의미는 `Lexie` 원천 데이터를 이 저장소로 복사해 vendor 하겠다는 뜻이 아니다. 원천 데이터는 계속 외부 read-only dependency로 두고, 이 저장소 안에는 아래만 고정한다.

- 시험범위 메모
- 생성 대상 목록
- 외부 source 절대경로 목록
- 제외 규칙
- 최종 산출물 폴더

핵심 요구는 아래와 같다.

- 시험범위를 더 이상 대화에만 남기지 않고 파일로 고정한다.
- 산출물은 `교재 > 과/강 > 지문` 단위로 분리한다.
- 각 지문마다 기존 CLI가 이미 지원하는 `writing`과 `relations` 출력물을 재사용한다.
- 사람은 자주 쓰는 파일만 빠르게 찾을 수 있어야 하므로 `대표` 출력 동선을 함께 제공한다.
- 이후 다른 에이전트가 같은 범위를 다시 생성할 수 있도록 source-of-truth와 제외 규칙을 명시한다.

## 2. 범위 고정

이번 설계는 아래 시험범위를 고정한다.

### YBM 박준언 영어I

- 1과
- 3과

운영 해석:

- `1과 = 1지문`
- `3과 = 1지문`
- 단, 데이터상 3과에는 본문 `01`과 추가 읽기 `FR`가 함께 존재하지만, 이번 중간고사 범위에서는 `01 본문만` 사용하고 `FR`는 제외한다.

### 올림포스 전국연합학력평가 기출문제 고2

- Unit 1: 3, 4, 5
- Unit 3: 2, 3, 4, 5
- Unit 5: 2, 4, 5, 6
- Unit 7: 1, 2, 4, 5, 6
- Unit 9: 3, 4, 5
- Unit 11: 1, 2, 3, 5, 6

운영 해석:

- `올림포스는 강 전체가 아니라 지정 지문만 사용한다.`
- 각 지문은 독립된 출력 단위다.

## 3. 소스 오브 트루스

### 시험범위 메모용 소스

사람이 읽고 검증하기 쉬운 범위 메모의 기준은 아래로 둔다.

- 올림포스 범위 묶음:
  - `/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_01_03.json`
  - `/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_05_07.json`
  - `/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_09_11.json`

이 세 파일은 이미 이번 범위의 `강/지문번호`를 정확히 품고 있으므로, 범위 메모 검증의 기준으로 적합하다.

### 생성용 소스

실제 생성 기준은 아래처럼 나눈다.

외부 source dependency 정책은 아래로 고정한다.

- `Lexie` 데이터를 이 저장소로 복사하지 않는다.
- 생성 시점에는 외부 절대경로를 직접 읽는다.
- 대신 최종 산출물 루트의 `README.md`와 `시험범위.md`에 사용한 source 절대경로를 기록한다.
- source 파일이 없거나 지정 범위가 맞지 않으면 경고 후 계속하지 않고 `fail fast`로 중단한다.

#### YBM

YBM 범위 검증용 source-of-truth는 `lesson01/lesson03` 본문 구조 CSV이며, 허용 범위는 `1과 item_no=01`, `3과 item_no=01`로 고정한다.

- 본문 구조 참고:
  - `/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/본문연습데이터/교과서/YBM박 영어1(고2)/lesson01/MD 정제본/lesson1_main_text_passage_csv_final_v2.csv`
  - `/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/본문연습데이터/교과서/YBM박 영어1(고2)/lesson03/lesson3_passage_csv.csv`
- 단어 데이터:
  - `/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/data/csv/동대전고2_YBM박영어I_1과_기본어휘.csv`
  - `/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/data/csv/동대전고2_YBM박영어I_3과_기본어휘.csv`

#### 올림포스

- 지문 구조 및 단어 데이터가 함께 들어 있는 원천:
  - `/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unitXX/json/items/unitXX_YY.json`
- 범위용 단어 추출 묶음:
  - `/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_01_03.json`
  - `/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_05_07.json`
  - `/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_09_11.json`

여기서 `unitXX_YY.json`은 `sentence_pairs`와 `words`를 같이 제공하므로 지문 라벨, 지문 제목, 단어 세트, 원문 대응을 모두 확보할 수 있다.

## 4. 출력 단위

출력 단위는 아래처럼 고정한다.

- `YBM-1과`
- `YBM-3과`
- `올림포스-unit01-03`
- `올림포스-unit01-04`
- `올림포스-unit01-05`
- `올림포스-unit03-02`
- `올림포스-unit03-03`
- `올림포스-unit03-04`
- `올림포스-unit03-05`
- `올림포스-unit05-02`
- `올림포스-unit05-04`
- `올림포스-unit05-05`
- `올림포스-unit05-06`
- `올림포스-unit07-01`
- `올림포스-unit07-02`
- `올림포스-unit07-04`
- `올림포스-unit07-05`
- `올림포스-unit07-06`
- `올림포스-unit09-03`
- `올림포스-unit09-04`
- `올림포스-unit09-05`
- `올림포스-unit11-01`
- `올림포스-unit11-02`
- `올림포스-unit11-03`
- `올림포스-unit11-05`
- `올림포스-unit11-06`

지문 묶음은 서로 합치지 않는다. 각 폴더는 하나의 source 범위만 담당한다.

## 5. 출력 구조

최종 산출물 루트는 아래로 고정한다.

- `output/delivery/동대전고2-2026-1학기-중간고사-단어시험`

상위 폴더 이름은 아래로 고정한다.

- `동대전고2-2026-1학기-중간고사-단어시험`

기본 구조는 아래와 같다.

```text
output/delivery/동대전고2-2026-1학기-중간고사-단어시험/
  README.md
  시험범위.md
  YBM-1과/
    writing/
    relations/
    대표/
  YBM-3과/
    writing/
    relations/
    대표/
  올림포스-unit01-03/
    writing/
    relations/
    대표/
  ...
```

### `writing/`

기존 grouped CLI 계약을 그대로 사용한다.

- `korean_writing_practice.html`
- `korean_writing_practice.md`
- `english_writing_practice.html`
- `english_writing_practice.md`
- `korean_writing_test.html`
- `korean_writing_test.md`
- `english_writing_test.html`
- `english_writing_test.md`

### `relations/`

기존 grouped CLI 계약을 그대로 사용한다.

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

### `대표/`

생성은 전체 묶음을 유지하되, 사용 빈도가 높은 대표본만 모은다.

- `한글쓰기-실전.html` + `한글쓰기-실전.md`
  - source: `writing/korean_writing_test.html`, `writing/korean_writing_test.md`
- `영어쓰기-실전.html` + `영어쓰기-실전.md`
  - source: `writing/english_writing_test.html`, `writing/english_writing_test.md`
- `동의어-시험.html` + `동의어-시험.md`
  - source: `relations/synonym_test.html`, `relations/synonym_test.md`
- `반의어-시험.html` + `반의어-시험.md`
  - source: `relations/antonym_test.html`, `relations/antonym_test.md`

이 디렉터리는 사람 중심 동선이다. 구현 방식은 파일 복사든 링크든 가능하지만, 사용자 관점에서는 "바로 열어볼 수 있는 대표본 모음"이면 충분하다.

## 6. 생성 규칙

### YBM

- `YBM-1과`는 1과 기본어휘 CSV 전체를 사용한다.
- `YBM-3과`는 3과 기본어휘 CSV를 사용하되, source 해석은 `lesson3_passage_csv.csv`의 `item_no=01` 본문 기준으로 둔다.
- `lesson3_passage_csv.csv` 안의 `item_no=FR`는 이번 범위에서 제외한다.
- 현재 spot check 기준으로 `동대전고2_YBM박영어I_3과_기본어휘.csv`에는 `FR` 전용 표지어가 명확히 보이지 않으므로 raw CSV 재사용을 우선 허용한다.
- 단, 구현에는 `FR 제외 검증 단계`를 반드시 둔다.
- 검증 통과 조건은 아래 둘 다 만족하는 경우로 고정한다.
  - `lesson3_passage_csv.csv`에 `item_no=01`과 `item_no=FR`가 모두 존재한다.
  - `동대전고2_YBM박영어I_3과_기본어휘.csv`의 `word`와 `sentence_text` 어디에도 `seam`, `seams`, `Magnus`, `sweet spot`가 나타나지 않는다.
- 검증 실패 시 `YBM-3과` 생성은 건너뛰지 않고 전체 작업을 `fail fast`로 중단한다.

즉, YBM은 실제 생성 입력으로는 `기본어휘 CSV`를 사용하고, 지문 메타데이터 및 범위 정합성 확인에는 본문 구조 CSV를 사용한다.

### 올림포스

- 범위 판별은 `extracted_01_03.json`, `extracted_05_07.json`, `extracted_09_11.json`의 `source_unit + item_no` 조합을 기준으로 한다.
- 지문 제목 및 원문 연결은 해당 `unitXX_YY.json`에서 가져온다.
- 지문별 시험지는 해당 지문의 `words`만 사용해 생성한다.
- 지정된 `source_unit + item_no`가 원천 `unitXX_YY.json`에서 하나라도 확인되지 않으면 경고 후 계속하지 않고 전체 작업을 `fail fast`로 중단한다.

즉, 올림포스는 `범위용 추출 JSON`으로 시험범위를 고정하고, `unitXX_YY.json`으로 지문별 실제 생성 입력을 확보하는 2층 구조로 간다.

## 7. 메모 파일 계약

상위 폴더에는 최소 두 개의 메모 파일을 둔다.

### `시험범위.md`

포함 내용:

- 시험명
- 작성일
- YBM 범위
- 올림포스 범위
- `YBM 3과는 FR 제외` 규칙
- 생성 폴더 목록

### `README.md`

포함 내용:

- 이 폴더의 목적
- 폴더 읽는 법
- `대표/`, `writing/`, `relations/` 의미
- 재생성 기준 source 절대경로
- 외부 dependency가 `Lexie`이며 repo에 vendor되지 않는다는 점
- source mismatch 시 중단한다는 운영 규칙

## 8. 권장 접근안과 채택 이유

검토한 접근은 세 가지다.

1. 필요한 4종만 직접 생성
2. 기존 grouped CLI 전체 묶음을 지문마다 생성
3. 전체 묶음을 생성하고 대표본만 따로 모음

채택안은 `3번`이다.

이유는 아래와 같다.

- 기존 CLI 산출 계약을 그대로 재사용할 수 있어 가장 안전하다.
- 다른 에이전트가 재생성할 때 규칙이 단순하다.
- 사용자는 `대표/`만 보면 되므로 파일 수 부담을 줄일 수 있다.
- 나중에 혼합 관계어 또는 정답지를 다시 써야 할 때 재생성 없이 바로 접근할 수 있다.

## 9. 비목표

이번 설계에서 하지 않는 일은 아래와 같다.

- 여러 지문을 합친 `중간고사 통합 단일 시험지` 생성
- 본문 기반 새 단어 추출 로직 재작성
- YBM 기본어휘를 다시 본문 문장 기준으로 분해하는 정제 작업
- 새로운 시험 유형 추가
- GUI 또는 웹 대시보드 제공

## 10. 위험과 대응

### 위험 1. 올림포스 범위는 추출 JSON과 원천 JSON이 서로 어긋날 수 있다

대응:

- 범위 판별은 `extracted_*`를 우선 기준으로 삼고, 실제 생성 전에 `source_unit/item_no` 존재 여부를 검증한다.

### 위험 2. YBM 3과는 FR 포함 여부를 나중에 다시 헷갈릴 수 있다

대응:

- spec, `시험범위.md`, 생성 로그 모두에 `FR 제외`를 명시한다.

### 위험 3. 지문별 전체 묶음 생성은 파일 수가 많다

대응:

- `대표/` 폴더를 운영상 기본 진입점으로 둔다.

## 11. 승인 기준

이 설계는 아래가 만족되면 구현 계획 단계로 넘어간다.

- 시험범위가 파일로 고정된다.
- YBM과 올림포스의 source-of-truth가 명시된다.
- 출력 단위가 `교재 > 과/강 > 지문`으로 고정된다.
- `대표/ + writing/ + relations/` 구조가 고정된다.
- `YBM 3과 FR 제외` 규칙이 명시된다.
