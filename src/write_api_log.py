from pathlib import Path
import json,time
import pandas as pd
from fastapi.testclient import TestClient
from app import app
from src.predict import predict_one,predict_batch
R=Path(__file__).resolve().parents[1]; client=TestClient(app)
orders=pd.read_csv(R/'data/processed/orders_clean.csv')

def order_payload(i):
 d=orders.iloc[i].to_dict(); d['order_date']=pd.Timestamp(d['order_date']).strftime('%d-%m-%Y')
 for k,v in list(d.items()):
  if hasattr(v,'item'): d[k]=v.item()
 return d
logs={}
requests={
 '/predict-risk':[order_payload(0),order_payload(265),{'order_id':'ORD000001'}],
 '/triage':[{'ticket_text':'my order is very late, please help'},{'ticket_text':'money got debited but order not confirmed'},{'ticket_text':''}],
 '/ask':[{'message':'Hi, I am API Tester from Pune.','session_id':'api-demo'},{'message':'How long does a UPI refund take?','session_id':'api-demo'},{'message':'','session_id':'api-demo'}]
}
for endpoint,items in requests.items():
 logs[endpoint]=[]
 for payload in items:
  t=time.perf_counter(); resp=client.post(endpoint,json=payload); ms=(time.perf_counter()-t)*1000
  logs[endpoint].append({'request':payload,'status_code':resp.status_code,'response':resp.json(),'response_time_ms':round(ms,3)})
client.close()
# batch parity and timing
sample=orders.iloc[0].to_dict(); sample['order_date']=pd.Timestamp(sample['order_date']).strftime('%d-%m-%Y')
start=time.perf_counter()
for _ in range(100): predict_one(sample)
one_100=(time.perf_counter()-start)*1000
start=time.perf_counter(); batch=predict_batch(R/'data/processed/orders_clean.csv',R/'data/processed/batch_predictions.csv'); batch_ms=(time.perf_counter()-start)*1000
one=predict_one(sample)['refund_risk_probability']; batch_one=float(batch.iloc[0].refund_risk_probability)
report={'startup_command':'uvicorn app:app --host 0.0.0.0 --port 8000','endpoint_examples':logs,'batch_vs_one':{'orders_in_batch':len(batch),'predict_one_calls':100,'predict_one_100_calls_total_ms':round(one_100,3),'predict_one_average_ms':round(one_100/100,3),'batch_4000_total_ms':round(batch_ms,3),'batch_per_order_ms':round(batch_ms/len(batch),5),'first_order_probability_predict_one':one,'first_order_probability_batch':batch_one,'absolute_difference':abs(one-batch_one),'tolerance':1e-9,'parity_pass':abs(one-batch_one)<=1e-9}}
(R/'models'/'api_results.json').write_text(json.dumps(report,indent=2,default=str))
print(json.dumps(report,indent=2,default=str))
