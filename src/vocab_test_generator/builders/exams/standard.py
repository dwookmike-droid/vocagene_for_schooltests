from __future__ import annotations

import random
from typing import Dict, List, Optional

from ...models import ExamQuestion, VocabEntry
from . import AnswerKey, ExamPaper


QUESTION_TYPES = ("word_to_meaning", "meaning_to_word", "multiple_choice")


def build_standard_exam_paper(
    entries: List[VocabEntry],
    title: str,
    count: int = 30,
    seed: int = 7,
    question_type_counts: Optional[Dict[str, int]] = None,
) -> ExamPaper:
    if not entries:
        raise ValueError("No vocab entries provided.")

    type_counts = _resolve_type_counts(count, question_type_counts)
    requested_count = sum(type_counts.values())
    usable_count = min(requested_count, len(entries))
    if usable_count < requested_count:
        raise ValueError("Not enough vocab entries to satisfy the requested question counts.")

    randomizer = random.Random(seed)
    pool = entries[:]
    randomizer.shuffle(pool)
    selected_entries = pool[:usable_count]

    questions: List[ExamQuestion] = []
    question_no = 1
    cursor = 0
    for question_type in QUESTION_TYPES:
        section_count = type_counts[question_type]
        section_entries = selected_entries[cursor : cursor + section_count]
        cursor += section_count
        for entry in section_entries:
            if question_type == "word_to_meaning":
                questions.append(
                    ExamQuestion(
                        question_no=question_no,
                        question_type=question_type,
                        prompt=entry.word,
                        answer=entry.meaning_ko,
                        source_item_no=entry.item_no,
                    )
                )
            elif question_type == "meaning_to_word":
                questions.append(
                    ExamQuestion(
                        question_no=question_no,
                        question_type=question_type,
                        prompt=entry.meaning_ko,
                        answer=entry.word,
                        source_item_no=entry.item_no,
                    )
                )
            else:
                questions.append(_build_multiple_choice_question(question_no, entry, entries, randomizer))
            question_no += 1

    return ExamPaper(title=title, questions=questions, total_count=len(questions))


def build_standard_answer_key(
    entries: List[VocabEntry],
    title: str,
    count: int = 30,
    seed: int = 7,
    question_type_counts: Optional[Dict[str, int]] = None,
) -> AnswerKey:
    document = build_standard_exam_paper(
        entries,
        title=title,
        count=count,
        seed=seed,
        question_type_counts=question_type_counts,
    )
    return AnswerKey(title=document.title, questions=document.questions, total_count=document.total_count)


def summarize_answers(document: AnswerKey) -> Dict[int, str]:
    return {question.question_no: question.answer for question in document.questions}


def _build_multiple_choice_question(
    question_no: int,
    entry: VocabEntry,
    entries: List[VocabEntry],
    randomizer: random.Random,
) -> ExamQuestion:
    distractor_candidates = [candidate for candidate in entries if candidate.item_no != entry.item_no]
    ranked_distractors = sorted(
        distractor_candidates,
        key=lambda candidate: (
            _meaning_similarity_score(entry, candidate),
            randomizer.random(),
        ),
        reverse=True,
    )
    distractor_meanings = []
    for candidate in ranked_distractors:
        meaning = candidate.meaning_ko
        if meaning == entry.meaning_ko or meaning in distractor_meanings:
            continue
        distractor_meanings.append(meaning)
        if len(distractor_meanings) == 3:
            break

    if len(distractor_meanings) < 3:
        raise ValueError("Not enough unique meanings to build a 4-choice multiple-choice question.")

    choices = distractor_meanings + [entry.meaning_ko]
    randomizer.shuffle(choices)
    answer_label = _choice_label(choices.index(entry.meaning_ko))
    return ExamQuestion(
        question_no=question_no,
        question_type="multiple_choice",
        prompt=entry.word,
        answer=f"{answer_label}. {entry.meaning_ko}",
        source_item_no=entry.item_no,
        choices=choices,
    )


def _resolve_type_counts(
    count: int,
    question_type_counts: Optional[Dict[str, int]],
) -> Dict[str, int]:
    if question_type_counts is None:
        base, remainder = divmod(count, len(QUESTION_TYPES))
        resolved = {question_type: base for question_type in QUESTION_TYPES}
        for question_type in QUESTION_TYPES[:remainder]:
            resolved[question_type] += 1
        return resolved

    resolved = {question_type: question_type_counts.get(question_type, 0) for question_type in QUESTION_TYPES}
    invalid = [question_type for question_type, value in resolved.items() if value < 0]
    if invalid:
        raise ValueError(f"Question counts must be non-negative: {', '.join(invalid)}")
    if sum(resolved.values()) <= 0:
        raise ValueError("At least one question must be requested.")
    return resolved


def _choice_label(index: int) -> str:
    return ["A", "B", "C", "D"][index]


def _meaning_similarity_score(target: VocabEntry, candidate: VocabEntry) -> int:
    target_meaning = target.meaning_ko
    candidate_meaning = candidate.meaning_ko

    score = 0
    score -= abs(len(target_meaning) - len(candidate_meaning))
    score -= abs(target.word.count(" ") - candidate.word.count(" "))
    if target_meaning.count(",") == candidate_meaning.count(","):
        score += 4
    if ("(" in target_meaning) == ("(" in candidate_meaning):
        score += 3
    if ("~" in target_meaning) == ("~" in candidate_meaning):
        score += 2
    if candidate.primary_synonym() and target.primary_synonym():
        score += 1
    return score


__all__ = [
    "AnswerKey",
    "ExamPaper",
    "QUESTION_TYPES",
    "build_standard_answer_key",
    "build_standard_exam_paper",
    "summarize_answers",
]
