from __future__ import annotations

from html import escape

from ...domain.worksheet import WritingSheetDocument, WritingSheetRow


def render_writing_sheet_html(document: WritingSheetDocument) -> str:
    is_practice = document.show_faint_answer
    page_class = "practice" if is_practice else "test"
    rows = "\n".join(
        _render_row(
            row,
            show_faint_answer=document.show_faint_answer,
        )
        for row in document.rows
    )
    guidance = (
        "보조 힌트를 참고해 정답을 따라 쓰며 어휘와 관계어를 함께 정리한다."
        if document.show_faint_answer
        else "빈칸에 정답을 직접 쓰며 시험지처럼 빠르게 답을 회상한다."
    )
    legend = ""
    if is_practice:
        legend = f"""
    <div class="legend">
      <span>제시어: {escape(document.prompt_label)}</span>
      <span>쓰기 답안: {escape(document.answer_label)}</span>
      <span>보조 힌트: 동의어 / 반의어</span>
    </div>"""
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(document.title)} {escape(document.subtitle)}</title>
  <style>
    :root {{
      --paper: #ffffff;
      --ink: #111111;
      --ink-soft: #555555;
      --line: #d1d1d1;
      --line-strong: #222222;
      --fill-soft: #f3f3f3;
      --faint: rgba(17, 17, 17, 0.3);
    }}
    * {{ box-sizing: border-box; }}
    @page {{ size: A4; margin: 12mm; }}
    body {{
      margin: 0;
      color: var(--ink);
      background: #f5f5f3;
      font-family: "Noto Sans KR", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
      line-height: 1.35;
    }}
    .page {{
      width: min(760px, calc(100vw - 24px));
      margin: 12px auto;
      padding: 18px 18px 22px;
      background: var(--paper);
      border: 1px solid var(--line);
    }}
    .header {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) auto;
      gap: 12px 20px;
      align-items: end;
      border-bottom: 1.4px solid var(--line-strong);
      padding-bottom: 10px;
      margin-bottom: 12px;
    }}
    h1 {{
      margin: 0;
      font-size: 21px;
      line-height: 1.2;
    }}
    .meta {{
      min-width: 180px;
      font-size: 11px;
      color: var(--ink-soft);
      text-align: right;
    }}
    .meta-line {{
      margin-top: 8px;
      border-bottom: 1px solid var(--line-strong);
      height: 18px;
    }}
    .guide {{
      margin: 0 0 10px;
      color: var(--ink-soft);
      font-size: 11px;
    }}
    .sheet {{
      display: grid;
      gap: 8px 16px;
    }}
    .sheet--practice {{
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
    .sheet--test {{
      grid-template-columns: 1fr;
    }}
    .item {{
      display: grid;
      grid-template-columns: 40px minmax(0, 1fr);
      gap: 8px;
      align-items: start;
      padding: 6px 0 7px;
      border-bottom: 1px solid var(--line);
      break-inside: avoid;
    }}
    .no {{
      font-size: 11px;
      color: var(--ink-soft);
      padding-top: 2px;
    }}
    .content {{
      display: grid;
      gap: 5px;
    }}
    .prompt {{
      font-size: 15px;
      font-weight: 600;
      line-height: 1.35;
    }}
    .relations {{
      display: grid;
      gap: 4px;
      grid-template-columns: repeat(2, minmax(0, 1fr));
    }}
    .relation {{
      padding: 3px 5px;
      border: 1px solid var(--line);
      background: var(--fill-soft);
      font-size: 10px;
      line-height: 1.35;
      color: var(--ink-soft);
    }}
    .relation-label {{
      display: block;
      font-size: 9px;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--ink);
      margin-bottom: 1px;
    }}
    .answer {{
      min-height: 24px;
      padding: 1px 0 4px;
      border-bottom: 1px solid var(--line-strong);
      font-size: 15px;
      line-height: 1.35;
    }}
    .page--practice .answer {{
      min-height: 24px;
    }}
    .page--test .answer {{
      min-height: 30px;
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
      gap: 8px;
      flex-wrap: wrap;
      font-size: 10.5px;
      color: var(--ink-soft);
      margin-bottom: 10px;
      padding: 4px 8px;
      border: 1px solid var(--line);
      background: var(--fill-soft);
    }}
    @media print {{
      body {{ background: white; }}
      .page {{
        width: auto;
        margin: 0;
        border: 0;
        padding: 0;
      }}
    }}
    @media (max-width: 720px) {{
      .page {{ padding: 16px 14px 18px; width: calc(100vw - 12px); }}
      .sheet--practice, .sheet--test {{ grid-template-columns: 1fr; }}
      h1 {{ font-size: 19px; }}
      .relations {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <main class="page page--{page_class}">
    <header class="header">
      <div>
        <h1>{escape(document.title)} {escape(document.subtitle)}</h1>
      </div>
      <div class="meta">
        <div>문항 수: {len(document.rows)}</div>
        <div class="meta-line">이름</div>
        <div class="meta-line">학급 / 번호</div>
      </div>
    </header>
    <p class="guide">{escape(guidance)}</p>
    {legend}
    <section class="sheet sheet--{page_class}">
      {rows}
    </section>
  </main>
</body>
</html>
"""


def _render_row(row: WritingSheetRow, show_faint_answer: bool) -> str:
    answer_class = "answer faint" if show_faint_answer else "answer blank"
    answer_text = escape(row.answer) if show_faint_answer else "&nbsp;"
    relations = ""
    if show_faint_answer:
        relations = f"""
        <div class="relations">
          <div class="relation">
            <span class="relation-label">Synonym</span>
            {escape(row.synonym)}
          </div>
          <div class="relation">
            <span class="relation-label">Antonym</span>
            {escape(row.antonym)}
          </div>
        </div>"""
    return f"""
    <article class="item">
      <div class="no">{row.item_no:03d}</div>
      <div class="content">
        <div class="prompt">{escape(row.prompt)}</div>
        {relations}
        <div class="{answer_class}">{answer_text}</div>
      </div>
    </article>
    """


__all__ = ["render_writing_sheet_html"]
