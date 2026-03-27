from __future__ import annotations

from html import escape
from pathlib import Path
from typing import List

from .models import VocabEntry


def write_writing_sheet_set(entries: List[VocabEntry], title: str, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    output_dir.joinpath("korean_writing_practice.html").write_text(
        _render_sheet(
            entries=entries,
            title=title,
            subtitle="한글쓰기 연습버전",
            prompt_label="영어",
            answer_label="한글",
            prompt_getter=lambda entry: entry.word,
            answer_getter=lambda entry: entry.meaning_ko,
            show_faint_answer=True,
        ),
        encoding="utf-8",
    )
    output_dir.joinpath("english_writing_practice.html").write_text(
        _render_sheet(
            entries=entries,
            title=title,
            subtitle="영어쓰기 연습버전",
            prompt_label="한글",
            answer_label="영어",
            prompt_getter=lambda entry: entry.meaning_ko,
            answer_getter=lambda entry: entry.word,
            show_faint_answer=True,
        ),
        encoding="utf-8",
    )
    output_dir.joinpath("korean_writing_test.html").write_text(
        _render_sheet(
            entries=entries,
            title=title,
            subtitle="한글쓰기 실전버전",
            prompt_label="영어",
            answer_label="한글",
            prompt_getter=lambda entry: entry.word,
            answer_getter=lambda entry: entry.meaning_ko,
            show_faint_answer=False,
        ),
        encoding="utf-8",
    )
    output_dir.joinpath("english_writing_test.html").write_text(
        _render_sheet(
            entries=entries,
            title=title,
            subtitle="영어쓰기 실전버전",
            prompt_label="한글",
            answer_label="영어",
            prompt_getter=lambda entry: entry.meaning_ko,
            answer_getter=lambda entry: entry.word,
            show_faint_answer=False,
        ),
        encoding="utf-8",
    )


def _render_sheet(
    entries: List[VocabEntry],
    title: str,
    subtitle: str,
    prompt_label: str,
    answer_label: str,
    prompt_getter,
    answer_getter,
    show_faint_answer: bool,
) -> str:
    rows = "\n".join(
        _render_row(entry, prompt_getter(entry), answer_getter(entry), show_faint_answer)
        for entry in entries
    )
    guidance = (
        "동의어와 반의어를 함께 보면서 정답을 옅게 따라 쓰며 연습한다."
        if show_faint_answer
        else "동의어와 반의어 힌트를 참고해 빈칸에 정답을 직접 써서 실전처럼 연습한다."
    )
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} {escape(subtitle)}</title>
  <style>
    :root {{
      --paper: #fcfaf5;
      --ink: #231c13;
      --warm: #b67927;
      --line: #dccdb6;
      --faint: rgba(35, 28, 19, 0.24);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--ink);
      background:
        linear-gradient(135deg, rgba(182, 121, 39, 0.12), transparent 30%),
        repeating-linear-gradient(0deg, rgba(220, 205, 182, 0.18) 0, rgba(220, 205, 182, 0.18) 1px, transparent 1px, transparent 28px),
        var(--paper);
      font-family: Georgia, "Times New Roman", serif;
    }}
    .page {{
      width: min(980px, calc(100vw - 24px));
      margin: 16px auto;
      padding: 28px 28px 36px;
      background: rgba(252, 250, 245, 0.96);
      border: 1px solid var(--line);
      box-shadow: 0 18px 40px rgba(35, 28, 19, 0.10);
    }}
    .header {{
      display: flex;
      justify-content: space-between;
      gap: 16px;
      align-items: flex-end;
      border-bottom: 2px solid var(--ink);
      padding-bottom: 16px;
      margin-bottom: 18px;
    }}
    .eyebrow {{
      margin: 0 0 6px;
      color: var(--warm);
      font-size: 13px;
      letter-spacing: 0.1em;
      text-transform: uppercase;
    }}
    h1 {{
      margin: 0;
      font-size: 32px;
      line-height: 1.15;
    }}
    .meta {{
      min-width: 240px;
      font-size: 14px;
    }}
    .meta-line {{
      margin-top: 10px;
      border-bottom: 1px solid var(--ink);
      height: 24px;
    }}
    .guide {{
      margin: 0 0 18px;
      color: #5f503d;
      font-size: 14px;
    }}
    .sheet {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px 22px;
    }}
    .item {{
      display: grid;
      grid-template-columns: 48px minmax(0, 1fr);
      gap: 10px;
      align-items: start;
      padding: 8px 0 10px;
      border-bottom: 1px dashed var(--line);
      break-inside: avoid;
    }}
    .no {{
      font-size: 13px;
      color: var(--warm);
      padding-top: 4px;
    }}
    .content {{
      display: grid;
      gap: 8px;
    }}
    .prompt {{
      font-size: 18px;
      font-weight: 700;
      line-height: 1.35;
    }}
    .relations {{
      display: grid;
      gap: 6px;
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
    .relation {{
      padding: 6px 8px;
      border: 1px solid #e0d2bb;
      background: rgba(242, 234, 221, 0.72);
      font-size: 13px;
      line-height: 1.45;
      color: #5f503d;
    }}
    .relation-label {{
      display: block;
      font-size: 11px;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--warm);
      margin-bottom: 2px;
    }}
    .answer {{
      min-height: 34px;
      padding: 4px 0 6px;
      border-bottom: 1px solid var(--ink);
      font-size: 18px;
      line-height: 1.35;
      letter-spacing: 0.01em;
    }}
    .answer.faint {{
      color: var(--faint);
    }}
    .answer.blank {{
      color: transparent;
      text-shadow: 0 0 0 transparent;
    }}
    .legend {{
      display: inline-flex;
      gap: 10px;
      flex-wrap: wrap;
      font-size: 13px;
      color: #6a5945;
      margin-bottom: 12px;
      padding: 6px 10px;
      border: 1px solid var(--line);
      background: rgba(239, 228, 211, 0.5);
    }}
    @media print {{
      body {{ background: white; }}
      .page {{
        width: auto;
        margin: 0;
        border: 0;
        box-shadow: none;
      }}
    }}
    @media (max-width: 720px) {{
      .page {{ padding: 20px; width: calc(100vw - 12px); }}
      .sheet {{ grid-template-columns: 1fr; }}
      h1 {{ font-size: 27px; }}
      .relations {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <main class="page">
    <header class="header">
      <div>
        <p class="eyebrow">Writing Worksheet</p>
        <h1>{escape(title)} {escape(subtitle)}</h1>
      </div>
      <div class="meta">
        <div>문항 수: {len(entries)}</div>
        <div class="meta-line">이름</div>
        <div class="meta-line">학급 / 번호</div>
      </div>
    </header>
    <p class="guide">{escape(guidance)}</p>
    <div class="legend">
      <span>제시어: {escape(prompt_label)}</span>
      <span>쓰기 답안: {escape(answer_label)}</span>
      <span>보조 힌트: 동의어 / 반의어</span>
    </div>
    <section class="sheet">
      {rows}
    </section>
  </main>
</body>
</html>
"""


def _render_row(entry: VocabEntry, prompt: str, answer: str, show_faint_answer: bool) -> str:
    answer_class = "answer faint" if show_faint_answer else "answer blank"
    answer_text = escape(answer) if show_faint_answer else "&nbsp;"
    synonym = entry.primary_synonym() or "-"
    antonym = entry.primary_antonym() or "-"
    return f"""
    <article class="item">
      <div class="no">{entry.item_no:03d}</div>
      <div class="content">
        <div class="prompt">{escape(prompt)}</div>
        <div class="relations">
          <div class="relation">
            <span class="relation-label">Synonym</span>
            {escape(synonym)}
          </div>
          <div class="relation">
            <span class="relation-label">Antonym</span>
            {escape(antonym)}
          </div>
        </div>
        <div class="{answer_class}">{answer_text}</div>
      </div>
    </article>
    """
