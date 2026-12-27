"""Synthetic access data, underserved-cluster discovery, and coverage planning."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd


def _pairwise_euclidean(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    delta = left[:, None, :] - right[None, :, :]
    return np.sqrt(np.sum(delta * delta, axis=2))


def generate_access_data(
    n_demand: int = 400, n_candidates: int = 24, random_state: int = 42
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Generate fictional local-kilometer coordinates with no real-world locations."""
    if n_demand < 50 or n_candidates < 3:
        raise ValueError("Use at least 50 demand points and 3 candidate locations.")

    rng = np.random.default_rng(random_state)
    centers = np.array([[3.5, 4.0], [12.0, 6.5], [8.0, 15.0]])
    cluster = rng.integers(0, len(centers), size=n_demand)
    coordinates = centers[cluster] + rng.normal(0.0, 1.25, (n_demand, 2))
    demand = pd.DataFrame(
        {
            "x_km": coordinates[:, 0].clip(0.0, 20.0).round(3),
            "y_km": coordinates[:, 1].clip(0.0, 20.0).round(3),
            "member_households": rng.integers(8, 180, n_demand),
        }
    )

    existing = pd.DataFrame(
        {
            "x_km": [1.0, 10.0, 17.0],
            "y_km": [10.0, 2.0, 16.0],
            "service_type": ["Branch", "ATM", "Branch"],
        }
    )
    access_distance = _pairwise_euclidean(
        demand[["x_km", "y_km"]].to_numpy(),
        existing[["x_km", "y_km"]].to_numpy(),
    ).min(axis=1)
    demand["nearest_service_km"] = access_distance.round(2)
    demand["access_gap_weight"] = (
        demand["member_households"] * (1.0 + access_distance / 8.0)
    ).round(2)

    candidates = pd.DataFrame(
        {
            "candidate_id": [f"POP-{index:02d}" for index in range(1, n_candidates + 1)],
            "x_km": rng.uniform(0.5, 19.5, n_candidates).round(3),
            "y_km": rng.uniform(0.5, 19.5, n_candidates).round(3),
            "monthly_cost_k": rng.integers(8, 26, n_candidates),
        }
    )
    return demand, candidates, existing


def discover_underserved_clusters(
    demand: pd.DataFrame, epsilon_km: float = 1.8, min_samples: int = 5
) -> pd.DataFrame:
    """Cluster synthetic demand coordinates with DBSCAN."""
    if epsilon_km <= 0.0 or min_samples < 2:
        raise ValueError("epsilon_km must be positive and min_samples at least 2.")
    result = demand.copy()
    coordinates = result[["x_km", "y_km"]].to_numpy()
    distances = _pairwise_euclidean(coordinates, coordinates)
    labels = np.full(len(result), -2, dtype=int)
    cluster_id = 0

    for point_index in range(len(result)):
        if labels[point_index] != -2:
            continue
        neighbors = np.flatnonzero(distances[point_index] <= epsilon_km)
        if neighbors.size < min_samples:
            labels[point_index] = -1
            continue

        labels[point_index] = cluster_id
        queue = [int(neighbor) for neighbor in neighbors]
        queued = set(queue)
        while queue:
            neighbor_index = queue.pop(0)
            if labels[neighbor_index] == -1:
                labels[neighbor_index] = cluster_id
            if labels[neighbor_index] != -2:
                continue
            labels[neighbor_index] = cluster_id
            local_neighbors = np.flatnonzero(distances[neighbor_index] <= epsilon_km)
            if local_neighbors.size >= min_samples:
                for local_neighbor in local_neighbors:
                    local_neighbor = int(local_neighbor)
                    if labels[local_neighbor] in (-2, -1) and local_neighbor not in queued:
                        queue.append(local_neighbor)
                        queued.add(local_neighbor)
        cluster_id += 1

    result["underserved_cluster"] = labels
    return result


def select_access_sites(
    demand: pd.DataFrame,
    candidates: pd.DataFrame,
    coverage_radius_km: float = 2.5,
    budget_k: int = 60,
) -> dict[str, Any]:
    """Greedily select affordable sites by newly covered weighted demand per cost."""
    if coverage_radius_km <= 0.0 or budget_k < 0:
        raise ValueError("Coverage radius must be positive and budget non-negative.")
    if demand.empty or candidates.empty:
        raise ValueError("Demand and candidate tables must not be empty.")

    distances = _pairwise_euclidean(
        demand[["x_km", "y_km"]].to_numpy(),
        candidates[["x_km", "y_km"]].to_numpy(),
    )
    weights = demand["access_gap_weight"].to_numpy()
    costs = candidates["monthly_cost_k"].to_numpy()
    uncovered = np.ones(len(demand), dtype=bool)
    remaining = budget_k
    selected: list[int] = []
    rows: list[dict[str, float | int | str]] = []

    while True:
        best_index: int | None = None
        best_ratio = 0.0
        best_covered = np.zeros(len(demand), dtype=bool)
        for index in range(len(candidates)):
            if index in selected or costs[index] > remaining:
                continue
            covered = (distances[:, index] <= coverage_radius_km) & uncovered
            benefit = float(weights[covered].sum())
            ratio = benefit / float(costs[index])
            if ratio > best_ratio:
                best_index = index
                best_ratio = ratio
                best_covered = covered
        if best_index is None or best_covered.sum() == 0:
            break

        selected.append(best_index)
        remaining -= int(costs[best_index])
        uncovered[best_covered] = False
        rows.append(
            {
                "candidate_id": str(candidates.iloc[best_index]["candidate_id"]),
                "monthly_cost_k": int(costs[best_index]),
                "new_households_covered": int(demand.loc[best_covered, "member_households"].sum()),
                "new_weighted_access_gain": float(weights[best_covered].sum()),
                "x_km": float(candidates.iloc[best_index]["x_km"]),
                "y_km": float(candidates.iloc[best_index]["y_km"]),
            }
        )

    covered = np.zeros(len(demand), dtype=bool)
    if selected:
        covered = (distances[:, selected] <= coverage_radius_km).any(axis=1)
    selected_sites = pd.DataFrame(rows)
    total_weight = float(weights.sum())
    return {
        "selected_sites": selected_sites,
        "covered_demand": covered,
        "monthly_spend_k": budget_k - remaining,
        "weighted_coverage_rate": (
            float(weights[covered].sum() / total_weight) if total_weight else 0.0
        ),
        "households_covered": int(demand.loc[covered, "member_households"].sum()),
    }
