from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

def read_orders(path=ROOT/'data/raw/orders.csv'):
    return pd.read_csv(path)

def read_tickets(path=ROOT/'data/raw/tickets.csv'):
    return pd.read_csv(path)

def audit_orders(df):
    numeric = df.select_dtypes(include='number')
    return {'shape': df.shape, 'dtypes': df.dtypes.astype(str), 'missing': df.isna().sum(),
            'duplicates': int(df.duplicated().sum()), 'describe': numeric.describe().T}

def clean_orders(df):
    out = df.drop_duplicates(keep='first').copy()
    out['order_date'] = pd.to_datetime(out['order_date'], format='%d-%m-%Y', errors='raise')
    # Median is robust to skew/outliers and preserves valid bounds for both fields.
    out['restaurant_rating'] = out['restaurant_rating'].fillna(out['restaurant_rating'].median())
    out['customer_age'] = out['customer_age'].fillna(out['customer_age'].median())
    q1, q3 = out['order_value_inr'].quantile([.25,.75]); iqr=q3-q1
    out['is_high_value_order'] = ((out['order_value_inr'] < q1-1.5*iqr) | (out['order_value_inr'] > q3+1.5*iqr)).astype(bool)
    assert len(out)==4000 and out.isna().sum().sum()==0 and out.order_id.is_unique
    return out
