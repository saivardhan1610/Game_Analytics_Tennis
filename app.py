"""Streamlit entry point for the Tennis Game Analytics dashboard."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from streamlit_app.competitor import render_competitor_search
from streamlit_app.country_analysis import render_country_analysis
from streamlit_app.dashboard import render_dashboard
from streamlit_app.leaderboard import render_leaderboards


st.set_page_config(
    page_title="Game Analytics Tennis",
    page_icon="🎾",
    layout="wide",
    initial_sidebar_state="expanded",
)


def apply_theme() -> None:
    """Inject a polished, responsive visual theme."""
    st.markdown(
        """
        <style>
        :root {
            --bg: #0E1117;
            --panel: #161B22;
            --muted: #8B949E;
            --text: #F0F6FC;
            --line: rgba(255,255,255,0.08);
        }
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2.5rem;
            max-width: 1320px;
        }
        h1, h2, h3 {
            letter-spacing: 0;
        }
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #101820 0%, #131B2A 100%);
            border-right: 1px solid var(--line);
        }
        .metric-card {
            background: linear-gradient(180deg, rgba(255,255,255,0.06), rgba(255,255,255,0.025));
            border: 1px solid var(--line);
            border-left: 5px solid #00C2A8;
            border-radius: 8px;
            padding: 1rem;
            min-height: 112px;
            box-shadow: 0 12px 32px rgba(0,0,0,0.18);
        }
        .metric-title {
            color: var(--muted);
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.08rem;
            line-height: 1.2;
        }
        .metric-value {
            color: var(--text);
            font-size: clamp(1.45rem, 2vw, 2.05rem);
            font-weight: 800;
            margin-top: 0.45rem;
            overflow-wrap: anywhere;
        }
        .profile-card {
            border: 1px solid var(--line);
            background: linear-gradient(145deg, rgba(0,194,168,0.16), rgba(124,92,255,0.12));
            border-radius: 8px;
            padding: 1.25rem;
            min-height: 390px;
        }
        .profile-label {
            color: #00C2A8;
            font-weight: 700;
            text-transform: uppercase;
            font-size: 0.78rem;
            letter-spacing: 0.08rem;
        }
        .profile-grid {
            display: grid;
            grid-template-columns: 1fr auto;
            gap: 0.85rem 1rem;
            margin-top: 1.25rem;
            align-items: center;
        }
        .profile-grid span {
            color: var(--muted);
        }
        .profile-grid strong {
            color: var(--text);
            text-align: right;
        }
        div[data-testid="stDataFrame"] {
            border: 1px solid var(--line);
            border-radius: 8px;
            overflow: hidden;
        }
        @media (max-width: 900px) {
            .metric-card { min-height: 96px; }
            .profile-card { min-height: auto; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    """Run the dashboard application."""
    apply_theme()
    with st.sidebar:
        st.title("Tennis Analytics")
        st.caption("SportRadar API Intelligence")
        page = st.radio(
            "Navigate",
            ["Dashboard", "Competitor Search", "Country Analysis", "Leaderboards"],
            label_visibility="collapsed",
        )
        st.divider()
        st.caption("Run pipeline")
        st.code("python main.py", language="bash")
        st.caption("Launch dashboard")
        st.code("streamlit run streamlit_app/app.py", language="bash")

    if page == "Dashboard":
        render_dashboard()
    elif page == "Competitor Search":
        render_competitor_search()
    elif page == "Country Analysis":
        render_country_analysis()
    else:
        render_leaderboards()


if __name__ == "__main__":
    main()
