from pathlib import Path
import pandas as pd
from fastapi.testclient import TestClient
from app import app
from src.data import read_orders,clean_orders
from src.features import build_features
from src.predict import predict_one,predict_batch
from src.text import classify_ticket
from src.agent import run_agent
from src.memory import Memory
from src.rag import answer
R=Path(__file__).resolve().parents[1]

def test_data_cleaning_and_features():
    raw=read_orders(); assert raw.shape==(4080,21)
    clean=clean_orders(raw); assert len(clean)==4000 and clean.order_id.is_unique and clean.isna().sum().sum()==0
    f=build_features(clean); assert 'membership_level_code' in f and f.distance_band.notna().all()
    assert set(clean.membership_level.unique())=={'Basic','Silver','Gold'}

def test_risk_one_and_batch_match():
    model_table=pd.read_csv(R/'data/processed/orders_model.csv',nrows=1)
    assert {'segment_Frequent','segment_Occasional','segment_Regular'}.issubset(model_table.columns)
    df=pd.read_csv(R/'data/processed/orders_clean.csv')
    one=predict_one(df.iloc[0].to_dict())['refund_risk_probability']
    batch=predict_batch(R/'data/processed/orders_clean.csv')
    assert abs(one-float(batch.iloc[0].refund_risk_probability))<=1e-9

def test_ticket_routing():
    out=classify_ticket('my order is very late and the tracker is stuck')
    assert out['category']=='late_delivery' and 0<=out['confidence']<=1

def test_agent_validation_and_memory():
    bad=run_agent('Check ORD00026',Memory()); assert bad['tool_names']==[]
    missing=run_agent('Check ORD999999',Memory()); assert missing['tool_names']==['get_order_details']
    session=Memory()
    run_agent('Hi, I am Aarav from Pune.',session)
    run_agent('My order ORD000266 was very late.',session)
    result=run_agent('Will I get any compensation for it?',session)
    assert 'INR 100' in result['response']

def test_policy_refusal_and_citation():
    assert answer('How long does a UPI refund take?')['sources']==['P02']
    assert answer('Who won the cricket match?')['answer']=='No policy found for this question.'

def test_api_contracts():
    c=TestClient(app)
    assert c.get('/health').status_code==200
    assert c.post('/triage',json={'ticket_text':'my order is very late'}).status_code==200
    assert c.post('/triage',json={'ticket_text':''}).status_code==422
    assert c.post('/ask',json={'message':'What is the UPI refund timeline?','session_id':'test'}).status_code==200
