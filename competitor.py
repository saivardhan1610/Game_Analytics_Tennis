"""Competitor search and profile views."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from streamlit_app.dashboard import query_df


def _ranking_data() -> pd.DataFrame:
    return query_df(
        """
        SELECT
          c.competitor_id,
          c.name,
          c.country,
          c.country_code,
          cr.`rank` AS `rank`,
          cr.movement,
          cr.points
        FROM competitors AS c
        INNER JOIN competitor_rankings AS cr
          ON c.competitor_id = cr.competitor_id
        ORDER BY cr.`rank` ASC
        """
    )


def render_competitor_search() -> None:
    """Render competitor search, filters, and detail card."""
    st.title("Competitor Search")
    st.caption("Search doubles competitors by name, country, ranking, points, and movement.")

    data = _ranking_data()
    if data.empty:
        return

    filters = st.container()
    with filters:
        c1, c2, c3, c4 = st.columns((1.4, 1, 1, 1))
        search = c1.text_input("Search by name", placeholder="Example: Ram / Salisbury")
        countries = sorted(data["country"].dropna().unique().tolist())
        selected_countries = c2.multiselect("Country", countries)
        max_rank = int(data["rank"].max()) if not data.empty else 500
        rank_range = c3.slider("Rank range", 1, max(max_rank, 1), (1, max(max_rank, 1)))
        max_points = int(data["points"].max()) if not data.empty else 1
        points_range = c4.slider("Points", 0, max(max_points, 1), (0, max(max_points, 1)))

    movement_options = st.segmented_control(
        "Movement",
        options=["All", "Improving", "Stable", "Declining"],
        default="All",
    )

    filtered = data.copy()
    if search:
        filtered = filtered[filtered["name"].str.contains(search, case=False, na=False)]
    if selected_countries:
        filtered = filtered[filtered["country"].isin(selected_countries)]
    filtered = filtered[
        filtered["rank"].between(rank_range[0], rank_range[1])
        & filtered["points"].between(points_range[0], points_range[1])
    ]
    if movement_options == "Improving":
        filtered = filtered[filtered["movement"] > 0]
    elif movement_options == "Stable":
        filtered = filtered[filtered["movement"] == 0]
    elif movement_options == "Declining":
        filtered = filtered[filtered["movement"] < 0]

    st.subheader(f"Results ({len(filtered):,})")
    st.dataframe(
        filtered[["rank", "name", "country", "country_code", "movement", "points"]],
        hide_index=True,
        use_container_width=True,
    )

    if filtered.empty:
        st.info("No competitors match the selected filters.")
        return

    selected_name = st.selectbox("Open competitor profile", filtered["name"].tolist())
    selected = filtered.loc[filtered["name"] == selected_name].iloc[0]

    left, right = st.columns((0.8, 1.2))
    with left:
        st.markdown(
            f"""
            <div class="profile-card">
                <div class="profile-label">Competitor Profile</div>
                <h2>{selected['name']}</h2>
                <p>{selected['country']} ({selected['country_code']})</p>
                <div class="profile-grid">
                    <span>Rank</span><strong>{int(selected['rank']):,}</strong>
                    <span>Movement</span><strong>{int(selected['movement']):+,}</strong>
                    <span>Points</span><strong>{int(selected['points']):,}</strong>
                    <span>Competitions Played</span><strong>Not in ranking feed</strong>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with right:
        peer_data = data[data["country"] == selected["country"]].nsmallest(20, "rank")
        fig = px.scatter(
            peer_data,
            x="rank",
            y="points",
            size="points",
            color="movement",
            hover_name="name",
            color_continuous_scale="RdYlGn",
            labels={"rank": "Rank", "points": "Points", "movement": "Movement"},
        )
        fig.update_layout(height=390)
        st.plotly_chart(fig, use_container_width=True)
