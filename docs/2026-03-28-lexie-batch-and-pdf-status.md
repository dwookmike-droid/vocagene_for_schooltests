# 2026-03-28 Lexie Batch And PDF Status

## Summary

- Lexie CSV inventory scanned: `85` files
- Logical groups identified: `37`
- Batch-generatable vocab groups: `17`
- Non-generatable groups: `20`

## Batch Generation Result

- Processed groups: `17`
- `standard` success: `17/17`
- `writing` success: `17/17`
- `relations` success: `16/17`
- `relations` skipped: `1/17`
- Failures: `0`

Skipped relation case:

- `prism_polysemy_2025-10_고3_학평`
  - relation data absent, so `relations` output was skipped

## Output Locations

- Lexie inventory:
  - `output/2026-03-28-lexie-inventory/lexie_group_inventory.md`
  - `output/2026-03-28-lexie-inventory/lexie_group_inventory.csv`
- Lexie batch summary:
  - `output/2026-03-28-lexie-batch/batch_summary.md`
  - `output/2026-03-28-lexie-batch/batch_summary.csv`
- Example generated set:
  - `output/2026-03-28-lexie-ybm3/`
  - `output/2026-03-28-lexie-olympos-all/`

## PDF Engine

- Installed skill: `html-to-pdf`
- Skill path: `/Users/mikekangmoltbot/.agents/skills/html-to-pdf`
- Setup status: `setup_complete: true`
- Runtime: `Puppeteer + Chromium`
- Verified PDF generation:
  - source: `output/2026-03-28-lexie-ybm3/standard/student_test.html`
  - result: `output/2026-03-28-lexie-ybm3/standard/student_test.pdf`
  - verification: PDF file created successfully

## Current Output Contract

- CLI build outputs now target paired artifacts per basename:
  - `html`
  - `md`
- PDF-enabled auto workflows keep generating matching `pdf` files under `output/PDFs/...`

Example:

- `student_test.html`
- `student_test.md`
- `student_test.pdf`
