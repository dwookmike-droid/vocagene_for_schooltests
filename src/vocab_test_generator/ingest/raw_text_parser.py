from __future__ import annotations

import re
from collections import defaultdict
from typing import DefaultDict, Dict, List, Optional, Tuple

from ..domain.review import ParsedItemLine, ReviewRow, SectionContext

HEADER_RE = re.compile(r"^\[(?P<content>.+)\]$")
SECTION_RANGE_RE = re.compile(r"(?P<start>\d+)\s*~\s*(?P<end>\d+)")
ITEM_RE = re.compile(r"^(?P<num>\d{1,3})\.\s+(?P<body>.+)$")
BODY_RE = re.compile(r"^(?P<word>.+?)\s+\((?P<meaning>.*)\)$")


def parse_raw_text_to_review_rows(text: str) -> list[ReviewRow]:
    sections: Dict[int, SectionContext] = {}
    items_by_section: DefaultDict[int, List[ParsedItemLine]] = defaultdict(list)
    review_rows: List[ReviewRow] = []

    current_title = ""
    current_section_id = -1

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue

        header_match = HEADER_RE.match(line)
        if header_match:
            content = header_match.group("content").strip()
            section_range = SECTION_RANGE_RE.search(content)
            if section_range:
                current_section_id += 1
                sections[current_section_id] = SectionContext(
                    source_title=current_title,
                    section_label=content,
                    section_start=int(section_range.group("start")),
                    section_end=int(section_range.group("end")),
                )
            else:
                current_title = content
            continue

        item_match = ITEM_RE.match(line)
        if not item_match:
            section = _get_or_create_default_section(sections, current_section_id, current_title)
            review_rows.append(
                ReviewRow(
                    source_title=section.source_title,
                    section_label=section.section_label,
                    item_no=None,
                    word="",
                    meaning_ko="",
                    parse_status="needs_review",
                    issue_code="unparsed_line",
                    raw_line=line,
                )
            )
            continue

        raw_item_no = int(item_match.group("num"))
        body = item_match.group("body").strip()
        body_match = BODY_RE.match(body)
        section = _get_or_create_default_section(sections, current_section_id, current_title)

        if body_match:
            word = body_match.group("word").strip()
            meaning_ko = body_match.group("meaning").strip()
            issue_code = "encoding_corruption" if "\ufffd" in line else None
            items_by_section[current_section_id].append(
                ParsedItemLine(
                    source_title=section.source_title,
                    section_label=section.section_label,
                    raw_line=line,
                    raw_item_no=raw_item_no,
                    word=word,
                    meaning_ko=meaning_ko,
                    issue_code=issue_code,
                )
            )
            continue

        review_rows.append(
            ReviewRow(
                source_title=section.source_title,
                section_label=section.section_label,
                item_no=raw_item_no,
                word="",
                meaning_ko="",
                parse_status="needs_review",
                issue_code="unparsed_line",
                raw_line=line,
            )
        )

    for section_id in sorted(items_by_section):
        section = sections[section_id]
        review_rows.extend(_build_section_review_rows(section, items_by_section[section_id]))

    review_rows.sort(key=_review_row_sort_key)
    return review_rows


def _get_or_create_default_section(
    sections: Dict[int, SectionContext],
    current_section_id: int,
    current_title: str,
) -> SectionContext:
    if current_section_id not in sections:
        sections[current_section_id] = SectionContext(
            source_title=current_title,
            section_label="",
            section_start=None,
            section_end=None,
        )
    return sections[current_section_id]


def _build_section_review_rows(section: SectionContext, items: list[ParsedItemLine]) -> list[ReviewRow]:
    rows: List[ReviewRow] = []
    assigned_items = _assign_item_numbers(section, items)
    previous_item_no: Optional[int] = None

    for item_no, item, inferred in assigned_items:
        if previous_item_no is not None and item_no is not None and item_no > previous_item_no + 1:
            rows.append(
                ReviewRow(
                    source_title=section.source_title,
                    section_label=section.section_label,
                    item_no=previous_item_no + 1,
                    word="",
                    meaning_ko="",
                    parse_status="needs_review",
                    issue_code="missing_sequence_gap",
                    raw_line=f"{previous_item_no + 1:03d}-{item_no - 1:03d} missing",
                )
            )

        issue_code = item.issue_code or ""
        parse_status = "ok"
        if inferred:
            issue_code = "item_number_inferred"
            parse_status = "needs_review"
        elif issue_code:
            parse_status = "needs_review"

        rows.append(
            ReviewRow(
                source_title=item.source_title,
                section_label=item.section_label,
                item_no=item_no,
                word=item.word,
                meaning_ko=item.meaning_ko,
                parse_status=parse_status,
                issue_code=issue_code,
                raw_line=item.raw_line,
            )
        )
        previous_item_no = item_no

    return rows


def _assign_item_numbers(
    section: SectionContext,
    items: List[ParsedItemLine],
) -> List[Tuple[Optional[int], ParsedItemLine, bool]]:
    assigned: List[Tuple[Optional[int], ParsedItemLine, bool]] = []
    previous_item_no: Optional[int] = None

    for index, item in enumerate(items):
        item_no = item.raw_item_no
        inferred = False
        if item_no is not None and _needs_inference(section, item_no, previous_item_no):
            inferred_item_no = _infer_item_number(section, items, index, previous_item_no)
            if inferred_item_no is not None:
                item_no = inferred_item_no
                inferred = True
        assigned.append((item_no, item, inferred))
        previous_item_no = item_no if item_no is not None else previous_item_no

    return assigned


def _needs_inference(
    section: SectionContext,
    item_no: int,
    previous_item_no: Optional[int],
) -> bool:
    if section.section_start is None or section.section_end is None:
        return False
    if item_no < section.section_start or item_no > section.section_end:
        return True
    if previous_item_no is not None and item_no <= previous_item_no:
        return True
    return False


def _infer_item_number(
    section: SectionContext,
    items: List[ParsedItemLine],
    current_index: int,
    previous_item_no: Optional[int],
) -> Optional[int]:
    if section.section_start is None or section.section_end is None:
        return None

    raw_item_no = items[current_index].raw_item_no
    if raw_item_no is None:
        return None

    lower_bound = section.section_start if previous_item_no is None else previous_item_no + 1
    candidates = [
        candidate
        for candidate in range(lower_bound, section.section_end + 1)
        if str(candidate).endswith(str(raw_item_no))
    ]
    if not candidates:
        return None

    next_explicit = _next_explicit_item_no(section, items, current_index + 1, previous_item_no)
    if next_explicit is not None:
        bounded_candidates = [candidate for candidate in candidates if candidate < next_explicit]
        if bounded_candidates:
            return max(bounded_candidates)

    return min(candidates)


def _next_explicit_item_no(
    section: SectionContext,
    items: List[ParsedItemLine],
    start_index: int,
    previous_item_no: Optional[int],
) -> Optional[int]:
    for item in items[start_index:]:
        if item.raw_item_no is None:
            continue
        raw_item_no = item.raw_item_no
        if section.section_start is None or section.section_end is None:
            return raw_item_no
        if raw_item_no < section.section_start or raw_item_no > section.section_end:
            continue
        if previous_item_no is not None and raw_item_no <= previous_item_no:
            continue
        return raw_item_no
    return None


def _review_row_sort_key(row: ReviewRow) -> Tuple[str, str, int, str]:
    item_no = row.item_no if row.item_no is not None else 10**9
    return (row.source_title, row.section_label, item_no, row.raw_line)
