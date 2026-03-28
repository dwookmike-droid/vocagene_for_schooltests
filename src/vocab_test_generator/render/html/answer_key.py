from __future__ import annotations

from html import escape

from ...domain.exam import ExamDocument


def render_answer_key_html(document: ExamDocument) -> str:
    rows = "\n".join(
        _render_answer_row(question.question_no, question.question_type, question.answer)
        for question in document.questions
    )
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(document.title)} 정답지</title>
  <style>
    :root {{
      --ink: #111111;
      --ink-soft: #4b4b4b;
      --line: #cccccc;
      --line-strong: #1f1f1f;
    }}
    * {{ box-sizing: border-box; }}
    @page {{ size: A4; margin: 10mm 12mm; }}
    body {{
      margin: 0;
      background: #f5f5f3;
      color: var(--ink);
      font-family: "Noto Sans KR", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
    }}
    .page {{
      width: min(760px, calc(100vw - 24px));
      margin: 12px auto;
      padding: 18px 18px 20px;
      background: #ffffff;
      border: 1px solid var(--line);
    }}
    h1 {{
      margin: 0 0 12px;
      font-size: 22px;
      line-height: 1.2;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      table-layout: fixed;
    }}
    th, td {{
      padding: 6px 8px;
      border-bottom: 1px solid var(--line);
      text-align: left;
      vertical-align: top;
      font-size: 12px;
    }}
    th {{
      background: #f1f1f1;
      border-top: 1px solid var(--line-strong);
      border-bottom: 1px solid var(--line-strong);
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }}
    td:first-child {{
      width: 52px;
    }}
    td:nth-child(2) {{
      width: 112px;
      color: var(--ink-soft);
    }}
    @media print {{
      body {{ background: white; }}
      .page {{
        width: auto;
        margin: 0;
        padding: 0;
        border: 0;
      }}
    }}
  </style>
</head>
<body>
  <main class="page">
    <h1>{escape(document.title)} 정답지</h1>
    <table>
      <thead>
        <tr>
          <th>번호</th>
          <th>유형</th>
          <th>정답</th>
        </tr>
      </thead>
      <tbody>
        {rows}
      </tbody>
    </table>
  </main>
</body>
</html>
"""


def _render_answer_row(question_no: int, question_type: str, answer: str) -> str:
    label_map = {
        "word_to_meaning": "영어 -> 뜻",
        "meaning_to_word": "뜻 -> 영어",
        "multiple_choice": "객관식",
        "word_to_synonym": "단어 -> 동의어",
        "synonym_to_word": "동의어 -> 단어",
        "word_to_antonym": "단어 -> 반의어",
        "antonym_to_word": "반의어 -> 단어",
        "synonym_choice": "객관식 동의어",
        "antonym_choice": "객관식 반의어",
    }
    return f"<tr><td>{question_no}</td><td>{label_map[question_type]}</td><td>{escape(answer)}</td></tr>"


__all__ = ["_render_answer_row", "render_answer_key_html"]
