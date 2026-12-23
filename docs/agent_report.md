# Agent and memory report

The agent follows Perceive → Reason → Act → Observe. Tool calls are logged with thought, action, action_input and observation. Order facts are validated from the cleaned order table; compensation follows P01 thresholds; refund risk is a triage signal only and high-risk decisions remain subject to human review.

## Scripted 12-turn transcript

| Turn | User | Assistant | Tools | Buffer tokens | Dropped old turns | Recalled turns |
|---:|---|---|---|---:|---:|---|
| 1 | Hi, I am Aarav from Pune. | Hello Aarav! Happy to help. How can I assist you today? | none | 7 | 0 | 1 (1.00) |
| 2 | My order ORD000266 was very late. | Order ORD000266 was delivered 104 minutes after its promised ETA. Under P01, the compensation is INR 100. Your refund-risk score is 0.78; a high-risk case requires human review. | get_order_details, check_delay_compensation, predict_refund_risk | 26 | 0 | 2 (1.00), 1 (0.00) |
| 3 | Will I get any compensation for it? | Your order ORD000266 was delayed by 104 minutes. The P01 compensation is INR 100 and is credited automatically within 24 hours. | get_order_details, check_delay_compensation | 63 | 0 | 3 (1.00), 2 (0.10) |
| 4 | Also what is the refund timeline for UPI? | ## P02 - Refund Timelines Approved refunds go back to the original payment method. [P02] | search_policy | 94 | 0 | 4 (1.00), 3 (0.14) |
| 5 | Can I use two promo codes next time? | ## P08 - Promo Codes and Discounts Only one promo code can be applied to an order. [P08] | search_policy | 119 | 0 | 5 (1.00), 1 (0.08) |
| 6 | How do I change my registered mobile number? | ## P09 - Account and Mobile Number Changes The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. [P09] | search_policy | 147 | 0 | 6 (1.00), 1 (0.16) |
| 7 | Do Gold members get free delivery? | ## P11 - Gold Membership Benefits Gold members get free delivery on orders above 199 INR and priority handling of care tickets. [P11] | search_policy | 130 | 4 | 7 (1.00), 1 (0.17) |
| 8 | The app freezes on the cart page. | ## P10 - App Problems For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. [P10] | search_policy | 132 | 6 | 8 (1.00), 4 (0.20) |
| 9 | What is the cancellation fee after the restaurant accepts? | After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. [P07] | search_policy | 143 | 8 | 9 (1.00), 4 (0.41) |
| 10 | Is Cash on Delivery allowed for a 2500 rupee order? | ## P06 - Cash on Delivery Rules Cash on Delivery is available only for orders up to 2000 INR. [P06] | search_policy | 146 | 10 | 10 (1.00), 4 (0.13) |
| 11 | Remind me which order I complained about and what is my name? | Your name is Aarav, and the order you mentioned is ORD000266. | none | 140 | 12 | 11 (1.00), 6 (0.24) |
| 12 | What did I ask earlier about changing my number? | Earlier, you asked: How do I change my registered mobile number? (turn 6). | none | 131 | 14 | 12 (1.00), 6 (0.25) |

## Scenario checks

| Scenario | Expected delay / credit | Actual delay / credit | Pass |
|---|---|---|---|
| ORD000266 | 104 min / INR 100 | 104 min / INR 100 | True |
| ORD000047 | 58 min / INR 50 | 58 min / INR 50 | True |
| ORD000009 | 30 min / INR 50 | 30 min / INR 50 | True |
| ORD000001 | 29 min / INR 0 | 29 min / INR 0 | True |
| ORD000002 | 8 min / INR 0 | 8 min / INR 0 | True |
| unknown_order | unknown_order behavior | I could not find ORD999999. Please check the order ID and try again. | True |
| malformed_order | malformed_order behavior | Please share a valid order ID in the format ORD followed by six digits. | True |
| policy_question | policy_question behavior | ## P02 - Refund Timelines Approved refunds go back to the original payment method. [P02] | True |

Scenario checks passed: 8/8. Key facts persisted: `{'name': 'Aarav', 'city': 'Pune', 'last_order_id': 'ORD000266'}`. The 150-word approximate context window drops older buffer entries while key facts and vector recall remain available. Turn 12 recalls the registered-mobile-number question from turn 6.

## One agent vs multiple agents

- A single agent has one control loop, shared memory and fewer hand-offs to debug.
- It is simpler to enforce order validation and policy refusal in one place.
- Multiple specialized agents can isolate refund risk, ticket routing and policy retrieval.
- Specialization can improve independent testing and ownership boundaries.
- Multi-agent systems add orchestration latency, duplicated context and failure modes.
- Agents can disagree or pass incomplete state between one another.
- For this small deterministic care workflow, one orchestrator with narrow tools is easier to audit.