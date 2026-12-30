from __future__ import annotations

import random
from typing import Any

from app.loader import Encounter


def init_player_state(state: dict[str, Any], realms_cfg: dict[str, Any]) -> None:
    state.setdefault('xp', 0)
    state.setdefault('streak', 0)
    state.setdefault('shields', 3)
    state.setdefault('cleared', 0)
    state.setdefault('seen_hashes', [])
    state.setdefault('realm_rank', {k: 1 for k in realms_cfg['realms']})
    state.setdefault('last_format', '')
    state.setdefault('active_id', None)
    state.setdefault('last_result', None)
    state.setdefault('read_drops', [])
    state.setdefault('bookmarks', [])


def current_level(xp: int) -> int:
    return max(1, xp // 100 + 1)


def rank_label(rank_tier: int, ranks: list[str]) -> str:
    idx = max(0, min(len(ranks) - 1, rank_tier - 1))
    return ranks[idx]


def pick_encounter(
    encounters: list[Encounter],
    realm: str,
    seen_hashes: list[str],
    target_rank: int,
    last_format: str,
) -> Encounter | None:
    pool = [e for e in encounters if e.realm == realm]
    if not pool:
        return None
    seen = set(seen_hashes)
    unseen = [e for e in pool if e.fingerprint not in seen]
    candidates = unseen if unseen else pool
    ranked = sorted(candidates, key=lambda e: (abs(e.difficulty - target_rank), e.format == last_format))
    top_band = ranked[: max(1, min(3, len(ranked)))]
    return random.choice(top_band)


def apply_answer(
    state: dict[str, Any],
    encounter: Encounter,
    selected_idx: int,
    realms_cfg: dict[str, Any],
) -> dict[str, Any]:
    correct = selected_idx == encounter.answer
    base_xp = int(realms_cfg.get('xp_per_correct', 20))
    step = int(realms_cfg.get('streak_bonus_step', 3))
    penalty_ratio = float(realms_cfg.get('wrong_penalty_ratio', 0.25))

    if encounter.fingerprint not in state['seen_hashes']:
        state['seen_hashes'].append(encounter.fingerprint)

    realm_ranks = state['realm_rank']
    cur_rank = realm_ranks.get(encounter.realm, 1)

    if correct:
        state['streak'] += 1
        state['cleared'] += 1
        mult = 1.0 + (state['streak'] // max(1, step)) * 0.25
        delta_xp = int(round(base_xp * mult))
        state['xp'] += delta_xp
        if state['streak'] % step == 0 and cur_rank < 5:
            realm_ranks[encounter.realm] = cur_rank + 1
        result = {
            'encounter_id': encounter.id,
            'correct': True,
            'delta_xp': delta_xp,
            'explanation': encounter.explanation,
            'correct_option': encounter.options[encounter.answer],
        }
    else:
        state['streak'] = 0
        state['shields'] = max(0, state['shields'] - 1)
        delta_xp = -int(round(base_xp * penalty_ratio))
        state['xp'] = max(0, state['xp'] + delta_xp)
        if cur_rank > 1:
            realm_ranks[encounter.realm] = cur_rank - 1
        result = {
            'encounter_id': encounter.id,
            'correct': False,
            'delta_xp': delta_xp,
            'explanation': encounter.explanation,
            'correct_option': encounter.options[encounter.answer],
        }

    state['last_format'] = encounter.format
    state['last_result'] = result
    return result
