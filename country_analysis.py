"""Country-level ranking and venue analysis."""

from __future__ import annotations

import altair as alt
import matplotlib.pyplot as plt
import plotly.express as px
import streamlit as st

from streamlit_app.dashboard import query_df


def render_country_analysis() -> None:
    """Render country analytics visualizations."""
    st.title("Country Analysis")
    st.caption("Analyze ranked competitors, average points, total points, and venue geography.")

    country_rankings = query_df(
        """
        SELECT
          c.country,
          c.country_code,
          COUNT(*) AS competitors,
          SUM(cr.points) AS total_points,
          AVG(cr.points) AS average_points,
          MIN(cr.`rank`) AS best_rank
        FROM competitors AS c
        INNER JOIN competitor_rankings AS cr
          ON c.competitor_id = cr.competitor_id
        GROUP BY c.country, c.country_code
        ORDER BY total_points DESC
        """
    )
    if country_rankings.empty:
        return

    min_competitors = st.slider("Minimum ranked competitors", 1, int(country_rankings["competitors"].max()), 1)
    filtered = country_rankings[country_rankings["competitors"] >= min_competitors]

    left, right = st.columns((1.1, 1))
    with left:
        st.subheader("Total Points by Country")
        fig = px.bar(
            filtered.head(20),
            x="country",
            y="total_points",
            color="average_points",
            color_continuous_scale="Viridis",
            hover_data=["country_code", "competitors", "best_rank"],
        )
        fig.update_layout(height=430, xaxis_tickangle=-35)
        st.plotly_chart(fig, use_container_width=True)

    with right:
        st.subheader("Competitors per Country")
        chart = (
            alt.Chart(filtered.head(20))
            .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
            .encode(
                x=alt.X("country:N", sort="-y", title="Country"),
                y=alt.Y("competitors:Q", title="Competitors"),
                color=alt.Color("average_points:Q", scale=alt.Scale(scheme="tealblues")),
                tooltip=["country", "country_code", "competitors", "average_points", "best_rank"],
            )
            .properties(height=430)
        )
        st.altair_chart(chart, use_container_width=True)

    st.subheader("World Ranking Map")
    fig = px.choropleth(
        filtered,
        locations="country_code",
        color="total_points",
        hover_name="country",
        hover_data=["competitors", "average_points", "best_rank"],
        color_continuous_scale="Plasma",
        projection="natural earth",
    )
    fig.update_layout(height=520, margin=dict(t=0, l=0, r=0, b=0))
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Country Hierarchy")
    c1, c2 = st.columns(2)
    with c1:
        fig = px.sunburst(
            filtered.head(30),
            path=["country_code", "country"],
            values="total_points",
            color="average_points",
            color_continuous_scale="Magma",
        )
        fig.update_layout(height=430)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        top = filtered.head(12).sort_values("total_points")
        fig_mpl, ax = plt.subplots(figsize=(7, 5))
        ax.barh(top["country"], top["total_points"], color="#00C2A8")
        ax.set_xlabel("Total points")
        ax.set_ylabel("")
        ax.grid(axis="x", alpha=0.25)
        fig_mpl.tight_layout()
        st.pyplot(fig_mpl, clear_figure=True)

    venues = query_df(
        """
        SELECT country_name, COUNT(*) AS venues
        FROM venues
        GROUP BY country_name
        ORDER BY venues DESC
        LIMIT 25
        """
    )
    if not venues.empty:
        st.subheader("Venue Distribution")
        fig = px.treemap(
            venues,
            path=["country_name"],
            values="venues",
            color="venues",
            color_continuous_scale="Blues",
        )
        fig.update_layout(height=420, margin=dict(t=20, l=10, r=10, b=10))
        st.plotly_chart(fig, use_container_width=True)
