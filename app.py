"""Interactive synthetic financial-service access and coverage planning."""

from __future__ import annotations

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.model import (
    discover_underserved_clusters,
    generate_access_data,
    select_access_sites,
)

st.set_page_config(
    page_title="Branch Access Equity Intelligence",
    page_icon="A",
    layout="wide",
)
st.markdown(
    """
    <style>
    [data-testid="stAppViewContainer"] { background: #07111f; color: #eef5ff; }
    [data-testid="stSidebar"] { background: #0d1b2a; }
    .lab-banner { border: 1px solid #20cddd; border-radius: 16px; padding: 1.1rem 1.4rem;
        background: linear-gradient(115deg, #102235, #0b1524); margin-bottom: 1.2rem; }
    .lab-kicker { color: #20cddd; letter-spacing: .16em; font-size: .72rem; font-weight: 700; }
    div[data-testid="stMetric"] { background: #102235; border: 1px solid #1a5663;
        border-radius: 12px; padding: .8rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="lab-banner">
      <div class="lab-kicker">THE PREDICTIVE INTELLIGENCE LAB / PROJECT 03</div>
      <h1>Branch Access Equity Intelligence</h1>
      <p>Discover modeled access gaps and plan temporary service coverage under a budget.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.warning(
    "Synthetic planning demonstration. Coordinates are fictional local-kilometer values, "
    "not real communities or recommended financial-service sites."
)

with st.sidebar:
    st.header("Scenario controls")
    demand_count = st.slider("Synthetic demand points", 200, 900, 400, step=50)
    seed = st.number_input("Random seed", min_value=0, max_value=99_999, value=42)
    epsilon = st.slider("DBSCAN neighborhood (km)", 0.6, 4.0, 1.8, step=0.1)
    min_samples = st.slider("Minimum points per cluster", 3, 15, 5)
    radius = st.slider("Service coverage radius (km)", 0.8, 5.0, 2.5, step=0.1)
    budget = st.slider("Monthly operating budget (thousands)", 10, 160, 60, step=5)

demand, candidates, existing = generate_access_data(n_demand=demand_count, random_state=int(seed))
demand = discover_underserved_clusters(demand, float(epsilon), int(min_samples))
plan = select_access_sites(demand, candidates, float(radius), int(budget))
demand["covered_by_plan"] = plan["covered_demand"]
selected_ids = set(plan["selected_sites"].get("candidate_id", []))
candidates["selected"] = candidates["candidate_id"].isin(selected_ids)

metrics = st.columns(4)
metrics[0].metric("Weighted demand covered", f"{plan['weighted_coverage_rate']:.1%}")
metrics[1].metric("Selected pop-up sites", f"{len(plan['selected_sites']):,}")
metrics[2].metric("Monthly spend", f"${plan['monthly_spend_k']:,}k")
metrics[3].metric("Households reached", f"{plan['households_covered']:,}")

map_tab, explore_tab, workflow_tab = st.tabs(
    ["Access scenario", "Data exploration", "Technical workflow"]
)

with map_tab:
    st.subheader("Fictional service-area planning map")
    map_figure = px.scatter(
        demand,
        x="x_km",
        y="y_km",
        color=demand["underserved_cluster"].astype(str),
        size="member_households",
        hover_data=["nearest_service_km", "access_gap_weight", "covered_by_plan"],
        title="Synthetic demand clusters and selected temporary-service locations",
        labels={"color": "DBSCAN cluster", "x_km": "Local x (km)", "y_km": "Local y (km)"},
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    map_figure.add_trace(
        go.Scatter(
            x=existing["x_km"],
            y=existing["y_km"],
            mode="markers",
            marker={"symbol": "x", "size": 14, "color": "#f5a742"},
            name="Existing service",
            hovertext=existing["service_type"],
        )
    )
    map_figure.add_trace(
        go.Scatter(
            x=candidates.loc[~candidates["selected"], "x_km"],
            y=candidates.loc[~candidates["selected"], "y_km"],
            mode="markers",
            marker={"symbol": "circle-open", "size": 10, "color": "#8c9bad"},
            name="Candidate",
            text=candidates.loc[~candidates["selected"], "candidate_id"],
        )
    )
    map_figure.add_trace(
        go.Scatter(
            x=candidates.loc[candidates["selected"], "x_km"],
            y=candidates.loc[candidates["selected"], "y_km"],
            mode="markers+text",
            marker={"symbol": "diamond", "size": 16, "color": "#20cddd"},
            name="Selected pop-up",
            text=candidates.loc[candidates["selected"], "candidate_id"],
            textposition="top center",
        )
    )
    map_figure.update_layout(
        xaxis_title="Fictional local x coordinate (km)",
        yaxis_title="Fictional local y coordinate (km)",
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(13,27,42,.72)",
    )
    st.plotly_chart(    map_figure, width="stretch")
    st.dataframe(plan["selected_sites"], width="stretch", hide_index=True)

with explore_tab:
    left, right = st.columns(2)
    with left:
        fig = px.histogram(
            demand,
            x="nearest_service_km",
            color="covered_by_plan",
            nbins=25,
            title="Modeled distance to an existing service point",
            color_discrete_sequence=["#ff8b72", "#20cddd"],
        )
        st.plotly_chart(fig, width="stretch")
    with right:
        cluster_summary = demand.groupby("underserved_cluster", as_index=False).agg(
            demand_points=("member_households", "size"),
            households=("member_households", "sum"),
            access_gap_weight=("access_gap_weight", "sum"),
        )
        fig = px.bar(
            cluster_summary,
            x="underserved_cluster",
            y="access_gap_weight",
            title="Synthetic access-gap weight by DBSCAN cluster (-1 is noise)",
            color_discrete_sequence=["#20cddd"],
        )
        st.plotly_chart(fig, width="stretch")
    st.dataframe(demand.head(30), width="stretch", hide_index=True)

with workflow_tab:
    st.subheader("Access-equity planning workflow")
    st.markdown(
        """
        1. Generate fictional member demand, existing services, and candidate pop-up sites.
        2. Use DBSCAN to discover dense demand clusters without assigning real geography.
        3. Score access gaps by distance and synthetic household demand.
        4. Greedily select affordable sites for new weighted coverage.
        5. Compare budget, radius, cluster, and coverage scenarios before human review.
        """
    )
    st.info(
        "The site selector is a greedy maximum-coverage heuristic, not a proof of global "
        "optimality. It does not model travel networks, leases, real population, or equity law."
    )

st.subheader("Download synthetic planning tables")
download_columns = st.columns(2)
download_columns[0].download_button(
    "Download synthetic demand",
    data=demand.to_csv(index=False).encode("utf-8"),
    file_name="synthetic_access_demand.csv",
    mime="text/csv",
)
download_columns[1].download_button(
    "Download candidate locations",
    data=candidates.to_csv(index=False).encode("utf-8"),
    file_name="synthetic_access_candidates.csv",
    mime="text/csv",
)
st.caption(
    "Every coordinate, demand value, cost, and selected location is synthetic and generated "
    "at runtime from the selected seed."
)
