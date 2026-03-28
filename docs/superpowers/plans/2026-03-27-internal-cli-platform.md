# Internal CLI Platform Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Restructure the project into a small internal CLI platform that supports preprocessing plus three first-class output families: standard exams, relation exams, and writing worksheets.

**Architecture:** Keep preprocessing and generation as separate command families, move orchestration out of the top-level CLI, and split content building from HTML file writing. Standard and relation outputs share exam-oriented domain/build/render paths, while writing remains a separate worksheet output family under the same application and CLI structure.

**Tech Stack:** Python 3.9+, `argparse`, `unittest`, filesystem-based HTML generation

**Compatibility Policy:** The grouped `ingest/build` commands are the canonical interface for this release. Existing top-level commands such as `raw-to-review`, `csv-dir-to-vocab`, `vocab-to-html`, `vocab-to-relations-html`, and `vocab-to-writing-html` remain supported as compatibility shims for this release only, and should receive smoke coverage but not primary documentation emphasis.

---

## File Structure Map

### Existing files to keep and adapt

- `src/vocab_test_generator/parser.py`
  Raw text parsing logic for `raw-to-review`.
- `src/vocab_test_generator/csv_ingest.py`
  CSV directory merge and gap detection logic for preprocessing.
- `src/vocab_test_generator/vocab_load.py`
  Normalized vocab CSV loading logic to move under ingest responsibilities.
- `src/vocab_test_generator/exam_generator.py`
  Standard exam builder logic to move under `builders/exams/standard.py`.
- `src/vocab_test_generator/relations_exam_generator.py`
  Relation exam builder logic to move under `builders/exams/relations.py`.
- `src/vocab_test_generator/html_renderer.py`
  Exam/answer rendering logic to split under `render/html/`.
- `src/vocab_test_generator/writing_renderer.py`
  Writing worksheet generation and file output logic to split into builder + renderer.
- `src/vocab_test_generator/models.py`
  Shared data structures to split into domain-focused modules.

### New files to create

- `src/vocab_test_generator/cli/__init__.py`
- `src/vocab_test_generator/cli/main.py`
- `src/vocab_test_generator/cli/argparse_app.py`
- `src/vocab_test_generator/application/__init__.py`
- `src/vocab_test_generator/application/options.py`
- `src/vocab_test_generator/application/commands/__init__.py`
- `src/vocab_test_generator/application/commands/raw_to_review.py`
- `src/vocab_test_generator/application/commands/csv_dir_to_vocab.py`
- `src/vocab_test_generator/application/commands/build_standard_exam.py`
- `src/vocab_test_generator/application/commands/build_relations_exam.py`
- `src/vocab_test_generator/application/commands/build_writing_set.py`
- `src/vocab_test_generator/domain/__init__.py`
- `src/vocab_test_generator/domain/review.py`
- `src/vocab_test_generator/domain/vocab.py`
- `src/vocab_test_generator/domain/exam.py`
  Canonical exam output models. This task must land explicit `ExamPaper`, `ExamSection`, `ExamItem`, and `AnswerKey` types.
- `src/vocab_test_generator/domain/worksheet.py`
  Canonical worksheet output models. This task must land explicit `WritingSheetDocument` and `WritingSheetSet` types.
- `src/vocab_test_generator/ingest/__init__.py`
- `src/vocab_test_generator/ingest/raw_text_parser.py`
- `src/vocab_test_generator/ingest/csv_directory_loader.py`
- `src/vocab_test_generator/ingest/normalized_csv_loader.py`
- `src/vocab_test_generator/builders/__init__.py`
- `src/vocab_test_generator/builders/exams/__init__.py`
- `src/vocab_test_generator/builders/exams/standard.py`
- `src/vocab_test_generator/builders/exams/relations.py`
- `src/vocab_test_generator/builders/worksheets/__init__.py`
- `src/vocab_test_generator/builders/worksheets/writing.py`
- `src/vocab_test_generator/render/__init__.py`
- `src/vocab_test_generator/render/export.py`
- `src/vocab_test_generator/render/html/__init__.py`
- `src/vocab_test_generator/render/html/exam_paper.py`
- `src/vocab_test_generator/render/html/answer_key.py`
- `src/vocab_test_generator/render/html/writing_sheet.py`
- `tests/__init__.py`
- `tests/integration/__init__.py`
- `tests/fixtures/README.md`
- `tests/integration/test_cli_pipeline.py`
- `tests/integration/test_cli_output_contracts.py`

### Existing tests to modify or relocate logically

- `tests/test_parser.py`
- `tests/test_csv_ingest.py`
- `tests/test_vocab_load.py`
- `tests/test_exam_generator.py`
- `tests/test_relations_exam_generator.py`
- `tests/test_html_renderer.py`
- `tests/test_writing_renderer.py`

### Existing files to delete during migration

- `src/vocab_test_generator/cli.py`
  Delete once `src/vocab_test_generator/cli/` becomes the public CLI package.

---

### Task 1: Freeze Output Contracts and Fix the Default Test Entry Point

**Files:**
- Create: `tests/__init__.py`
- Create: `tests/integration/__init__.py`
- Create: `tests/fixtures/README.md`
- Create: `tests/integration/test_cli_pipeline.py`
- Create: `tests/integration/test_cli_output_contracts.py`
- Modify: `tests/test_exam_generator.py`
- Modify: `tests/test_relations_exam_generator.py`
- Modify: `tests/test_html_renderer.py`
- Modify: `tests/test_writing_renderer.py`
- Modify: `README.md`

- [ ] **Step 1: Write the first failing grouped-CLI integration test**

```python
import unittest


class CliPipelineTestCase(unittest.TestCase):
    def test_grouped_ingest_command_contract(self) -> None:
        self.fail("grouped ingest CLI not implemented yet")
```

- [ ] **Step 2: Run discovery to verify the new integration package is discoverable and the new test fails cleanly**

Run: `PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py' -v`

Expected: FAIL because the new grouped CLI test is red, but not `Ran 0 tests`.

- [ ] **Step 3: Create the minimal test package scaffolding**

```python
# tests/__init__.py
# tests/integration/__init__.py
```

and add a fixture policy note in `tests/fixtures/README.md` describing:

- tiny synthetic fixtures
- canonical real vocab fixture
- pathological edge-case fixtures

- [ ] **Step 4: Add failing CLI output contract tests for all in-scope command families**

Cover:

- `raw-to-review`
- `csv-dir-to-vocab`
- `vocab-to-html`
- `vocab-to-relations-html`
- `vocab-to-writing-html`

Check:

- exit code
- expected filenames
- title
- section order
- question numbering
- section counts
- answer or choice regions
- print CSS presence in generated HTML
- failure on insufficient input for standard/relations
- no partial output file on failure

Add explicit preprocessing cases for:

- unparsable raw lines preserved in review CSV
- gap detection warning without `--fail-on-gap`
- hard failure with `--fail-on-gap`
- missing input path failure
- required-column failure in CSV preprocessing

Freeze output contracts against the canonical grouped commands, not just legacy shims:

- `vocab-review ingest raw-to-review`
- `vocab-review ingest csv-dir-to-vocab`
- `vocab-review build exam standard`
- `vocab-review build exam relations`
- `vocab-review build worksheet writing`

Legacy `vocab-to-*` commands remain supported as compatibility shims for this release and should receive a small smoke-test set only.

- [ ] **Step 5: Run the targeted integration tests and confirm they fail for the expected missing contracts**

Run: `PYTHONPATH=src python3 -m unittest tests.integration.test_cli_pipeline tests.integration.test_cli_output_contracts -v`

Expected: FAIL with missing tests/contracts before implementation.

- [ ] **Step 6: Update the README test command and fixture guidance**

Document this exact command as the blessed default:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py'
```

- [ ] **Step 7: Run the full current suite to establish the baseline before refactor**

Run: `PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py' -v`

Expected: FAIL only in the newly added contract/integration tests, while the pre-existing unit tests continue to pass. Do not treat this step as a blocker; it is the red phase for the new contracts.

- [ ] **Step 8: Commit**

```bash
git add tests/__init__.py tests/integration/__init__.py tests/fixtures/README.md tests/integration/test_cli_pipeline.py tests/integration/test_cli_output_contracts.py tests/test_exam_generator.py tests/test_relations_exam_generator.py tests/test_html_renderer.py tests/test_writing_renderer.py README.md
git commit -m "test: freeze CLI and output contracts"
```

### Task 2: Split Domain and Ingest Modules Without Changing Behavior

**Files:**
- Create: `src/vocab_test_generator/domain/__init__.py`
- Create: `src/vocab_test_generator/domain/review.py`
- Create: `src/vocab_test_generator/domain/vocab.py`
- Create: `src/vocab_test_generator/domain/exam.py`
- Create: `src/vocab_test_generator/domain/worksheet.py`
- Create: `src/vocab_test_generator/ingest/__init__.py`
- Create: `src/vocab_test_generator/ingest/raw_text_parser.py`
- Create: `src/vocab_test_generator/ingest/csv_directory_loader.py`
- Create: `src/vocab_test_generator/ingest/normalized_csv_loader.py`
- Modify: `src/vocab_test_generator/models.py`
- Modify: `src/vocab_test_generator/parser.py`
- Modify: `src/vocab_test_generator/csv_ingest.py`
- Modify: `src/vocab_test_generator/vocab_load.py`
- Test: `tests/test_parser.py`
- Test: `tests/test_csv_ingest.py`
- Test: `tests/test_vocab_load.py`
- Test: `tests/integration/test_cli_pipeline.py`

- [ ] **Step 1: Write a failing parser import-path test for the new ingest/domain boundary**

```python
from vocab_test_generator.ingest.raw_text_parser import parse_raw_text_to_review_rows
from vocab_test_generator.domain.review import ReviewRow
```

Add a test that asserts the new import paths work and return `ReviewRow` objects.

- [ ] **Step 2: Run the parser test to verify it fails**

Run: `PYTHONPATH=src python3 -m unittest tests.test_parser.ParserTestCase -v`

Expected: FAIL because the new modules do not exist yet.

- [ ] **Step 3: Move review/vocab/exam dataclasses into domain modules with compatibility re-exports**

Use `models.py` as a temporary compatibility shim:

```python
from .domain.review import ReviewRow, ParsedItemLine, SectionContext
from .domain.vocab import VocabEntry
from .domain.exam import ExamPaper, ExamSection, ExamItem, AnswerKey
from .domain.worksheet import WritingSheetSet
```

Also add compatibility aliases if needed so legacy builders can keep working while the refactor lands incrementally.

Add a red test in this task that imports and instantiates `WritingSheetDocument` and `WritingSheetSet` from `vocab_test_generator.domain.worksheet` so the worksheet output boundary exists before Task 5.

- [ ] **Step 4: Move parser/load helpers under ingest modules with compatibility wrappers**

Keep old module imports working temporarily by forwarding calls.

- [ ] **Step 5: Add a failing schema-validation test for normalized vocab CSV**

Cover:

- all 8 required columns must exist
- `item_no`, `word`, `meaning_ko`, `source_file` require non-empty values
- `synonym`, `antonym`, `example_en`, and `example_ko` may be blank without failing validation
- build commands fail before generation when schema validation fails

Use fixtures with missing `source_file` and missing required columns.

Assign coverage explicitly:

- unit-level validation tests in the normalized vocab loader path
- legacy-command or direct loader-path checks that already exist in the current surface
- concrete unit test file: `tests/test_vocab_load.py`

Grouped CLI schema-validation failure assertions for `build exam standard`, `build exam relations`, and `build worksheet writing` belong to Task 3 after the grouped CLI exists.

- [ ] **Step 6: Implement schema validation in the normalized vocab loading path**

Expose one validation path that all build commands share before generation begins.

- [ ] **Step 7: Run parser, CSV ingest, and schema-validation tests to verify the behavior still matches**

Run: `PYTHONPATH=src python3 -m unittest tests.test_parser tests.test_csv_ingest tests.test_vocab_load -v`

Expected: PASS. Do not include `tests.integration.test_cli_pipeline` in this task; grouped CLI assertions stay red until Task 3.

- [ ] **Step 8: Commit**

```bash
git add src/vocab_test_generator/domain src/vocab_test_generator/ingest src/vocab_test_generator/models.py src/vocab_test_generator/parser.py src/vocab_test_generator/csv_ingest.py src/vocab_test_generator/vocab_load.py tests/test_parser.py tests/test_csv_ingest.py tests/test_vocab_load.py
git commit -m "refactor: split domain and ingest modules"
```

### Task 3: Introduce Application Commands and a Thin CLI

**Files:**
- Create: `src/vocab_test_generator/cli/__init__.py`
- Create: `src/vocab_test_generator/cli/main.py`
- Create: `src/vocab_test_generator/cli/argparse_app.py`
- Create: `src/vocab_test_generator/cli/__main__.py`
- Create: `src/vocab_test_generator/application/__init__.py`
- Create: `src/vocab_test_generator/application/options.py`
- Create: `src/vocab_test_generator/application/commands/__init__.py`
- Create: `src/vocab_test_generator/application/commands/raw_to_review.py`
- Create: `src/vocab_test_generator/application/commands/csv_dir_to_vocab.py`
- Create: `src/vocab_test_generator/application/commands/build_standard_exam.py`
- Create: `src/vocab_test_generator/application/commands/build_relations_exam.py`
- Create: `src/vocab_test_generator/application/commands/build_writing_set.py`
- Delete: `src/vocab_test_generator/cli.py`
- Modify: `pyproject.toml`
- Test: `tests/integration/test_cli_pipeline.py`
- Test: `tests/integration/test_cli_output_contracts.py`

- [ ] **Step 1: Write a failing CLI routing test for the new command layout**

Add tests that call the entrypoint and assert the canonical grouped commands work:

- `ingest raw-to-review`
- `ingest csv-dir-to-vocab`
- `build exam standard --seed 7`
- `build exam relations`
- `build worksheet writing`

Add separate compatibility assertions for legacy commands only if they are intentionally kept during migration:

- `raw-to-review`
- `csv-dir-to-vocab`
- `vocab-to-html`
- `vocab-to-relations-html`
- `vocab-to-writing-html`

The grouped standard exam command contract must explicitly test:

- default seed `7`
- user override via `--seed <int>`

Add grouped CLI failure-path tests for invalid normalized CSV on:

- `build exam standard`
- `build exam relations`
- `build worksheet writing`

Each must assert:

- non-zero exit code
- no output files created

- [ ] **Step 2: Run the CLI integration tests to verify they fail**

Run: `PYTHONPATH=src python3 -m unittest tests.integration.test_cli_pipeline -v`

Expected: FAIL because the new CLI package and command handlers do not exist.

- [ ] **Step 3: Create `application.commands` handlers that encapsulate one use case each**

Each command module should expose one function like:

```python
def run(args) -> int:
    ...
```

No `argparse` construction inside command modules.

- [ ] **Step 4: Create the new CLI package and delegate parsing/dispatch through it**

`src/vocab_test_generator/cli/main.py` should expose `main() -> int`.

`src/vocab_test_generator/cli/__main__.py` should make `python3 -m vocab_test_generator.cli ...` work after `cli` becomes a package:

```python
from .main import main

raise SystemExit(main())
```

`src/vocab_test_generator/cli/__init__.py` should expose the package-level public surface:

```python
from .main import main
```

- [ ] **Step 5: Keep current legacy commands working while adding the grouped command family**

The grouped `ingest/build` commands are the canonical interface by the end of this task. Legacy top-level subcommands remain supported as compatibility shims for this release, but they should not be the primary tested or documented surface.

- [ ] **Step 6: Update `pyproject.toml` entry point if needed**

Keep the package script stable, but point it at the new CLI module explicitly, for example:

```toml
[project.scripts]
vocab-review = "vocab_test_generator.cli:main"
```

Delete `src/vocab_test_generator/cli.py` in this task so `vocab_test_generator.cli` resolves unambiguously to the package.

- [ ] **Step 7: Run the CLI integration tests and full suite**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.integration.test_cli_pipeline tests.integration.test_cli_output_contracts -v
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py' -v
```

Expected: PASS

- [ ] **Step 8: Commit**

```bash
git add src/vocab_test_generator/cli src/vocab_test_generator/application pyproject.toml tests/integration/test_cli_pipeline.py tests/integration/test_cli_output_contracts.py
git rm src/vocab_test_generator/cli.py
git commit -m "refactor: move CLI orchestration into application commands"
```

### Task 4: Split Standard and Relation Exam Builders from Exam HTML Rendering

**Files:**
- Create: `src/vocab_test_generator/builders/__init__.py`
- Create: `src/vocab_test_generator/builders/exams/__init__.py`
- Create: `src/vocab_test_generator/builders/exams/standard.py`
- Create: `src/vocab_test_generator/builders/exams/relations.py`
- Create: `src/vocab_test_generator/render/__init__.py`
- Create: `src/vocab_test_generator/render/export.py`
- Create: `src/vocab_test_generator/render/html/__init__.py`
- Create: `src/vocab_test_generator/render/html/exam_paper.py`
- Create: `src/vocab_test_generator/render/html/answer_key.py`
- Modify: `src/vocab_test_generator/exam_generator.py`
- Modify: `src/vocab_test_generator/relations_exam_generator.py`
- Modify: `src/vocab_test_generator/html_renderer.py`
- Modify: `src/vocab_test_generator/application/commands/build_standard_exam.py`
- Modify: `src/vocab_test_generator/application/commands/build_relations_exam.py`
- Test: `tests/test_exam_generator.py`
- Test: `tests/test_relations_exam_generator.py`
- Test: `tests/test_html_renderer.py`
- Test: `tests/integration/test_cli_output_contracts.py`

- [ ] **Step 1: Write a failing test for the new builder/render separation**

Add tests that import from:

- `vocab_test_generator.builders.exams.standard`
- `vocab_test_generator.builders.exams.relations`
- `vocab_test_generator.render.html.exam_paper`
- `vocab_test_generator.render.html.answer_key`

and assert builders return explicit exam output models without writing files:

- `ExamPaper`
- `AnswerKey`

- [ ] **Step 2: Run the focused tests and verify they fail**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_exam_generator tests.test_relations_exam_generator tests.test_html_renderer -v
```

Expected: FAIL because the new modules do not exist.

- [ ] **Step 3: Move standard exam selection/build logic into `builders/exams/standard.py`**

Keep compatibility wrappers in `exam_generator.py` temporarily:

```python
from .builders.exams.standard import build_standard_exam_paper, build_standard_answer_key
```

- [ ] **Step 4: Move relation exam selection/build logic into `builders/exams/relations.py`**

Keep compatibility wrappers in `relations_exam_generator.py`, but the canonical builder interface must return `ExamPaper` and `AnswerKey`.

- [ ] **Step 5: Split rendering into exam paper and answer key modules**

`render/html/exam_paper.py` should own exam HTML.

`render/html/answer_key.py` should own answer HTML.

`html_renderer.py` should remain a thin compatibility wrapper until final cleanup.

- [ ] **Step 6: Update build command modules to call builders first, then render/export**

Ensure standard exam behavior remains:

- 30 default questions
- 10/10/10 default distribution
- seed default `7`
- fail on insufficient eligible entries
- no partial output on failure

Ensure relation exam behavior remains:

- synonym seed `11`
- antonym seed `13`
- mixed seed `17`
- 30 questions per relation output
- all-or-nothing success across synonym/antonym/mixed outputs
- no partial output files on failure

- [ ] **Step 7: Add or update regression tests for standard exam contracts**

Cover:

- deterministic seed behavior
- relation default seed behavior (`11`, `13`, `17`)
- source entry uniqueness
- 4-choice multiple choice
- answer in choices
- no duplicate choices
- insufficient input failure

Add or update relation integration tests for:

- no partial files when any required relation output cannot be generated
- print CSS presence in relation HTML
- expected six-file output contract on success
- rerunning build commands into the same output directory overwrites same-name files without creating alternate filenames
- source entries may be reused across different relation output files while still remaining unique within each generated relation exam

- [ ] **Step 8: Run focused tests and the CLI contract tests**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_exam_generator tests.test_relations_exam_generator tests.test_html_renderer tests.integration.test_cli_output_contracts -v
```

Expected: PASS

- [ ] **Step 9: Commit**

```bash
git add src/vocab_test_generator/builders src/vocab_test_generator/render src/vocab_test_generator/exam_generator.py src/vocab_test_generator/relations_exam_generator.py src/vocab_test_generator/html_renderer.py src/vocab_test_generator/application/commands/build_standard_exam.py src/vocab_test_generator/application/commands/build_relations_exam.py tests/test_exam_generator.py tests/test_relations_exam_generator.py tests/test_html_renderer.py tests/integration/test_cli_output_contracts.py
git commit -m "refactor: split exam builders and renderers"
```

### Task 5: Split Writing Worksheet Building from HTML Output

**Files:**
- Create: `src/vocab_test_generator/builders/worksheets/__init__.py`
- Create: `src/vocab_test_generator/builders/worksheets/writing.py`
- Create: `src/vocab_test_generator/render/html/writing_sheet.py`
- Modify: `src/vocab_test_generator/writing_renderer.py`
- Modify: `src/vocab_test_generator/application/commands/build_writing_set.py`
- Test: `tests/test_writing_renderer.py`
- Test: `tests/integration/test_cli_output_contracts.py`

- [ ] **Step 1: Write a failing test for a pure writing worksheet builder**

Add a test that constructs a worksheet set without touching the filesystem.

```python
sheet_set = build_writing_sheet_set(entries, title="Test")
assert len(sheet_set.documents) == 4
```

- [ ] **Step 2: Run the writing tests to verify they fail**

Run: `PYTHONPATH=src python3 -m unittest tests.test_writing_renderer -v`

Expected: FAIL because the pure builder does not exist yet.

- [ ] **Step 3: Introduce a worksheet domain model and builder module**

Keep `writing_renderer.py` temporarily as a compatibility wrapper around:

- `builders/worksheets/writing.py`
- `render/html/writing_sheet.py`

- [ ] **Step 4: Update the writing command module to enforce the approved contract**

Behavior to preserve:

- all valid entries included
- exactly four HTML files
- fail if there are zero valid entries
- no partial output on failure

- [ ] **Step 5: Run focused writing tests and CLI integration tests**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.test_writing_renderer tests.integration.test_cli_output_contracts -v
```

Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add src/vocab_test_generator/builders/worksheets src/vocab_test_generator/render/html/writing_sheet.py src/vocab_test_generator/writing_renderer.py src/vocab_test_generator/application/commands/build_writing_set.py tests/test_writing_renderer.py tests/integration/test_cli_output_contracts.py
git commit -m "refactor: split writing builder and renderer"
```

### Task 6: Finalize Documentation, Contracts, and Compatibility Cleanup

**Files:**
- Modify: `README.md`
- Modify: `docs/mvp-checklist.md`
- Modify: `docs/project-plan.md`
- Modify: `pyproject.toml`
- Modify: `src/vocab_test_generator/__init__.py`
- Modify: compatibility wrappers only if all tests already cover the new paths
- Test: `tests/integration/test_cli_pipeline.py`
- Test: `tests/integration/test_cli_output_contracts.py`

- [ ] **Step 1: Write a failing documentation contract test or checklist assertion if appropriate**

Add the check to `tests/integration/test_cli_pipeline.py`.

At minimum, assert that README mentions:

- `vocab-review ingest raw-to-review`
- `vocab-review ingest csv-dir-to-vocab`
- `vocab-review build exam standard`
- `vocab-review build exam relations`
- `vocab-review build worksheet writing`
- the blessed test command

- [ ] **Step 2: Run the doc/CLI integration checks and confirm the gap**

Run:

```bash
PYTHONPATH=src python3 -m unittest tests.integration.test_cli_pipeline tests.integration.test_cli_output_contracts -v
```

Expected: any remaining failures should point at docs or compatibility cleanup.

- [ ] **Step 3: Update README and project metadata to match the real product**

Reflect:

- internal CLI positioning
- three first-class output families
- preprocessing + generation flow
- grouped `ingest/build` command surface as canonical usage
- legacy `vocab-to-*` commands as compatibility-only paths for this release
- canonical test command

- [ ] **Step 4: Update `docs/mvp-checklist.md` and `docs/project-plan.md`**

Bring the documentation in line with the approved spec instead of leaving the repo in a partially historical state.

- [ ] **Step 5: Remove obsolete wording and leave compatibility wrappers only where they protect the public CLI**

Do not remove compatibility shims that still protect external entrypoints unless tests prove the new paths are stable.

- [ ] **Step 6: Run the full verification suite**

Run:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py' -v
PYTHONPATH=src python3 -m vocab_test_generator.cli ingest raw-to-review data/samples/raw/ybm_english1_lesson3_raw.txt /tmp/plan-review.csv
PYTHONPATH=src python3 -m vocab_test_generator.cli ingest csv-dir-to-vocab data/samples/source_csv /tmp/plan-vocab.csv
PYTHONPATH=src python3 -m vocab_test_generator.cli build exam standard data/samples/vocab/ybm_lesson3_vocab_full149.csv /tmp/plan-standard --title 'Plan Check'
PYTHONPATH=src python3 -m vocab_test_generator.cli build exam relations data/samples/vocab/ybm_lesson3_vocab_full149.csv /tmp/plan-relations --title 'Plan Check'
PYTHONPATH=src python3 -m vocab_test_generator.cli build worksheet writing data/samples/vocab/ybm_lesson3_vocab_full149.csv /tmp/plan-writing --title 'Plan Check'
```

Expected:

- test suite passes
- review CSV is created by grouped ingest command
- normalized vocab CSV is created by grouped ingest command
- standard output writes `student_test.html` and `answer_sheet.html`
- relation output writes six HTML files
- writing output writes four HTML files

- [ ] **Step 7: Commit**

```bash
git add README.md docs/mvp-checklist.md docs/project-plan.md pyproject.toml src/vocab_test_generator/__init__.py tests/integration/test_cli_pipeline.py tests/integration/test_cli_output_contracts.py
git commit -m "docs: align project docs with internal CLI platform"
```

## Final Verification Checklist

- [ ] `PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py' -v`
- [ ] `PYTHONPATH=src python3 -m vocab_test_generator.cli ingest raw-to-review data/samples/raw/ybm_english1_lesson3_raw.txt /tmp/verify-review.csv`
- [ ] `PYTHONPATH=src python3 -m vocab_test_generator.cli ingest csv-dir-to-vocab data/samples/source_csv /tmp/verify-vocab.csv`
- [ ] `PYTHONPATH=src python3 -m vocab_test_generator.cli build exam standard data/samples/vocab/ybm_lesson3_vocab_full149.csv /tmp/verify-standard --title 'Verify'`
- [ ] `PYTHONPATH=src python3 -m vocab_test_generator.cli build exam relations data/samples/vocab/ybm_lesson3_vocab_full149.csv /tmp/verify-relations --title 'Verify'`
- [ ] `PYTHONPATH=src python3 -m vocab_test_generator.cli build worksheet writing data/samples/vocab/ybm_lesson3_vocab_full149.csv /tmp/verify-writing --title 'Verify'`
- [ ] Verify `/tmp/verify-review.csv` exists and preserves malformed raw lines as review rows
- [ ] Verify `/tmp/verify-vocab.csv` exists and contains normalized vocab headers
- [ ] Verify expected HTML filenames exist under each `/tmp/verify-*` directory
- [ ] Verify README mentions the canonical test command and three output families

## Notes for the Implementer

- The grouped `ingest/build` CLI is the target interface. Legacy commands may remain only as compatibility shims while tests and docs migrate.
- Do not invent new output types, UI layers, PDF generation, or template systems.
- Do not relax the approved failure contracts for standard exams, relation exams, or writing outputs.
- Relation outputs may reuse source entries across different relation exam files, but not within a single generated relation exam where uniqueness is already enforced by tests.
- Favor thin compatibility wrappers during migration, then clean up only after integration tests protect the new boundaries.
