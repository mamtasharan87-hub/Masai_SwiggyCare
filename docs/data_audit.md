# Data audit and cleaning

- Raw orders shape: **(4080, 21)**
- Exact duplicate rows: **80**
- Raw ticket rows: **900**

## Column types

| Column | dtype |
|---|---|
| order_id | object |
| customer_id | object |
| order_date | object |
| order_hour | int64 |
| city | object |
| city_tier | object |
| cuisine_category | object |
| membership_level | object |
| payment_mode | object |
| weather | object |
| items_count | int64 |
| order_value_inr | int64 |
| delivery_distance_km | float64 |
| promised_eta_min | int64 |
| actual_delivery_min | int64 |
| restaurant_rating | float64 |
| customer_age | float64 |
| customer_tenure_days | int64 |
| orders_last_90d | int64 |
| avg_order_value_inr | int64 |
| refund_requested | int64 |

## Missing values by column

| Column | Missing |
|---|---:|
| order_id | 0 |
| customer_id | 0 |
| order_date | 0 |
| order_hour | 0 |
| city | 0 |
| city_tier | 0 |
| cuisine_category | 0 |
| membership_level | 0 |
| payment_mode | 0 |
| weather | 0 |
| items_count | 0 |
| order_value_inr | 0 |
| delivery_distance_km | 0 |
| promised_eta_min | 0 |
| actual_delivery_min | 0 |
| restaurant_rating | 169 |
| customer_age | 195 |
| customer_tenure_days | 0 |
| orders_last_90d | 0 |
| avg_order_value_inr | 0 |
| refund_requested | 0 |

## Numeric describe

|                      |   count |       mean |        std |   min |    25% |   50% |   75% |   max |
|:---------------------|--------:|-----------:|-----------:|------:|-------:|------:|------:|------:|
| order_hour           |    4080 |  17.2833   |   3.78039  |  10   |  14    |  18   |  20   |    23 |
| items_count          |    4080 |   3.58922  |   1.58362  |   1   |   2    |   3   |   5   |     9 |
| order_value_inr      |    4080 | 397.344    | 370.4      |  95   | 244.75 | 312   | 430   |  8874 |
| delivery_distance_km |    4080 |   4.13203  |   2.36874  |   0.4 |   2.4  |   3.7 |   5.4 |    14 |
| promised_eta_min     |    4080 |  36.5123   |   9.91718  |  15   |  29    |  35   |  42   |    80 |
| actual_delivery_min  |    4080 |  50.9583   |  18.8397   |  13   |  39    |  49   |  59   |   290 |
| restaurant_rating    |    3911 |   4.08405  |   0.491884 |   2.5 |   3.7  |   4.1 |   4.4 |     5 |
| customer_age         |    3885 |  40.7977   |  13.8887   |  18   |  28    |  41   |  53   |    65 |
| customer_tenure_days |    4080 | 557.574    | 293.422    |   3   | 417.75 | 588   | 755   |  1309 |
| orders_last_90d      |    4080 |  10.913    |   5.77506  |   1   |   5    |  13   |  15   |    22 |
| avg_order_value_inr  |    4080 | 370.72     | 184.174    | 156   | 262    | 298.5 | 355   |   963 |
| refund_requested     |    4080 |   0.106863 |   0.308977 |   0   |   0    |   0   |   0   |     1 |

## Cleaning decisions

- Exact duplicates are removed with `drop_duplicates(keep="first")`; duplicate order rows must not count twice.
- `order_date` is parsed strictly with `%d-%m-%Y`.
- Missing `restaurant_rating` and `customer_age` are filled with their respective medians. The median is robust to skew and extreme values; both fields are numeric and median imputation stays within observed ranges.
- `is_high_value_order` flags IQR outliers; it does not delete them because rare large orders may be legitimate business observations and the brief explicitly requires flagging.
- Cleaned result: **4000 rows**, **0 missing cells**, **4000 unique order IDs**.
- Distance bands use edges `[0, 2, 4, 6, 9, 15]` km and labels `0-2`, `2-4`, `4-6`, `6-9`, `9-15 km`; all observed distances are covered.
- Membership is ordinal-coded Basic=0, Silver=1, Gold=2. Alphabetical integer codes would impose an arbitrary order unrelated to membership value.
- Scaling is intentionally deferred to model pipelines fitted only on training data; fitting a scaler here would expose hold-out distribution information. Cleaning and segmentation statistics use all rows by design, a known simplification.
- Feature matrix shape: **(4000, 36)**; distance-band missing values: **0**.