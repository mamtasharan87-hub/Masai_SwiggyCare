# Modelling report

## Customer segmentation

KMeans was evaluated for K=2..6 on standardized customer-level aggregates. K=3 was selected because it had the highest silhouette score; this is an unsupervised descriptive segmentation, not a refund-target-trained classifier.

| K | Inertia | Silhouette |
|---:|---:|---:|
| 2 | 1473.63 | 0.5337 |
| 3 | 465.91 | 0.7000 |
| 4 | 362.45 | 0.5825 |
| 5 | 305.23 | 0.5777 |
| 6 | 260.35 | 0.4919 |

### Segment profiles

| Segment | Customers | Orders/90d | Mean AOV (INR) | Tenure days | Order refund rate |
|---|---:|---:|---:|---:|---:|
| Occasional | 366 | 2.34 | 326.40 | 61.7 | 11.41% |
| Frequent | 412 | 14.66 | 278.55 | 701.6 | 9.90% |
| Regular | 270 | 5.37 | 743.80 | 499.4 | 12.78% |

## Split and baseline

Stratified 80/20 split with random_state=42: 3200 training rows and 800 test rows. Positive target rate: 10.675%. Predicting no refund for every test order yields accuracy 89.38% and positive-class recall 0%; accuracy alone is misleading under this imbalance.

## Initial classifiers (test set, threshold 0.5)

| Model | Accuracy | Precision | Recall | F1 | ROC AUC |
|---|---:|---:|---:|---:|---:|
| LogisticRegression | 0.745 | 0.242 | 0.659 | 0.354 | 0.795 |
| RandomForest | 0.863 | 0.374 | 0.435 | 0.402 | 0.780 |
| XGBoost | 0.914 | 0.944 | 0.200 | 0.330 | 0.784 |

### Five-fold stratified CV ROC AUC on training data

| Model | Train ROC AUC | CV mean | CV std | Train-CV gap |
|---|---:|---:|---:|---:|
| LogisticRegression | 0.7891 | 0.7654 | 0.0223 | 0.0237 |
| RandomForest | 0.9653 | 0.7597 | 0.0203 | 0.2055 |
| XGBoost | 0.8475 | 0.7699 | 0.0310 | 0.0775 |

The Random Forest has the largest train-CV gap (0.2055), consistent with overfitting; logistic regression has a smaller gap (0.0237), and XGBoost gap is 0.0775. The Random Forest OOB score is 0.8562.

## Hyperparameter tuning

Random Forest GridSearchCV evaluated 3 values each for n_estimators and max_depth (9 combinations, 5 folds). XGBoost RandomizedSearchCV evaluated 3 sampled combinations from the declared distributions (5 folds). ROC AUC was used because the positive class is only about 10.7%.

| Model | Best parameters | Best CV ROC AUC |
|---|---|---:|
| RandomForest | `{'max_depth': 3, 'n_estimators': 20}` | 0.7645 |
| XGBoost | `{'subsample': 0.8, 'n_estimators': 60, 'max_depth': 3, 'learning_rate': 0.06}` | 0.7695 |

**Champion:** XGBoost (highest tuned CV ROC AUC among tuned candidates). Test ROC AUC at threshold 0.5: 0.7849.

## Threshold and INR cost analysis

The assignment explicitly asks for this threshold table on the test set; therefore it is a diagnostic and threshold-selection limitation (it is not a clean untouched final estimate). Cost = INR 15 × FP + INR 120 × FN.

| Threshold | FP | FN | Precision | Recall | F1 | Cost (INR) |
|---:|---:|---:|---:|---:|---:|---:|
| 0.2 | 65 | 48 | 0.363 | 0.435 | 0.396 | 6,735 |
| 0.3 | 21 | 56 | 0.580 | 0.341 | 0.430 | 7,035 |
| 0.4 | 7 | 64 | 0.750 | 0.247 | 0.372 | 7,785 |
| 0.5 | 1 | 67 | 0.947 | 0.212 | 0.346 | 8,055 |

The lowest observed cost is at threshold **0.2** (INR 6,735); `RISK_THRESHOLD` in `src/predict.py` is set to this value.

## Regularization and feature diagnostics

L1 logistic regression set 7 of 34 coefficients to zero. The top ten impurity and permutation importance scores are saved to `data/processed/feature_importance.csv`. Low/negative permutation scores indicate weak or noisy conditional signal; feature importance is associational, not causal.

| Feature | Impurity | Permutation ROC AUC |
|---|---:|---:|
| delay_min | 0.2956 | 0.0525 |
| delay_ratio | 0.0568 | 0.0332 |
| actual_delivery_min | 0.0549 | 0.0118 |
| restaurant_rating | 0.0540 | 0.0342 |
| membership_level_code | 0.0423 | 0.0002 |
| orders_last_90d | 0.0388 | -0.0001 |
| value_per_item | 0.0347 | 0.0014 |
| items_count | 0.0343 | -0.0033 |
| payment_UPI | 0.0339 | -0.0034 |
| order_value_inr | 0.0331 | 0.0006 |

## Fairness check by city tier

| Tier | N | Actual positives | Predicted risky share | Recall | Precision |
|---|---:|---:|---:|---:|---:|
| Metro | 634 | 67 | 10.88% | 0.403 | 0.391 |
| Tier-2 | 166 | 18 | 19.88% | 0.556 | 0.303 |

Absolute Metro vs Tier-2 gaps: predicted-risk share 9.00 percentage points; recall 0.153; precision 0.088. Tier-2 has only 18 positive examples in the test sample, so its rates are unstable and not sufficient to declare parity. Mitigation: monitor confidence intervals and subgroup drift, keep human review for adverse decisions, and collect more representative outcomes.