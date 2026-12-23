from pathlib import Path
from typing import Optional
from fastapi import FastAPI
from pydantic import BaseModel, Field, ConfigDict
from src.predict import predict_one
from src.text import classify_ticket
from src.agent import run_agent
from src.memory import Memory

app=FastAPI(title='Swiggy Care Copilot API',version='1.0.0')
SESSIONS={}
class OrderPayload(BaseModel):
    model_config=ConfigDict(extra='allow')
    order_id:str
    customer_id:str
    order_date:str
    order_hour:int
    city:str
    city_tier:str
    cuisine_category:str
    membership_level:str
    payment_mode:str
    weather:str
    items_count:int
    order_value_inr:float
    delivery_distance_km:float
    promised_eta_min:int
    actual_delivery_min:int
    restaurant_rating:float
    customer_age:float
    customer_tenure_days:int
    orders_last_90d:int
    avg_order_value_inr:float
    is_high_value_order:Optional[bool]=False
class TicketPayload(BaseModel): ticket_text:str=Field(min_length=1)
class AskPayload(BaseModel): message:str=Field(min_length=1); session_id:str='default'
@app.get('/health')
def health(): return {'status':'ok','version':app.version}
@app.post('/predict-risk')
def predict_risk(payload:OrderPayload): return predict_one(payload.model_dump())
@app.post('/triage')
def triage(payload:TicketPayload): return classify_ticket(payload.ticket_text)
@app.post('/ask')
def ask(payload:AskPayload):
    session=SESSIONS.setdefault(payload.session_id,Memory())
    result=run_agent(payload.message,session)
    return {'session_id':payload.session_id,'response':result['response'],'trace':result.get('trace',[]),'memory':result.get('memory',{})}
