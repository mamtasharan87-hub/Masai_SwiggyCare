# Policy RAG report

Section-aware chunk count: 12; fixed 200-character chunk count: 15. Evidence threshold `MIN_SCORE`: 0.16, combined with a policy-domain scope gate. Embedding dimension: 384; manual cosine similarity was checked against scikit-learn on 144 pairs (maximum absolute difference 3.553e-15). Backend used in this run: `offline-hashing-fallback`. The implementation attempts `all-MiniLM-L6-v2` when sentence-transformers and the model are available; this environment had no cached model or network access, so it used a deterministic 384-dimensional hashing fallback. Install the pinned dependency and allow the first model download to reproduce the intended MiniLM path.

Fixed-size chunks can split section labels, words and sentences. Examples from the generated fixed chunks:

- Chunk 1: `s a 50 INR wallet credit. When it arrives 60 minutes or` → next chunk starts ` more after the promised ETA, the credit is 100 INR. Cr`.
- Chunk 2: `Timelines
Approved refunds go back to the original paym` → next chunk starts `ent method. Wallet refunds are instant, UPI refunds tak`.
- Chunk 3: ` when the refund is approved, not when the order was pl` → next chunk starts `aced.

## P03 - Missing or Wrong Items
A missing or inc`.

## Retrieval evaluation

| Question | Expected | Top 1 | Top 3 |
|---|---|---|---|
| How much credit for an order delayed by 70 minutes? | P01 | P01 | P01, P08, P07 |
| How long does a UPI refund take? | P02 | P02 | P02, P12, P03 |
| What if an item is missing? | P03 | P03 | P03, P04, P05 |
| How do I report cold food? | P04 | P04 | P04, P11, P08 |
| Money debited but order not placed? | P05 | P05 | P05, P02, P08 |
| Can I pay cash for a 2500 rupee order? | P06 | P06 | P06, P07, P05 |
| What is the cancellation fee after restaurant accepts? | P07 | P07 | P07, P04, P01 |
| Can I combine two promo codes? | P08 | P08 | P08, P07, P05 |
| How can I change my registered mobile? | P09 | P09 | P09, P08, P07 |
| What should I do if the app freezes? | P10 | P10 | P10, P05, P03 |
| Do Gold members get free delivery? | P11 | P11 | P11, P04, P06 |
| When is an unresolved ticket escalated? | P12 | P12 | P12, P10, P11 |

Section retrieval hit@1: 12/12 (100.0%); hit@3: 12/12 (100.0%). Fixed chunk hit@1: 9/12. Keyword-overlap baseline hit@1: 10/12. Section-aware chunking preserves policy boundaries; the fixed chunks lose heading-to-body association. Lexical baseline can miss paraphrases; embedding/lexical hybrid can still confuse overlapping terms, so citation verification is required.

## Out-of-scope refusal

- `No policy found for this question.` (top score 0.088).
- `No policy found for this question.` (top score 0.174).
- `No policy found for this question.` (top score 0.045).

## Retrieval vs fine-tuning (summary)

- Retrieval augments answers with current policy passages and explicit source IDs.
- Policy changes can be indexed without retraining model weights.
- Retrieval is inspectable: a reviewer can see which section supported an answer.
- Fine-tuning changes model parameters and may memorize stale policy text.
- Fine-tuning is useful for consistent tone or task behavior, not as the sole source of changing policy facts.
- Retrieval can still return irrelevant passages; score thresholds, scope checks and citation checks reduce but do not eliminate this risk.
- A trained Part B classifier is useful for numeric refund-risk ranking; a trained Part C classifier is useful for ticket routing. Neither should answer policy questions because neither retrieves the authoritative policy text.