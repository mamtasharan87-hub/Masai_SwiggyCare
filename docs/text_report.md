# Ticket text classification report

## Cleaning and preprocessing

The cleaner lowercases, removes URLs, mentions, hashtags, order references, punctuation and digits, then normalizes whitespace. `preprocess` removes a compact stop-word list and applies NLTK Porter stemming. Stemming was chosen for a lightweight, offline reproducible pipeline; it can produce non-dictionary stems and does not understand context.

| Original ticket | Cleaned |
|---|---|
| I was promised a refund but nothing has come back to my account, very disappointed!!! | i was promised a refund but nothing has come back to my account very disappointed |
| GOT PANEER INSTEAD OF CHICKEN, WRONG ITEM DELIVERED, THIS IS URGENT | got paneer instead of chicken wrong item delivered this is urgent |
| CARD WAS CHARGED AND THE APP SAYS PAYMENT PENDING, THIS IS URGENT | card was charged and the app says payment pending this is urgent |
| incomplete order delivered, the raita is absent https://help.example.com/t/6474 | incomplete order delivered the raita is absent |
| order delayed by almost an hour, nobody is updating me, thanks | order delayed by almost an hour nobody is updating me thanks |

Examples of stem changes: `waiting → wait`, `delayed → delay`, `changing → chang`. These are intentional conflations of related word forms.

## Bag-of-words and TF-IDF

BoW shape: [900, 245]; TF-IDF shape: [900, 245]; vocabulary size: 245; fraction of zero matrix cells: 95.06%.
Top five mean TF-IDF terms: the, is, was, my, order.

For manual TF-IDF, TF(t,d)=count(t,d)/total_terms(d), IDF(t)=ln(N/df(t)), and TF-IDF=TF×IDF. For a token appearing twice in a 10-token document with document frequency 5 among N=900 tickets: TF=2/10=0.2, IDF=ln(900/5)=5.193, TF-IDF≈1.039 (before any vector normalization).

## Category distribution

| Category | Tickets |
|---|---:|
| refund_status | 150 |
| wrong_or_missing_item | 150 |
| payment_failure | 150 |
| late_delivery | 150 |
| app_or_account | 150 |
| food_quality | 150 |

## TF-IDF + logistic regression

Test accuracy: 0.9833; macro-F1: 0.9833. The vectorizer is fitted on the training split only. Confusion matrix (label order: late_delivery, wrong_or_missing_item, payment_failure, refund_status, food_quality, app_or_account):

```text
[[29, 0, 0, 0, 0, 1], [0, 30, 0, 0, 0, 0], [0, 0, 30, 0, 0, 0], [0, 0, 0, 30, 0, 0], [0, 0, 0, 1, 29, 0], [0, 0, 1, 0, 0, 29]]
```

## Sentence embeddings + PyTorch

Embedding output shape: [900, 384]; backend: `offline-hashing-fallback`. Network: Linear(384,96) → ReLU → Dropout → Linear(96,6), CrossEntropyLoss on raw logits and integer labels, AdamW lr=0.003, weight decay 0.01, 120 epochs. Test macro-F1: 0.9668. Loss snapshots:

| Epoch | Loss |
|---:|---:|
| 10 | 1.59928 |
| 20 | 1.18198 |
| 30 | 0.67266 |
| 40 | 0.30825 |
| 50 | 0.15594 |
| 60 | 0.10464 |
| 70 | 0.07514 |
| 80 | 0.05239 |
| 90 | 0.04630 |
| 100 | 0.03687 |
| 110 | 0.03362 |
| 120 | 0.02931 |

## Error analysis

| Example type | Ticket | True | Predicted | Confidence | Likely cause |
|---|---|---|---:|---:|---|
| misclassification | The food was cold and tasted stale when it arrived, also i was promised a refund but nothing has come back to my account, this is urgent!!! | food_quality | refund_status | 0.480 | Mixed-category distractor or overlapping vocabulary. |
| misclassification | the delivery partner is taking forever and the tracker is stuck, also the promo code field does not load and the screen goes blank | late_delivery | app_or_account | 0.637 | Mixed-category distractor or overlapping vocabulary. |
| misclassification | unable to update my delivery address in the application, also the wallet payment did not go through yet money is gone order #ORD001761 | app_or_account | payment_failure | 0.614 | Mixed-category distractor or overlapping vocabulary. |
| low_confidence_correct | Cancelled my order last week and the money has not returned, also they packed the wrong item and forgot the extra side, this is urgent!!! | refund_status | refund_status | 0.421 | Correct top prediction, but low confidence makes this a useful manual-review example. |
| low_confidence_correct | MY COLD COFFEE WAS NOT IN THE PACKAGE AT ALL, ALSO THE DELIVERY PARTNER IS TAKING FOREVER AND THE TRACKER IS STUCK order #ORD000288 @support #worstservice | wrong_or_missing_item | wrong_or_missing_item | 0.426 | Correct top prediction, but low confidence makes this a useful manual-review example. |

Routing uses the TF-IDF logistic pipeline because it achieved the stronger measured macro-F1 on this hold-out. This choice is made on the test set as requested by the assignment, and is therefore a selection bias limitation. The sample phrase “my order is very late” routes to late_delivery.