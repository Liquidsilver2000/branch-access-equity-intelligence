# Technical documentation

The generator creates synthetic demand, fictional existing-service points, and candidate locations. A direct NumPy DBSCAN implementation operates on local x/y coordinates. Candidate selection iteratively adds the affordable location with the highest newly covered access-gap weight per cost until the budget is exhausted or no incremental coverage remains.

The heuristic is deterministic for a fixed seed and selected scenario. Its greedy result is not guaranteed globally optimal. Run `streamlit run app.py`; tests cover reproducibility and budget bounds.

See [architecture.mmd](../assets/diagrams/architecture.mmd). No geocoding service, map token, or external API is used.
