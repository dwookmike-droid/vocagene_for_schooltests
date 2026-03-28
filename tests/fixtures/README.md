# Test Fixtures

Task 1 freezes CLI and output contracts with three fixture tiers:

- Tiny synthetic fixtures: Prefer inline CSV/text fixtures created inside tests with `tempfile`. Keep them minimal and purpose-built for one behavior.
- Canonical real vocab fixture: Reuse [`data/samples/vocab/ybm_lesson3_vocab.csv`](/Volumes/Developer/mikekangmoltbot-work/Desktop/업무자동화/내신단어시험 자동생성기/data/samples/vocab/ybm_lesson3_vocab.csv) when a test needs a realistic normalized vocab contract instead of a tiny synthetic sample.
- Pathological edge-case fixtures: Add committed files under `tests/fixtures/` only when the edge case is too awkward to express inline, such as encoding breakage, malformed review rows, or schema-violation samples reused across multiple tests.

Guidelines:

- Keep committed fixtures small and stable.
- Name fixtures after the contract they exercise, not after the implementation.
- Prefer generating temporary outputs during tests instead of committing expected output files.
