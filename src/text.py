from pathlib import Path
import re, json, string
from functools import lru_cache
import numpy as np, pandas as pd, joblib
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import CountVectorizer,TfidfVectorizer,HashingVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report,confusion_matrix,f1_score,accuracy_score
from nltk.stem import PorterStemmer
import torch
from torch import nn
ROOT=Path(__file__).resolve().parents[1]
LABELS=['late_delivery','wrong_or_missing_item','payment_failure','refund_status','food_quality','app_or_account']
_stem=PorterStemmer()
def clean_text(s):
    s=str(s).lower(); s=re.sub(r'https?://\S+|www\.\S+',' ',s); s=re.sub(r'@\w+|#\w+',' ',s); s=re.sub(r'order\s*#?\s*ord\d+',' ',s); s=re.sub(r'[^a-z\s]',' ',s); return re.sub(r'\s+',' ',s).strip()
def preprocess(s): return ' '.join(_stem.stem(w) for w in clean_text(s).split() if w not in {'the','a','an','is','it','my','i','to','and','for','of','was','me','this','that','on','in','has','have','you'} )
@lru_cache(maxsize=2)
def _load_sentence_model(model_name):
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(model_name)

def get_embeddings(texts, model_name='sentence-transformers/all-MiniLM-L6-v2'):
    """384-dim sentence embeddings. Uses cached MiniLM when installed; offline fallback is deterministic hashing."""
    try:
        model=_load_sentence_model(model_name)
        vec=np.asarray(model.encode(list(texts),normalize_embeddings=True,show_progress_bar=False),dtype=np.float32)
        if vec.shape[1]!=384: raise ValueError(f'Expected 384 dimensions, got {vec.shape[1]}')
        return vec,'all-MiniLM-L6-v2'
    except Exception:
        hv=HashingVectorizer(n_features=384,alternate_sign=False,norm='l2',ngram_range=(1,2),token_pattern=r'(?u)\b\w+\b')
        return hv.transform([clean_text(t) for t in texts]).toarray().astype(np.float32),'offline-hashing-fallback'

class TicketNet(nn.Module):
    def __init__(self,n_classes=6):
        super().__init__(); self.net=nn.Sequential(nn.Linear(384,96),nn.ReLU(),nn.Dropout(.2),nn.Linear(96,n_classes))
    def forward(self,x): return self.net(x)

def train_text():
    df=pd.read_csv(ROOT/'data/raw/tickets.csv'); df['cleaned']=df.ticket_text.map(clean_text); df['processed']=df.ticket_text.map(preprocess)
    tr,te=train_test_split(np.arange(len(df)),test_size=.2,random_state=42,stratify=df.category)
    pipe=Pipeline([('tfidf',TfidfVectorizer(ngram_range=(1,2),min_df=1,sublinear_tf=True)),('clf',LogisticRegression(max_iter=2000,C=4,class_weight='balanced',random_state=42))])
    pipe.fit(df.ticket_text.iloc[tr],df.category.iloc[tr]); pred=pipe.predict(df.ticket_text.iloc[te]); probs=pipe.predict_proba(df.ticket_text.iloc[te]); macro=float(f1_score(df.category.iloc[te],pred,average='macro'))
    joblib.dump(pipe,ROOT/'models/ticket_tfidf.pkl')
    X,embed_backend=get_embeddings(df.ticket_text.tolist()); assert X.shape==(900,384)
    torch.manual_seed(42); tx=torch.tensor(X[tr]); ty=torch.tensor(pd.Categorical(df.category.iloc[tr],categories=LABELS).codes,dtype=torch.long); vx=torch.tensor(X[te]); vy=df.category.iloc[te].tolist()
    net=TicketNet(); opt=torch.optim.AdamW(net.parameters(),lr=.003,weight_decay=.01); loss_fn=nn.CrossEntropyLoss(); losses=[]
    for epoch in range(120):
        net.train(); opt.zero_grad(); logits=net(tx); loss=loss_fn(logits,ty); loss.backward(); opt.step()
        if (epoch+1)%10==0: losses.append({'epoch':epoch+1,'loss':float(loss.item())})
    net.eval()
    with torch.no_grad(): pp=torch.softmax(net(vx),dim=1).numpy()
    pred2=np.array(LABELS)[pp.argmax(axis=1)]; macro2=float(f1_score(vy,pred2,average='macro'))
    torch.save({'state_dict':net.state_dict(),'labels':LABELS,'embedding_backend':embed_backend},ROOT/'models/ticket_torch.pt')
    # Vectorizer and matrix diagnostics
    cv=CountVectorizer(); bow=cv.fit_transform(df.cleaned); tv=TfidfVectorizer(); tf=tv.fit_transform(df.cleaned)
    errors=[]
    for pos,(idx,predicted) in enumerate(zip(te,pred)):
        if predicted!=df.category.iloc[idx]: errors.append({'type':'misclassification','text':df.ticket_text.iloc[idx],'true':df.category.iloc[idx],'predicted':predicted,'confidence':float(probs[pos].max()),'cause':'Mixed-category distractor or overlapping vocabulary.'})
    correct_positions=[i for i,(idx,predicted) in enumerate(zip(te,pred)) if predicted==df.category.iloc[idx]]
    for pos in sorted(correct_positions,key=lambda i:probs[i].max())[:2]:
        idx=te[pos]; errors.append({'type':'low_confidence_correct','text':df.ticket_text.iloc[idx],'true':df.category.iloc[idx],'predicted':pred[pos],'confidence':float(probs[pos].max()),'cause':'Correct top prediction, but low confidence makes this a useful manual-review example.'})
    report={'ticket_count':len(df),'category_counts':df.category.value_counts().to_dict(),'cleaned_examples':df[['ticket_text','cleaned']].head(5).to_dict('records'),'bow_shape':list(bow.shape),'tfidf_shape':list(tf.shape),'vocabulary_size':len(tv.vocabulary_),'zero_fraction':float((tf.toarray()==0).mean()),'tfidf_logistic_macro_f1':macro,'tfidf_logistic_accuracy':float(accuracy_score(df.category.iloc[te],pred)),'tfidf_confusion_matrix':confusion_matrix(df.category.iloc[te],pred,labels=LABELS).tolist(),'torch_macro_f1':macro2,'torch_confusion_matrix':confusion_matrix(vy,pred2,labels=LABELS).tolist(),'torch_loss_every_10_epochs':losses,'embedding_backend':embed_backend,'embedding_shape':list(X.shape),'errors':errors,'routing_model':'tfidf_logistic','routing_model_test_macro_f1':macro}
    (ROOT/'models'/'text_results.json').write_text(json.dumps(report,indent=2))
    return report

def classify_ticket(text):
    model=joblib.load(ROOT/'models/ticket_tfidf.pkl'); p=model.predict_proba([text])[0]; i=int(p.argmax()); return {'category':str(model.classes_[i]),'confidence':float(p[i])}
if __name__=='__main__': print(json.dumps(train_text(),indent=2))
