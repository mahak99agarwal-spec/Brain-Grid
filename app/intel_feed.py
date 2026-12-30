from __future__ import annotations

import hashlib
import html
import json
import re
from pathlib import Path

import feedparser
import streamlit as st


def _clean_text(raw: str) -> str:
    no_tags = re.sub(r'<[^>]+>', ' ', raw or '')
    unescaped = html.unescape(no_tags)
    return ' '.join(unescaped.split()).strip()


def _categorize(title: str, summary: str) -> str:
    blob = f'{title} {summary}'.lower()
    if any(k in blob for k in ('fpi', 'foreign portfolio', 'custodian', 'beneficial')):
        return 'FPI'
    if any(k in blob for k in ('order', 'penalty', 'adjudication', 'enforcement', 'debar')):
        return 'Enforcement'
    if any(k in blob for k in ('settlement', 'clearing', 't+0', 'exchange', 'trading')):
        return 'Market Ops'
    return 'Regulations'


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_daily_drops(
    rss_url: str = 'https://www.sebi.gov.in/sebirss.xml',
    fallback_path: str = 'data/daily_drops.json',
) -> list[dict]:
    entries: list[dict] = []
    try:
        parsed = feedparser.parse(rss_url)
        for item in parsed.entries[:8]:
            title = _clean_text(item.get('title', ''))
            if not title:
                continue
            raw_summary = _clean_text(item.get('summary', '') or item.get('description', ''))
            if raw_summary.lower() == title.lower():
                raw_summary = ''
            summary = raw_summary[:220] if raw_summary else 'Fresh filing posted; open the source to review full terms.'
            link = (item.get('link') or '').strip()
            cat = _categorize(title, summary)
            drop_id = hashlib.sha256(f'{title}|{link}'.encode('utf-8')).hexdigest()[:12]
            entries.append({
                'id': drop_id,
                'title': title,
                'category': cat,
                'source': 'Live Feed',
                'url': link,
                'summary': summary,
                'why_it_matters': 'Regulatory shifts alter market-structure incentives, disclosure duties, and risk pricing.',
                'exam_angle': 'Note the issuing desk, effective date, and who must comply.',
                'spot_question': 'Which desk should review this circular first?',
                'spot_options': ['Compliance & Risk', 'Office Catering', 'Print Shop'],
                'spot_answer': 0,
            })
        if entries:
            return entries
    except Exception:
        pass

    path = Path(fallback_path)
    if path.exists():
        cached = json.loads(path.read_text(encoding='utf-8'))
        for idx, item in enumerate(cached):
            item.setdefault('id', f'cached-{idx}')
            item.setdefault('category', 'Regulations')
            item.setdefault('source', 'Cached Intel')
            item.setdefault('url', '')
        return cached
    return []
