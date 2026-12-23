from pathlib import Path
import re, pandas as pd
from src.predict import predict_one
from src.rag import retrieve
ROOT=Path(__file__).resolve().parents[1]

def get_order_details(order_id):
    """Validate and return trusted fields for one synthetic order."""
    if not re.fullmatch(r'ORD\d{6}',str(order_id)): return {'ok':False,'error':'Malformed order ID. Expected ORD followed by six digits.'}
    path=ROOT/'data/processed/orders_clean.csv'
    if not path.exists(): return {'ok':False,'error':'Order data is not prepared.'}
    df=pd.read_csv(path); rows=df[df.order_id==order_id]
    if rows.empty: return {'ok':False,'error':f'Order {order_id} was not found.'}
    r=rows.iloc[0]; delay=max(0,int(r.actual_delivery_min-r.promised_eta_min))
    return {'ok':True,'order_id':order_id,'city':r.city,'payment_mode':r.payment_mode,'promised_eta_min':int(r.promised_eta_min),'actual_delivery_min':int(r.actual_delivery_min),'delay_min':delay,'order_value_inr':int(r.order_value_inr),'membership_level':r.membership_level}

def check_delay_compensation(order_id):
    """Apply handbook P01 thresholds: >=60 min INR100, >=30 min INR50."""
    details=get_order_details(order_id)
    if not details.get('ok'): return details
    d=details['delay_min']; credit=100 if d>=60 else 50 if d>=30 else 0
    return {'ok':True,'order_id':order_id,'delay_min':d,'compensation_inr':credit,'policy_id':'P01'}

def predict_refund_risk(order_id):
    """Return model risk score and flag for a known order."""
    details=get_order_details(order_id)
    if not details.get('ok'): return details
    df=pd.read_csv(ROOT/'data/processed/orders_clean.csv'); r=df[df.order_id==order_id].iloc[0].to_dict()
    return {'ok':True,'order_id':order_id,**predict_one(r)}

def search_policy(query):
    """Return top three policy sections for a customer question."""
    return {'ok':True,'results':retrieve(query,3)}
