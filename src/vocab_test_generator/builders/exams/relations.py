from __future__ import annotations

import random
from typing import List

from ...models import ExamQuestion, VocabEntry
from . import AnswerKey, ExamPaper


def build_synonym_exam_paper(entries: List[VocabEntry], title: str, count: int = 30, seed: int = 11) -> ExamPaper:
    synonym_entries = [entry for entry in entries if entry.primary_synonym()]
    selected = _select_entries(synonym_entries, count, seed)
    questions = _build_written_relation_questions(
        selected,
        first_question_type="word_to_synonym",
        second_question_type="synonym_to_word",
        first_prompt=lambda entry: entry.word,
        first_answer=lambda entry: entry.primary_synonym(),
        second_prompt=lambda entry: entry.primary_synonym(),
        second_answer=lambda entry: entry.word,
    )
    return ExamPaper(title=title, questions=questions, total_count=len(questions))


def build_synonym_answer_key(entries: List[VocabEntry], title: str, count: int = 30, seed: int = 11) -> AnswerKey:
    document = build_synonym_exam_paper(entries, title=title, count=count, seed=seed)
    return AnswerKey(title=document.title, questions=document.questions, total_count=document.total_count)


def build_antonym_exam_paper(entries: List[VocabEntry], title: str, count: int = 30, seed: int = 13) -> ExamPaper:
    antonym_entries = [entry for entry in entries if entry.primary_antonym()]
    selected = _select_entries(antonym_entries, count, seed)
    questions = _build_written_relation_questions(
        selected,
        first_question_type="word_to_antonym",
        second_question_type="antonym_to_word",
        first_prompt=lambda entry: entry.word,
        first_answer=lambda entry: entry.primary_antonym(),
        second_prompt=lambda entry: entry.primary_antonym(),
        second_answer=lambda entry: entry.word,
    )
    return ExamPaper(title=title, questions=questions, total_count=len(questions))


def build_antonym_answer_key(entries: List[VocabEntry], title: str, count: int = 30, seed: int = 13) -> AnswerKey:
    document = build_antonym_exam_paper(entries, title=title, count=count, seed=seed)
    return AnswerKey(title=document.title, questions=document.questions, total_count=document.total_count)


def build_mixed_relations_exam_paper(
    entries: List[VocabEntry],
    title: str,
    count: int = 30,
    seed: int = 17,
) -> ExamPaper:
    synonym_entries = [entry for entry in entries if entry.primary_synonym()]
    antonym_entries = [entry for entry in entries if entry.primary_antonym()]
    relation_entries = [entry for entry in entries if entry.primary_synonym() or entry.primary_antonym()]

    synonym_count = min(count // 3, len(synonym_entries))
    antonym_count = min(count // 3, len(antonym_entries))
    choice_count = count - synonym_count - antonym_count

    if len(relation_entries) < count:
        raise ValueError("Not enough unique entries for the requested mixed relation exam.")

    synonym_only_entries = [entry for entry in synonym_entries if not entry.primary_antonym()]
    antonym_only_entries = [entry for entry in antonym_entries if not entry.primary_synonym()]
    both_relation_entries = [entry for entry in relation_entries if entry.primary_synonym() and entry.primary_antonym()]

    synonym_selected = _select_entries_with_priority(
        primary_entries=synonym_only_entries,
        secondary_entries=both_relation_entries,
        count=synonym_count,
        seed=seed,
    )
    used_item_numbers = {entry.item_no for entry in synonym_selected}

    antonym_selected = _select_entries_with_priority(
        primary_entries=[entry for entry in antonym_only_entries if entry.item_no not in used_item_numbers],
        secondary_entries=[entry for entry in both_relation_entries if entry.item_no not in used_item_numbers],
        count=antonym_count,
        seed=seed + 1,
    )
    used_item_numbers.update(entry.item_no for entry in antonym_selected)

    remaining_relation_entries = [entry for entry in relation_entries if entry.item_no not in used_item_numbers]
    synonym_choice_count = choice_count // 2
    antonym_choice_count = choice_count - synonym_choice_count

    choice_synonym_only = [entry for entry in remaining_relation_entries if entry.primary_synonym() and not entry.primary_antonym()]
    choice_antonym_only = [entry for entry in remaining_relation_entries if entry.primary_antonym() and not entry.primary_synonym()]
    choice_both = [entry for entry in remaining_relation_entries if entry.primary_synonym() and entry.primary_antonym()]

    synonym_choice_selected = _select_entries_with_priority(
        primary_entries=choice_synonym_only,
        secondary_entries=choice_both,
        count=synonym_choice_count,
        seed=seed + 2,
    )
    used_item_numbers.update(entry.item_no for entry in synonym_choice_selected)

    antonym_choice_selected = _select_entries_with_priority(
        primary_entries=[entry for entry in choice_antonym_only if entry.item_no not in used_item_numbers],
        secondary_entries=[entry for entry in choice_both if entry.item_no not in used_item_numbers],
        count=antonym_choice_count,
        seed=seed + 3,
    )

    randomizer = random.Random(seed)
    questions: List[ExamQuestion] = []
    question_no = 1

    for entry in synonym_selected:
        questions.append(
            ExamQuestion(
                question_no=question_no,
                question_type="word_to_synonym",
                prompt=entry.word,
                answer=entry.primary_synonym(),
                source_item_no=entry.item_no,
            )
        )
        question_no += 1

    for entry in antonym_selected:
        questions.append(
            ExamQuestion(
                question_no=question_no,
                question_type="word_to_antonym",
                prompt=entry.word,
                answer=entry.primary_antonym(),
                source_item_no=entry.item_no,
            )
        )
        question_no += 1

    for entry in synonym_choice_selected:
        questions.append(_build_relation_choice_question(question_no, entry, entries, randomizer, use_antonym=False))
        question_no += 1

    for entry in antonym_choice_selected:
        questions.append(_build_relation_choice_question(question_no, entry, entries, randomizer, use_antonym=True))
        question_no += 1

    return ExamPaper(title=title, questions=questions, total_count=len(questions))


def build_mixed_relations_answer_key(
    entries: List[VocabEntry],
    title: str,
    count: int = 30,
    seed: int = 17,
) -> AnswerKey:
    document = build_mixed_relations_exam_paper(entries, title=title, count=count, seed=seed)
    return AnswerKey(title=document.title, questions=document.questions, total_count=document.total_count)


def _build_written_relation_questions(
    selected: List[VocabEntry],
    *,
    first_question_type: str,
    second_question_type: str,
    first_prompt,
    first_answer,
    second_prompt,
    second_answer,
) -> List[ExamQuestion]:
    split = len(selected) // 2
    questions: List[ExamQuestion] = []
    question_no = 1

    for entry in selected[:split]:
        questions.append(
            ExamQuestion(
                question_no=question_no,
                question_type=first_question_type,
                prompt=first_prompt(entry),
                answer=first_answer(entry),
                source_item_no=entry.item_no,
            )
        )
        question_no += 1

    for entry in selected[split:]:
        questions.append(
            ExamQuestion(
                question_no=question_no,
                question_type=second_question_type,
                prompt=second_prompt(entry),
                answer=second_answer(entry),
                source_item_no=entry.item_no,
            )
        )
        question_no += 1

    return questions


def _build_relation_choice_question(
    question_no: int,
    entry: VocabEntry,
    entries: List[VocabEntry],
    randomizer: random.Random,
    *,
    use_antonym: bool,
) -> ExamQuestion:
    relation_type = "antonym_choice" if use_antonym else "synonym_choice"
    correct_answer = entry.primary_antonym() if use_antonym else entry.primary_synonym()
    pool = [
        candidate.primary_antonym() if use_antonym else candidate.primary_synonym()
        for candidate in entries
        if candidate.item_no != entry.item_no
    ]
    pool = [candidate for candidate in dict.fromkeys(pool) if candidate and candidate != correct_answer]
    ranked = sorted(
        pool,
        key=lambda candidate: (-(abs(len(candidate) - len(correct_answer))), randomizer.random()),
        reverse=True,
    )
    if len(ranked) < 3:
        raise ValueError("Not enough unique relation choices to build a 4-choice relation question.")
    choices = ranked[:3] + [correct_answer]
    randomizer.shuffle(choices)
    answer_label = ["A", "B", "C", "D"][choices.index(correct_answer)]
    prompt = f"{entry.word}의 {'반의어' if use_antonym else '동의어'}"
    return ExamQuestion(
        question_no=question_no,
        question_type=relation_type,
        prompt=prompt,
        answer=f"{answer_label}. {correct_answer}",
        source_item_no=entry.item_no,
        choices=choices,
    )


def _select_entries(entries: List[VocabEntry], count: int, seed: int) -> List[VocabEntry]:
    if count <= 0:
        return []
    if len(entries) < count:
        raise ValueError("Not enough entries for the requested relation exam.")
    randomizer = random.Random(seed)
    pool = entries[:]
    randomizer.shuffle(pool)
    return pool[:count]


def _select_entries_with_priority(
    primary_entries: List[VocabEntry],
    secondary_entries: List[VocabEntry],
    count: int,
    seed: int,
) -> List[VocabEntry]:
    if count <= 0:
        return []

    primary_selected = _select_entries(primary_entries, min(count, len(primary_entries)), seed)
    remaining = count - len(primary_selected)
    if remaining <= 0:
        return primary_selected

    secondary_selected = _select_entries(secondary_entries, remaining, seed + 1000)
    return primary_selected + secondary_selected


__all__ = [
    "AnswerKey",
    "ExamPaper",
    "build_antonym_answer_key",
    "build_antonym_exam_paper",
    "build_mixed_relations_answer_key",
    "build_mixed_relations_exam_paper",
    "build_synonym_answer_key",
    "build_synonym_exam_paper",
]
