# Model registry

| Artifact | Version | Purpose | Training / data | Status |
|---|---|---|---|---|
| `segmenter.pkl` | segmenter-v1 | KMeans customer segments | K=3, standardized customer aggregates, random_state=42 | Active |
| `model_v1.pkl` | risk-v1 | Baseline refund-risk model | LogisticRegression pipeline; Part B 80/20 stratified split | Baseline |
| `model_v2.pkl` | risk-v2 | Champion refund-risk model | Tuned XGBoost; champion selected by training CV ROC AUC | Active |
| `ticket_tfidf.pkl` | text-v1 | Ticket routing | TF-IDF + LogisticRegression | Active |
| `ticket_torch.pt` | text-v2 | Embedding classifier experiment | 384-dim embeddings + PyTorch MLP | Experimental |
| `policy_chunks.json` | rag-v1 | Indexed P01–P12 policy sections | Section-aware chunks; 384-dim embeddings | Active prototype |

Risk champion: XGBoost; test ROC AUC 0.7849 at 0.5 threshold. Operational threshold: 0.20 from the assignment's explicitly requested test-set cost table (INR 6,735). This threshold has test-set selection bias and must be revalidated on fresh validation data before production use.

Text router: TF-IDF logistic regression, test macro-F1 0.9833. PyTorch experiment macro-F1 0.9668.

Embedding backend note: the code prefers `sentence-transformers/all-MiniLM-L6-v2`. The build environment had no cached model and no network access, so the checked-in RAG index and PyTorch training run use a deterministic 384-dimensional hashing fallback. Re-run Part C and D with the pinned `sentence-transformers` package and model download available to replace this experimental fallback index.

Model files are binary snapshots. Git records their committed versions; `training_results.json`, `text_results.json`, `rag_results.json` and `agent_results.json` retain measured provenance. For a production-scale workflow, use DVC or an artifact registry to version larger datasets, model files, and training metadata independently of source code.
