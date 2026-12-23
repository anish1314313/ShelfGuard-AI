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

## Intended features

All of the following remain **planned**; no product features have been
implemented yet:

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

**Current milestone: repository and Python development environment setup.**
The monorepo, starter documentation, GitHub repository, Python 3.13 virtual
environment, and pinned backend/ML dependencies are in place. No application
behavior, models, API endpoints, frontend, datasets, or automated workflows
have been implemented.

Future work should be delivered in small, reviewed milestones. Synthetic and
real data must be clearly distinguished, training and evaluation datasets must
remain independent, and model performance must not be reported without actual
evaluation. Potentially recalled or affected inventory must not be recommended
for redistribution pending verification, and the system must never
automatically certify food as safe.

## Development setup

The environment uses Python 3.13. To activate it in PowerShell and verify the
installed dependency set:

```powershell
.\.venv\Scripts\Activate.ps1
python --version
python -m pip check
```

To reproduce the Python setup in the virtual environment:

```powershell
python -m pip install -r backend\requirements.txt -r ml\requirements.txt
```

Frontend dependencies and application run commands will be documented when
that part of the project is implemented.
