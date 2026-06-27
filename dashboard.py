"""Homepage dashboard components for the Streamlit app."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import text

from database.db_connection import get_engine
from utils.logger import logger


def query_df(sql: str, params: dict | None = None) -> pd.DataFrame:
    """Run a SQL query and return a DataFrame with graceful Streamlit errors."""
    try:
        engine = get_engine(include_database=True)
        return pd.read_sql(text(sql), engine, params=params)
    except Exception as exc:
        logger.exception("Streamlit query failed")
        st.warning(
            "Database is not ready yet. Configure `.env`, run `python main.py`, "
            "and refresh this dashboard."
        )
        st.caption(f"Details: {exc}")
        return pd.DataFrame()


def metric_card(title: str, value: str | int | float, accent: str) -> None:
    """Render a compact KPI card."""
    st.markdown(
        f"""
        <div class="metric-card" style="border-left-color:{accent};">
            <div class="metric-title">{title}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _metrics() -> pd.DataFrame:
    return query_df(
        """
        SELECT
          (SELECT COUNT(*) FROM competitors) AS total_competitors,
          (SELECT COUNT(DISTINCT country) FROM competitors) AS total_countries,
          (SELECT COUNT(*) FROM competitions) AS total_competitions,
          (SELECT COUNT(*) FROM venues) AS total_venues,
          (SELECT COALESCE(MAX(points), 0) FROM competitor_rankings) AS highest_points,
          (SELECT COALESCE(MIN(NULLIF(`rank`, 0)), 0) FROM competitor_rankings) AS highest_rank
        """
    )


def render_dashboard() -> None:
    """Render the app landing dashboard."""
    st.title("Game Analytics: Tennis Intelligence")
    st.caption("SportRadar tennis API analytics across competitions, venues, and doubles rankings.")

    metrics = _metrics()
    if metrics.empty:
        return

    row = metrics.iloc[0].to_dict()
    cols = st.columns(6)
    values = [
        ("Competitors", int(row["total_competitors"]), "#00C2A8"),
        ("Countries", int(row["total_countries"]), "#7C5CFF"),
        ("Competitions", int(row["total_competitions"]), "#FFB000"),
        ("Venues", int(row["total_venues"]), "#2E86DE"),
        ("Highest Points", int(row["highest_points"]), "#FF5C8A"),
        ("Best Rank", int(row["highest_rank"]), "#19A7CE"),
    ]
    for col, (title, value, accent) in zip(cols, values):
        with col:
            metric_card(title, f"{value:,}", accent)

    st.divider()
    left, right = st.columns((1.2, 1))

    competitions = query_df(
        """
        SELECT cat.category_name, COUNT(*) AS competition_count
        FROM competitions AS c
        INNER JOIN categories AS cat ON c.category_id = cat.category_id
        GROUP BY cat.category_name
        ORDER BY competition_count DESC
        LIMIT 12
        """
    )
    if not competitions.empty:
        with left:
            st.subheader("Competition Footprint")
            fig = px.bar(
                competitions,
                x="competition_count",
                y="category_name",
                orientation="h",
                color="competition_count",
                color_continuous_scale="Tealgrn",
                labels={"competition_count": "Competitions", "category_name": "Category"},
            )
            fig.update_layout(height=420, yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(fig, use_container_width=True)

    type_distribution = query_df(
        """
        SELECT COALESCE(type, 'unknown') AS competition_type, COUNT(*) AS count
        FROM competitions
        GROUP BY COALESCE(type, 'unknown')
        ORDER BY count DESC
        """
    )
    if not type_distribution.empty:
        with right:
            st.subheader("Competition Types")
            fig = px.pie(
                type_distribution,
                names="competition_type",
                values="count",
                hole=0.45,
                color_discrete_sequence=px.colors.qualitative.Set2,
            )
            fig.update_layout(height=420, legend_title_text="")
            st.plotly_chart(fig, use_container_width=True)

    country_points = query_df(
        """
        SELECT c.country, c.country_code, SUM(cr.points) AS total_points, COUNT(*) AS competitors
        FROM competitors AS c
        INNER JOIN competitor_rankings AS cr ON c.competitor_id = cr.competitor_id
        GROUP BY c.country, c.country_code
        ORDER BY total_points DESC
        LIMIT 15
        """
    )
    if not country_points.empty:
        st.subheader("Country Ranking Strength")
        fig = px.treemap(
            country_points,
            path=["country"],
            values="total_points",
            color="competitors",
            color_continuous_scale="Viridis",
            hover_data=["country_code", "competitors"],
        )
        fig.update_layout(height=460, margin=dict(t=20, l=10, r=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    venues = query_df(
        """
        SELECT country_name, COUNT(*) AS venue_count
        FROM venues
        GROUP BY country_name
        ORDER BY venue_count DESC
        LIMIT 10
        """
    )
    if not venues.empty:
        st.subheader("Venue Density by Country")
        chart = (
            px.bar(
                venues,
                x="country_name",
                y="venue_count",
                color="venue_count",
                color_continuous_scale="Blues",
                labels={"country_name": "Country", "venue_count": "Venues"},
            )
            .update_layout(height=380)
        )
        st.plotly_chart(chart, use_container_width=True)
