from __future__ import annotations

from html import escape
from typing import List

from ...domain.exam import ExamDocument
from ...models import ExamQuestion


def render_exam_paper_html(document: ExamDocument) -> str:
    ordered_types = _ordered_types(document.questions)
    section_blocks = "\n".join(
        _render_section(document.questions, question_type, index + 1)
        for index, question_type in enumerate(ordered_types)
    )
    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(document.title)} 시험지</title>
  <style>
    :root {{
      --ink: #121212;
      --ink-soft: #4b4b4b;
      --line: #d7d7d7;
      --line-strong: #1f1f1f;
      --page: #ffffff;
      --column-gap: 9mm;
      --font-body: "Noto Sans KR", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      background: #f6f6f4;
      color: var(--ink);
      font-family: "Noto Sans KR", "Apple SD Gothic Neo", "Malgun Gothic", sans-serif;
      line-height: 1.35;
    }}
    .page {{
      width: min(760px, calc(100vw - 24px));
      margin: 12px auto;
      padding: 24px 22px 26px;
      background: var(--page);
      border: 1px solid var(--line);
    }}
    .header {{
      display: grid;
      grid-template-columns: minmax(0, 1fr) auto;
      gap: 12px 24px;
      align-items: end;
      padding-bottom: 10px;
      border-bottom: 1.5px solid var(--line-strong);
      margin-bottom: 14px;
    }}
    .title {{
      margin: 0;
      font-size: 24px;
      line-height: 1.15;
      letter-spacing: -0.01em;
    }}
    .meta {{
      font-size: 11px;
      text-align: right;
      color: var(--ink-soft);
    }}
    .meta-line {{
      margin-top: 8px;
      min-width: 170px;
      border-bottom: 1px solid var(--line-strong);
      height: 18px;
    }}
    .section {{
      margin-top: 16px;
      padding-top: 8px;
      border-top: 1px solid var(--line);
    }}
    .section-title {{
      margin: 0 0 4px;
      font-size: 16px;
      line-height: 1.25;
    }}
    .section-note {{
      margin: 0 0 10px;
      color: var(--ink-soft);
      font-size: 11px;
    }}
    .question-list {{
      column-count: 2;
      column-gap: 9mm;
      column-fill: balance;
    }}
    .question {{
      padding: 7px 0 8px;
      border-bottom: 1px solid var(--line);
      break-inside: avoid;
      page-break-inside: avoid;
      margin-bottom: 6px;
    }}
    .question.question--full-width {{
      column-span: all;
    }}
    .question-head {{
      font-size: 10px;
      margin-bottom: 5px;
      color: var(--ink-soft);
      text-transform: uppercase;
      letter-spacing: 0.11em;
    }}
    .prompt {{
      font-size: 14px;
      font-weight: 600;
      margin-bottom: 6px;
      line-height: 1.35;
    }}
    .answer-line {{
      width: 100%;
      min-height: 24px;
      border-bottom: 1px solid var(--line-strong);
    }}
    .choices {{
      display: grid;
      grid-template-columns: 1fr;
      gap: 2px;
      font-size: 13px;
      line-height: 1.35;
      margin-left: 12px;
    }}
    .choice {{
      padding: 0;
      color: var(--ink);
    }}
    .footer {{
      margin-top: 14px;
      font-size: 10px;
      color: var(--ink-soft);
    }}
    @media print {{
      @page {{ size: A4; margin: 10mm 12mm; }}
      body {{ background: white; }}
      .page {{
        width: auto;
        margin: 0;
        border: 0;
        padding: 0;
      }}
      .footer {{ color: var(--ink-soft); }}
    }}
    @media (max-width: 720px) {{
      .page {{ padding: 18px 16px 20px; width: calc(100vw - 12px); }}
      .title {{ font-size: 22px; }}
      .question-list {{ column-count: 1; }}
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
    <footer class="footer">객관식은 세로 흐름으로 읽고, 주관식은 밑줄 안에 바로 작성한다.</footer>
  </main>
</body>
</html>
"""


def _render_question_block(question: ExamQuestion) -> str:
    question_classes = ["question"]
    if question.choices:
        question_classes.append("question--full-width")
    if question.choices:
        choices = "\n".join(
            f"<div class=\"choice\">{label}. {escape(choice)}</div>"
            for label, choice in zip(["A", "B", "C", "D"], question.choices or [])
        )
        body = f'<div class="choices">{choices}</div>'
    else:
        body = '<div class="answer-line"></div>'
    return f"""
    <article class="{' '.join(question_classes)}">
      <div class="prompt">{question.question_no}. {escape(question.prompt)}</div>
      {body}
    </article>
    """


def _render_section(questions: List[ExamQuestion], question_type: str, section_number: int) -> str:
    section_questions = [question for question in questions if question.question_type == question_type]
    blocks = "\n".join(_render_question_block(question) for question in section_questions)
    title_map = {
        "word_to_meaning": "영어를 보고 뜻 쓰기",
        "meaning_to_word": "뜻을 보고 영어 쓰기",
        "multiple_choice": "객관식 뜻 고르기",
        "word_to_synonym": "단어를 보고 동의어 쓰기",
        "synonym_to_word": "동의어를 보고 원 단어 쓰기",
        "word_to_antonym": "단어를 보고 반의어 쓰기",
        "antonym_to_word": "반의어를 보고 원 단어 쓰기",
        "synonym_choice": "객관식 동의어 고르기",
        "antonym_choice": "객관식 반의어 고르기",
    }
    section_title = title_map[question_type]
    return f"""
    <section class="section">
      <div class="question-head">Section {section_number}</div>
      <h2 class="section-title">{section_title}</h2>
      <p class="section-note">총 {len(section_questions)}문항</p>
      <div class="question-list">
        {blocks}
      </div>
    </section>
    """


def _ordered_types(questions: List[ExamQuestion]) -> List[str]:
    seen = []
    for question in questions:
        if question.question_type not in seen:
            seen.append(question.question_type)
    return seen


__all__ = [
    "_ordered_types",
    "_render_question_block",
    "_render_section",
    "render_exam_paper_html",
]
