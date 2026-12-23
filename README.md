# Swiggy Care Copilot

## Overview

An end-to-end, deterministic customer-care prototype for synthetic Swiggy-style data. It audits and engineers order data, segments customers, predicts refund-request risk, classifies support tickets, retrieves policy evidence, runs a tool-using care agent with bounded conversation memory, and exposes FastAPI endpoints. All money amounts are INR. The dataset is synthetic and must not be interpreted as actual Swiggy customer or operational data.

## Setup

Use Python 3.11+ (the build was executed with Python 3.13.5). From the repository root:

```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows PowerShell: .venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The sentence embedding code attempts to load `sentence-transformers/all-MiniLM-L6-v2` (384 dimensions). The first run may download model weights. If the model package or weights are unavailable, the code falls back to a deterministic 384-dimensional hashing vectorizer so the project can run offline; the current committed RAG index and PyTorch experiment used this fallback. The report explicitly identifies that limitation.

## How to reproduce

Run commands from the repository root, in this order. Raw files are generated only by the unchanged generator; do not edit `data/raw/` by hand.

```bash
python src/generate_data.py
python -m src.run_part_a
python -m src.train
python -m src.text
python -m src.rag
python -m src.evaluate_agent
python -m src.write_reports
python -m src.write_api_log
pytest -q
```

To start the API after the models have been generated:

```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

Endpoints: `GET /health`, `POST /predict-risk`, `POST /triage`, and `POST /ask`. Interactive API docs are available at `/docs` while the server is running.

## Repository layout

```text
Masai_SwiggyCare/
├── README.md
├── requirements.txt
├── app.py
├── data/
│   ├── raw/                 # generator-owned, never hand-edited
│   └── processed/           # clean data, features, segments, predictions
├── notebooks/               # optional exploration
├── src/                     # importable implementation for Parts A–F
├── models/                  # serialized models, metrics, registry
├── prompts/                 # policy-grounded agent prompt
├── docs/                    # Markdown reports and API request/response logs
└── tests/                   # smoke and acceptance tests
```

## Versions used

Python 3.13.5; NumPy 2.3.5; pandas 2.2.3; scikit-learn 1.8.0; XGBoost 3.1.3; PyTorch 2.10.0; FastAPI 0.128.2; Uvicorn 0.48.0; NLTK 3.9.2. Exact third-party pins are in `requirements.txt`.

## Results summary

| Part | Evaluation | Measured result |
|---|---|---|
| B – Refund risk | Champion XGBoost test ROC AUC | 0.7849 |
| B – Refund risk | Cost-selected threshold | 0.20; INR 6,735 on requested test-set table |
| C – Ticket routing | TF-IDF logistic test macro-F1 | 0.9833 |
| C – Embedding MLP | PyTorch test macro-F1 | 0.9668 |
| D – Policy retrieval | Section retrieval hit@1 / hit@3 | 12/12 (100%) / 12/12 (100%) |
| E – Agent | Scripted policy/order scenarios | 8/8 passed |
| F – Batch inference | First-row batch vs one prediction | Absolute difference 0.0 (tolerance 1e-9) |

**Important evaluation caveats:** the assignment explicitly requests threshold selection and routing-model selection on their respective test sets; both decisions carry selection bias. The RAG and PyTorch embeddings used the documented offline hashing fallback, not MiniLM, because model weights were not available in the build environment. Re-run those tasks with MiniLM available before claiming MiniLM evaluation.

## Model card

- **Intended use:** internal triage assistance for synthetic food-delivery customer-care examples; prioritization and policy lookup only.
- **Not intended for:** automatic refund denial, customer eligibility decisions, real customer profiling, or production deployment without validation.
- **Training data:** generated synthetic orders and tickets, fixed generator seed 2604; 4,000 unique cleaned orders and 900 tickets.
- **Performance:** risk model ROC AUC 0.7849; ticket router macro-F1 0.9833; policy retrieval hit@1 100% on 12 authored questions with offline fallback embeddings.
- **Fairness:** test-set Metro/Tier-2 subgroup recall and precision are reported in `docs/modelling_report.md`; Tier-2 has a small positive sample, so subgroup estimates are uncertain.
- **Limitations:** synthetic distribution, small subgroup samples, test-set threshold/routing selection, fallback embeddings, possible data leakage from full-data cleaning/segmentation statistics (documented simplification), and no live operational integrations.
- **Human oversight:** all high-risk refund decisions must be reviewed by a human. Model scores are not refund entitlement decisions.

## Monitoring and retraining

1. Monitor input drift in delivery delay, order value, payment mode, city tier, and membership distributions; investigate material PSI or distribution shifts.
2. Monitor delayed-label ROC AUC, precision, recall, calibration and false-negative cost once refund outcomes mature; retrain if ROC AUC falls below 0.70 or recall falls by more than 10 percentage points from the validation baseline.
3. Monitor Metro/Tier-2 predicted-risk share, recall and precision with confidence intervals; pause automated prioritization if subgroup gaps materially widen or a subgroup has too few outcomes.
4. Monitor ticket macro-F1 and category confusion monthly; retrain if macro-F1 falls below 0.85 or new categories emerge.
5. Monitor retrieval hit@k, citation correctness and refusal rate after every policy revision; rebuild the index whenever `policies.md` changes.
6. Log model version, feature schema, threshold, prediction, latency and human override; roll back to the previous registered artifact if quality or latency regresses.

## Versioning

Git versions source code, reports, configuration and the checked-in synthetic artifacts. A code commit alone is not sufficient to reproduce a model: package versions, random seeds, raw data, feature schema, model weights, embedding backend, and training parameters all affect outputs. This repository commits the generated raw data and serialized model snapshots and records provenance in `models/model_registry.md` and JSON metrics. For larger or frequently changing datasets/models, use DVC or an artifact registry to version data and model artifacts separately, while Git tracks the DVC metadata and code.

## Responsible AI checklist

- [x] **Data provenance:** synthetic generator and fixed seed documented in `src/generate_data.py` and `docs/data_audit.md`.
- [x] **Data minimization:** no real customer records or direct personal identifiers are used; identifiers are synthetic keys.
- [x] **Reproducibility:** fixed seeds, pinned dependencies, reproduction commands and committed metrics are documented.
- [x] **Fairness review:** Metro/Tier-2 metrics and sample-size limitations are reported in `docs/modelling_report.md`.
- [x] **Human oversight:** high-risk refund cases are explicitly routed for human review in the prompt and model card.
- [x] **Explainability:** risk feature importance and threshold cost table are provided in `docs/modelling_report.md`.
- [ ] **Production privacy/security:** authentication, authorization, secrets management, rate limiting and production data-retention controls are not implemented; this is a local coursework API only.
- [ ] **External validity:** no real-world Swiggy validation or independent prospective evaluation exists; synthetic test performance must not be generalized to live customers.

## Publish to the provided GitHub repository

The local Git repository is on branch `main` and has the `origin` remote configured for `https://github.com/mamtasharan87-hub/Masai_SwiggyCare.git`. After extracting this project on a machine with GitHub authentication configured, publish the full 15-commit history with:

```bash
git push -u origin main
```

The remote repository was empty when inspected. This build session prepared the local Git history but did not push it; publishing requires an authenticated GitHub connection.
