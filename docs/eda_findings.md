# Exploratory data analysis

## Five-number summaries

| Feature | Min | Q1 | Median | Q3 | Max | Skew | IQR outliers |
|---|---:|---:|---:|---:|---:|---:|---:|
| order_value_inr | 95.00 | 244.75 | 312.00 | 430.00 | 8874.00 | 12.342 | 421 |
| delivery_distance_km | 0.40 | 2.40 | 3.70 | 5.40 | 14.00 | 1.059 | 106 |
| actual_delivery_min | 13.00 | 39.00 | 49.00 | 59.00 | 290.00 | 2.629 | 108 |
| restaurant_rating | 2.50 | 3.70 | 4.10 | 4.40 | 5.00 | -0.139 | 13 |

**Most skewed:** `order_value_inr` (absolute skew 12.342); its long tail means a small number of large values pull the distribution away from symmetry.

## Numeric correlations with refund_requested

| Numeric feature | Correlation |
|---|---:|
| actual_delivery_min | 0.3343 |
| restaurant_rating | -0.1204 |
| order_hour | 0.0769 |
| items_count | 0.0512 |
| orders_last_90d | -0.0337 |
| avg_order_value_inr | 0.0334 |
| delivery_distance_km | 0.0197 |
| promised_eta_min | 0.0170 |
| customer_tenure_days | -0.0154 |
| customer_age | -0.0062 |
| order_value_inr | 0.0004 |

## Refund rate by city_tier

| Group | Refunds | Orders | Refund rate (%) |
|---|---:|---:|---:|
| Metro | 326 | 3242 | 10.06 |
| Tier-2 | 110 | 838 | 13.13 |

## Refund rate by payment_mode

| Group | Refunds | Orders | Refund rate (%) |
|---|---:|---:|---:|
| Card | 83 | 758 | 10.95 |
| Cash on Delivery | 84 | 696 | 12.07 |
| UPI | 221 | 2208 | 10.01 |
| Wallet | 48 | 418 | 11.48 |

## Refund rate by weather

| Group | Refunds | Orders | Refund rate (%) |
|---|---:|---:|---:|
| Clear | 323 | 3299 | 9.79 |
| Rain | 113 | 781 | 14.47 |