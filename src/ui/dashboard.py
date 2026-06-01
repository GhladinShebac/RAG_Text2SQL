"""
Dashboard — automatic KPI cards and smart chart selection for query results.
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from typing import List, Tuple


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def render_dashboard(df: pd.DataFrame) -> None:
    """
    Render an auto-generated dashboard for a query result DataFrame.

    Includes KPI cards for numeric columns, smart chart selection based on
    column types, and an export section.
    """
    if df is None or df.empty:
        return

    render_kpi_cards(df)
    _render_smart_charts(df)
    _render_export(df)


def render_kpi_cards(df: pd.DataFrame) -> None:
    """Create a row of KPI cards for numeric columns in *df*."""
    if df is None or df.empty:
        return

    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    if not numeric_cols:
        return

    # Pick up to 5 numeric columns for KPI cards
    display_cols = numeric_cols[:5]
    color_classes = ["kpi-blue", "kpi-purple", "kpi-teal", "kpi-amber", "kpi-rose"]

    cols = st.columns(len(display_cols))
    for idx, col_name in enumerate(display_cols):
        series = df[col_name].dropna()
        if series.empty:
            continue

        color = color_classes[idx % len(color_classes)]
        count = len(series)
        total = series.sum()
        avg = series.mean()

        # Choose the most meaningful single stat to display
        if count <= 1:
            value = f"{total:,.2f}" if isinstance(total, float) else f"{total:,}"
            label = col_name
        else:
            value = f"{avg:,.2f}" if abs(avg) < 1_000_000 else f"{avg:,.0f}"
            label = f"Avg {col_name}"

        with cols[idx]:
            st.markdown(
                f"""
                <div class="kpi-card {color}">
                    <div class="kpi-label">{label}</div>
                    <div class="kpi-value">{value}</div>
                    <div style="font-size:0.72rem;color:var(--text-muted);margin-top:0.3rem;">
                        {count:,} values · sum {total:,.2f}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ---------------------------------------------------------------------------
# Smart chart selection
# ---------------------------------------------------------------------------

# Plotly layout defaults
_LAYOUT = dict(
    template="plotly_dark",
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", size=12),
    margin=dict(l=40, r=20, t=40, b=40),
    legend=dict(
        bgcolor="rgba(0,0,0,0)",
        bordercolor="rgba(255,255,255,0.08)",
    ),
    colorway=[
        "#667eea", "#764ba2", "#2dd4bf", "#f59e0b", "#f43f5e",
        "#10b981", "#6366f1", "#ec4899", "#06b6d4", "#8b5cf6",
    ],
)


def _render_smart_charts(df: pd.DataFrame) -> None:
    """Automatically select and render charts based on column types."""
    if df is None or len(df) < 2:
        return

    cat_cols, num_cols, dt_cols = _classify_columns(df)

    charts_rendered = 0

    # datetime + numeric → line chart
    if dt_cols and num_cols:
        _line_chart(df, dt_cols[0], num_cols[:3])
        charts_rendered += 1

    # categorical + numeric → bar chart
    if cat_cols and num_cols and charts_rendered < 2:
        _bar_chart(df, cat_cols[0], num_cols[0])
        charts_rendered += 1

    # two numerics → scatter
    if len(num_cols) >= 2 and charts_rendered < 2:
        color_col = cat_cols[0] if cat_cols else None
        _scatter_chart(df, num_cols[0], num_cols[1], color_col)
        charts_rendered += 1

    # single categorical → pie
    if cat_cols and not num_cols and charts_rendered < 2:
        _pie_chart(df, cat_cols[0])
        charts_rendered += 1

    # categorical + numeric (pie alternative)
    if cat_cols and num_cols and charts_rendered < 2 and len(df[cat_cols[0]].unique()) <= 10:
        _pie_chart(df, cat_cols[0], num_cols[0])
        charts_rendered += 1


def _classify_columns(
    df: pd.DataFrame,
) -> Tuple[List[str], List[str], List[str]]:
    """Split columns into categorical, numeric, and datetime lists."""
    cat_cols: List[str] = []
    num_cols: List[str] = []
    dt_cols: List[str] = []

    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            dt_cols.append(col)
        elif pd.api.types.is_numeric_dtype(df[col]):
            # Treat low-cardinality integers as categorical
            if df[col].nunique() <= 8 and pd.api.types.is_integer_dtype(df[col]):
                cat_cols.append(col)
            else:
                num_cols.append(col)
        else:
            # Try parsing as datetime
            try:
                pd.to_datetime(df[col], infer_datetime_format=True, errors="raise")
                dt_cols.append(col)
            except (ValueError, TypeError):
                cat_cols.append(col)

    return cat_cols, num_cols, dt_cols


# ---------------------------------------------------------------------------
# Individual chart renderers
# ---------------------------------------------------------------------------


def _line_chart(
    df: pd.DataFrame, dt_col: str, num_cols: List[str]
) -> None:
    """Render a Plotly line chart (datetime × numerics)."""
    try:
        plot_df = df.copy()
        if not pd.api.types.is_datetime64_any_dtype(plot_df[dt_col]):
            plot_df[dt_col] = pd.to_datetime(plot_df[dt_col], errors="coerce")
        plot_df = plot_df.dropna(subset=[dt_col]).sort_values(dt_col)

        fig = go.Figure()
        for col in num_cols:
            fig.add_trace(
                go.Scatter(
                    x=plot_df[dt_col],
                    y=plot_df[col],
                    name=col,
                    mode="lines+markers",
                    line=dict(width=2),
                    marker=dict(size=4),
                )
            )
        fig.update_layout(
            title=f"{', '.join(num_cols)} over {dt_col}",
            xaxis_title=dt_col,
            yaxis_title="Value",
            **_LAYOUT,
        )
        st.plotly_chart(fig, use_container_width=True)
    except Exception:
        pass


def _bar_chart(
    df: pd.DataFrame, cat_col: str, num_col: str
) -> None:
    """Render a Plotly bar chart (categorical × numeric)."""
    try:
        agg = (
            df.groupby(cat_col, dropna=True)[num_col]
            .sum()
            .reset_index()
            .sort_values(num_col, ascending=False)
            .head(20)
        )
        fig = px.bar(
            agg,
            x=cat_col,
            y=num_col,
            color=num_col,
            color_continuous_scale=["#667eea", "#764ba2"],
        )
        fig.update_layout(
            title=f"{num_col} by {cat_col}",
            showlegend=False,
            **_LAYOUT,
        )
        st.plotly_chart(fig, use_container_width=True)
    except Exception:
        pass


def _scatter_chart(
    df: pd.DataFrame, x_col: str, y_col: str, color_col: str = None
) -> None:
    """Render a Plotly scatter plot (two numerics, optional color)."""
    try:
        fig = px.scatter(
            df.dropna(subset=[x_col, y_col]),
            x=x_col,
            y=y_col,
            color=color_col,
            opacity=0.7,
        )
        fig.update_layout(
            title=f"{y_col} vs {x_col}",
            **_LAYOUT,
        )
        fig.update_traces(marker=dict(size=6, line=dict(width=0.5, color="#1a1a2e")))
        st.plotly_chart(fig, use_container_width=True)
    except Exception:
        pass


def _pie_chart(
    df: pd.DataFrame, cat_col: str, num_col: str = None
) -> None:
    """Render a Plotly pie/donut chart."""
    try:
        if num_col:
            agg = (
                df.groupby(cat_col, dropna=True)[num_col]
                .sum()
                .reset_index()
                .sort_values(num_col, ascending=False)
                .head(10)
            )
            values_col = num_col
        else:
            agg = (
                df[cat_col]
                .value_counts()
                .head(10)
                .reset_index()
            )
            agg.columns = [cat_col, "count"]
            values_col = "count"

        fig = px.pie(
            agg,
            names=cat_col,
            values=values_col,
            hole=0.45,
        )
        fig.update_layout(
            title=f"Distribution of {cat_col}",
            **_LAYOUT,
        )
        fig.update_traces(
            textposition="inside",
            textinfo="percent+label",
            marker=dict(line=dict(color="#0e1117", width=2)),
        )
        st.plotly_chart(fig, use_container_width=True)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Export
# ---------------------------------------------------------------------------


def _render_export(df: pd.DataFrame) -> None:
    """CSV download button."""
    if df is None or df.empty:
        return

    col1, col2 = st.columns([1, 4])
    with col1:
        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download CSV",
            data=csv,
            file_name="query_results.csv",
            mime="text/csv",
        )
