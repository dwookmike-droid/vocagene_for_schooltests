from __future__ import annotations

import random
from typing import List

from .models import ExamDocument, ExamQuestion, VocabEntry


def build_synonym_exam(entries: List[VocabEntry], title: str, count: int = 30, seed: int = 11) -> ExamDocument:
    synonym_entries = [entry for entry in entries if entry.primary_synonym()]
    selected = _select_entries(synonym_entries, count, seed)
    split = len(selected) // 2
    questions: List[ExamQuestion] = []
    question_no = 1

    for entry in selected[:split]:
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

    for entry in selected[split:]:
        questions.append(
            ExamQuestion(
                question_no=question_no,
                question_type="synonym_to_word",
                prompt=entry.primary_synonym(),
                answer=entry.word,
                source_item_no=entry.item_no,
            )
        )
        question_no += 1

    return ExamDocument(title=title, questions=questions, total_count=len(questions))


def build_antonym_exam(entries: List[VocabEntry], title: str, count: int = 30, seed: int = 13) -> ExamDocument:
    antonym_entries = [entry for entry in entries if entry.primary_antonym()]
    selected = _select_entries(antonym_entries, count, seed)
    split = len(selected) // 2
    questions: List[ExamQuestion] = []
    question_no = 1

    for entry in selected[:split]:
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

    for entry in selected[split:]:
        questions.append(
            ExamQuestion(
                question_no=question_no,
                question_type="antonym_to_word",
                prompt=entry.primary_antonym(),
                answer=entry.word,
                source_item_no=entry.item_no,
            )
        )
        question_no += 1

    return ExamDocument(title=title, questions=questions, total_count=len(questions))


def build_mixed_relations_exam(entries: List[VocabEntry], title: str, count: int = 30, seed: int = 17) -> ExamDocument:
    synonym_entries = [entry for entry in entries if entry.primary_synonym()]
    antonym_entries = [entry for entry in entries if entry.primary_antonym()]

    synonym_count = min(count // 3, len(synonym_entries))
    antonym_count = min(count // 3, len(antonym_entries))
    choice_count = count - synonym_count - antonym_count

    synonym_selected = _select_entries(synonym_entries, synonym_count, seed)
    antonym_selected = _select_entries(antonym_entries, antonym_count, seed + 1)
    choice_selected = _select_entries(antonym_entries + synonym_entries, choice_count, seed + 2)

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

    for entry in choice_selected:
        questions.append(_build_relation_choice_question(question_no, entry, entries, randomizer))
        question_no += 1

    return ExamDocument(title=title, questions=questions, total_count=len(questions))


def _build_relation_choice_question(
    question_no: int,
    entry: VocabEntry,
    entries: List[VocabEntry],
    randomizer: random.Random,
) -> ExamQuestion:
    use_antonym = bool(entry.primary_antonym()) and (not entry.primary_synonym() or question_no % 2 == 0)
    relation_type = "antonym_choice" if use_antonym else "synonym_choice"
    correct_answer = entry.primary_antonym() if use_antonym else entry.primary_synonym()
    pool = [
        candidate.primary_antonym() if use_antonym else candidate.primary_synonym()
        for candidate in entries
        if candidate.item_no != entry.item_no
    ]
    pool = [candidate for candidate in pool if candidate]
    pool = list(dict.fromkeys(pool))
    ranked = sorted(
        pool,
        key=lambda candidate: (-(abs(len(candidate) - len(correct_answer))), randomizer.random()),
        reverse=True,
    )
    choices = ranked[:3]
    if correct_answer not in choices:
        choices.append(correct_answer)
    choices = list(dict.fromkeys(choices))
    while len(choices) < 4 and pool:
        filler = randomizer.choice(pool)
        if filler not in choices:
            choices.append(filler)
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
