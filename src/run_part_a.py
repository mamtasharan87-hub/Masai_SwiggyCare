from pathlib import Path
import pandas as pd, numpy as np
from src.data import read_orders,read_tickets,audit_orders,clean_orders
from src.features import build_features
R=Path(__file__).resolve().parents[1]; raw=read_orders(); tickets=read_tickets(); a=audit_orders(raw)
clean=clean_orders(raw); clean.to_csv(R/'data/processed/orders_clean.csv',index=False)
features=build_features(clean); features.to_csv(R/'data/processed/orders_features.csv',index=False)
lines=['# Data audit and cleaning','',f"- Raw orders shape: **{a['shape']}**",f"- Exact duplicate rows: **{a['duplicates']}**",f"- Raw ticket rows: **{len(tickets)}**",'', '## Column types','', '| Column | dtype |','|---|---|']
lines += [f'| {k} | {v} |' for k,v in a['dtypes'].items()]
lines += ['', '## Missing values by column','', '| Column | Missing |','|---|---:|']+[f'| {k} | {v} |' for k,v in a['missing'].items()]
lines += ['', '## Numeric describe','',a['describe'].to_markdown(), '', '## Cleaning decisions','', '- Exact duplicates are removed with `drop_duplicates(keep="first")`; duplicate order rows must not count twice.','- `order_date` is parsed strictly with `%d-%m-%Y`.','- Missing `restaurant_rating` and `customer_age` are filled with their respective medians. The median is robust to skew and extreme values; both fields are numeric and median imputation stays within observed ranges.','- `is_high_value_order` flags IQR outliers; it does not delete them because rare large orders may be legitimate business observations and the brief explicitly requires flagging.','- Cleaned result: **%d rows**, **%d missing cells**, **%d unique order IDs**.'%(len(clean),int(clean.isna().sum().sum()),clean.order_id.nunique()),'- Distance bands use edges `[0, 2, 4, 6, 9, 15]` km and labels `0-2`, `2-4`, `4-6`, `6-9`, `9-15 km`; all observed distances are covered.','- Membership is ordinal-coded Basic=0, Silver=1, Gold=2. Alphabetical integer codes would impose an arbitrary order unrelated to membership value.','- Scaling is intentionally deferred to model pipelines fitted only on training data; fitting a scaler here would expose hold-out distribution information. Cleaning and segmentation statistics use all rows by design, a known simplification.','- Feature matrix shape: **%s**; distance-band missing values: **%d**.'%(features.shape,int(features.distance_band.isna().sum()))]
(R/'docs/data_audit.md').write_text('\n'.join(lines))
cols=['order_value_inr','delivery_distance_km','actual_delivery_min','restaurant_rating']
desc=raw[cols].describe().T
eda=['# Exploratory data analysis','', '## Five-number summaries','', '| Feature | Min | Q1 | Median | Q3 | Max | Skew | IQR outliers |','|---|---:|---:|---:|---:|---:|---:|---:|']
for c in cols:
 s=raw[c].dropna(); q1,q3=s.quantile([.25,.75]); iqr=q3-q1; out=((s<q1-1.5*iqr)|(s>q3+1.5*iqr)).sum()
 eda.append(f"| {c} | {s.min():.2f} | {q1:.2f} | {s.median():.2f} | {q3:.2f} | {s.max():.2f} | {s.skew():.3f} | {out} |")
most=max(cols,key=lambda c:abs(raw[c].skew()))
eda+=['',f'**Most skewed:** `{most}` (absolute skew {abs(raw[most].skew()):.3f}); its long tail means a small number of large values pull the distribution away from symmetry.','', '## Numeric correlations with refund_requested','', '| Numeric feature | Correlation |','|---|---:|']
corr=raw.select_dtypes(include='number').corr()['refund_requested'].drop('refund_requested').sort_values(key=lambda s:s.abs(),ascending=False)
eda += [f'| {k} | {v:.4f} |' for k,v in corr.items()]
for group in ['city_tier','payment_mode','weather']:
 t=raw.groupby(group).refund_requested.agg(['mean','sum','count']).reset_index()
 eda += ['',f'## Refund rate by {group}','', '| Group | Refunds | Orders | Refund rate (%) |','|---|---:|---:|---:|']+[f"| {r[group]} | {int(r['sum'])} | {int(r['count'])} | {r['mean']*100:.2f} |" for _,r in t.iterrows()]
(R/'docs/eda_findings.md').write_text('\n'.join(eda))
print('A complete',raw.shape,tickets.shape,clean.shape,features.shape)
