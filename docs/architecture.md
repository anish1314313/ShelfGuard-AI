# Proposed architecture

This document describes the intended architecture. It is a design proposal,
not a description of implemented or deployed components.

## Repository boundaries

- `backend/` will contain the FastAPI application, configuration, persistence
  models, API schemas, routes, and business services.
- `frontend/` will contain the React and TypeScript user interface.
- `ml/` will contain preprocessing, forecasting, recall matching, and model
  evaluation code.
- `data/` separates raw, processed, and synthetic inputs. Data provenance and
  the distinction between simulated and real data must be maintained.
- `tests/` will hold backend and ML automated tests.
- `scripts/` is reserved for repeatable developer and data workflows.

## Implemented backend foundation

- `backend/app/config.py` loads `APP_NAME`, `APP_ENV`, and `DATABASE_URL` from
  process environment variables or the repository-root `.env` file. Defaults
  provide a development app name/environment and a local SQLite URL.
- `backend/app/database.py` creates the SQLAlchemy engine and session factory,
  exposes the declarative base for future models, and provides a session
  dependency that closes each session after use. SQLite connections disable
  the same-thread check so synchronous sessions can be used in the web request
  environment.
- `backend/app/main.py` creates the FastAPI application and exposes `GET
  /health` as a liveness endpoint. It confirms the API process responds; it
  intentionally does not claim that the database or other services are
  healthy.
- Backend tests cover health responses, environment-based settings, and
  database connectivity against a temporary isolated SQLite database.

No inventory schema or product-specific behavior is implemented in this
foundation.

## Planned request and data flow

```text
Users
  -> React dashboard
  -> FastAPI routes and Pydantic schemas
  -> backend services
      -> SQLAlchemy persistence (SQLite initially)
      -> ML and optimization components
          -> forecasting / waste prediction
          -> recall matching / supply-chain tracing
          -> surplus allocation
```

The API is the intended boundary between the frontend and backend services.
Routes should validate requests and delegate business logic to services. The
data and model pipelines should remain modular so they can be evaluated
independently of the user interface.

## Planned analytical components

- Forecasting and waste prediction will use separately evaluated
  scikit-learn/XGBoost models.
- Recall matching remains unimplemented, and its final approach has not been
  selected. RapidFuzz is an installed candidate for fuzzy product-name
  matching against recall notices; it has not yet been integrated or
  evaluated. Sentence Transformers is a deferred option for semantic matching.
- Supply-chain relationships will be represented and traversed with
  NetworkX.
- Surplus allocation will be modeled as a constrained optimization problem
  using Google OR-Tools.

The pinned Python dependencies are listed in the backend and ML requirement
files and are installed in the local Python 3.13 environment. Dependency
availability does not imply that these components or methods have been
implemented. PyTorch, Sentence Transformers, and the Adaption SDK are deferred.
No performance claims should be made before reproducible evaluation.

## Safety, data, and evaluation boundaries

- Training and evaluation datasets must be independent. Evaluation data must
  not leak into training or model selection.
- Data sources, transformations, and whether records are synthetic or real
  must be documented.
- A recall match or supply-chain trace indicates a need for verification; it
  is not a food-safety determination.
- Inventory that is recalled or potentially affected must not be recommended
  for redistribution pending verification.
- The system must never automatically certify food as safe.
