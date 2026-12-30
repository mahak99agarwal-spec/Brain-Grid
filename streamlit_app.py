from __future__ import annotations

import html
import json
import streamlit as st

from app.engine import apply_answer, current_level, init_player_state, pick_encounter, rank_label
from app.intel_feed import fetch_daily_drops
from app.loader import format_badge, load_encounters, load_realms
from app.theme import apply_game_theme


realms_cfg = load_realms()
st.set_page_config(
    page_title=realms_cfg.get('app_title', 'BrainGrid'),
    layout='wide',
    initial_sidebar_state='collapsed',
)
apply_game_theme()

state = st.session_state
init_player_state(state, realms_cfg)

encounters = load_encounters()
realms = realms_cfg['realms']
ranks = realms_cfg['ranks']
daily_goal = int(realms_cfg.get('daily_goal', 20))
drop_xp = int(realms_cfg.get('daily_drop_xp', 5))

# Header + Save/Reset Popover (kept out of main tabs)
hdr_left, hdr_right = st.columns([5, 1.5], vertical_alignment='center')
with hdr_left:
    st.markdown(f"<div class='bg-brand-title'>{html.escape(realms_cfg.get('app_title', 'BrainGrid'))}</div>", unsafe_allow_html=True)
with hdr_right:
    with st.popover('⚙️ Save / Reset', use_container_width=True):
        snapshot = {
            'xp': state['xp'],
            'streak': state['streak'],
            'shields': state['shields'],
            'cleared': state['cleared'],
            'realm_rank': state['realm_rank'],
            'seen_hashes': state['seen_hashes'],
            'read_drops': state['read_drops'],
            'bookmarks': state['bookmarks'],
        }
        st.download_button(
            'Export Save JSON',
            data=json.dumps(snapshot, indent=2),
            file_name='braingrid_save.json',
            use_container_width=True,
        )
        uploaded_save = st.file_uploader('Import Save JSON', type=['json'], key='save_uploader')
        if uploaded_save is not None:
            try:
                loaded = json.loads(uploaded_save.getvalue().decode('utf-8'))
                for k in ('xp', 'streak', 'shields', 'cleared', 'realm_rank', 'seen_hashes', 'read_drops', 'bookmarks'):
                    if k in loaded:
                        state[k] = loaded[k]
                state['last_result'] = None
                state['active_id'] = None
                st.success('Save restored!')
                st.rerun()
            except Exception:
                st.error('Invalid save file.')
        if st.button('Restore Shields (3)', type='secondary', use_container_width=True):
            state['shields'] = 3
            st.rerun()
        if st.button('Reset Run', use_container_width=True):
            state.clear()
            st.rerun()

# Compact Top HUD Strip
lvl = current_level(state['xp'])
st.markdown(
    f"""
    <div class='bg-hud-strip'>
      <div class='bg-hud-cell'><div class='bg-hud-label'>Level</div><div class='bg-hud-val'>{lvl}</div></div>
      <div class='bg-hud-cell'><div class='bg-hud-label'>XP</div><div class='bg-hud-val'>{state['xp']}</div></div>
      <div class='bg-hud-cell'><div class='bg-hud-label'>Streak</div><div class='bg-hud-val'>{state['streak']}x</div></div>
      <div class='bg-hud-cell'><div class='bg-hud-label'>Shields</div><div class='bg-hud-val'>{state['shields']}</div></div>
      <div class='bg-hud-cell'><div class='bg-hud-label'>Goal</div><div class='bg-hud-val'>{state['cleared']}/{daily_goal}</div></div>
    </div>
    """,
    unsafe_allow_html=True,
)
st.progress(min(1.0, state['cleared'] / max(1, daily_goal)))

tab_arena, tab_drops = st.tabs(['⚔️ Arena', '📡 Daily Drop'])

# ---------------- ARENA ----------------
with tab_arena:
    realm_keys = list(realms.keys())
    selected_realm = st.selectbox(
        'Choose Realm',
        options=realm_keys,
        format_func=lambda k: f"{realms[k]['icon']} {realms[k]['label']} ({rank_label(state['realm_rank'][k], ranks)})",
    )

    active = next((e for e in encounters if e.id == state['active_id']), None)
    if active is None or active.realm != selected_realm:
        active = pick_encounter(
            encounters=encounters,
            realm=selected_realm,
            seen_hashes=state['seen_hashes'],
            target_rank=state['realm_rank'][selected_realm],
            last_format=state['last_format'],
        )
        state['active_id'] = active.id if active else None
        if state.get('last_result') and state['last_result'].get('encounter_id') != state['active_id']:
            state['last_result'] = None

    if active is None:
        st.info('No encounters loaded yet.')
    else:
        realm_meta = realms[active.realm]
        badge_html = (
            f"<span class='bg-pill'>{html.escape(active.topic)}</span>"
            f"<span class='bg-pill'>{html.escape(rank_label(active.difficulty, ranks))}</span>"
            f"<span class='bg-pill'>{html.escape(format_badge(active.format))}</span>"
        )
        st.markdown(
            f"""
            <div class='bg-card'>
              <div class='bg-card-header-amber'>{realm_meta['icon']} {html.escape(realm_meta['label'])} Encounter</div>
              <div class='bg-card-body'>
                <div style='margin-bottom:0.55rem;'>{badge_html}</div>
                <div style='font-size:1.15rem;font-weight:800;color:#1F2A4D;'>{html.escape(active.stem)}</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        res = state.get('last_result')
        already_answered = bool(res and res.get('encounter_id') == active.id)

        choice = st.radio(
            'Select your answer',
            options=list(range(len(active.options))),
            index=None,
            format_func=lambda i: active.options[i],
            key=f'q_{active.id}',
            disabled=already_answered,
        )

        c1, c2 = st.columns([1, 1])
        with c1:
            if st.button('Lock In', type='primary', disabled=(choice is None or already_answered), use_container_width=True):
                apply_answer(state, active, choice, realms_cfg)
                st.rerun()
        with c2:
            if already_answered and st.button('Next Encounter', type='secondary', use_container_width=True):
                state['last_result'] = None
                state['active_id'] = None
                st.rerun()

        if already_answered and res is not None:
            feedback_text = (
                f"Hit! ({res['delta_xp']:+d} XP) — {res['explanation']}"
                if res['correct']
                else f"Shield lost! ({res['delta_xp']:+d} XP) • Answer: {res['correct_option']} — {res['explanation']}"
            )
            (st.success if res['correct'] else st.warning)(feedback_text)

# ---------------- DAILY DROP ----------------
with tab_drops:
    top_a, top_b, top_c = st.columns([3, 1.4, 1.4], vertical_alignment='center')
    with top_a:
        categories = ['All', 'FPI', 'Enforcement', 'Regulations', 'Market Ops', 'Saved']
        selected_cat = st.pills('Filter Intel', options=categories, default='All')
    with top_b:
        st.caption(f"Saved Tray: {len(state['bookmarks'])} items")
    with top_c:
        if st.button('Refresh Intel', type='secondary', use_container_width=True):
            fetch_daily_drops.clear()
            st.rerun()

    drops = fetch_daily_drops()
    if selected_cat == 'Saved':
        saved_set = set(state['bookmarks'])
        filtered = [d for d in drops if d.get('id') in saved_set]
    elif selected_cat and selected_cat != 'All':
        filtered = [d for d in drops if d.get('category') == selected_cat]
    else:
        filtered = drops

    if not filtered:
        st.info('No intel cards match this filter yet.')
    else:
        for drop in filtered:
            drop_id = drop.get('id', drop['title'])
            is_read = drop_id in state['read_drops']
            is_saved = drop_id in state['bookmarks']
            url = (drop.get('url') or '').strip()

            live_pill = "<span class='bg-pill bg-pill-live'>Live Feed</span>" if drop.get('source') == 'Live Feed' else "<span class='bg-pill'>Cached Intel</span>"
            cat_pill = f"<span class='bg-pill'>{html.escape(drop.get('category', 'Intel'))}</span>"
            read_pill = "<span class='bg-pill'>✓ Read</span>" if is_read else ''

            link_html = (
                f"<a class='bg-read-btn' href='{html.escape(url)}' target='_blank' rel='noopener noreferrer'>Read More ↗</a>"
                if url
                else "<span class='bg-read-disabled'>Source unavailable</span>"
            )

            st.markdown(
                f"""
                <div class='bg-card'>
                  <div class='bg-card-header-sky'>{html.escape(drop['title'])}</div>
                  <div class='bg-card-body'>
                    <div style='margin-bottom:0.5rem;'>{live_pill}{cat_pill}{read_pill}</div>
                    <div style='font-size:1rem;color:#1F2A4D;margin-bottom:0.75rem;'>{html.escape(drop['summary'])}</div>
                    <div>{link_html}</div>
                  </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            b1, b2, b3 = st.columns([1.4, 1.4, 2.2])
            with b1:
                if st.button(
                    'Read (+5 XP)' if not is_read else 'Marked Read',
                    key=f'read_{drop_id}',
                    type='primary' if not is_read else 'secondary',
                    disabled=is_read,
                    use_container_width=True,
                ):
                    state['read_drops'].append(drop_id)
                    state['xp'] += drop_xp
                    state['cleared'] += 1
                    st.toast(f'+{drop_xp} XP logged from Daily Drop!')
                    st.rerun()
            with b2:
                if st.button(
                    'Bookmark' if not is_saved else 'Saved ✓',
                    key=f'save_{drop_id}',
                    type='secondary',
                    use_container_width=True,
                ):
                    if is_saved:
                        state['bookmarks'].remove(drop_id)
                    else:
                        state['bookmarks'].append(drop_id)
                    st.rerun()
            with b3:
                with st.expander('Why It Matters & Spot Check'):
                    st.write(f"**Why It Matters:** {drop.get('why_it_matters', '')}")
                    st.caption(f"Angle: {drop.get('exam_angle', '')}")
                    opts = drop.get('spot_options') or []
                    if opts:
                        pick = st.radio(
                            drop.get('spot_question', 'Spot the Takeaway'),
                            options=list(range(len(opts))),
                            index=None,
                            format_func=lambda i: opts[i],
                            key=f'spot_{drop_id}',
                        )
                        if pick is not None:
                            if pick == drop.get('spot_answer', 0):
                                st.success('Spot on!')
                            else:
                                st.warning(f"Key focus: {opts[drop.get('spot_answer', 0)]}")
