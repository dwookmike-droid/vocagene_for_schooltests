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
    body {{
      margin: 0;
      background: #f4efe6;
      color: #211d17;
      font-family: Georgia, "Times New Roman", serif;
    }}
    .page {{
      width: min(860px, calc(100vw - 32px));
      margin: 24px auto;
      padding: 40px;
      background: #fffdf8;
      box-shadow: 0 16px 40px rgba(33, 29, 23, 0.12);
    }}
    h1 {{
      margin: 0 0 18px;
      font-size: 30px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
    }}
    th, td {{
      padding: 10px 12px;
      border-bottom: 1px solid #d8cdb9;
      text-align: left;
      vertical-align: top;
      font-size: 15px;
    }}
    th {{
      background: #efe3cf;
      font-size: 13px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }}
    @media print {{
      body {{ background: white; }}
      .page {{ width: auto; margin: 0; box-shadow: none; }}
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
