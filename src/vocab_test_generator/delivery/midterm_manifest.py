from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Mapping


DELIVERY_ROOT_NAME = "동대전고2-2026-1학기-중간고사-단어시험"
REPRESENTATIVE_TARGETS = (
    "한글쓰기-실전",
    "영어쓰기-실전",
    "동의어-시험",
    "반의어-시험",
)
FR_VALIDATION_SENTINELS = ("seam", "seams", "Magnus", "sweet spot")
DEFAULT_MANIFEST_PATH = Path(__file__).resolve().parents[3] / "data/delivery/dongdaejeon_g2_midterm_2026_1.json"
EXPECTED_TARGET_SLUGS = {
    "YBM-1과",
    "YBM-3과",
    "올림포스-unit01-03",
    "올림포스-unit01-04",
    "올림포스-unit01-05",
    "올림포스-unit03-02",
    "올림포스-unit03-03",
    "올림포스-unit03-04",
    "올림포스-unit03-05",
    "올림포스-unit05-02",
    "올림포스-unit05-04",
    "올림포스-unit05-05",
    "올림포스-unit05-06",
    "올림포스-unit07-01",
    "올림포스-unit07-02",
    "올림포스-unit07-04",
    "올림포스-unit07-05",
    "올림포스-unit07-06",
    "올림포스-unit09-03",
    "올림포스-unit09-04",
    "올림포스-unit09-05",
    "올림포스-unit11-01",
    "올림포스-unit11-02",
    "올림포스-unit11-03",
    "올림포스-unit11-05",
    "올림포스-unit11-06",
}
EXPECTED_YBM_STRUCTURE_KEYS = ("1과", "3과")
EXPECTED_YBM_VOCAB_KEYS = ("1과", "3과")
EXPECTED_OLYMPOS_RANGE_BUNDLES = (
    "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_01_03.json",
    "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_05_07.json",
    "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_09_11.json",
)
EXPECTED_REPRESENTATIVE_MAP = {
    "한글쓰기-실전": "writing/korean_writing_test.html",
    "영어쓰기-실전": "writing/english_writing_test.html",
    "동의어-시험": "relations/synonym_test.html",
    "반의어-시험": "relations/antonym_test.html",
}
VALID_PROVIDERS = {"ybm", "olympos"}
YBM_LESSON_KEYS_BY_SOURCE_UNIT = {
    "lesson01": "1과",
    "lesson03": "3과",
}
EXPECTED_TARGET_CONTRACT_BY_SLUG = {
    "YBM-1과": {
        "provider": "ybm",
        "source_unit": "lesson01",
        "item_no": "01",
        "structure_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/본문연습데이터/교과서/YBM박 영어1(고2)/lesson01/MD 정제본/lesson1_main_text_passage_csv_final_v2.csv",
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/data/csv/동대전고2_YBM박영어I_1과_기본어휘.csv",
        "range_bundle_json": None,
        "item_json": None,
    },
    "YBM-3과": {
        "provider": "ybm",
        "source_unit": "lesson03",
        "item_no": "01",
        "structure_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/본문연습데이터/교과서/YBM박 영어1(고2)/lesson03/lesson3_passage_csv.csv",
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/data/csv/동대전고2_YBM박영어I_3과_기본어휘.csv",
        "range_bundle_json": None,
        "item_json": None,
    },
    "올림포스-unit01-03": {
        "provider": "olympos",
        "source_unit": "unit01",
        "item_no": "03",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit01/json/items/unit01_03.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_01_03.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit01/json/items/unit01_03.json",
    },
    "올림포스-unit01-04": {
        "provider": "olympos",
        "source_unit": "unit01",
        "item_no": "04",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit01/json/items/unit01_04.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_01_03.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit01/json/items/unit01_04.json",
    },
    "올림포스-unit01-05": {
        "provider": "olympos",
        "source_unit": "unit01",
        "item_no": "05",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit01/json/items/unit01_05.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_01_03.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit01/json/items/unit01_05.json",
    },
    "올림포스-unit03-02": {
        "provider": "olympos",
        "source_unit": "unit03",
        "item_no": "02",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit03/json/items/unit03_02.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_01_03.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit03/json/items/unit03_02.json",
    },
    "올림포스-unit03-03": {
        "provider": "olympos",
        "source_unit": "unit03",
        "item_no": "03",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit03/json/items/unit03_03.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_01_03.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit03/json/items/unit03_03.json",
    },
    "올림포스-unit03-04": {
        "provider": "olympos",
        "source_unit": "unit03",
        "item_no": "04",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit03/json/items/unit03_04.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_01_03.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit03/json/items/unit03_04.json",
    },
    "올림포스-unit03-05": {
        "provider": "olympos",
        "source_unit": "unit03",
        "item_no": "05",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit03/json/items/unit03_05.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_01_03.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit03/json/items/unit03_05.json",
    },
    "올림포스-unit05-02": {
        "provider": "olympos",
        "source_unit": "unit05",
        "item_no": "02",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit05/json/items/unit05_02.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_05_07.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit05/json/items/unit05_02.json",
    },
    "올림포스-unit05-04": {
        "provider": "olympos",
        "source_unit": "unit05",
        "item_no": "04",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit05/json/items/unit05_04.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_05_07.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit05/json/items/unit05_04.json",
    },
    "올림포스-unit05-05": {
        "provider": "olympos",
        "source_unit": "unit05",
        "item_no": "05",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit05/json/items/unit05_05.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_05_07.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit05/json/items/unit05_05.json",
    },
    "올림포스-unit05-06": {
        "provider": "olympos",
        "source_unit": "unit05",
        "item_no": "06",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit05/json/items/unit05_06.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_05_07.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit05/json/items/unit05_06.json",
    },
    "올림포스-unit07-01": {
        "provider": "olympos",
        "source_unit": "unit07",
        "item_no": "01",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit07/json/items/unit07_01.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_05_07.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit07/json/items/unit07_01.json",
    },
    "올림포스-unit07-02": {
        "provider": "olympos",
        "source_unit": "unit07",
        "item_no": "02",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit07/json/items/unit07_02.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_05_07.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit07/json/items/unit07_02.json",
    },
    "올림포스-unit07-04": {
        "provider": "olympos",
        "source_unit": "unit07",
        "item_no": "04",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit07/json/items/unit07_04.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_05_07.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit07/json/items/unit07_04.json",
    },
    "올림포스-unit07-05": {
        "provider": "olympos",
        "source_unit": "unit07",
        "item_no": "05",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit07/json/items/unit07_05.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_05_07.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit07/json/items/unit07_05.json",
    },
    "올림포스-unit07-06": {
        "provider": "olympos",
        "source_unit": "unit07",
        "item_no": "06",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit07/json/items/unit07_06.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_05_07.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit07/json/items/unit07_06.json",
    },
    "올림포스-unit09-03": {
        "provider": "olympos",
        "source_unit": "unit09",
        "item_no": "03",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit09/json/items/unit09_03.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_09_11.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit09/json/items/unit09_03.json",
    },
    "올림포스-unit09-04": {
        "provider": "olympos",
        "source_unit": "unit09",
        "item_no": "04",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit09/json/items/unit09_04.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_09_11.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit09/json/items/unit09_04.json",
    },
    "올림포스-unit09-05": {
        "provider": "olympos",
        "source_unit": "unit09",
        "item_no": "05",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit09/json/items/unit09_05.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_09_11.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit09/json/items/unit09_05.json",
    },
    "올림포스-unit11-01": {
        "provider": "olympos",
        "source_unit": "unit11",
        "item_no": "01",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit11/json/items/unit11_01.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_09_11.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit11/json/items/unit11_01.json",
    },
    "올림포스-unit11-02": {
        "provider": "olympos",
        "source_unit": "unit11",
        "item_no": "02",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit11/json/items/unit11_02.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_09_11.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit11/json/items/unit11_02.json",
    },
    "올림포스-unit11-03": {
        "provider": "olympos",
        "source_unit": "unit11",
        "item_no": "03",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit11/json/items/unit11_03.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_09_11.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit11/json/items/unit11_03.json",
    },
    "올림포스-unit11-05": {
        "provider": "olympos",
        "source_unit": "unit11",
        "item_no": "05",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit11/json/items/unit11_05.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_09_11.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit11/json/items/unit11_05.json",
    },
    "올림포스-unit11-06": {
        "provider": "olympos",
        "source_unit": "unit11",
        "item_no": "06",
        "structure_csv": None,
        "vocab_csv": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit11/json/items/unit11_06.json",
        "range_bundle_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/동대전고2-시험범위/올림포스/extracted_09_11.json",
        "item_json": "/Volumes/Developer/mikekangmoltbot-work/Desktop/앱개발/Lexie/데이터/올림포스/2026올림포스 전국연합학력평가 기출문제 고2/units/unit11/json/items/unit11_06.json",
    },
}


@dataclass(frozen=True)
class PassageTarget:
    slug: str
    provider: str
    vocab_csv: str
    structure_csv: str | None
    range_bundle_json: str | None
    item_json: str | None
    source_unit: str | None
    item_no: str
    output_title: str


@dataclass(frozen=True)
class MidtermManifest:
    delivery_root_name: str
    targets: tuple[PassageTarget, ...]
    representative_targets: dict[str, str]
    fr_validation_sentinels: tuple[str, ...]
    ybm_structure_csvs: dict[str, str]
    ybm_vocab_csvs: dict[str, str]
    olympos_range_bundles: tuple[str, ...]
    olympos_item_json_root: str

    @classmethod
    def from_dict(cls, payload: Mapping[str, Any]) -> "MidtermManifest":
        delivery_root_name = _require_str(payload, "delivery_root_name")
        if delivery_root_name != DELIVERY_ROOT_NAME:
            raise ValueError(
                f"Expected delivery_root_name {DELIVERY_ROOT_NAME!r}, got {delivery_root_name!r}."
            )

        representative_targets = _require_dict_of_str(payload, "representative_targets")
        if representative_targets != EXPECTED_REPRESENTATIVE_MAP:
            raise ValueError(
                "Representative target mapping does not match the approved contract."
            )

        fr_validation_sentinels = _require_str_sequence(payload, "fr_validation_sentinels")
        if tuple(fr_validation_sentinels) != FR_VALIDATION_SENTINELS:
            raise ValueError("FR validation sentinel words do not match the approved contract.")

        ybm_structure_csvs = _require_dict_of_str(payload, "ybm_structure_csvs")
        if set(ybm_structure_csvs) != set(EXPECTED_YBM_STRUCTURE_KEYS):
            raise ValueError("YBM structure CSV mapping must contain lessons 1 and 3 only.")

        ybm_vocab_csvs = _require_dict_of_str(payload, "ybm_vocab_csvs")
        if set(ybm_vocab_csvs) != set(EXPECTED_YBM_VOCAB_KEYS):
            raise ValueError("YBM vocab CSV mapping must contain lessons 1 and 3 only.")

        olympos_range_bundles = tuple(_require_str_sequence(payload, "olympos_range_bundles"))
        if set(olympos_range_bundles) != set(EXPECTED_OLYMPOS_RANGE_BUNDLES):
            raise ValueError("OlympOS extracted bundle paths do not match the approved contract.")

        olympos_item_json_root = _require_str(payload, "olympos_item_json_root")

        targets_payload = _require_list_of_dicts(payload, "targets")
        targets = tuple(_build_target(entry) for entry in targets_payload)
        _validate_targets(
            targets,
            ybm_structure_csvs=ybm_structure_csvs,
            ybm_vocab_csvs=ybm_vocab_csvs,
            olympos_range_bundles=olympos_range_bundles,
            olympos_item_json_root=olympos_item_json_root,
        )
        if len(targets) != len(EXPECTED_TARGET_SLUGS):
            raise ValueError("Midterm manifest must contain 26 approved targets.")
        if {target.slug for target in targets} != EXPECTED_TARGET_SLUGS:
            raise ValueError("Midterm manifest target slugs do not match the approved contract.")
        for target in targets:
            _validate_target_contract(target)

        return cls(
            delivery_root_name=delivery_root_name,
            targets=targets,
            representative_targets=dict(representative_targets),
            fr_validation_sentinels=tuple(fr_validation_sentinels),
            ybm_structure_csvs=dict(ybm_structure_csvs),
            ybm_vocab_csvs=dict(ybm_vocab_csvs),
            olympos_range_bundles=olympos_range_bundles,
            olympos_item_json_root=olympos_item_json_root,
        )


def load_midterm_manifest(path: Path | str = DEFAULT_MANIFEST_PATH) -> MidtermManifest:
    manifest_path = Path(path)
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError("Manifest file must contain a JSON object.")
    return MidtermManifest.from_dict(payload)


def _build_target(entry: Mapping[str, Any]) -> PassageTarget:
    return PassageTarget(
        slug=_require_str(entry, "slug"),
        provider=_require_str(entry, "provider"),
        vocab_csv=_require_str(entry, "vocab_csv"),
        structure_csv=_require_optional_str(entry, "structure_csv"),
        range_bundle_json=_require_optional_str(entry, "range_bundle_json"),
        item_json=_require_optional_str(entry, "item_json"),
        source_unit=_require_optional_str(entry, "source_unit"),
        item_no=_require_str(entry, "item_no"),
        output_title=_require_str(entry, "output_title"),
    )


def _validate_targets(
    targets: tuple[PassageTarget, ...],
    *,
    ybm_structure_csvs: Mapping[str, str],
    ybm_vocab_csvs: Mapping[str, str],
    olympos_range_bundles: tuple[str, ...],
    olympos_item_json_root: str,
) -> None:
    for target in targets:
        if target.provider not in VALID_PROVIDERS:
            raise ValueError(f"Unsupported provider {target.provider!r} for target {target.slug!r}.")
        if target.provider == "ybm":
            _validate_ybm_target(target, ybm_structure_csvs=ybm_structure_csvs, ybm_vocab_csvs=ybm_vocab_csvs)
        else:
            _validate_olympos_target(
                target,
                olympos_range_bundles=olympos_range_bundles,
                olympos_item_json_root=olympos_item_json_root,
            )


def _validate_ybm_target(
    target: PassageTarget,
    *,
    ybm_structure_csvs: Mapping[str, str],
    ybm_vocab_csvs: Mapping[str, str],
) -> None:
    lesson_key = YBM_LESSON_KEYS_BY_SOURCE_UNIT.get(target.source_unit or "")
    if lesson_key is None:
        raise ValueError(f"YBM target {target.slug!r} must use lesson01 or lesson03 source_unit.")
    if target.structure_csv != ybm_structure_csvs[lesson_key]:
        raise ValueError(f"YBM target {target.slug!r} has an invalid structure_csv path.")
    if target.vocab_csv != ybm_vocab_csvs[lesson_key]:
        raise ValueError(f"YBM target {target.slug!r} has an invalid vocab_csv path.")
    if target.range_bundle_json is not None or target.item_json is not None:
        raise ValueError(f"YBM target {target.slug!r} must not define OlympOS source paths.")


def _validate_olympos_target(
    target: PassageTarget,
    *,
    olympos_range_bundles: tuple[str, ...],
    olympos_item_json_root: str,
) -> None:
    if target.source_unit is None:
        raise ValueError(f"OlympOS target {target.slug!r} requires source_unit.")
    if target.range_bundle_json is None or target.item_json is None:
        raise ValueError(f"OlympOS target {target.slug!r} requires range_bundle_json and item_json.")
    if target.structure_csv is not None:
        raise ValueError(f"OlympOS target {target.slug!r} must not define structure_csv.")
    if target.range_bundle_json not in olympos_range_bundles:
        raise ValueError(f"OlympOS target {target.slug!r} has an invalid range_bundle_json path.")
    expected_item_json = f"{olympos_item_json_root}/{target.source_unit}/json/items/{target.source_unit}_{target.item_no}.json"
    if target.item_json != expected_item_json:
        raise ValueError(f"OlympOS target {target.slug!r} has an invalid item_json path.")
    if target.vocab_csv != target.item_json:
        raise ValueError(f"OlympOS target {target.slug!r} must mirror item_json in vocab_csv.")


def _validate_target_contract(target: PassageTarget) -> None:
    expected = EXPECTED_TARGET_CONTRACT_BY_SLUG.get(target.slug)
    if expected is None:
        raise ValueError(f"Unexpected target slug {target.slug!r}.")
    if target.provider != expected["provider"]:
        raise ValueError(f"Target {target.slug!r} has an invalid provider.")
    if target.source_unit != expected["source_unit"]:
        raise ValueError(f"Target {target.slug!r} has an invalid source_unit.")
    if target.item_no != expected["item_no"]:
        raise ValueError(f"Target {target.slug!r} has an invalid item_no.")
    if target.structure_csv != expected["structure_csv"]:
        raise ValueError(f"Target {target.slug!r} has an invalid structure_csv.")
    if target.vocab_csv != expected["vocab_csv"]:
        raise ValueError(f"Target {target.slug!r} has an invalid vocab_csv.")
    if target.range_bundle_json != expected["range_bundle_json"]:
        raise ValueError(f"Target {target.slug!r} has an invalid range_bundle_json.")
    if target.item_json != expected["item_json"]:
        raise ValueError(f"Target {target.slug!r} has an invalid item_json.")


def _require_str(payload: Mapping[str, Any], key: str) -> str:
    value = payload.get(key)
    if not isinstance(value, str) or not value:
        raise ValueError(f"Manifest field {key!r} must be a non-empty string.")
    return value


def _require_optional_str(payload: Mapping[str, Any], key: str) -> str | None:
    if key not in payload or payload[key] is None:
        return None
    value = payload[key]
    if not isinstance(value, str) or not value:
        raise ValueError(f"Manifest field {key!r} must be a string or null.")
    return value


def _require_dict_of_str(payload: Mapping[str, Any], key: str) -> dict[str, str]:
    value = payload.get(key)
    if not isinstance(value, dict):
        raise ValueError(f"Manifest field {key!r} must be an object.")
    result: dict[str, str] = {}
    for mapping_key, mapping_value in value.items():
        if not isinstance(mapping_key, str) or not isinstance(mapping_value, str) or not mapping_value:
            raise ValueError(f"Manifest field {key!r} must map strings to non-empty strings.")
        result[mapping_key] = mapping_value
    return result


def _require_str_sequence(payload: Mapping[str, Any], key: str) -> list[str]:
    value = payload.get(key)
    if not isinstance(value, list) or not value:
        raise ValueError(f"Manifest field {key!r} must be a non-empty array.")
    result: list[str] = []
    for entry in value:
        if not isinstance(entry, str) or not entry:
            raise ValueError(f"Manifest field {key!r} must contain only non-empty strings.")
        result.append(entry)
    return result


def _require_list_of_dicts(payload: Mapping[str, Any], key: str) -> list[Mapping[str, Any]]:
    value = payload.get(key)
    if not isinstance(value, list) or not value:
        raise ValueError(f"Manifest field {key!r} must be a non-empty array.")
    result: list[Mapping[str, Any]] = []
    for entry in value:
        if not isinstance(entry, dict):
            raise ValueError(f"Manifest field {key!r} must contain only objects.")
        result.append(entry)
    return result
