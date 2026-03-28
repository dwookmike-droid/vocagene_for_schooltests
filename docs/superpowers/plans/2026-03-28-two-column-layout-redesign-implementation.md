# Two-Column Layout Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `standard / relations` 시험지를 2단으로, `writing practice`를 2단으로, `writing test`를 1단으로 재설계해 학생 UX와 인쇄 효율을 동시에 개선한다.

**Architecture:** 기존 renderer와 builder는 유지하고, HTML renderer의 레이아웃 규칙과 테스트 계약만 재정의한다. 시험지 계열은 공통 2단 골격을 공유하고, 쓰기 시트는 practice/test 모드별로 서로 다른 column behavior를 가진다.

**Tech Stack:** Python 3.9+, `unittest`, 기존 HTML string renderer, local PDF regeneration scripts

---

### Task 1: Standard Exam 2단 계약 고정

**Files:**
- Modify: `tests/test_html_renderer.py`
- Modify: `src/vocab_test_generator/render/html/exam_paper.py`

- [ ] **Step 1: Write the failing test**

`tests/test_html_renderer.py`에 아래 기대치를 추가한다.

- `standard / relations` 본문 2단 grid
- section header는 전체 폭
- question block은 column 내부 분리 방지
- 객관식은 세로 리스트 유지
- 긴 문항 fallback용 class hook 존재

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_html_renderer.HtmlRendererTestCase.test_render_exam_html_freezes_title_counts_and_print_css -v
```

Expected:

- FAIL
- 기존 `grid-template-columns: 1fr;` 등 1단 계약과 충돌

- [ ] **Step 3: Write minimal implementation**

`src/vocab_test_generator/render/html/exam_paper.py`에서 아래를 구현한다.

- `.exam-layout` 또는 동등 역할의 2단 grid 추가
- `.section`은 전체 폭, `.question-list`는 2단 본문
- 긴 prompt / choice 문항용 full-width fallback class 추가
- print에서 column gap, break-inside 규칙 명시

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_html_renderer -v
```

Expected:

- PASS

- [ ] **Step 5: Commit**

```bash
git add tests/test_html_renderer.py src/vocab_test_generator/render/html/exam_paper.py
git commit -m "feat: redesign standard exam layout to two columns"
```

### Task 2: Relations Exam 2단 리듬 정렬

**Files:**
- Modify: `tests/test_html_renderer.py`
- Modify: `src/vocab_test_generator/render/html/exam_paper.py`

- [ ] **Step 1: Write the failing test**

relations 관련 assertion을 추가한다.

- `word_to_synonym`, `word_to_antonym`, `synonym_choice`, `antonym_choice`가 2단 골격을 공유
- mixed 객관식도 세로 리스트 유지
- section numbering과 전체 폭 헤더 유지

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_html_renderer.HtmlRendererTestCase.test_render_exam_html_numbers_sections_in_display_order -v
```

Expected:

- FAIL

- [ ] **Step 3: Write minimal implementation**

`src/vocab_test_generator/render/html/exam_paper.py`에서 relations 계열 prompt, choice, answer line spacing을 standard와 같은 2단 리듬으로 정리한다.

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_html_renderer -v
```

Expected:

- PASS

- [ ] **Step 5: Commit**

```bash
git add tests/test_html_renderer.py src/vocab_test_generator/render/html/exam_paper.py
git commit -m "feat: align relations exam layout with two-column system"
```

### Task 3: Writing Practice 2단 / Writing Test 1단 계약 고정

**Files:**
- Modify: `tests/test_writing_renderer.py`
- Modify: `src/vocab_test_generator/render/html/writing_sheet.py`

- [ ] **Step 1: Write the failing test**

`tests/test_writing_renderer.py`에 아래를 추가한다.

- `sheet--practice`는 2단 유지
- `sheet--test`는 1단 고정
- practice hint box는 compact
- test answer line은 더 긴 1단 폭 사용

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_writing_renderer -v
```

Expected:

- FAIL

- [ ] **Step 3: Write minimal implementation**

`src/vocab_test_generator/render/html/writing_sheet.py`에서 아래를 구현한다.

- practice용 2단 grid와 compact hint card
- test용 1단 grid와 expanded answer line
- item spacing, numbering, relation fallback 정리

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_writing_renderer -v
```

Expected:

- PASS

- [ ] **Step 5: Commit**

```bash
git add tests/test_writing_renderer.py src/vocab_test_generator/render/html/writing_sheet.py
git commit -m "feat: split writing practice and test layouts"
```

### Task 4: Preview Output 재생성

**Files:**
- Modify: `tools/reapply_output_templates.py`
- Modify: `tools/rebuild_output_pdfs.py`
- Verify: `output/2026-03-28-template-v2-preview/`

- [ ] **Step 1: Verify regeneration scripts still target current renderer outputs**

`tools/reapply_output_templates.py`와 `tools/rebuild_output_pdfs.py`가 새 레이아웃 결과를 그대로 재생성할 수 있는지 점검한다.

- [ ] **Step 2: Run preview regeneration**

Run:

```bash
PYTHONPATH=src python3 tools/reapply_output_templates.py
```

Expected:

- HTML output sets regenerated without error

- [ ] **Step 3: Rebuild preview PDFs**

Run:

```bash
PYTHONPATH=src python3 tools/rebuild_output_pdfs.py
```

Expected:

- PDFs regenerated successfully

- [ ] **Step 4: Verify representative outputs**

Check:

- `output/2026-03-28-template-v2-preview/standard/student_test.html`
- `output/2026-03-28-template-v2-preview/relations/synonym_test.html`
- `output/2026-03-28-template-v2-preview/writing/english_writing_practice.html`
- `output/2026-03-28-template-v2-preview/writing/english_writing_test.html`

- [ ] **Step 5: Commit**

```bash
git add tools/reapply_output_templates.py tools/rebuild_output_pdfs.py output/2026-03-28-template-v2-preview output/PDFs
git commit -m "chore: regenerate outputs for two-column layout redesign"
```

### Task 5: 문서 및 최종 회귀 검증

**Files:**
- Modify: `README.md`
- Modify: `docs/2026-03-28-two-column-layout-redesign-spec.md`
- Verify: `tests/`

- [ ] **Step 1: Update docs if implementation details changed**

README 또는 spec의 텍스트가 실제 layout lock과 다르면 맞춘다.

- [ ] **Step 2: Run full regression**

Run:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py'
```

Expected:

- All tests PASS

- [ ] **Step 3: Spot-check one real auto-generated output**

Run:

```bash
tmp_dir=$(mktemp -d) && mkdir -p "$tmp_dir/input/inbox" && cat > "$tmp_dir/input/inbox/lesson.txt" <<'EOF'
[Lesson 3]
[1~4]
1. win (이기다)
2. lose (지다)
3. draw (비기다)
4. play (경기하다)
EOF
PYTHONPATH=src python3 -m vocab_test_generator.cli watch "$tmp_dir/input" --once --no-pdf --output-root "$tmp_dir/output"
```

Expected:

- `output/<date>-auto/lesson/standard/student_test.html` generated
- layout classes and columns match new design

- [ ] **Step 4: Commit**

```bash
git add README.md docs/2026-03-28-two-column-layout-redesign-spec.md
git commit -m "docs: align product docs with two-column redesign"
```
