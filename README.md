# Branch Access Equity Intelligence

An independent Streamlit workbench for synthetic access-gap discovery and temporary/mobile financial-service planning. Unlike a conventional permanent-site selector, this project finds underserved demand clusters and chooses affordable pop-up locations to increase modeled access.

## Executive summary and business problem

Planning teams need to compare temporary service scenarios when permanent branches are not the only option. This demonstration uses fictional local coordinates, demand weights, and site costs; it does not identify real communities or recommend real locations.

## Objectives and methodology

- Generate deterministic synthetic demand, existing services, and candidate pop-up sites.
- Discover dense demand clusters with DBSCAN.
- Estimate weighted access gaps and greedily select candidate sites under a configurable budget.
- Compare coverage radius, budget, cluster, and demand scenarios with runtime metrics.

## Architecture and workflow

See [architecture.mmd](assets/diagrams/architecture.mmd). `src/model.py` contains data generation, DBSCAN, and the coverage heuristic. `app.py` provides controls, maps, KPIs, tables, and CSV downloads.

## Technology stack

Python 3.11–3.13, Streamlit, pandas, NumPy, and Plotly.

## Application screenshot

![Application screenshot](assets/screenshots/application.png)

*Overview: fictional service-area planning controls, access metrics, and the synthetic branch-access map.*

![Data exploration](assets/screenshots/02_analytical_workflow.png)

*Data exploration: compares synthetic access distributions and branch coverage.*

## Repository structure

`app.py` contains the interface; `src/model.py` holds reusable analysis; `tests/` covers reproducibility and budget constraints; `docs/` contains the data dictionary, technical documentation, model card, and user guide; `assets/` holds architecture and screenshots.

## Installation and local execution

Create an isolated environment with Python 3.11–3.13:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
streamlit run app.py
```

## Synthetic-data methodology and evaluation

Seeded local-kilometer coordinates form three fictional demand concentrations. A direct NumPy DBSCAN implementation labels dense groups; a greedy maximum-coverage heuristic selects sites by incremental access-gap weight per cost. Coverage and spend are computed for the selected run, not hardcoded.

## Limitations and responsible use

Coordinates are not real geography. Euclidean distance is not travel time; the heuristic does not guarantee a global optimum and excludes leases, transit, legal constraints, demographics, and community consultation. Independent geographic and equity analysis is required before real planning.

## Testing and quality checks

Run `pytest -q`, `ruff check .`, and `pip-audit -r requirements.txt`.

## Future enhancements

Add network travel times, uncertainty-aware demand, robust optimization, real-data governance, and community-reviewed access measures.

Author: Sital Nayee
