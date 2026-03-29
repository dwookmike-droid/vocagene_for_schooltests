from __future__ import annotations

from .exam_paper import _inline_markdown_value

from ...domain.worksheet import WritingSheetDocument, WritingSheetRow


def render_writing_sheet_markdown(document: WritingSheetDocument, *, variant: str | None = None) -> str:
    lines = [
        f"# {_inline_markdown_value(document.title)} {_inline_markdown_value(document.subtitle)}",
        "",
        "- document_kind: writing_sheet",
        f"- variant: {_inline_markdown_value(variant or document.output_name.removesuffix('.html'))}",
        f"- mode: {'practice' if document.show_faint_answer else 'test'}",
        f"- direction: {_direction_label(document)}",
        f"- prompt_label: {_inline_markdown_value(document.prompt_label)}",
        f"- answer_label: {_inline_markdown_value(document.answer_label)}",
        "",
        "## Items",
        "",
    ]
    for row in document.rows:
        lines.extend(_render_row(row, document.show_faint_answer))
        lines.append("")
    if lines and lines[-1] == "":
        lines.pop()
    lines.append("")
    return "\n".join(lines)


def _direction_label(document: WritingSheetDocument) -> str:
    mapping = {
        ("영어", "한글"): "english_to_korean",
        ("한글", "영어"): "korean_to_english",
    }
    return mapping.get((document.prompt_label, document.answer_label), f"{document.prompt_label}_to_{document.answer_label}")


def _render_row(row: WritingSheetRow, show_faint_answer: bool) -> list[str]:
    lines = [
        f"### Item {row.item_no}",
        f"- prompt: {_inline_markdown_value(row.prompt)}",
    ]
    if show_faint_answer:
        if row.synonym:
            lines.append(f"- hint: synonym: {_inline_markdown_value(row.synonym)}")
        if row.antonym:
            lines.append(f"- hint: antonym: {_inline_markdown_value(row.antonym)}")
        lines.append(f"- answer: {_inline_markdown_value(row.answer)}")
    else:
        lines.append("- answer_line: true")
    return lines


__all__ = ["render_writing_sheet_markdown"]
