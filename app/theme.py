from __future__ import annotations

import streamlit as st


GAME_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@500;600;700&family=Nunito:wght@500;600;700;800&display=swap');

.stApp {
  background: linear-gradient(180deg, #5BB5F5 0%, #8FD3FE 45%, #E6F6FF 100%) !important;
  color: #1F2A4D !important;
  font-family: 'Nunito', -apple-system, BlinkMacSystemFont, sans-serif;
}

.block-container {
  padding-top: 2.35rem !important;
  padding-bottom: 3rem !important;
  max-width: 1060px;
}

h1, h2, h3, .display-font {
  font-family: 'Fredoka', 'Nunito', sans-serif !important;
  color: #1F2A4D !important;
  letter-spacing: 0.01em;
}

.bg-brand-title {
  font-family: 'Fredoka', 'Nunito', sans-serif;
  font-size: clamp(1.9rem, 3.6vw, 2.65rem);
  font-weight: 700;
  line-height: 1.12;
  color: #FFFFFF;
  text-shadow: 0 3px 0 #1F2A4D, 0 5px 12px rgba(31, 42, 77, 0.25);
  margin: 0;
  padding: 0.15rem 0;
}

.bg-hud-strip {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 0.65rem;
  background: #FFFFFF;
  border: 2.5px solid #2B3A67;
  border-radius: 16px;
  box-shadow: 0 4px 0 #1F2A4D;
  padding: 0.7rem 0.9rem;
  margin-bottom: 0.7rem;
}

@media (max-width: 768px) {
  .bg-hud-strip {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

.bg-hud-cell {
  background: #F3FAFF;
  border: 2px solid #2B3A67;
  border-radius: 12px;
  padding: 0.35rem 0.55rem;
  text-align: center;
}

.bg-hud-label {
  font-size: 0.72rem;
  font-weight: 800;
  text-transform: uppercase;
  color: #465B8A;
  letter-spacing: 0.04em;
}

.bg-hud-val {
  font-family: 'Fredoka', sans-serif;
  font-size: 1.25rem;
  font-weight: 700;
  color: #1F2A4D;
}

.bg-card {
  background: #FFFFFF;
  border: 2.5px solid #2B3A67;
  border-radius: 16px;
  box-shadow: 0 4px 0 #1F2A4D;
  overflow: hidden;
  margin-bottom: 1rem;
}

.bg-card-header-amber {
  background: linear-gradient(90deg, #FFC107 0%, #FF9F00 100%);
  border-bottom: 2.5px solid #2B3A67;
  padding: 0.5rem 1rem;
  font-family: 'Fredoka', sans-serif;
  font-weight: 700;
  font-size: 0.88rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #1F2A4D;
}

.bg-card-header-sky {
  background: linear-gradient(90deg, #29B6F6 0%, #0288D1 100%);
  border-bottom: 2.5px solid #2B3A67;
  padding: 0.45rem 1rem;
  font-family: 'Fredoka', sans-serif;
  font-weight: 700;
  font-size: 0.84rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: #FFFFFF;
  text-shadow: 0 1px 0 #1F2A4D;
}

.bg-card-body {
  padding: 1rem 1.15rem;
}

.bg-pill {
  display: inline-block;
  background: #E6F6FF;
  color: #1F2A4D;
  border: 2px solid #2B3A67;
  border-radius: 999px;
  padding: 0.14rem 0.65rem;
  font-size: 0.78rem;
  font-weight: 800;
  margin-right: 0.35rem;
  margin-bottom: 0.35rem;
}

.bg-pill-live {
  background: #D9F99D;
  color: #1A2E05;
}

.bg-read-btn {
  display: inline-block;
  background: linear-gradient(180deg, #29B6F6 0%, #0288D1 100%);
  color: #FFFFFF !important;
  text-decoration: none !important;
  font-family: 'Fredoka', sans-serif;
  font-weight: 600;
  font-size: 0.9rem;
  padding: 0.42rem 0.9rem;
  border: 2.5px solid #2B3A67;
  border-radius: 12px;
  box-shadow: 0 3px 0 #1F2A4D;
}

.bg-read-btn:active {
  transform: translateY(2px);
  box-shadow: 0 1px 0 #1F2A4D;
}

.bg-read-disabled {
  display: inline-block;
  background: #E2E8F0;
  color: #475569;
  font-weight: 700;
  font-size: 0.85rem;
  padding: 0.4rem 0.85rem;
  border: 2px solid #94A3B8;
  border-radius: 12px;
}

.stButton > button[kind="primary"] {
  background: linear-gradient(180deg, #8CE600 0%, #68C700 100%) !important;
  color: #1A2E05 !important;
  border: 2.5px solid #2B3A67 !important;
  border-radius: 14px !important;
  box-shadow: 0 4px 0 #3E7D00 !important;
  font-family: 'Fredoka', sans-serif !important;
  font-weight: 700 !important;
  font-size: 1rem !important;
}

.stButton > button[kind="primary"]:active {
  transform: translateY(3px) !important;
  box-shadow: 0 1px 0 #3E7D00 !important;
}

.stButton > button[kind="secondary"] {
  background: linear-gradient(180deg, #FFD54F 0%, #FFB300 100%) !important;
  color: #1F2A4D !important;
  border: 2.5px solid #2B3A67 !important;
  border-radius: 14px !important;
  box-shadow: 0 3px 0 #1F2A4D !important;
  font-family: 'Fredoka', sans-serif !important;
  font-weight: 700 !important;
}

.stButton > button[kind="secondary"]:active {
  transform: translateY(2px) !important;
  box-shadow: 0 1px 0 #1F2A4D !important;
}

.stTabs [data-baseweb="tab-list"] {
  gap: 0.5rem;
}

.stTabs [data-baseweb="tab"] {
  background: #FFFFFF !important;
  color: #1F2A4D !important;
  border: 2.5px solid #2B3A67 !important;
  border-radius: 12px 12px 0 0 !important;
  font-family: 'Fredoka', sans-serif !important;
  font-weight: 700 !important;
  padding: 0.45rem 1.1rem !important;
}

.stTabs [aria-selected="true"] {
  background: #FFC107 !important;
  color: #1F2A4D !important;
}

.stProgress > div > div > div > div {
  background: linear-gradient(90deg, #68C700 0%, #FFC107 100%) !important;
}
</style>
"""


def apply_game_theme() -> None:
    st.markdown(GAME_CSS, unsafe_allow_html=True)
