from pathlib import Path
import joblib, pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
ROOT=Path(__file__).resolve().parents[1]
SEG_COLS=['orders_last_90d','avg_order_value_inr','customer_tenure_days']
def build_segments(orders):
    c=orders.groupby('customer_id').agg(orders_last_90d=('orders_last_90d','first'),avg_order_value_inr=('avg_order_value_inr','first'),customer_tenure_days=('customer_tenure_days','first')).reset_index()
    scaler=StandardScaler(); z=scaler.fit_transform(c[SEG_COLS])
    scores=[]
    for k in range(2,7):
        km=KMeans(n_clusters=k,random_state=42,n_init=10).fit(z)
        scores.append({'k':k,'inertia':float(km.inertia_),'silhouette':float(silhouette_score(z,km.labels_))})
    best=max(scores,key=lambda r:r['silhouette'])['k']
    model=KMeans(n_clusters=best,random_state=42,n_init=10).fit(z); c['segment_id']=model.labels_
    # stable descriptive labels based on centroid order, for readable reports
    prof=c.groupby('segment_id')[SEG_COLS].mean().sort_values('orders_last_90d')
    names={sid:f"{'Occasional' if i==0 else 'Regular' if i<len(prof)-1 else 'Frequent'}" for i,sid in enumerate(prof.index)}
    c['segment']=c.segment_id.map(names)
    order_seg=orders.merge(c[['customer_id','segment_id','segment']],on='customer_id',how='left')
    summary=order_seg.groupby(['segment_id','segment']).agg(customer_count=('customer_id','nunique'),orders_last_90d=('orders_last_90d','mean'),avg_order_value_inr=('avg_order_value_inr','mean'),customer_tenure_days=('customer_tenure_days','mean'),refund_rate=('refund_requested','mean')).reset_index()
    ROOT.joinpath('models').mkdir(exist_ok=True)
    joblib.dump({'scaler':scaler,'model':model,'columns':SEG_COLS,'label_map':names},ROOT/'models/segmenter.pkl')
    return c,order_seg,summary,scores
