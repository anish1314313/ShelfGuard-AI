# ShelfGuard AI

ShelfGuard AI is a planned food inventory intelligence platform for the
ForgeHacks December 2026 hackathon, under the **AI for Social Good** track.
Its goal is to help food organizations make better-informed inventory
decisions, reduce avoidable waste, and support responsible surplus
redistribution.

## Motivation

Food inventory decisions are time-sensitive and interconnected: demand changes,
recalls can affect products across a supply chain, and surplus food may be
useful elsewhere. ShelfGuard AI is intended to bring these signals together
while keeping food safety and data provenance explicit.

## Implemented backend capability

The backend supports inventory batch creation, listing, retrieval, partial
updates, and soft deletion through its REST API. Deleted records are excluded
from normal reads but retained in SQLite for possible future traceability.
The inventory API does not classify products as safe or unsafe.

## Planned features

The following product capabilities remain **planned**:

- Machine-learning demand forecasting and food-waste prediction.
- NLP-based matching of food inventory against recall notices.
- Graph-based tracing of potentially affected inventory through supply chains.
- Constraint-based matching of eligible surplus food with redistribution
  opportunities.
- An interactive inventory dashboard.

## Technology stack and status

The local Python 3.13 environment is configured, and the following pinned
dependencies are installed:

- **Backend:** FastAPI, Uvicorn, SQLAlchemy, Pydantic, pydantic-settings,
  python-dotenv, HTTPX, and pytest.
- **Data and machine learning:** pandas, NumPy, scikit-learn, XGBoost,
  NetworkX, Google OR-Tools, and RapidFuzz.

The dependency pins are recorded in
[backend/requirements.txt](backend/requirements.txt) and
[ml/requirements.txt](ml/requirements.txt). Installing these libraries does not
mean that application behavior or model pipelines have been implemented.

The following remain planned or deferred: SQLite as the initial database; a
React, TypeScript, Vite, and Tailwind CSS frontend; Sentence Transformers;
PyTorch; and the Adaption SDK for model customization. GitHub Actions workflows
have not yet been configured. Prelint is connected for pull-request reviews;
Vixentio is intended for coordinated development.

RapidFuzz is an **initial candidate** for fuzzy product-name matching during
recall detection. It is installed, but no recall-matching code uses it yet; the
final matching approach remains to be evaluated and selected.

## Architecture

The planned monorepo separates the API, user interface, machine-learning
pipelines, data areas, tests, and operational documentation. See
[docs/architecture.md](docs/architecture.md) for the proposed component
boundaries and data-safety principles.

## Development status

**Current milestone: inventory management.** The backend foundation and
inventory batch API are implemented, including environment-based settings,
SQLite persistence, soft deletion, and a `GET /health` liveness endpoint.
Forecasting, recall matching, the frontend, datasets, and automated workflows
remain unimplemented.

Future work should be delivered in small, reviewed milestones. Synthetic and
real data must be clearly distinguished, training and evaluation datasets must
remain independent, and model performance must not be reported without actual
evaluation. Potentially recalled or affected inventory must not be recommended
for redistribution pending verification, and the system must never
automatically certify food as safe.

## Development setup

The environment uses Python 3.13. Copy the example configuration if you want
to override the defaults, then activate the virtual environment:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\Activate.ps1
python --version
python -m pip check
```

Run the backend from the repository root:

```powershell
python -m uvicorn backend.app.main:app --reload
```

The liveness endpoint is available at `http://127.0.0.1:8000/health` and
returns `{"status":"ok"}` when the API process is responsive. This endpoint
does not check database connectivity; database connectivity has a separate
automated test.

Interactive API documentation is available at `http://127.0.0.1:8000/docs`.
Inventory routes support `POST /inventory`, `GET /inventory`,
`GET /inventory/{inventory_id}`, `PATCH /inventory/{inventory_id}`, and
`DELETE /inventory/{inventory_id}`. The DELETE route soft-deletes records and
returns no content; it does not erase their stored history.

`GET /inventory` supports database-backed filtering, sorting, and pagination.
It returns a typed object with the `items` array and pagination metadata:

```text
GET /inventory?search=milk&brand=Farm%20Fresh&storage_location=Cooler%20A
GET /inventory?expires_after=2026-12-01&expires_before=2026-12-31
GET /inventory?sort_by=expiration_date&sort_order=asc&limit=25&offset=0
```

The response contains `items`, `total`, `limit`, `offset`, and `has_more`.
`total` counts all matches before pagination and excludes soft-deleted batches;
`has_more` indicates whether additional filtered records remain after the
returned page.

`search` matches part of a product name using Unicode case-insensitive
casefolding on SQLite. It is not accent-insensitive: for example, `Éclair`
matches `écl` and `STRASSE` matches `Straße`, but `ecl` does not match
`Éclair`. `brand`, `supplier`, and `storage_location` are case-insensitive
exact matches. Expiration bounds are inclusive, and a batch with no expiration
date is excluded whenever either expiration bound is supplied. Sorting accepts
`id`, `product_name`, `expiration_date`, `received_date`, or `quantity`, with
`asc` or `desc` direction; tied values are ordered by ID ascending and missing
expiration dates sort last. The default is ID ascending. `limit` defaults to
100 and must be between 1 and 100; `offset` defaults to 0 and must be between
0 and 10,000. Invalid dates, unsupported sort values, out-of-range pagination,
and reversed expiration ranges are rejected with HTTP 422.
