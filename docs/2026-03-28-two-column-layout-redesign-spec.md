# Two-Column Assessment Layout Redesign Spec

## Goal

학생용 단어시험지 레이아웃을 `읽기 속도`, `필기 안정성`, `학습효과`, `인쇄 효율` 기준으로 다시 정의한다.

이번 개편의 기준은 아래다.

- `standard / relations`: 2단
- `writing practice`: 2단
- `writing test`: 1단

핵심 원칙은 심미성보다 `학생이 실제 시험장에서 덜 헤매고 더 빨리 풀 수 있는 문서`를 만드는 것이다.

## Product Decision Lock

이 문서는 아래 결정을 고정한다.

- 시험지는 브로슈어형 문서가 아니라 `교실 시험 운영 문서`로 설계한다.
- 2단은 페이지 수 절감 목적이 아니라 `짧은 문제의 시선 처리 효율`을 높이기 위한 장치로 쓴다.
- 쓰기 실전지는 페이지 수보다 `답안 작성 안정성`을 우선한다.
- 연습지와 실전지는 같은 톤을 공유해도 정보 구조는 다르게 간다.

## Student UX Model

학생이 실제로 겪는 흐름은 아래다.

1. 시험지를 받는다.
2. 어디부터 봐야 하는지 2초 안에 이해한다.
3. 문제를 위에서 아래로 빠르게 스캔한다.
4. 시선 이동을 최소화한 상태에서 즉시 답을 적는다.
5. 페이지를 넘길 때 리듬이 끊기지 않는다.
6. 긴장 상태에서도 답란과 문제 번호를 놓치지 않는다.

레이아웃은 이 여섯 단계의 마찰을 줄이는 방향으로 결정한다.

## Core Layout Strategy

### A. Standard Exam

목표:

- 빠른 스캔
- 짧은 정지 시간
- 최소 시선 점프
- 안정적 필기

전략:

- 페이지 본문 2단
- 각 단은 문제 번호가 위에서 아래로 자연스럽게 이어지도록 구성
- 섹션은 가능하면 단을 넘기지 않고 단 내부에서 끝내거나, 반드시 새 단/새 페이지에서 시작
- 객관식은 카드형 금지, 줄형 선택지 사용
- 답란은 문제 바로 아래 배치

권장 구조:

- 헤더 1회
- 섹션 헤더는 가로 전체 폭 사용
- 섹션 본문은 2단 grid
- 문항은 `번호 + prompt + answer/choices`

### B. Relations Exam

목표:

- 관계어 인식 속도 향상
- 의미 혼동 감소
- 문제 유형 전환 피로 최소화

전략:

- standard와 같은 2단 골격 사용
- 동의어/반의어/혼합은 제목만 다르고 본문 레이아웃 리듬은 동일하게 유지
- mixed의 객관식 선택지도 세로 리스트 고정
- 문제 라벨은 시각적으로 더 작게, prompt는 더 강하게

### C. Writing Practice

목표:

- 반복 노출량 확보
- 힌트 기반 회상 강화
- 페이지 효율 유지

전략:

- 2단 유지
- 힌트 박스는 작고 규칙적인 크기
- 정답선은 너무 길지 않게, 단 폭 안에서 일정하게 유지
- 연습지는 `많이 보게 하는 것`이 목적이므로 약간의 고밀도 허용

### D. Writing Test

목표:

- 실제 시험과 가장 유사한 쓰기 행동
- 답안 작성 실수 감소
- 손글씨 공간 확보

전략:

- 1단 고정
- 문제 간 세로 리듬 유지
- 답란을 충분히 길게 제공
- 힌트 완전 제거
- 한 페이지당 문항 수보다 `스트레스 없는 응답 행동`을 우선

## Layout Blueprint

### Global Page Spec

- Paper: A4
- Print margin: 10mm to 12mm
- Content width: full printable area
- Header height: compact
- Decorative background: 없음
- Shadow: 없음
- 색 의존 정보 전달: 금지

### Column Spec

#### Standard / Relations

- 본문 2단
- column gap: 8mm to 10mm
- 각 단 너비는 문제 + 답란 + 객관식 4지선다를 무리 없이 담을 정도
- 문항 block은 column 내부에서 쪼개지지 않음
- 너무 긴 문항은 전체 폭 사용 fallback 허용

#### Writing Practice

- 본문 2단
- relation hint는 단 폭에 맞춰 2칸 또는 1칸 fallback
- 단 내부 문항 높이를 일정하게 유지

#### Writing Test

- 본문 1단
- 답란 길이 우선
- 긴 단어도 손으로 적기 편한 폭 유지

## Typography System

### Priority

- 장식적 개성보다 시험장 가독성 우선
- 숫자, 영단어, 한글 뜻이 한 페이지 안에서 동시에 안정적으로 보여야 함

### Locked Scale

- Title: 20px to 22px
- Section title: 14px to 16px
- Meta label: 10px to 11px
- Prompt: 13.5px to 15px
- Choice text: 12.5px to 14px
- Hint text: 10px to 11px
- Number label: 10px to 11px

### Weight

- Title: 700
- Section title: 700
- Prompt: 600
- Choice/hint/body: 400 to 500

### Line Height

- Prompt: 1.3 to 1.4
- Choice list: 1.3 to 1.35
- Hint box: 1.25 to 1.35

## Spacing Rules

### Exam

- section top spacing: 10px to 14px
- question gap: 4px to 7px
- question padding bottom: 6px to 8px
- choice gap: 2px to 4px

### Writing

- item gap: 6px to 8px
- relation hint gap: 3px to 4px
- answer line top gap: 4px to 6px

## Answer Interaction Rules

### Written Answer

- 답란은 `문항 바로 아래`
- 학생이 어디에 써야 하는지 즉시 이해되어야 함
- 밑줄은 지나치게 길지 않게, 문제 단 폭에 맞춤
- 번호와 답란 사이 빈 공간은 최소화

### Multiple Choice

- 보기 방향은 항상 세로
- A/B/C/D는 같은 폭의 인지 단위로 보이게 정렬
- 보기 전체를 박스로 감싸지 않음
- 정답 탐색은 `위 -> 아래` 흐름 유지

## Cognitive Load Rules

레이아웃은 아래를 줄여야 한다.

- 좌우 점프
- 과도한 빈 공간
- 과도한 장식
- 문제와 답란의 분리
- 라벨과 실제 정보의 시각적 충돌

아래는 늘려야 한다.

- 번호 식별성
- 문제 시작점의 명확성
- 답안 작성 위치의 명확성
- 섹션 전환의 예측 가능성

## Learning Effect Rules

### Standard / Relations

- 문제는 빠른 회상 중심
- 시각적 잡음 제거로 retrieval speed를 높임
- 동일한 문제 rhythm 유지로 working memory 낭비 감소

### Writing Practice

- 힌트는 기억을 대체하는 게 아니라 회상 cue 역할만 해야 함
- hint 영역은 작고 안정적이어야 함
- 정답은 학생이 `따라 쓰는 대상`처럼 보여야 함

### Writing Test

- 시험 환경과 최대한 유사
- 힌트 없음
- 시트 리듬이 느리고 안정적이어야 함

## Visual Language

### Tone

- 중립적
- 신뢰감
- 시험 운영 문서다운 단정함

### Avoid

- gradient
- shadow
- 카드형 보기
- 과한 테두리 장식
- 브랜딩 과시형 색상

### Use

- 검정/짙은 회색 텍스트
- 연한 회색 구분선
- 아주 제한적인 톤 차이

## Per-Template Acceptance Criteria

### Standard / Relations

- 한 페이지에서 좌우 2단이 명확히 읽힌다.
- 문항 번호를 찾는 데 시선이 흔들리지 않는다.
- 객관식 보기 스캔이 세로 방향으로 안정적이다.
- 답란 위치가 즉시 이해된다.
- 기존 1단 대비 페이지 수가 줄어든다.

### Writing Practice

- 힌트와 답란이 충돌하지 않는다.
- 2단이어도 답안 작성 흐름이 깨지지 않는다.
- 같은 페이지 내 반복 노출량이 높다.

### Writing Test

- 1단에서 문제 -> 답란 흐름이 가장 안정적이다.
- 손글씨 작성 공간이 충분하다.
- 시험지다운 긴장감과 질서가 있다.

## Implementation Targets

### Standard / Relations

- `section` 헤더는 전체 폭
- `question-list`는 2단 옵션 지원
- 긴 객관식 prompt는 전체 폭 fallback
- `choices`는 세로 리스트 고정

### Writing Practice

- `sheet--practice`는 2단 유지
- hint box를 더 작고 조밀하게 재배치
- answer line과 hint의 우선순위 분리

### Writing Test

- `sheet--test`는 1단 고정
- answer line 길이 확대
- item block 높이 재조정

## Final Recommendation

최종 권장안은 아래다.

- `standard`: 2단
- `relations`: 2단
- `writing practice`: 2단
- `writing test`: 1단

이 조합이 현재 기준에서 가장 균형이 좋다.

- 시험지는 더 빨라진다.
- 연습지는 더 효율적이 된다.
- 실전 쓰기지는 더 안정적이 된다.

즉, `페이지 효율`과 `학생 경험` 사이의 균형점이 가장 좋다.
