from pathlib import Path
import joblib, pandas as pd, numpy as np
from functools import lru_cache
from src.features import build_features
ROOT=Path(__file__).resolve().parents[1]
RISK_THRESHOLD=0.20

@lru_cache(maxsize=4)
def load_model(version='v2'):
    return joblib.load(ROOT/'models'/f'model_{version}.pkl')

@lru_cache(maxsize=1)
def _load_segmenter():
    return joblib.load(ROOT/'models/segmenter.pkl')

def _add_segment(features, raw):
    bundle=_load_segmenter()
    cols=bundle['columns']; vals=raw[cols].astype(float)
    features=features.copy(); ids=bundle['model'].predict(bundle['scaler'].transform(vals))
    labels=pd.Series(ids,index=features.index).map(bundle['label_map'])
    for name in sorted(set(bundle['label_map'].values())): features[f'segment_{name}']=(labels==name).astype(int)
    return features

def _prepare(raw):
    row=pd.DataFrame([raw]).copy()
    if not pd.api.types.is_datetime64_any_dtype(row['order_date']):
        row['order_date']=pd.to_datetime(row['order_date'],format='%d-%m-%Y',errors='coerce')
    f=build_features(row)
    return _add_segment(f,row)

def predict_one(order_dict,version='v2'):
    bundle=load_model(version); row=_prepare(order_dict)
    X=row.reindex(columns=bundle['feature_columns'],fill_value=0).select_dtypes(include=[np.number])
    p=float(bundle['model'].predict_proba(X)[0,1])
    return {'refund_risk_probability':p,'is_high_risk':bool(p>=RISK_THRESHOLD),'threshold':RISK_THRESHOLD}

def predict_batch(input_csv,output_csv=None,version='v2'):
    df=pd.read_csv(input_csv); df['order_date']=pd.to_datetime(df['order_date'],format='%d-%m-%Y',errors='coerce')
    feat=build_features(df); feat=_add_segment(feat,df)
    b=load_model(version); X=feat.reindex(columns=b['feature_columns'],fill_value=0).select_dtypes(include=[np.number])
    out=df[['order_id']].copy(); out['refund_risk_probability']=b['model'].predict_proba(X)[:,1]; out['is_high_risk']=out.refund_risk_probability>=RISK_THRESHOLD
    if output_csv: out.to_csv(output_csv,index=False)
    return out
