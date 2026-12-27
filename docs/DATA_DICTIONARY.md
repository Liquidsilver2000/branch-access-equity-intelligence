# Data dictionary

Coordinates are fictional local-kilometer values generated at runtime.

| Field | Meaning |
|---|---|
| `x_km`, `y_km` | Synthetic local coordinates in kilometers |
| `member_households` | Synthetic household demand count |
| `nearest_service_km` | Euclidean distance to a fictional existing service point |
| `access_gap_weight` | Household count weighted by distance to existing service |
| `underserved_cluster` | DBSCAN cluster label; `-1` denotes noise |
| `candidate_id` | Synthetic temporary-service site identifier |
| `monthly_cost_k` | Synthetic monthly operating cost in thousands |
| `selected` | Whether the greedy heuristic selected the candidate |
| `covered_by_plan` | Whether a demand point falls within the chosen radius of a selected site |
