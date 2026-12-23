# API log

**Startup command:** `uvicorn app:app --host 0.0.0.0 --port 8000`

The request/response pairs below were executed in-process with FastAPI TestClient against the same app handlers. `response_time_ms` is measured around each request in this runtime; first-call timings include model loading. Invalid payloads are expected to return HTTP 422.

## `/predict-risk`

### Example 1 — HTTP 200 (545.041 ms)

**Request**

```json
{
  "order_id": "ORD001627",
  "customer_id": "C0878",
  "order_date": "16-03-2026",
  "order_hour": 22,
  "city": "Mumbai",
  "city_tier": "Metro",
  "cuisine_category": "Biryani",
  "membership_level": "Silver",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 864,
  "delivery_distance_km": 3.0,
  "promised_eta_min": 33,
  "actual_delivery_min": 57,
  "restaurant_rating": 3.4,
  "customer_age": 29.0,
  "customer_tenure_days": 654,
  "orders_last_90d": 4,
  "avg_order_value_inr": 766,
  "refund_requested": 0,
  "is_high_value_order": true
}
```

**Response**

```json
{
  "refund_risk_probability": 0.246399387717247,
  "is_high_risk": true,
  "threshold": 0.2
}
```

### Example 2 — HTTP 200 (108.467 ms)

**Request**

```json
{
  "order_id": "ORD002958",
  "customer_id": "C0081",
  "order_date": "22-04-2026",
  "order_hour": 20,
  "city": "Mumbai",
  "city_tier": "Metro",
  "cuisine_category": "North Indian",
  "membership_level": "Silver",
  "payment_mode": "Card",
  "weather": "Clear",
  "items_count": 3,
  "order_value_inr": 1258,
  "delivery_distance_km": 0.6,
  "promised_eta_min": 20,
  "actual_delivery_min": 29,
  "restaurant_rating": 4.6,
  "customer_age": 30.0,
  "customer_tenure_days": 496,
  "orders_last_90d": 7,
  "avg_order_value_inr": 892,
  "refund_requested": 0,
  "is_high_value_order": true
}
```

**Response**

```json
{
  "refund_risk_probability": 0.05599835887551308,
  "is_high_risk": false,
  "threshold": 0.2
}
```

### Example 3 — HTTP 422 (14.364 ms)

**Request**

```json
{
  "order_id": "ORD000001"
}
```

**Response**

```json
{
  "detail": [
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_id"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_date"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_hour"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "city"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "city_tier"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "cuisine_category"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "membership_level"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "payment_mode"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "weather"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "items_count"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_value_inr"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "delivery_distance_km"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "promised_eta_min"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "actual_delivery_min"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "restaurant_rating"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_age"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_tenure_days"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "orders_last_90d"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "avg_order_value_inr"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    }
  ]
}
```

## `/triage`

### Example 1 — HTTP 200 (48.853 ms)

**Request**

```json
{
  "ticket_text": "my order is very late, please help"
}
```

**Response**

```json
{
  "category": "late_delivery",
  "confidence": 0.7547255824433899
}
```

### Example 2 — HTTP 200 (25.684 ms)

**Request**

```json
{
  "ticket_text": "money got debited but order not confirmed"
}
```

**Response**

```json
{
  "category": "payment_failure",
  "confidence": 0.8243437852336106
}
```

### Example 3 — HTTP 422 (13.129 ms)

**Request**

```json
{
  "ticket_text": ""
}
```

**Response**

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "ticket_text"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

## `/ask`

### Example 1 — HTTP 200 (29.101 ms)

**Request**

```json
{
  "message": "Hi, I am API Tester from Pune.",
  "session_id": "api-demo"
}
```

**Response**

```json
{
  "session_id": "api-demo",
  "response": "Hello there! Happy to help. How can I assist you today?",
  "trace": [],
  "memory": {
    "key_facts": {
      "city": "Pune"
    },
    "buffer_tokens": 8,
    "dropped_turns": 0,
    "recalled_turns": [
      {
        "turn": 1,
        "text": "Hi, I am API Tester from Pune.",
        "similarity": 1.0
      }
    ],
    "prompt": "Goal:\nHi, I am API Tester from Pune.\n\nContext:\n[MEMORY]\nKEY_FACTS={'city': 'Pune'}\nBUFFER=[{'role': 'user', 'text': 'Hi, I am API Tester from Pune.', 'turn': 1}]\nRECALLED=[{'turn': 1, 'text': 'Hi, I am API Tester from Pune.', 'similarity': 1.0}]\nTOOLS=[]\n\nConstraint:\nUse only supplied policy evidence; cite policy IDs; refuse unsupported questions.\n\nFormat:\nConcise customer-care answer with source tag.\n\nExample:\nIf no relevant policy evidence exists, respond exactly: No policy found for this question."
  }
}
```

### Example 2 — HTTP 200 (39.841 ms)

**Request**

```json
{
  "message": "How long does a UPI refund take?",
  "session_id": "api-demo"
}
```

**Response**

```json
{
  "session_id": "api-demo",
  "response": "## P02 - Refund Timelines Approved refunds go back to the original payment method. [P02]",
  "trace": [
    {
      "thought": "Retrieve the relevant handbook section for this policy question.",
      "action": "search_policy",
      "action_input": {
        "query": "How long does a UPI refund take?"
      },
      "observation": {
        "ok": true,
        "results": [
          {
            "id": "P02",
            "text": "## P02 - Refund Timelines\nApproved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.",
            "score": 0.5487030989988206
          },
          {
            "id": "P12",
            "text": "## P12 - Escalation\nA ticket that stays unresolved for 48 hours is escalated to a senior care executive, who must respond within 24 hours. Orders flagged as high refund risk are reviewed by a human before any automatic rejection.",
            "score": 0.21337983290508827
          },
          {
            "id": "P03",
            "text": "## P03 - Missing or Wrong Items\nA missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers.",
            "score": 0.20986654646492517
          }
        ]
      }
    }
  ],
  "memory": {
    "key_facts": {
      "city": "Pune"
    },
    "buffer_tokens": 28,
    "dropped_turns": 0,
    "recalled_turns": [
      {
        "turn": 2,
        "text": "How long does a UPI refund take?",
        "similarity": 1.0
      },
      {
        "turn": 1,
        "text": "Hi, I am API Tester from Pune.",
        "similarity": 0.07692307978868484
      }
    ],
    "prompt": "Goal:\nHow long does a UPI refund take?\n\nContext:\n[MEMORY]\nKEY_FACTS={'city': 'Pune'}\nBUFFER=[{'role': 'user', 'text': 'Hi, I am API Tester from Pune.', 'turn': 1}, {'role': 'assistant', 'text': 'Hello there! Happy to help. How can I assist you today?', 'turn': 1}, {'role': 'user', 'text': 'How long does a UPI refund take?', 'turn': 2}]\nRECALLED=[{'turn': 2, 'text': 'How long does a UPI refund take?', 'similarity': 1.0}, {'turn': 1, 'text': 'Hi, I am API Tester from Pune.', 'similarity': 0.07692307978868484}]\nTOOLS=['search_policy']\n\nConstraint:\nUse only supplied policy evidence; cite policy IDs; refuse unsupported questions.\n\nFormat:\nConcise customer-care answer with source tag.\n\nExample:\nIf no relevant policy evidence exists, respond exactly: No policy found for this question."
  }
}
```

### Example 3 — HTTP 422 (12.147 ms)

**Request**

```json
{
  "message": "",
  "session_id": "api-demo"
}
```

**Response**

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "message"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

## Batch versus real-time inference

- `predict_one` calls: 100 total 6158.410 ms; average 61.584 ms per call.
- `predict_batch` over 4000 rows: 190.891 ms total; 0.04772 ms per order.
- First-row probability: predict_one=0.246399387717; batch=0.246399387717; absolute difference=0; tolerance=1e-09; pass=True.

Batch inference is appropriate for scheduled backfills, daily monitoring and offline portfolio triage. Real-time inference is appropriate when a customer-care agent needs an immediate score for one order. Batch scoring amortizes model and preprocessing overhead; real-time scoring avoids waiting for a scheduled batch.