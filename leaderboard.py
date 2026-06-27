"""Leaderboard views for ranked tennis doubles competitors."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

from streamlit_app.dashboard import query_df


BASE_QUERY = """
SELECT
  c.name,
  c.country,
  c.country_code,
  cr.`rank` AS `rank`,
  cr.movement,
  cr.points
FROM competitor_rankings AS cr
INNER JOIN competitors AS c
  ON cr.competitor_id = c.competitor_id
"""


def _show_leaderboard(sql_suffix: str, title: str, color: str) -> None:
    data = query_df(f"{BASE_QUERY} {sql_suffix}")
    if data.empty:
        return
    st.dataframe(data, hide_index=True, use_container_width=True)
    fig = px.bar(
        data.head(15),
        x="points",
        y="name",
        orientation="h",
        color=color,
        color_continuous_scale="Turbo",
        hover_data=["country", "rank", "movement"],
        labels={"name": "Competitor", "points": "Points"},
        title=title,
    )
    fig.update_layout(height=500, yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)


def render_leaderboards() -> None:
    """Render interactive ranking leaderboards."""
    st.title("Leaderboards")
    st.caption("Top doubles teams, highest points, movement leaders, and stable rankings.")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["Top 10", "Highest Points", "Fastest Improving", "Stable"]
    )
    with tab1:
        _show_leaderboard("ORDER BY cr.`rank` ASC LIMIT 10", "Top 10 by Ranking", "points")
    with tab2:
        _show_leaderboard("ORDER BY cr.points DESC, cr.`rank` ASC LIMIT 20", "Highest Points", "rank")
    with tab3:
        _show_leaderboard(
            "WHERE cr.movement > 0 ORDER BY cr.movement DESC, cr.`rank` ASC LIMIT 20",
            "Fastest Improving Competitors",
            "movement",
        )
    with tab4:
        _show_leaderboard(
            "WHERE cr.movement = 0 ORDER BY cr.`rank` ASC LIMIT 20",
            "Stable Competitors",
            "points",
        )

    distribution = query_df(
        """
        SELECT `rank`, movement, points
        FROM competitor_rankings
        WHERE `rank` > 0
        """
    )
    if not distribution.empty:
        st.subheader("Ranking Distribution")
        left, right = st.columns(2)
        with left:
            fig = px.histogram(
                distribution,
                x="points",
                nbins=30,
                color_discrete_sequence=["#00C2A8"],
                labels={"points": "Ranking Points"},
            )
            fig.update_layout(height=360)
            st.plotly_chart(fig, use_container_width=True)
        with right:
            fig = px.scatter(
                distribution,
                x="rank",
                y="points",
                color="movement",
                color_continuous_scale="RdBu",
                labels={"rank": "Rank", "points": "Points"},
            )
            fig.update_layout(height=360)
            st.plotly_chart(fig, use_container_width=True)
