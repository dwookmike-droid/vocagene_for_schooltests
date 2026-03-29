# Multi-Format Output Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** grouped CLI와 auto-ingest가 모든 출력물에 대해 구조형 `html / md` 세트를 저장하고, PDF 흐름은 같은 basename 계약을 유지하도록 확장한다.

**Architecture:** build command가 직접 `html`만 쓰지 않고, export 계층에 전달할 rendered artifact 목록을 만든다. markdown은 HTML에서 역변환하지 않고 exam/writing domain object에서 직접 렌더링하며, export는 html/md 번들을 atomic write 하고 auto-ingest PDF 후처리는 이 basename 계약을 따라간다.

**Tech Stack:** Python 3.9+, `unittest`, existing domain/builders/renderers, local `node`-based Puppeteer PDF tool

---

### Task 1: Export 계층을 멀티 포맷 아티팩트 번들로 확장

**Files:**
- Modify: `tests/test_render_export.py`
- Create: `src/vocab_test_generator/render/artifacts.py`
- Modify: `src/vocab_test_generator/render/export.py`
- Modify: `src/vocab_test_generator/render/__init__.py`

- [ ] **Step 1: Write the failing test**

`tests/test_render_export.py`에 아래 기대치를 추가한다.

- `RenderedArtifact("student_test", html="...", markdown="...")`와 `RenderedArtifact("answer_sheet", ...)`를 넘기면
- `student_test.html`, `student_test.md`, `answer_sheet.html`, `answer_sheet.md`가 함께 생성된다.
- 도중 replace 실패 시 `.html`과 `.md` 모두 원본으로 rollback 된다.

예상 테스트 골격:

```python
def test_write_artifact_bundle_writes_html_and_markdown_atomically(self) -> None:
    artifacts = [
        RenderedArtifact(basename="student_test", html="<h1>Student</h1>", markdown="# Student\n"),
        RenderedArtifact(basename="answer_sheet", html="<h1>Answers</h1>", markdown="# Answers\n"),
    ]
    write_artifact_bundle(output_dir, artifacts)
    self.assertTrue((output_dir / "student_test.html").exists())
    self.assertTrue((output_dir / "student_test.md").exists())
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_render_export.RenderExportTestCase -v
```

Expected:

- FAIL
- `RenderedArtifact` 또는 `write_artifact_bundle` 미정의

- [ ] **Step 3: Write minimal implementation**

아래를 구현한다.

- `src/vocab_test_generator/render/artifacts.py`
  - `RenderedArtifact` dataclass
  - `basename`, `html`, `markdown`, `kind` 필드
- `src/vocab_test_generator/render/export.py`
  - 기존 atomic stage/rollback 로직을 재사용하는 `write_artifact_bundle`
  - artifact 하나당 `.html`과 `.md`를 같은 staging root에 함께 기록
  - 기존 `write_html_bundle`는 compatibility wrapper로 유지하거나 내부에서 artifact path writer를 재사용
- `src/vocab_test_generator/render/__init__.py`
  - 새 export surface를 노출

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_render_export.RenderExportTestCase -v
```

Expected:

- PASS

- [ ] **Step 5: Commit**

```bash
git add tests/test_render_export.py src/vocab_test_generator/render/artifacts.py src/vocab_test_generator/render/export.py src/vocab_test_generator/render/__init__.py
git commit -m "feat: add multi-format artifact bundle export"
```

### Task 2: Standard 시험지와 정답지 markdown renderer 추가

**Files:**
- Modify: `tests/test_html_renderer.py`
- Create: `src/vocab_test_generator/render/markdown/__init__.py`
- Create: `src/vocab_test_generator/render/markdown/exam_paper.py`
- Create: `src/vocab_test_generator/render/markdown/answer_key.py`
- Modify: `src/vocab_test_generator/application/commands/build_standard_exam.py`

- [ ] **Step 1: Write the failing test**

`tests/test_html_renderer.py`에 markdown 계약 테스트를 추가한다.

- standard 시험 markdown이 제목, `document_kind`, section 순서, question 번호, question type, choice 순서를 보존한다.
- answer markdown이 제목, `document_kind`, 정답 row 번호, prompt, answer를 보존한다.
- standard build command가 `.html`뿐 아니라 `.md`도 같이 만든다.

예상 테스트 골격:

```python
def test_render_exam_markdown_freezes_sections_and_question_structure(self) -> None:
    markdown = render_exam_paper_markdown(document)
    self.assertIn("# Contract 시험지", markdown)
    self.assertIn("- document_kind: exam_paper", markdown)
    self.assertIn("## Section 1 | 영어를 보고 뜻 쓰기", markdown)
    self.assertIn("- type: multiple_choice", markdown)
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_html_renderer.HtmlRendererTestCase -v
```

Expected:

- FAIL
- markdown renderer import 또는 `.md` output assertion 실패

- [ ] **Step 3: Write minimal implementation**

아래를 구현한다.

- `src/vocab_test_generator/render/markdown/exam_paper.py`
  - `render_exam_paper_markdown(document: ExamPaper | ExamDocument) -> str`
  - section title, question type, prompt, choices, answer line marker 포함
- `src/vocab_test_generator/render/markdown/answer_key.py`
  - `render_answer_key_markdown(document: AnswerKey | ExamDocument) -> str`
  - answer row 중심 markdown 생성
- `src/vocab_test_generator/render/markdown/__init__.py`
  - public renderer export
- `src/vocab_test_generator/application/commands/build_standard_exam.py`
  - `RenderedArtifact` 목록으로 standard build를 저장하도록 전환
  - `student_test`와 `answer_sheet`에 대해 basename 기준 `.html` + `.md` 동시 저장

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_html_renderer tests.integration.test_cli_output_contracts.CanonicalGroupedCliOutputContractsTestCase.test_grouped_build_exam_standard_matches_current_output_contract -v
```

Expected:

- PASS
- standard output dir에 `student_test.md`, `answer_sheet.md` 추가 생성

- [ ] **Step 5: Commit**

```bash
git add tests/test_html_renderer.py src/vocab_test_generator/render/markdown/__init__.py src/vocab_test_generator/render/markdown/exam_paper.py src/vocab_test_generator/render/markdown/answer_key.py src/vocab_test_generator/application/commands/build_standard_exam.py
git add src/vocab_test_generator/render/artifacts.py src/vocab_test_generator/render/export.py
git commit -m "feat: add markdown outputs for standard exam artifacts"
```

### Task 3: Relations 시험 전 출력물에 markdown 계약 적용

**Files:**
- Modify: `tests/integration/test_cli_output_contracts.py`
- Modify: `tests/test_html_renderer.py`
- Modify: `src/vocab_test_generator/application/commands/build_relations_exam.py`
- Modify: `src/vocab_test_generator/render/markdown/exam_paper.py`
- Modify: `src/vocab_test_generator/render/markdown/answer_key.py`

- [ ] **Step 1: Write the failing test**

relations 계약 assertion을 추가한다.

- 6개 html output 각각에 대응하는 6개 md output 생성
- `word_to_synonym`, `word_to_antonym`, `synonym_choice`, `antonym_choice`가 markdown에 type으로 보존
- mixed choice의 보기 순서가 markdown에도 유지

예상 assertion:

```python
self.assertEqual(
    sorted(path.name for path in output_dir.glob("*.md")),
    [
        "antonym_answers.md",
        "antonym_test.md",
        "mixed_relations_answers.md",
        "mixed_relations_test.md",
        "synonym_answers.md",
        "synonym_test.md",
    ],
)
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.integration.test_cli_output_contracts.CanonicalGroupedCliOutputContractsTestCase.test_grouped_build_exam_relations_matches_current_output_contract tests.test_html_renderer.HtmlRendererTestCase.test_render_exam_html_numbers_sections_in_display_order -v
```

Expected:

- FAIL
- `.md` files missing 또는 relations markdown content missing

- [ ] **Step 3: Write minimal implementation**

아래를 구현한다.

- `src/vocab_test_generator/application/commands/build_relations_exam.py`
  - 6개 rendered artifact를 basename 기준으로 생성
- markdown renderer
  - relations question type labels와 mixed choices를 그대로 markdown으로 출력
  - answer key markdown에서도 relations 정답 행을 그대로 보존

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.integration.test_cli_output_contracts.CanonicalGroupedCliOutputContractsTestCase.test_grouped_build_exam_relations_matches_current_output_contract tests.test_html_renderer -v
```

Expected:

- PASS

- [ ] **Step 5: Commit**

```bash
git add tests/integration/test_cli_output_contracts.py tests/test_html_renderer.py src/vocab_test_generator/application/commands/build_relations_exam.py src/vocab_test_generator/render/markdown/exam_paper.py src/vocab_test_generator/render/markdown/answer_key.py
git commit -m "feat: add markdown outputs for relations exams"
```

### Task 4: Writing sheet 출력물에 markdown renderer 적용

**Files:**
- Modify: `tests/test_writing_renderer.py`
- Modify: `tests/integration/test_cli_output_contracts.py`
- Create: `src/vocab_test_generator/render/markdown/writing_sheet.py`
- Modify: `src/vocab_test_generator/writing_renderer.py`

- [ ] **Step 1: Write the failing test**

`tests/test_writing_renderer.py`와 integration contract에 아래를 추가한다.

- writing build가 4개 `.html`과 4개 `.md`를 함께 생성
- practice markdown에 `mode: practice`, hint row, prompt/answer labels가 포함
- test markdown에 `mode: test`, hint 없음, answer line marker 포함
- `english_writing_practice.md`, `english_writing_test.md` 등 basename 규약 유지

예상 테스트 골격:

```python
def test_write_writing_sheet_set_creates_four_html_and_four_markdown_files(self) -> None:
    write_writing_sheet_set(entries, "Test", output_dir)
    self.assertTrue((output_dir / "english_writing_practice.md").exists())
    self.assertTrue((output_dir / "english_writing_test.md").exists())
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_writing_renderer tests.integration.test_cli_output_contracts.CanonicalGroupedCliOutputContractsTestCase.test_grouped_build_worksheet_writing_contract -v
```

Expected:

- FAIL
- `.md` files missing 또는 mode/direction assertions 실패

- [ ] **Step 3: Write minimal implementation**

아래를 구현한다.

- `src/vocab_test_generator/render/markdown/writing_sheet.py`
  - writing practice/test용 구조형 markdown renderer
  - `mode`, `prompt_label`, `answer_label`, `item_no`, `prompt`, `hint`, `answer_line` 포함
- `src/vocab_test_generator/writing_renderer.py`
  - document.output_name basename을 이용해 html/md artifact 목록 생성 후 export 호출

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_writing_renderer tests.integration.test_cli_output_contracts.CanonicalGroupedCliOutputContractsTestCase.test_grouped_build_worksheet_writing_contract -v
```

Expected:

- PASS

- [ ] **Step 5: Commit**

```bash
git add tests/test_writing_renderer.py tests/integration/test_cli_output_contracts.py src/vocab_test_generator/render/markdown/writing_sheet.py src/vocab_test_generator/writing_renderer.py
git commit -m "feat: add markdown outputs for writing worksheets"
```

### Task 5: CLI 계약, auto-ingest, PDF basename 검증 마무리

**Files:**
- Modify: `tests/integration/test_cli_output_contracts.py`
- Modify: `tests/integration/test_cli_pipeline.py`
- Modify: `src/vocab_test_generator/automation/auto_ingest.py`
- Modify: `README.md`
- Modify: `docs/2026-03-28-lexie-batch-and-pdf-status.md`

- [ ] **Step 1: Write the failing test**

아래 계약 테스트를 추가한다.

- watch `--once --no-pdf`가 auto output 내부에 html/md 세트를 남긴다.
- PDF 활성화 helper가 html basename 기준으로 `output_root/PDFs/.../*.pdf`를 만든다.
- README가 build output을 `html + md`로 설명한다.

예상 assertion:

```python
self.assertTrue((auto_dirs[0] / "lesson" / "standard" / "student_test.md").exists())
self.assertTrue((auto_dirs[0] / "lesson" / "writing" / "english_writing_test.md").exists())
```

- [ ] **Step 2: Run test to verify it fails**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.integration.test_cli_pipeline.LegacyCliCompatibilitySmokeTestCase.test_watch_once_processes_inbox_file tests.integration.test_cli_pipeline.DocumentationContractTestCase -v
```

Expected:

- FAIL
- `.md` outputs missing 또는 docs assertions 실패

- [ ] **Step 3: Write minimal implementation**

아래를 구현한다.

- `src/vocab_test_generator/automation/auto_ingest.py`
  - html/md 산출은 build command가 처리하도록 유지
  - PDF renderer는 `.html`만 스캔하되 basename 유지 계약 검증에 맞게 동작 확인
- `README.md`
  - build output examples에 `.md` 추가
  - auto-ingest output summary에 html/md/pdf 규약 반영
- `docs/2026-03-28-lexie-batch-and-pdf-status.md`
  - next step을 완료 상태 또는 실제 구현 상태에 맞게 갱신

- [ ] **Step 4: Run test to verify it passes**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.integration.test_cli_output_contracts tests.integration.test_cli_pipeline -v
```

Expected:

- PASS

- [ ] **Step 5: Commit**

```bash
git add tests/integration/test_cli_output_contracts.py tests/integration/test_cli_pipeline.py src/vocab_test_generator/automation/auto_ingest.py README.md docs/2026-03-28-lexie-batch-and-pdf-status.md
git commit -m "feat: wire markdown outputs into cli and auto-ingest flows"
```

### Task 6: 전체 회귀와 실제 생성 스모크 검증

**Files:**
- Verify: `tests/`
- Verify: temporary output under `/tmp`

- [ ] **Step 1: Run full regression**

Run:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py'
```

Expected:

- All tests PASS

- [ ] **Step 2: Run one real CLI build smoke**

Run:

```bash
tmp_dir=$(mktemp -d) && PYTHONPATH=src python3 -m vocab_test_generator.cli build exam standard data/samples/vocab/ybm_lesson3_vocab.csv "$tmp_dir/standard" --title "Smoke Standard"
```

Expected:

- `student_test.html`
- `student_test.md`
- `answer_sheet.html`
- `answer_sheet.md`

- [ ] **Step 3: Run one watch smoke**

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

- auto output 생성
- standard/writing 하위에 `.html`과 `.md` 동시 생성

- [ ] **Step 4: Spot-check generated markdown**

Check:

- `student_test.md`에 `document_kind`, `Section`, `Question` 구조 존재
- `english_writing_test.md`에 `mode: test`와 `answer_line: true` 존재

- [ ] **Step 5: Commit**

```bash
git add -A
git commit -m "test: verify multi-format output workflow"
```
