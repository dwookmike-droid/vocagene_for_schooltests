# Commercial Template Product Spec

## 1. Product Thesis

이 제품은 단순한 "시험지 HTML 출력기"가 아니라, 중고등 영어 단어 평가 운영을 위한 `print-first assessment document system`이어야 한다.

핵심 가치는 세 가지다.

- 교사/학원이 시험지를 만드는 시간을 줄인다.
- 학생이 실제 시험장에서 더 빨리 읽고 더 안정적으로 쓸 수 있게 만든다.
- 결과물이 "AI가 만든 문서"가 아니라 "현장에서 바로 복사해 배포할 수 있는 상용 인쇄물"처럼 보여야 한다.

제품 레벨에서의 정의는 아래와 같다.

- 입력: 정규화된 단어 데이터
- 출력: 평가용 시험지, 정답지, 훈련지, PDF
- 기준: 미감보다 읽기 속도, 필기 안정성, 인쇄 효율, 운영 일관성

## 2. Market Position

### 2.1 시장 문제

현재 시장의 주요 도구들은 대체로 네 가지 축에 몰려 있다.

- 디자인 템플릿 중심: Canva
- 인터랙티브/게임형 활동 중심: Wordwall, Quizizz
- PDF를 디지털 활동으로 바꾸는 전환 도구: TeacherMade
- 범용 AI worksheet generator: Chalkie, TuroBot, Sheetworks, Revision Genie, wsgen 등

이들은 공통적으로 "만들기 쉽다"는 가치에는 강하지만, `중고등 단어시험지의 인쇄 UX`에 특화되어 있지 않다.

우리 제품이 들어갈 시장 틈은 아래다.

- `영어 단어시험`처럼 반복 빈도가 높고
- `A4 인쇄 품질`이 핵심이며
- `교실/학원 운영 속도`가 중요한
- `국문+영문 혼합 시험지`가 필요한
- `시험/훈련/정답지`를 한 세트로 통제해야 하는 현장

### 2.2 시장 기회

시장에 이미 수요가 있다는 신호는 충분하다.

- Wordwall은 2026년 3월 기준 1억 개가 넘는 리소스와 수천만 개의 활동을 강조하며, printables를 핵심 가치로 내세운다.
- Quizizz는 2025년 문서/PDF 기반 AI assessment 생성 기능을 적극 확장했다.
- Canva는 worksheet를 별도 제작 카테고리로 제공하고, 인쇄용 PDF를 강조한다.
- TeacherMade는 PDF 문서를 과제로 전환하는 흐름을 전면에 내세운다.
- 범용 AI worksheet SaaS들이 빠르게 증가하고 있다.

해석:

- 교사용 문서 생성 수요는 이미 크다.
- "worksheet/assessment generator"는 시장 카테고리로 성립했다.
- 그러나 시험지 인쇄 UX 최적화는 아직 대체로 약하다.

따라서 이 제품은 `AI worksheet generator`와 경쟁하기보다, `exam-ops grade printable assessment system`으로 포지셔닝해야 한다.

## 3. Target Segments

### 3.1 Primary Segment

- 내신 대비 영어를 운영하는 학원 원장/실무 강사
- 주당 반복 시험을 제작하는 중고등 영어 교사
- 단어/관계어/쓰기 시험을 루틴하게 배포하는 운영자

### 3.2 Secondary Segment

- 과외/소규모 스터디 운영자
- 학교 보충 자료 제작자
- 교재 기반 복습지 제작 실무자

### 3.3 Enterprise-Like Segment

- 학원 브랜드 본부
- 다수 캠퍼스에서 통일된 시험지 포맷이 필요한 조직

## 4. Jobs To Be Done

### 4.1 Functional Jobs

- 교재/CSV 기반 단어 데이터를 시험지로 바꾼다.
- 기본 시험, 관계어 시험, 쓰기 훈련지를 빠르게 만든다.
- PDF로 바로 인쇄 가능한 결과물을 얻는다.
- 브랜드별, 학년별, 목적별로 템플릿을 바꾼다.

### 4.2 Emotional Jobs

- 교사는 "급하게 만든 시험지"처럼 보이지 않기를 원한다.
- 학생은 문제를 보자마자 구조를 이해하고 싶어 한다.
- 운영자는 인쇄 후 레이아웃 사고가 나지 않는 안정감을 원한다.

### 4.3 Social Jobs

- 학원은 시험지가 곧 브랜드 품질처럼 보이길 원한다.
- 교사는 동료/원장/학부모 앞에서 문서 완성도를 보여줘야 한다.

## 5. Product Principles

### Principle 1. Print-First

화면 미리보기는 보조다. 정답은 종이에 출력됐을 때의 품질이다.

### Principle 2. Student Throughput Over Decoration

학생이 더 빨리 읽고 더 적게 헤매고 더 안정적으로 쓰는 것이 장식보다 우선이다.

### Principle 3. Assessment And Practice Must Diverge

시험지와 훈련지는 같은 브랜드 톤을 공유할 수는 있어도, 정보 구조는 분리되어야 한다.

### Principle 4. Density Is A Feature

정보 밀도는 "적을수록 좋다"가 아니라 "목적에 맞게 최적화되어야 한다"가 맞다.

### Principle 5. Deterministic Output

같은 입력과 옵션이면 같은 결과가 나와야 한다. 인쇄 운영은 예측 가능성이 중요하다.

## 6. Template System Vision

제품의 핵심은 단일 템플릿이 아니라 `template system`이다.

시스템은 아래 구조를 가져야 한다.

- Document family
  - Standard exam
  - Relations exam
  - Writing worksheet
  - Answer key
- Mode
  - Classroom test
  - Intensive drill
  - Brand showcase
  - High-density cram mode
- Theme token set
  - Typography
  - Spacing
  - Rule thickness
  - Answer line behavior
  - Section style
  - Print margins

이렇게 해야 "브랜드 미감"과 "학생 UX"를 동시에 제어할 수 있다.

## 7. Core Product Differentiation

### 7.1 What We Must Beat

- Canva보다 교실 실전성이 높아야 한다.
- Wordwall보다 인쇄 시험지 완성도가 높아야 한다.
- Quizizz보다 종이 시험 운영 적합성이 높아야 한다.
- 범용 AI worksheet generator보다 "검수 없이 바로 복사 가능한 출력물"에 가까워야 한다.

### 7.2 Defensible Differentiators

- 한국 영어 내신 단어시험 특화
- 국문/영문 혼합 인쇄 UX 최적화
- 시험/정답/훈련지 통합 세트 출력
- print-first layout engine
- academy operations friendly naming and bundling
- high-density but readable assessment layout library

## 8. Current Product Diagnosis

현재 템플릿은 상용 디자인 문서처럼 보이지만, 시험 운영 문서로는 비효율이 있다.

- 제목/섹션/문항 타이포가 큼
- 장식성 배경/그림자/카드형 선택지가 인쇄 품질을 방해
- 필기 공간이 행동 공간으로 설계되지 않음
- 쓰기 훈련지 정보량이 지나치게 큼
- 시험지와 훈련지의 UX 언어가 충분히 분리되지 않음
- `@page` 기반의 print 규칙이 약함

실제 샘플 지표:

- standard 30문항 샘플이 7페이지
- synonym 시험 샘플이 5페이지
- writing test 샘플이 38페이지

이는 상용 제품 기준으로 `정보 밀도와 목적 적합성이 맞지 않다`는 강한 신호다.

## 9. Commercial Grade Template Architecture

### 9.1 Product Families

#### A. Test Sheet Family

목표:

- 빠른 시선 스캔
- 낮은 장식
- 높은 필기 안정성
- 짧은 판단 시간

구성:

- standard exam
- relations exam
- compact exam variant

#### B. Practice Sheet Family

목표:

- 반복 노출
- 힌트 활용
- 자가 점검
- 긴 분량 처리

구성:

- guided practice
- semi-guided practice
- exam simulation practice

#### C. Answer Key Family

목표:

- 빠른 검토
- 채점 효율
- 교사용 압축 보기

구성:

- standard answer key
- compact 2-column answer key
- marking view

## 10. Layout Specifications

### 10.1 Global Print Spec

- Page size: A4
- Default print margin: 10mm to 12mm
- No decorative background in print mode
- No box shadow in print mode
- No color dependency for meaning
- Explicit `@page` rules required
- Page-break control required at section and item-group levels

### 10.2 Typography Spec

#### Exam Body

- Primary font class: print-safe sans-serif
- Title: 22-24px
- Section title: 16-18px
- Metadata: 11-12px
- Question prompt: 14-16px
- Choice text: 13-14px
- Answer key table text: 11.5-12.5px

#### Practice Body

- Prompt: 13.5-15px
- Hint text: 10.5-11.5px
- Answer line text area: 14-16px

#### Line Height

- Title: 1.15-1.2
- Section title: 1.2-1.25
- Question prompt: 1.3-1.4
- Choice text: 1.35-1.45
- Hint text: 1.3-1.4

### 10.3 Spacing Spec

#### Exam

- Page padding: 14-18mm equivalent
- Header bottom spacing: compact
- Section gap: 10-14px visual separation max
- Item vertical rhythm: 6-10px internal spacing
- No card-style block gap feeling

#### Practice

- Slightly looser than exam, but still dense
- Hints must not exceed 35% of item visual weight

### 10.4 Answer Space Spec

#### Korean Meaning Writing

- Wider baseline
- Slightly taller handwriting zone
- Multi-character stability prioritized

#### English Word Writing

- Longer line length
- Slightly tighter vertical height than Korean
- Spelling visibility prioritized

#### Longer Phrases

- Optional double-line mode if answer exceeds threshold

## 11. Document-Level UX Requirements

### 11.1 Standard Exam

Must:

- Keep a stable top-to-bottom solving rhythm
- Minimize section ceremony
- Make answer lines visually predictable
- Avoid app-like boxes and cards

Should:

- Offer compact mode for academy high-volume printing
- Support school mode with slightly looser spacing

### 11.2 Relations Exam

Must:

- Distinguish relation type with labels, not decoration
- Reduce label noise
- Keep prompt and response area visually tight

Should:

- Support mixed relation mode with stronger inline cues

### 11.3 Writing Worksheet

Must:

- Separate practice and test modes clearly
- Reduce per-item information overload
- Control the visual weight of synonym/antonym hints

Should:

- Offer `1-column readable`, `2-column balanced`, `high-density cram` variants

### 11.4 Answer Key

Must:

- Fit dense review workflows
- Use smaller type and tighter table rhythm
- Avoid oversized row height

Should:

- Support 2-column compact answer list
- Support teacher annotation margin mode

## 12. Template Modes

### Mode A. Classroom Test

- Default commercial mode
- Neutral sans-serif
- Minimal color
- Medium density
- High reliability

### Mode B. Academy Intensive

- Higher density
- Reduced header
- Narrower spacing
- More items per page

### Mode C. Guided Practice

- More hint visibility
- Clear prompt/answer separation
- More forgiving spacing

### Mode D. Brand Premium

- Slightly richer visual tone
- Still print-safe
- Suitable for parent-facing or marketing-facing materials

## 13. Operational Features Required For Market Leadership

상용 제품으로 팔리려면 템플릿만 좋아서는 부족하다. 운영 기능이 붙어야 한다.

### 13.1 Batch Consistency

- 같은 날 생성한 세트가 같은 디자인 규칙을 공유해야 함
- title, metadata, naming, output bundle 일관성 보장

### 13.2 Preview Confidence

- HTML preview와 PDF 결과 차이가 작아야 함
- print overflow detection 필요

### 13.3 Template Presets

- 학원 preset
- 학교 시험 preset
- 훈련지 preset
- compact preset

### 13.4 Output Bundles

- Student pack
- Teacher pack
- Practice pack
- PDF bundle zip

## 14. Quality Standards

### 14.1 Non-Negotiable Standards

- A4 인쇄 시 레이아웃 깨짐 없음
- 페이지 overflow 없음
- orphan/widow style break 최소화
- 답안선 잘림 없음
- 흑백 프린터에서도 정보 손실 없음

### 14.2 Readability Standards

- 문제 번호 식별 1초 이하
- 섹션 전환 이해 2초 이하
- 답안 작성 위치 판단 즉시 가능
- 객관식 시선 점프 최소화

### 14.3 Commercial Acceptance Standards

- 교사가 수정 없이 바로 출력 가능
- 학생이 별도 설명 없이 사용 가능
- 정답지 채점 속도가 현재보다 개선

## 15. Metrics

### 15.1 Product Metrics

- 시험지 30문항 기준 페이지 수
- 문항당 평균 세로 점유율
- PDF 재생성률
- 템플릿 preset 사용 비율

### 15.2 UX Metrics

- 학생 풀이 시간
- 학생 시트당 빈칸 누락률
- 교사 수정 요청 빈도
- 인쇄 후 재작업률

### 15.3 Commercial Metrics

- 첫 PDF 생성까지 시간
- 반복 사용률
- 템플릿별 재구매/잔존율
- 기관별 preset adoption

## 16. Pricing Logic

상용 제품으로 팔기 위해서는 아래 구조가 적합하다.

- Solo teacher/tutor plan
  - 월 구독
  - 기본 template preset
  - 월 생성량 제한
- Academy plan
  - 다수 클래스/캠퍼스
  - brand preset
  - batch generation
  - shared template governance
- Enterprise/content team plan
  - multi-campus template control
  - approval workflow
  - template lock and audit

고객이 돈을 내는 이유는 생성 AI 자체가 아니라 다음이다.

- 현장 적합성
- 출력 품질
- 시간 절약
- 브랜드 일관성
- 실패 없는 PDF

## 17. Go-To-Market Narrative

제품 메시지는 아래처럼 잡아야 한다.

### Wrong Positioning

- AI로 예쁜 시험지를 만들어 드립니다
- 누구나 쉽게 만드는 워크시트

### Correct Positioning

- 학원/학교에서 바로 복사해 배포할 수 있는 영어 단어시험지 시스템
- 학생이 더 빨리 읽고 더 안정적으로 쓸 수 있게 설계된 print-first assessment templates
- 교재 데이터를 넣으면 시험지, 정답지, 훈련지가 운영 가능한 수준으로 바로 나오는 도구

## 18. Recommended V1 Commercial Release

V1에서 반드시 팔리는 패키지는 아래다.

### Package 1. Standard Exam Suite

- standard exam
- answer key
- compact answer key

### Package 2. Relations Exam Suite

- synonym
- antonym
- mixed relations
- answer sheets

### Package 3. Writing Suite

- guided writing
- test writing
- compact cram writing

### Package 4. Presets

- school clean
- academy dense
- premium brand

## 19. Template Blueprint

### 19.1 Standard Exam Blueprint

문서 목적:

- 20-40문항 단어시험
- 교실/학원 실전 배포
- 빠른 판독과 필기

기본 구조:

- Header
  - 시험명
  - 총 문항 수
  - 이름 / 학급 / 번호 / 점수 중 preset 기반 2-4개 표시
- Section block
  - 섹션 번호
  - 섹션 방식 한 줄 설명
  - 섹션 문항 수
- Question rows
  - 번호
  - prompt
  - answer area 또는 choice list
- Footer
  - 기본적으로 제거
  - 필요한 경우만 짧은 감독 지시문 허용

레이아웃 원칙:

- 문항은 카드가 아니라 `행(row)`처럼 느껴져야 함
- 섹션은 존재해야 하지만 리듬을 끊으면 안 됨
- 한 페이지 내 정보량이 충분해야 함
- 배경이 아니라 rule과 정렬로 구조를 보여야 함

### 19.2 Relations Exam Blueprint

문서 목적:

- 동의어/반의어/혼합 관계어 평가
- relation type이 즉시 인지되어야 함

기본 구조:

- Header는 standard exam과 동일
- Section label은 relation type을 짧게 설명
- 문항은 prompt 중심
- relation cue는 섹션 수준에서 설명하고, 문항 내 반복 라벨은 최소화

레이아웃 원칙:

- `동의어 시험`, `반의어 시험`, `혼합 시험`은 시각 언어를 달리하기보다 구조를 통일
- 용어 라벨은 작고 단단하게
- label noise를 줄이고 본문 밀도를 높임

### 19.3 Writing Worksheet Blueprint

문서 목적:

- 반복 연습
- 실전 대비
- 장문 분량 대응

모드 분리:

- Guided Practice
  - prompt + 힌트 + faint answer 가능
- Semi-Guided
  - prompt + 제한적 힌트
- Test Simulation
  - prompt + answer line 중심
  - 힌트 최소화
- Cram Dense
  - 페이지 수 최소화
  - 고밀도 반복 훈련

레이아웃 원칙:

- 연습형과 실전형의 시각 구조를 명확히 분리
- 동일한 문항 묶음에서 prompt, hint, answer의 우선순위가 항상 예측 가능해야 함
- 긴 분량에서 심리적 피로를 줄이기 위해 페이지당 시각 리듬이 일정해야 함

### 19.4 Answer Key Blueprint

문서 목적:

- 빠른 채점
- 교사용 검토
- 높은 정보 밀도

모드:

- Standard review
- Compact 2-column
- Teacher marking margin

레이아웃 원칙:

- 표는 허용하되 여백은 최소
- 글자보다 빈칸이 더 크면 실패
- 행 높이는 정답의 평균 길이에 맞춰 최적화

## 20. Exact Design Tokens

### 20.1 Typography Tokens

- `title-xl`: 24px / 1.15 / 700
- `title-lg`: 18px / 1.2 / 700
- `title-md`: 15px / 1.25 / 700
- `body-lg`: 15px / 1.35 / 600
- `body-md`: 14px / 1.35 / 500
- `body-sm`: 12px / 1.35 / 500
- `meta-xs`: 11px / 1.25 / 500
- `hint-xs`: 10.5px / 1.3 / 500

### 20.2 Spacing Tokens

- `page-pad-y`: 14mm
- `page-pad-x`: 12mm
- `header-gap`: 8px
- `section-gap`: 12px
- `section-pad-top`: 8px
- `item-gap-tight`: 4px
- `item-gap-base`: 6px
- `item-gap-loose`: 8px
- `list-gap`: 2px

### 20.3 Rule Tokens

- `rule-strong`: 1.4px solid
- `rule-base`: 1px solid
- `rule-soft`: 0.6px solid
- `rule-dashed`: 사용 금지

### 20.4 Color Tokens

Print-first 모드에서는 아래만 허용한다.

- `ink-primary`: #111111
- `ink-secondary`: #444444
- `ink-muted`: #666666
- `line-primary`: #222222
- `line-soft`: #b9b9b9
- `fill-soft`: #f3f3f3

금지:

- warm gradient
- ornamental paper tint
- shadow-dependent depth
- low-contrast beige hierarchy

### 20.5 Font Strategy

- 시험지 본문: sans-serif 우선
- 제목: same-family bold 또는 neutral companion family
- 훈련지 가이드 텍스트: same sans family
- serif theme는 `premium brand`에서만 옵션으로 허용

## 21. Per-Document Quantitative Targets

### 21.1 Standard Exam

- 30문항 기본 시험
  - 목표: 3-4페이지
  - 상한: 5페이지
  - 현재: 7페이지
- 20문항 compact preset
  - 목표: 2-3페이지
- 40문항 academy dense
  - 목표: 4-5페이지

### 21.2 Relations Exam

- 30문항 synonym/antonym
  - 목표: 2-3페이지
  - 상한: 4페이지
  - 현재 샘플: 5페이지

### 21.3 Writing Worksheet

- 149문항 guided practice
  - 목표: 12-18페이지
  - 현재: 38페이지 수준은 실패
- 149문항 test simulation
  - 목표: 10-15페이지
- cram dense mode
  - 목표: 8-12페이지

### 21.4 Answer Key

- 30문항 정답지
  - 목표: 1페이지
- 60문항 정답지
  - 목표: 1-2페이지

## 22. Component Specifications

### 22.1 Header Component

필수 필드:

- title
- total count
- student info fields

규칙:

- 시험지 header 높이는 전체 페이지 높이의 12%를 넘지 않아야 함
- title block은 좌측 정렬
- metadata는 우측 정렬
- field line은 label + baseline or underbar 방식
- decorative eyebrow는 기본 off

### 22.2 Section Header Component

구성:

- section index
- short label
- item count

규칙:

- section title은 1줄 우선
- 설명 문장은 최대 1줄
- section 구분은 색이 아니라 선과 간격으로 해결
- section block 높이는 문항 1개 높이의 2배를 넘지 않음

### 22.3 Question Row Component

구성:

- question no
- prompt
- response area

규칙:

- number column은 폭 고정
- prompt는 답안보다 먼저 읽히되 시각 무게가 과하지 않아야 함
- row break-inside avoid
- row padding은 compact default

### 22.4 Answer Line Component

종류:

- `line-short`
- `line-medium`
- `line-long`
- `line-double`

규칙:

- 영어 쓰기와 한글 쓰기를 별도 preset으로 분리
- 한글 답은 vertical zone을 더 확보
- line 길이는 문항 유형과 평균 답 길이로 결정
- line 앞뒤 불필요한 vertical gap 금지

### 22.5 Choice List Component

구성:

- label
- text

규칙:

- 배경 카드 금지
- checkbox/radio 스타일 금지
- 2열은 dense preset에서만 허용
- default는 1열 vertical list
- 보기 간 간격은 좁게
- 텍스트 줄바꿈 시 들여쓰기 정렬 필요

### 22.6 Hint Component

훈련지 전용:

- hint text는 body보다 항상 한 단계 작아야 함
- hint box는 fill보다 border-light 또는 inline text 우선
- 동의어/반의어는 주정보가 아니라 보조정보로 보이게 해야 함

### 22.7 Answer Key Table Component

규칙:

- row padding 축소
- head row는 compact
- 3열 기본
- dense mode에서는 2-column table grouping 허용

## 23. Preset Matrix

### 23.1 School Clean

- 목적: 학교 시험
- 폰트: neutral sans
- 밀도: medium
- 장식: 거의 없음
- 객체감: 낮음
- 정답지: compact

### 23.2 Academy Dense

- 목적: 학원 반복 운영
- 폰트: neutral sans
- 밀도: high
- 헤더: 축소
- section ceremony: 최소
- answer key: high-density

### 23.3 Guided Practice

- 목적: 복습/숙제
- 힌트: 적극 노출
- 문항당 높이: medium
- answer visibility: optional faint answer

### 23.4 Premium Brand

- 목적: 브랜드 완성도 강조
- 장식: 제한적으로 허용
- 단, print-first 제약 유지
- parent-facing 배포 자료에서만 권장

## 24. Configuration Schema Requirements

템플릿 시스템은 아래와 같은 논리 옵션을 가져야 한다.

- document_family
- preset
- density_level
- student_info_fields
- page_margin_mode
- answer_line_mode
- choice_layout_mode
- hint_visibility_mode
- section_style_mode
- answer_key_mode

필수 원칙:

- 모든 옵션은 deterministic 해야 함
- preset이 token set을 override하되, print safety rule은 override 불가

## 25. PDF And Print Reliability Rules

### 25.1 Mandatory Print Rules

- `@page size A4`
- `@page margin explicit`
- background off in print
- shadow off in print
- color is optional, not required
- widow/orphan-like split 최소화

### 25.2 PDF QA Rules

- 생성 후 overflow detection
- empty page detection
- answer line clipping detection
- section heading isolation detection
- file size sanity check

### 25.3 Failure Conditions

아래 중 하나면 상용등급 실패다.

- 30문항 시험지가 6페이지 이상
- 한 페이지에서 header가 과도하게 큼
- 답란이 잘려 보이거나 손글씨 공간이 부족
- 객관식 시선 흐름이 좌우로 과하게 튐
- 훈련지에서 hint가 answer보다 더 눈에 띔
- 흑백 출력 시 계층이 무너짐

## 26. UX Acceptance Checklist

### Student Checklist

- 3초 안에 문서 구조를 이해할 수 있는가
- 1초 안에 다음에 어디에 써야 하는지 보이는가
- 페이지를 넘겨도 리듬이 유지되는가
- 글씨를 쓰기에 충분히 안정적인가

### Teacher Checklist

- 감독 설명이 거의 필요 없는가
- 채점할 때 정답지가 빠르게 읽히는가
- 바로 복사/출력해도 불안하지 않은가

### Operator Checklist

- preset만 바꿔도 문서 성격이 달라지는가
- PDF 결과가 브라우저 미리보기와 충분히 일치하는가
- 대량 생성 시 품질 편차가 없는가

## 27. Product Decision Lock

아래는 결정 사항으로 잠근다.

- 시험지 본문은 sans-serif 계열 중심으로 간다.
- 시험지와 훈련지는 동일 템플릿이 아니라 family 분리로 간다.
- print-first rules는 aesthetic override보다 우선한다.
- dense mode는 옵션이지 기본값이 아니다.
- answer line은 문항 유형별로 분화한다.
- choice card 스타일은 기본 제품에서 제거한다.
- decorative background는 premium mode 외 기본 금지다.

## 28. Immediate Next Spec

다음 실행 단위는 아래 세 가지다.

- standard exam v2 spec
- relations exam v2 spec
- writing worksheet v2 spec

각 spec은 아래를 반드시 포함해야 한다.

- before / after page target
- exact CSS token map
- component tree
- print overflow strategy
- acceptance screenshots or PDF checkpoints

## 29. Implementation Priority

### Phase 1. Print-First Redesign

- typography downsize
- spacing compression
- print rules and pagination
- answer line redesign

### Phase 2. Family Separation

- exam vs practice template divergence
- compact answer key
- writing modes

### Phase 3. Productization

- preset system
- bundle export
- PDF QA

### Phase 4. Commercial Layer

- brand configuration
- batch presets
- packaging and pricing integration

## 30. Final Product Decision

이 제품은 `예쁜 템플릿 엔진`으로 가면 시장에서 쉽게 대체된다.

반대로 아래 정체성을 유지하면 시장성이 생긴다.

- assessment operations product
- print-first document system
- Korean/academy-oriented vocabulary assessment specialist
- high-density, high-trust, high-repeat workflow tool

한 줄로 요약하면 이렇다.

> 이 제품은 "문서를 생성하는 도구"가 아니라, "학원과 학교가 반복적으로 판매 가능한 품질의 시험 운영물을 찍어내는 시스템"이어야 한다.

## Sources

- GOV.UK accessibility assessment guidance: https://www.gov.uk/government/consultations/consultation-on-designing-and-developing-accessible-assessments/guidance-on-designing-and-developing-accessible-assessments
- W3C WCAG visual presentation: https://www.w3.org/WAI/WCAG21/Understanding/visual-presentation
- W3C WCAG text spacing: https://www.w3.org/WAI/WCAG21/Understanding/text-spacing
- ONS accessible text formatting: https://service-manual.ons.gov.uk/brand-guidelines/typography/accessible-text-formatting
- Disability Gateway print and digital document guidance: https://www.disabilitygateway.gov.au/ads/strategy/good-practice-guidelines/print-digital-document
- Wordwall product page: https://wordwall.net/
- Wordwall features: https://wordwall.net/en-us/features
- Quizizz AI assessment generation: https://support.quizizz.com/hc/en-us/articles/21615394077337-Quizizz-AI-Create-Assessments-from-Documents-Images-More
- Canva worksheet maker: https://www.canva.com/create/worksheets/
- TeacherMade digital worksheets: https://teachermade.com/digital-worksheets/
- Chalkie worksheet generator: https://chalkie.ai/ai-worksheet-generator
- Revision Genie worksheet generator: https://www.revisiongenie.com/worksheet-generator
- TuroBot worksheet generator: https://shop.turobot.io/
- Sheetworks: https://sheetworks.ai/
- Serif vs sans serif reading research: https://pubmed.ncbi.nlm.nih.gov/35661978/
- Older readability comparison study: https://pubmed.ncbi.nlm.nih.gov/16099015/
