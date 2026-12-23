import pandas as pd

def build_features(df):
    x=df.copy()
    x['order_month']=x.order_date.dt.month
    x['order_dayofweek']=x.order_date.dt.dayofweek
    x['is_weekend']=x.order_dayofweek.isin([5,6]).astype(int)
    x['delay_min']=x.actual_delivery_min-x.promised_eta_min
    x['delay_ratio']=x.delay_min/x.promised_eta_min.clip(lower=1)
    x['value_per_item']=x.order_value_inr/x.items_count.clip(lower=1)
    edges=[0,2,4,6,9,15]; labels=['0-2 km','2-4 km','4-6 km','6-9 km','9-15 km']
    x['distance_band']=pd.cut(x.delivery_distance_km,bins=edges,labels=labels,include_lowest=True,right=True).astype(str)
    x['membership_level_code']=x.membership_level.map({'Basic':0,'Silver':1,'Gold':2}).astype(int)
    d=pd.get_dummies(x[['city_tier','cuisine_category','payment_mode','weather']],prefix=['city_tier','cuisine','payment','weather'],dtype=int)
    x=pd.concat([x,d],axis=1)
    keep=['customer_id','order_id','refund_requested','order_month','order_dayofweek','is_weekend','delay_min','delay_ratio','value_per_item','distance_band','membership_level_code','is_high_value_order','items_count','order_value_inr','delivery_distance_km','promised_eta_min','actual_delivery_min','restaurant_rating','customer_age','customer_tenure_days','orders_last_90d','avg_order_value_inr']
    return x[keep+list(d.columns)]
