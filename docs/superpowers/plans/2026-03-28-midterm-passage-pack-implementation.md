# Midterm Passage Pack Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a repo-local, repeatable delivery command that generates the approved `동대전고2-2026-1학기-중간고사-단어시험` passage-by-passage `writing`, `relations`, and `대표` outputs from external Lexie source files.

**Architecture:** Store the approved range as a repo-local manifest under `data/delivery/`, including external Lexie absolute paths, selected YBM/OlympOS passages, and representative-file mappings. Add a new grouped CLI delivery command that loads the manifest, validates external sources, materializes per-passage `normalized_vocab.csv`, reuses existing `build_writing_set` and `build_relations_exam` commands, then writes delivery-root memo files and representative artifacts under `output/delivery/...`.

**Tech Stack:** Python 3.9+, `argparse`, `unittest`, existing grouped build commands, filesystem-based HTML/Markdown artifact generation, repo-local JSON manifest data

---

## File Structure

### New files

- `data/delivery/dongdaejeon_g2_midterm_2026_1.json`
  - Repo-local manifest for the approved YBM/OlympOS passage pack, external Lexie source paths, output root name, and representative mapping.
- `src/vocab_test_generator/delivery/__init__.py`
  - Delivery package exports.
- `src/vocab_test_generator/delivery/midterm_manifest.py`
  - Manifest dataclasses, JSON loader, and static validation.
- `src/vocab_test_generator/delivery/source_adapters.py`
  - Exact field mapping from Lexie YBM CSV rows and OlympOS `words` rows into unique `VocabEntry` items.
- `src/vocab_test_generator/delivery/midterm_pack.py`
  - Delivery orchestration: external-source validation, per-passage normalized CSV generation, grouped output generation, representative artifact copy, root memo writing.
- `tests/test_midterm_manifest.py`
  - Unit tests for manifest parsing and validation.
- `tests/test_source_adapters.py`
  - Unit tests for YBM/OlympOS source row normalization and deterministic item numbering.
- `tests/test_midterm_pack.py`
  - Unit tests for delivery builder behavior, fail-fast rules, and representative mapping.
- `tests/integration/test_midterm_passage_pack_cli.py`
  - CLI integration tests for the new delivery command using repo-local temp fixtures.

### Modified files

- `src/vocab_test_generator/cli/argparse_app.py`
  - Add `build delivery midterm-passage-pack` parser and `--manifest` / `--output-root` options.
- `README.md`
  - Document the new delivery command and delivery-root output contract.
- `docs/2026-03-28-lexie-batch-and-pdf-status.md`
  - Add a note that the approved midterm delivery flow now has a dedicated command and output root.

### Existing files reused as integration boundaries

- `src/vocab_test_generator/application/commands/build_relations_exam.py`
- `src/vocab_test_generator/application/commands/build_writing_set.py`
- `src/vocab_test_generator/ingest/csv_directory_loader.py`
- `src/vocab_test_generator/application/options.py`
- `src/vocab_test_generator/domain/vocab.py`
- `src/vocab_test_generator/cli/main.py`

---

### Task 1: Add The Delivery Manifest Contract

**Files:**
- Create: `data/delivery/dongdaejeon_g2_midterm_2026_1.json`
- Create: `src/vocab_test_generator/delivery/__init__.py`
- Create: `src/vocab_test_generator/delivery/midterm_manifest.py`
- Test: `tests/test_midterm_manifest.py`

- [ ] **Step 1: Write the failing manifest contract tests**

```python
class MidtermManifestTestCase(unittest.TestCase):
    def test_load_midterm_manifest_returns_full_approved_scope(self) -> None:
        manifest = load_midterm_manifest(Path("data/delivery/dongdaejeon_g2_midterm_2026_1.json"))
        self.assertEqual(manifest.delivery_root_name, "동대전고2-2026-1학기-중간고사-단어시험")
        self.assertEqual(
            {target.slug for target in manifest.targets},
            {
                "YBM-1과",
                "YBM-3과",
                "올림포스-unit01-03",
                "올림포스-unit01-04",
                "올림포스-unit01-05",
                "올림포스-unit03-02",
                "올림포스-unit03-03",
                "올림포스-unit03-04",
                "올림포스-unit03-05",
                "올림포스-unit05-02",
                "올림포스-unit05-04",
                "올림포스-unit05-05",
                "올림포스-unit05-06",
                "올림포스-unit07-01",
                "올림포스-unit07-02",
                "올림포스-unit07-04",
                "올림포스-unit07-05",
                "올림포스-unit07-06",
                "올림포스-unit09-03",
                "올림포스-unit09-04",
                "올림포스-unit09-05",
                "올림포스-unit11-01",
                "올림포스-unit11-02",
                "올림포스-unit11-03",
                "올림포스-unit11-05",
                "올림포스-unit11-06",
            },
        )
        self.assertEqual(len(manifest.targets), 26)
        self.assertEqual(
            set(manifest.representatives.keys()),
            {"한글쓰기-실전", "영어쓰기-실전", "동의어-시험", "반의어-시험"},
        )

    def test_load_midterm_manifest_rejects_missing_representative_mapping(self) -> None:
        with self.assertRaisesRegex(ValueError, "representative"):
            load_midterm_manifest(invalid_manifest_path)
```

- [ ] **Step 2: Run the manifest tests to verify they fail**

Run: `PYTHONPATH=src python3 -m unittest tests.test_midterm_manifest -v`

Expected: `ImportError` or `AttributeError` because the delivery manifest module does not exist yet.

- [ ] **Step 3: Implement the manifest loader and checked dataclasses**

```python
@dataclass(frozen=True)
class PassageTarget:
    slug: str
    provider: str
    vocab_csv: str
    structure_csv: str | None
    range_bundle_json: str | None
    item_json: str | None
    source_unit: str | None
    item_no: str
    output_title: str


def load_midterm_manifest(path: Path) -> MidtermManifest:
    payload = json.loads(path.read_text(encoding="utf-8"))
    _validate_manifest_payload(payload)
    return MidtermManifest.from_dict(payload)
```

Implementation notes:
- The manifest must keep full external Lexie absolute paths.
- Include repo-local representative mapping so implementation does not invent it later.
- Include YBM lesson 3 FR validation sentinel words directly in the manifest or manifest-backed constants, not magic strings inside orchestration code.
- Include explicit source-of-truth paths for:
  - YBM structure CSVs
  - YBM vocab CSVs
  - OlympOS `extracted_*` range bundles
  - OlympOS `unitXX_YY.json` item files

- [ ] **Step 4: Re-run manifest tests to verify they pass**

Run: `PYTHONPATH=src python3 -m unittest tests.test_midterm_manifest -v`

Expected: PASS for all new manifest loader tests.

- [ ] **Step 5: Commit the manifest contract**

```bash
git add data/delivery/dongdaejeon_g2_midterm_2026_1.json src/vocab_test_generator/delivery/__init__.py src/vocab_test_generator/delivery/midterm_manifest.py tests/test_midterm_manifest.py
git commit -m "feat: add midterm delivery manifest contract"
```

### Task 2: Add Source Adapters For Lexie Inputs

**Files:**
- Create: `src/vocab_test_generator/delivery/source_adapters.py`
- Test: `tests/test_source_adapters.py`

- [ ] **Step 1: Write the failing source-adapter tests**

```python
class SourceAdaptersTestCase(unittest.TestCase):
    def test_map_ybm_csv_rows_to_vocab_entries_uses_definition_and_sentence_fields(self) -> None:
        entries = map_ybm_csv_rows_to_entries(sample_ybm_rows, source_file="동대전고2_YBM박영어I_1과_기본어휘.csv")
        self.assertEqual(entries[0].item_no, 1)
        self.assertEqual(entries[0].word, "left-handed")
        self.assertEqual(entries[0].meaning_ko, "왼손잡이의")
        self.assertEqual(entries[0].example_en, "About 10% of the population is left-handed.")

    def test_map_olympos_words_to_vocab_entries_assigns_unique_item_numbers(self) -> None:
        entries = map_olympos_words_to_entries(sample_item_json_words, slug="올림포스-unit11-05")
        self.assertEqual([entry.item_no for entry in entries[:3]], [1, 2, 3])
        self.assertEqual(entries[0].source_file, "올림포스-unit11-05")
```

- [ ] **Step 2: Run the source-adapter tests to verify they fail**

Run: `PYTHONPATH=src python3 -m unittest tests.test_source_adapters -v`

Expected: FAIL because the source adapter module does not exist yet.

- [ ] **Step 3: Implement exact field mapping for YBM and OlympOS**

```python
def map_ybm_csv_rows_to_entries(rows: list[dict[str, str]], *, source_file: str) -> list[VocabEntry]:
    return [
        VocabEntry(
            item_no=index,
            word=row["word"].strip(),
            meaning_ko=row["definition_ko"].strip(),
            synonym=_normalize_relation(row["synonyms"]),
            antonym=_normalize_relation(row["antonyms"]),
            example_en=row["sentence_text"].strip(),
            example_ko=row["sentence_ko"].strip(),
            source_file=source_file,
        )
        for index, row in enumerate(rows, start=1)
    ]


def map_olympos_words_to_entries(words: list[dict[str, str]], *, slug: str) -> list[VocabEntry]:
    return [
        VocabEntry(
            item_no=index,
            word=row["word"].strip(),
            meaning_ko=(row["context_meaning_ko"] or row["base_meaning_ko"]).strip(),
            synonym=_normalize_relation(row["synonyms"]),
            antonym=_normalize_relation(row["antonyms"]),
            example_en=row["source_sentence_en"].strip(),
            example_ko=row["source_sentence_ko"].strip(),
            source_file=slug,
        )
        for index, row in enumerate(words, start=1)
    ]
```

Implementation notes:
- Do not rely on Lexie YBM CSV `item_no`; it does not exist in the approved files.
- Do not reuse OlympOS `words[].item_no` as the normalized `item_no`; that value is the passage number, not a unique row id.
- Use deterministic per-target enumeration starting at `1` for normalized entries in both adapters.

- [ ] **Step 4: Re-run source-adapter tests to verify they pass**

Run: `PYTHONPATH=src python3 -m unittest tests.test_source_adapters -v`

Expected: PASS for the YBM and OlympOS normalization contract tests.

- [ ] **Step 5: Commit the source adapters**

```bash
git add src/vocab_test_generator/delivery/source_adapters.py tests/test_source_adapters.py
git commit -m "feat: add lexie source adapters for midterm delivery"
```

### Task 3: Build And Validate Passage Inputs

**Files:**
- Modify: `src/vocab_test_generator/delivery/midterm_manifest.py`
- Create: `src/vocab_test_generator/delivery/midterm_pack.py`
- Test: `tests/test_midterm_pack.py`

- [ ] **Step 1: Write the failing validation tests**

```python
class MidtermPackValidationTestCase(unittest.TestCase):
    def test_validate_ybm_lesson1_sources_requires_item01_rows(self) -> None:
        with self.assertRaisesRegex(ValueError, "lesson 1.+item_no=01"):
            validate_ybm_lesson1_sources(bad_lesson1_target)

    def test_validate_ybm_lesson3_sources_requires_item01_and_fr_rows(self) -> None:
        with self.assertRaisesRegex(ValueError, "item_no=01.+item_no=FR"):
            validate_ybm_lesson3_sources(bad_manifest_target)

    def test_validate_ybm_lesson3_sources_rejects_fr_sentinel_words_in_vocab_csv(self) -> None:
        with self.assertRaisesRegex(ValueError, "sweet spot"):
            validate_ybm_lesson3_sources(target_with_fr_vocab)

    def test_validate_olympos_target_requires_matching_unit_item_json(self) -> None:
        with self.assertRaisesRegex(ValueError, "unit11_05"):
            validate_olympos_target(missing_item_target)

    def test_validate_olympos_target_requires_selected_item_in_extracted_range_bundle(self) -> None:
        with self.assertRaisesRegex(ValueError, "extracted_09_11.json"):
            validate_olympos_target(target_missing_from_extracted_bundle)

    def test_validate_olympos_target_rejects_manifest_title_drift_from_item_json(self) -> None:
        with self.assertRaisesRegex(ValueError, "source_title"):
            validate_olympos_target(target_with_wrong_manifest_title)
```

- [ ] **Step 2: Run the new pack validation tests to verify they fail**

Run: `PYTHONPATH=src python3 -m unittest tests.test_midterm_pack.MidtermPackValidationTestCase -v`

Expected: FAIL because validation helpers do not exist yet.

- [ ] **Step 3: Implement external-source validation and per-passage vocab materialization**

```python
def validate_ybm_lesson1_sources(target: PassageTarget) -> None:
    rows = _read_csv_rows(Path(target.structure_csv))
    if {row["item_no"] for row in rows} != {"01"}:
        raise ValueError("YBM lesson 1 validation requires only item_no=01 rows.")


def validate_ybm_lesson3_sources(target: PassageTarget) -> None:
    rows = _read_csv_rows(Path(target.structure_csv))
    item_numbers = {row["item_no"] for row in rows}
    if {"01", "FR"} - item_numbers:
        raise ValueError("YBM lesson 3 validation requires item_no=01 and item_no=FR rows.")
    _reject_fr_sentinel_words(Path(target.vocab_csv), ["seam", "seams", "Magnus", "sweet spot"])


def build_passage_entries(target: PassageTarget) -> list[VocabEntry]:
    if target.provider == "olympos":
        return map_olympos_words_to_entries(_read_item_json_words(Path(target.item_json)), slug=target.slug)
    return map_ybm_csv_rows_to_entries(_read_csv_rows(Path(target.vocab_csv)), source_file=Path(target.vocab_csv).name)
```

Implementation notes:
- Keep fail-fast behavior. Missing external files or mismatched passage refs must raise `ValueError`.
- OlympOS validation must be two-stage:
  - confirm the approved `source_unit + item_no` appears in the relevant `extracted_*` bundle
  - confirm the matching `unitXX_YY.json` file exists and is readable
- OlympOS validation must also cross-check title linkage: the manifest title or label must match `unitXX_YY.json` metadata such as `source_title` or `title_short`.
- OlympOS passage entries should come from the per-item JSON `words` list, mapped into `VocabEntry`.
- YBM uses the approved source vocab CSV through `load_vocab_entries_from_csv_file`, and lesson 3 must pass explicit FR exclusion validation first.
- YBM uses the approved source vocab CSV through the new source adapter, not `load_vocab_entries_from_csv_file`.
- YBM lesson 1 must also validate its structure CSV contract before generation, not just lesson 3.

- [ ] **Step 4: Re-run validation tests to verify they pass**

Run: `PYTHONPATH=src python3 -m unittest tests.test_midterm_pack.MidtermPackValidationTestCase -v`

Expected: PASS for all validation-only tests.

- [ ] **Step 5: Commit the validation layer**

```bash
git add src/vocab_test_generator/delivery/midterm_manifest.py src/vocab_test_generator/delivery/midterm_pack.py tests/test_midterm_pack.py
git commit -m "feat: validate midterm passage sources"
```

### Task 3: Generate Passage Output Folders

**Files:**
- Modify: `src/vocab_test_generator/delivery/midterm_pack.py`
- Test: `tests/test_midterm_pack.py`

- [ ] **Step 1: Write the failing generation tests**

```python
class MidtermPackBuildTestCase(unittest.TestCase):
    def test_build_midterm_passage_pack_writes_writing_and_relations_per_target(self) -> None:
        result = build_midterm_passage_pack(manifest, output_root=temp_output_root)
        self.assertTrue((result.root_dir / "YBM-1과" / "writing" / "korean_writing_test.html").exists())
        self.assertTrue((result.root_dir / "YBM-1과" / "relations" / "synonym_test.md").exists())

    def test_build_midterm_passage_pack_cleans_partial_output_when_later_target_fails(self) -> None:
        with self.assertRaises(ValueError):
            build_midterm_passage_pack(manifest_with_late_failure, output_root=temp_output_root)
        self.assertFalse((temp_output_root / "동대전고2-2026-1학기-중간고사-단어시험").exists())

    def test_build_midterm_passage_pack_can_replace_existing_delivery_root_on_rerun(self) -> None:
        first = build_midterm_passage_pack(manifest, output_root=temp_output_root)
        second = build_midterm_passage_pack(manifest, output_root=temp_output_root)
        self.assertTrue((second.root_dir / "YBM-1과" / "writing" / "korean_writing_test.html").exists())
        self.assertEqual(first.root_dir, second.root_dir)
```

- [ ] **Step 2: Run generation tests to verify they fail**

Run: `PYTHONPATH=src python3 -m unittest tests.test_midterm_pack.MidtermPackBuildTestCase -v`

Expected: FAIL because the delivery builder does not yet write target folders.

- [ ] **Step 3: Implement minimal passage-pack generation using existing grouped builders**

```python
def build_midterm_passage_pack(manifest: MidtermManifest, output_root: Path) -> DeliveryResult:
    staging_root = output_root / f".{manifest.delivery_root_name}.tmp"
    delivery_root = output_root / manifest.delivery_root_name
    for target in manifest.targets:
        target_dir = staging_root / target.slug
        normalized_csv = staging_root / ".staging" / f"{target.slug}.csv"
        entries = build_passage_entries(target)
        relation_counts = _derive_relation_counts(entries)
        _write_normalized_vocab_csv(normalized_csv, entries)
        build_writing(normalized_csv, target_dir / "writing", title=target.output_title, allow_empty=False, include_markdown=True)
        _build_relations_with_fallback(
            normalized_csv,
            target_dir / "relations",
            title=target.output_title,
            relation_counts=relation_counts,
        )
    backup_root = output_root / f".{manifest.delivery_root_name}.bak"
    if delivery_root.exists():
        if backup_root.exists():
            shutil.rmtree(backup_root)
        delivery_root.replace(backup_root)
    staging_root.replace(delivery_root)
    if backup_root.exists():
        shutil.rmtree(backup_root)
    return DeliveryResult(root_dir=delivery_root)
```

Implementation notes:
- Reuse `build_writing_set.run_with_paths` and `build_relations_exam.run_with_paths`; do not fork renderer logic.
- Compute relation counts defensively with the same minimum-available logic already used in `auto_ingest`.
- Reuse the same mixed-relations fallback behavior as `auto_ingest`: try the requested `mixed_count`, and on `ValueError` retry once with `mixed_count=0` when synonym/antonym outputs are still valid.
- Treat per-target `normalized_vocab.csv` as staging-only input, not a delivery artifact. Final delivery tree should expose only `writing/`, `relations/`, `대표/`, `README.md`, and `시험범위.md`.
- Preserve no-partial-output semantics for the whole delivery root. Build in a staging directory and atomically move into place only after all targets succeed.
- Define rerun behavior explicitly: a successful rerun replaces the prior fixed delivery root owned by this command.
- Do not generate `standard/` outputs for this feature.

- [ ] **Step 4: Re-run generation tests to verify they pass**

Run: `PYTHONPATH=src python3 -m unittest tests.test_midterm_pack.MidtermPackBuildTestCase -v`

Expected: PASS with per-target `writing/` and `relations/` outputs present, the delivery root replaced cleanly on rerun, and no final `normalized_vocab.csv` files exposed.

- [ ] **Step 5: Commit the passage output builder**

```bash
git add src/vocab_test_generator/delivery/midterm_pack.py tests/test_midterm_pack.py
git commit -m "feat: build passage-scoped midterm delivery outputs"
```

### Task 4: Add Representative Artifacts And Root Memo Files

**Files:**
- Modify: `src/vocab_test_generator/delivery/midterm_pack.py`
- Test: `tests/test_midterm_pack.py`

- [ ] **Step 1: Write the failing representative/memo tests**

```python
class MidtermPackArtifactTestCase(unittest.TestCase):
    def test_build_midterm_passage_pack_copies_all_representative_files(self) -> None:
        rep_dir = result.root_dir / "YBM-1과" / "대표"
        self.assertTrue((rep_dir / "한글쓰기-실전.html").exists())
        self.assertTrue((rep_dir / "한글쓰기-실전.md").exists())
        self.assertTrue((rep_dir / "영어쓰기-실전.html").exists())
        self.assertTrue((rep_dir / "영어쓰기-실전.md").exists())
        self.assertTrue((rep_dir / "동의어-시험.html").exists())
        self.assertTrue((rep_dir / "동의어-시험.md").exists())
        self.assertTrue((rep_dir / "반의어-시험.html").exists())
        self.assertTrue((rep_dir / "반의어-시험.md").exists())

    def test_build_midterm_passage_pack_writes_root_readme_and_scope_memo(self) -> None:
        readme = (result.root_dir / "README.md").read_text(encoding="utf-8")
        scope = (result.root_dir / "시험범위.md").read_text(encoding="utf-8")
        self.assertIn("Lexie", readme)
        self.assertIn("YBM 3과는 FR 제외", scope)
```

- [ ] **Step 2: Run the representative/memo tests to verify they fail**

Run: `PYTHONPATH=src python3 -m unittest tests.test_midterm_pack.MidtermPackArtifactTestCase -v`

Expected: FAIL because `대표/`, `README.md`, and `시험범위.md` are not yet written.

- [ ] **Step 3: Implement representative copy logic and root memo writers**

```python
def _write_representatives(target_dir: Path, mapping: RepresentativeMapping) -> None:
    rep_dir = target_dir / "대표"
    shutil.copy2(target_dir / mapping.source_html, rep_dir / mapping.output_html)
    shutil.copy2(target_dir / mapping.source_md, rep_dir / mapping.output_md)


def _write_delivery_root_docs(manifest: MidtermManifest, root_dir: Path) -> None:
    (root_dir / "README.md").write_text(render_delivery_readme(manifest), encoding="utf-8")
    (root_dir / "시험범위.md").write_text(render_scope_memo(manifest), encoding="utf-8")
```

Implementation notes:
- Choose `copy2`, not symlink, for deterministic portable outputs.
- Root docs must list external Lexie absolute paths and the fail-fast rule.
- Keep content deterministic so tests can assert on exact phrases.

- [ ] **Step 4: Re-run the representative/memo tests to verify they pass**

Run: `PYTHONPATH=src python3 -m unittest tests.test_midterm_pack.MidtermPackArtifactTestCase -v`

Expected: PASS with representative and root memo artifacts generated.

- [ ] **Step 5: Commit representative artifacts and memo generation**

```bash
git add src/vocab_test_generator/delivery/midterm_pack.py tests/test_midterm_pack.py
git commit -m "feat: add representative artifacts and delivery memos"
```

### Task 5: Expose The Delivery Command Through The CLI

**Files:**
- Create: `src/vocab_test_generator/application/commands/build_midterm_passage_pack.py`
- Modify: `src/vocab_test_generator/cli/argparse_app.py`
- Test: `tests/integration/test_midterm_passage_pack_cli.py`

- [ ] **Step 1: Write the failing CLI integration tests**

```python
class MidtermPassagePackCliIntegrationTestCase(CliIntegrationTestCase):
    def test_build_delivery_midterm_passage_pack_creates_delivery_root(self) -> None:
        exit_code = main([
            "build",
            "delivery",
            "midterm-passage-pack",
            "--manifest",
            manifest_path.as_posix(),
            "--output-root",
            output_root.as_posix(),
        ])
        self.assertEqual(exit_code, 0)
        self.assertTrue((output_root / "동대전고2-2026-1학기-중간고사-단어시험" / "YBM-1과").exists())
```

- [ ] **Step 2: Run the CLI integration tests to verify they fail**

Run: `PYTHONPATH=src python3 -m unittest tests.integration.test_midterm_passage_pack_cli -v`

Expected: FAIL because the parser and command handler do not exist yet.

- [ ] **Step 3: Add the delivery command and parser wiring**

```python
def _configure_midterm_delivery_parser(parser: argparse.ArgumentParser, handler) -> None:
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MIDTERM_MANIFEST_PATH)
    parser.add_argument("--output-root", type=Path, default=Path("output/delivery"))
    parser.set_defaults(handler=handler)
```

Implementation notes:
- Add a new grouped subtree under `build delivery`.
- Keep the default manifest path repo-local so the command works without extra flags in normal use.
- Keep `--manifest` overridable for tests and future reuse.

- [ ] **Step 4: Re-run CLI integration tests to verify they pass**

Run: `PYTHONPATH=src python3 -m unittest tests.integration.test_midterm_passage_pack_cli -v`

Expected: PASS with the delivery command invoking the new orchestration layer successfully.

- [ ] **Step 5: Commit the CLI command**

```bash
git add src/vocab_test_generator/application/commands/build_midterm_passage_pack.py src/vocab_test_generator/cli/argparse_app.py tests/integration/test_midterm_passage_pack_cli.py
git commit -m "feat: add midterm passage pack delivery command"
```

### Task 6: Update Documentation And Run Full Verification

**Files:**
- Modify: `README.md`
- Modify: `docs/2026-03-28-lexie-batch-and-pdf-status.md`
- Test: `tests/test_midterm_manifest.py`
- Test: `tests/test_midterm_pack.py`
- Test: `tests/integration/test_midterm_passage_pack_cli.py`

- [ ] **Step 1: Write documentation contract assertions if needed**

```python
def test_readme_mentions_midterm_delivery_command(self) -> None:
    readme = Path("README.md").read_text(encoding="utf-8")
    self.assertIn("build delivery midterm-passage-pack", readme)
```

If an existing documentation contract test is a better fit, extend it instead of creating a redundant test file.

- [ ] **Step 2: Run the focused verification suite before docs edits**

Run: `PYTHONPATH=src python3 -m unittest tests.test_midterm_manifest tests.test_source_adapters tests.test_midterm_pack tests.integration.test_midterm_passage_pack_cli -v`

Expected: PASS for the new feature tests before touching docs.

- [ ] **Step 3: Update docs with the new delivery flow**

```md
PYTHONPATH=src python3 -m vocab_test_generator.cli build delivery midterm-passage-pack
```

Documentation notes:
- Document the fixed delivery root: `output/delivery/동대전고2-2026-1학기-중간고사-단어시험`
- State that `Lexie` remains an external read-only dependency
- State that the flow generates `writing/`, `relations/`, `대표/`, `README.md`, and `시험범위.md`

- [ ] **Step 4: Run the full regression suite**

Run the focused docs contract check only after the docs update in Step 3.

Run:

`PYTHONPATH=src python3 -m unittest tests.integration.test_cli_pipeline.DocumentationContractTestCase -v`

Expected: PASS with the new command documented.

- [ ] **Step 5: Run the full regression suite**

Run: `PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py'`

Expected: PASS for the entire repository test suite.

- [ ] **Step 6: Run a smoke build of the delivery command**

Run:

```bash
PYTHONPATH=src python3 -m vocab_test_generator.cli build delivery midterm-passage-pack
```

Expected:
- `output/delivery/동대전고2-2026-1학기-중간고사-단어시험/README.md` exists
- `output/delivery/동대전고2-2026-1학기-중간고사-단어시험/YBM-1과/writing/korean_writing_test.html` exists
- `output/delivery/동대전고2-2026-1학기-중간고사-단어시험/올림포스-unit11-05/relations/synonym_test.md` exists

- [ ] **Step 7: Commit the docs and final verified implementation**

```bash
git add README.md docs/2026-03-28-lexie-batch-and-pdf-status.md
git commit -m "docs: add midterm passage pack delivery flow"
```

---

## Verification Checklist

- [ ] `PYTHONPATH=src python3 -m unittest tests.test_midterm_manifest -v`
- [ ] `PYTHONPATH=src python3 -m unittest tests.test_source_adapters -v`
- [ ] `PYTHONPATH=src python3 -m unittest tests.test_midterm_pack -v`
- [ ] `PYTHONPATH=src python3 -m unittest tests.integration.test_midterm_passage_pack_cli -v`
- [ ] `PYTHONPATH=src python3 -m unittest tests.integration.test_cli_pipeline.DocumentationContractTestCase -v`
- [ ] `PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_*.py'`
- [ ] `PYTHONPATH=src python3 -m vocab_test_generator.cli build delivery midterm-passage-pack`

## Notes For Implementers

- Reuse existing grouped builders. Do not duplicate HTML/Markdown rendering logic.
- Keep all external Lexie reads behind one delivery layer so future packs do not spread absolute-path logic across the codebase.
- Use `copy2` for `대표/` artifacts to keep delivery outputs portable and deterministic.
- Preserve fail-fast behavior. Any missing source, range mismatch, or YBM lesson 3 FR validation failure should abort the whole run.
