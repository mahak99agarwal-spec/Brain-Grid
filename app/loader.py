from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Literal

import streamlit as st
from pydantic import BaseModel, Field

RealmKey = Literal['world_pulse', 'number_forge', 'logic_lab', 'word_craft']


class Encounter(BaseModel):
    id: str
    realm: RealmKey
    topic: str
    format: str = 'single_choice'
    difficulty: int = Field(ge=1, le=5)
    stem: str
    options: list[str]
    answer: int = Field(ge=0)
    explanation: str
    fingerprint: str = ''

    def model_post_init(self, __context: object) -> None:
        if not self.fingerprint:
            raw = f'{self.realm}|{self.stem.strip().lower()}|' + '|'.join(o.strip().lower() for o in self.options)
            self.fingerprint = hashlib.sha256(raw.encode('utf-8')).hexdigest()[:16]


def format_badge(fmt: str) -> str:
    mapping = {
        'single_choice': 'Quick Pick',
        'assertion_reason': 'Assertion & Reason',
        'mini_caselet': 'Mini Caselet',
        'statement_roman': 'Statement Logic',
    }
    return mapping.get(fmt, fmt.replace('_', ' ').title())


@st.cache_data(show_spinner=False)
def load_realms(config_path: str = 'config/realms.json') -> dict:
    return json.loads(Path(config_path).read_text(encoding='utf-8'))


@st.cache_data(show_spinner=False)
def load_encounters(bank_path: str = 'data/encounters.jsonl') -> list[Encounter]:
    path = Path(bank_path)
    if not path.exists():
        return []
    items: list[Encounter] = []
    for line in path.read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if line:
            items.append(Encounter.model_validate(json.loads(line)))
    return items
