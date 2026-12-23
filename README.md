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

All of the following are **planned**; none are implemented in this initialization
milestone:

- Machine-learning demand forecasting and food-waste prediction.
- NLP-based matching of food inventory against recall notices.
- Graph-based tracing of potentially affected inventory through supply chains.
- Constraint-based matching of eligible surplus food with redistribution
  opportunities.
- An interactive inventory dashboard.

## Planned technology stack

- **Backend:** Python, FastAPI, SQLite, SQLAlchemy, and Pydantic.
- **Frontend:** React, TypeScript, Vite, and Tailwind CSS.
- **Machine learning and optimization:** scikit-learn, XGBoost, Sentence
  Transformers, NetworkX, and Google OR-Tools.
- **Quality and delivery:** pytest and GitHub Actions.
- **Development workflow:** Adaptation for model customization, Prelint for
  pull-request reviews, and Vixentio for coordinated development.

These are intended technologies, not installed or configured dependencies.

## Architecture

The planned monorepo separates the API, user interface, machine-learning
pipelines, data areas, tests, and operational documentation. See
[docs/architecture.md](docs/architecture.md) for the proposed component
boundaries and data-safety principles.

## Development status

**Current milestone: project initialization only.** The repository structure,
starter documentation, Git `main` branch, and local Python virtual environment
are set up. No application behavior, models, API endpoints, UI, datasets, or
project dependencies have been added.

Future work should be delivered in small, reviewed milestones. Synthetic and
real data must be clearly distinguished, training and evaluation datasets must
remain independent, and model performance must not be reported without actual
evaluation. Potentially recalled or affected inventory must not be recommended
for redistribution pending verification, and the system must never
automatically certify food as safe.

## Getting started

The local environment was created with Python 3.13. No dependencies have been
installed yet. Once a later milestone defines dependencies, they can be
installed into the local environment using:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt
```

The backend and ML requirement files are intentionally empty at this stage.
Frontend dependencies and runnable commands will be documented when the
frontend is implemented.
