import pandas as pd

from src.model import (
    discover_underserved_clusters,
    generate_access_data,
    select_access_sites,
)


def test_synthetic_access_data_is_reproducible():
    first = generate_access_data(100, 8, random_state=3)
    second = generate_access_data(100, 8, random_state=3)
    assert all(left.equals(right) for left, right in zip(first, second))


def test_cluster_and_site_selection_respect_budget_and_coverage():
    demand, candidates, _ = generate_access_data(120, 10, random_state=5)
    clustered = discover_underserved_clusters(demand, epsilon_km=1.8, min_samples=4)
    result = select_access_sites(clustered, candidates, coverage_radius_km=2.5, budget_k=35)
    assert len(clustered) == 120
    assert result["monthly_spend_k"] <= 35
    assert 0.0 <= result["weighted_coverage_rate"] <= 1.0
    assert result["covered_demand"].dtype == bool
    assert result["weighted_coverage_rate"] >= 0.0


def test_dbscan_separates_dense_groups_and_marks_noise():
    demand = pd.DataFrame(
        {
            "x_km": [0.0, 0.1, 0.0, 10.0, 10.1, 50.0],
            "y_km": [0.0, 0.0, 0.1, 10.0, 10.1, 50.0],
            "member_households": [10, 12, 8, 9, 11, 4],
            "nearest_service_km": [5.0] * 6,
            "access_gap_weight": [15.0, 18.0, 12.0, 14.0, 17.0, 6.0],
        }
    )
    result = discover_underserved_clusters(demand, epsilon_km=0.5, min_samples=2)
    labels = result["underserved_cluster"].to_numpy()
    assert labels[0] == labels[1] == labels[2]
    assert labels[3] == labels[4]
    assert labels[0] != labels[3]
    assert labels[5] == -1
