from __future__ import annotations

from html import escape
from pathlib import Path
from typing import Dict, List

from .models import ExamDocument, ExamQuestion


def write_exam_html(document: ExamDocument, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(_render_exam_html(document), encoding="utf-8")


def write_answer_html(document: ExamDocument, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(_render_answer_html(document), encoding="utf-8")


def _render_exam_html(document: ExamDocument) -> str:
    section_blocks = "\n".join(_render_section(document.questions, question_type) for question_type in _ordered_types(document.questions))
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(document.title)} 시험지</title>
  <style>
    :root {{
      --paper: #f8f5ee;
      --ink: #1f1b16;
      --accent: #9d5c0d;
      --line: #d7ccb9;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background:
        radial-gradient(circle at top left, rgba(157, 92, 13, 0.08), transparent 28rem),
        linear-gradient(180deg, #efe7d6 0%, #f9f7f1 100%);
      color: var(--ink);
      font-family: Georgia, "Times New Roman", serif;
    }}
    .page {{
      width: min(920px, calc(100vw - 32px));
      margin: 24px auto;
      padding: 40px;
      background: rgba(248, 245, 238, 0.94);
      border: 1px solid var(--line);
      box-shadow: 0 24px 60px rgba(31, 27, 22, 0.12);
    }}
    .header {{
      display: flex;
      justify-content: space-between;
      gap: 16px;
      align-items: flex-end;
      padding-bottom: 20px;
      border-bottom: 2px solid var(--ink);
      margin-bottom: 24px;
    }}
    .title {{
      margin: 0;
      font-size: 34px;
      letter-spacing: 0.03em;
    }}
    .meta {{
      font-size: 14px;
      text-align: right;
    }}
    .meta-line {{
      margin-top: 10px;
      min-width: 220px;
      border-bottom: 1px solid var(--ink);
    }}
    .section {{
      margin-top: 28px;
      padding-top: 12px;
      border-top: 2px solid #c9b38f;
    }}
    .section-title {{
      margin: 0 0 6px;
      font-size: 24px;
    }}
    .section-note {{
      margin: 0 0 16px;
      color: #6b5a46;
      font-size: 14px;
    }}
    .question-list {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 12px;
    }}
    .question {{
      padding: 12px 0 14px;
      border-bottom: 1px dashed var(--line);
      break-inside: avoid;
    }}
    .question-head {{
      font-size: 15px;
      margin-bottom: 8px;
      color: var(--accent);
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }}
    .prompt {{
      font-size: 20px;
      font-weight: 700;
      margin-bottom: 10px;
      line-height: 1.4;
    }}
    .answer-line {{
      height: 34px;
      border-bottom: 1px solid var(--ink);
    }}
    .choices {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 8px 16px;
      font-size: 16px;
      line-height: 1.5;
    }}
    .choice {{
      padding: 8px 10px;
      background: rgba(239, 227, 207, 0.45);
      border: 1px solid #ddcfb7;
    }}
    .footer {{
      margin-top: 28px;
      font-size: 13px;
      color: #5b5145;
    }}
    @media print {{
      body {{ background: white; }}
      .page {{
        width: auto;
        margin: 0;
        box-shadow: none;
        border: 0;
      }}
    }}
    @media (max-width: 720px) {{
      .page {{ padding: 24px; width: calc(100vw - 16px); }}
      .title {{ font-size: 28px; }}
      .choices {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <main class="page">
    <header class="header">
      <div>
        <p class="question-head">English Vocab Test</p>
        <h1 class="title">{escape(document.title)}</h1>
      </div>
      <div class="meta">
        <div>문항 수: {document.total_count}</div>
        <div class="meta-line">이름</div>
        <div class="meta-line">점수</div>
      </div>
    </header>
    <section>
      {section_blocks}
    </section>
    <footer class="footer">
      객관식은 가장 알맞은 뜻을 고르고, 주관식은 답란에 직접 작성한다. 각 섹션의 배점을 동일하게 적용하거나 필요에 따라 조정한다.
    </footer>
  </main>
</body>
</html>
"""


def _render_question_block(question: ExamQuestion) -> str:
    if question.choices:
        choices = "\n".join(
            f"<div class=\"choice\">{label}. {escape(choice)}</div>"
            for label, choice in zip(["A", "B", "C", "D"], question.choices or [])
        )
        body = f'<div class="choices">{choices}</div>'
    else:
        body = '<div class="answer-line"></div>'
    return f"""
    <article class="question">
      <div class="prompt">{question.question_no}. {escape(question.prompt)}</div>
      {body}
    </article>
    """


def _render_section(questions: List[ExamQuestion], question_type: str) -> str:
    section_questions = [question for question in questions if question.question_type == question_type]
    blocks = "\n".join(_render_question_block(question) for question in section_questions)
    title_map = {
        "word_to_meaning": ("Section 1", "영어를 보고 뜻 쓰기"),
        "meaning_to_word": ("Section 2", "뜻을 보고 영어 쓰기"),
        "multiple_choice": ("Section 3", "객관식 뜻 고르기"),
        "word_to_synonym": ("Section 1", "단어를 보고 동의어 쓰기"),
        "synonym_to_word": ("Section 2", "동의어를 보고 원 단어 쓰기"),
        "word_to_antonym": ("Section 1", "단어를 보고 반의어 쓰기"),
        "antonym_to_word": ("Section 2", "반의어를 보고 원 단어 쓰기"),
        "synonym_choice": ("Section 3", "객관식 동의어 고르기"),
        "antonym_choice": ("Section 3", "객관식 반의어 고르기"),
    }
    section_code, section_title = title_map[question_type]
    return f"""
    <section class="section">
      <div class="question-head">{section_code}</div>
      <h2 class="section-title">{section_title}</h2>
      <p class="section-note">총 {len(section_questions)}문항</p>
      <div class="question-list">
        {blocks}
      </div>
    </section>
    """


def _render_answer_html(document: ExamDocument) -> str:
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


def _ordered_types(questions: List[ExamQuestion]) -> List[str]:
    seen = []
    for question in questions:
        if question.question_type not in seen:
            seen.append(question.question_type)
    return seen
