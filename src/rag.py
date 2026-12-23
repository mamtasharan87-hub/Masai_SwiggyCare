from pathlib import Path
import re,json
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from src.text import get_embeddings,clean_text
from src.llm import build_prompt,mock_llm
ROOT=Path(__file__).resolve().parents[1]
MIN_SCORE=.16

def cosine_sim(a,b):
    a=np.asarray(a,dtype=float); b=np.asarray(b,dtype=float)
    den=np.linalg.norm(a,axis=-1,keepdims=True)*np.linalg.norm(b,axis=-1,keepdims=True).T
    return np.divide(a@b.T,den,out=np.zeros((a.shape[0],b.shape[0])),where=den!=0)

def chunk_policies(text,mode='section',size=200):
    if mode=='section':
        parts=re.split(r'(?=## P\d{2})',text)
        return [{'id':re.search(r'P\d{2}',p).group(0),'text':p.strip()} for p in parts if re.search(r'P\d{2}',p)]
    return [{'id':f'FIX{i//size+1:03d}','text':text[i:i+size]} for i in range(0,len(text),size)]

def load_chunks():
    text=(ROOT/'data/raw/policies.md').read_text(encoding='utf-8'); chunks=chunk_policies(text)
    vec,backend=get_embeddings([c['text'] for c in chunks]);
    for c,v in zip(chunks,vec): c['vector']=v.tolist()
    (ROOT/'data/processed/policy_chunks.json').write_text(json.dumps({'backend':backend,'chunks':chunks},indent=2))
    return chunks,backend

def retrieve(query,k=3,chunks=None):
    if chunks is None:
        p=ROOT/'data/processed/policy_chunks.json'
        if not p.exists(): chunks,_=load_chunks()
        else: chunks=json.loads(p.read_text())['chunks']
    q,b=get_embeddings([query]); mat=np.asarray([c['vector'] for c in chunks]); cosine=cosine_sim(q,mat)[0]
    stop={'what','how','do','does','can','i','my','is','the','a','an','for','to','if','when','me','you','it','of','on','after','with','will','get','are','be','this','that'}
    qwords={w for w in clean_text(query).split() if len(w)>2 and w not in stop}
    scores=[]
    for i,c in enumerate(chunks):
        words=set(clean_text(c['text']).split())
        lexical=len(qwords & words)/max(1,len(qwords))
        scores.append(.35*float(cosine[i])+.65*lexical)
    scores=np.asarray(scores); ids=np.argsort(scores)[::-1][:k]
    return [{'id':chunks[i]['id'],'text':chunks[i]['text'],'score':float(scores[i])} for i in ids]

def answer(query):
    hits=retrieve(query,3)
    policy_terms={'refund','delay','delayed','compensation','credit','delivery','item','missing','wrong','food','quality','payment','debited','upi','card','cash','cancellation','cancelled','cancel','promo','code','mobile','account','app','freezes','gold','membership','ticket','escalated','order','wallet','restaurant','eta','unresolved'}
    qterms=set(clean_text(query).split())
    in_domain=bool(qterms & policy_terms)
    evidence=[h for h in hits if h['score']>=MIN_SCORE] if in_domain else []
    if not evidence: return {'answer':'No policy found for this question.','sources':[],'score':hits[0]['score'] if hits else 0.0}
    prompt=build_prompt(query,'\n'.join(x['text'] for x in evidence[:1]))
    return {'answer':mock_llm(prompt,evidence[:1],query),'sources':[evidence[0]['id']],'score':evidence[0]['score']}

EVAL=[('How much credit for an order delayed by 70 minutes?','P01'),('How long does a UPI refund take?','P02'),('What if an item is missing?','P03'),('How do I report cold food?','P04'),('Money debited but order not placed?','P05'),('Can I pay cash for a 2500 rupee order?','P06'),('What is the cancellation fee after restaurant accepts?','P07'),('Can I combine two promo codes?','P08'),('How can I change my registered mobile?','P09'),('What should I do if the app freezes?','P10'),('Do Gold members get free delivery?','P11'),('When is an unresolved ticket escalated?','P12')]
def evaluate_rag():
    chunks,backend=load_chunks(); rows=[]
    for q,expected in EVAL:
        hits=retrieve(q,3,chunks); rows.append({'question':q,'expected':expected,'top1':hits[0]['id'],'top3':[h['id'] for h in hits]})
    hit1=sum(r['top1']==r['expected'] for r in rows); hit3=sum(r['expected'] in r['top3'] for r in rows)
    # Fixed-size chunk count and keyword baseline.
    fixed=chunk_policies((ROOT/'data/raw/policies.md').read_text(),mode='fixed')
    fvec,_=get_embeddings([c['text'] for c in fixed])
    for c,v in zip(fixed,fvec): c['vector']=v.tolist()
    fixed_hit=0; keyword_hit=0
    for q,exp in EVAL:
        f=retrieve(q,1,fixed)[0]
        found=re.search(r'P\d{2}',f['text'])
        fixed_hit += int(bool(found) and found.group(0)==exp)
        kw=sorted(chunks,key=lambda c:len(set(clean_text(q).split()) & set(clean_text(c['text']).split())),reverse=True)[0]
        keyword_hit += int(kw['id']==exp)
    pairs=np.asarray(chunks[0]['vector'] and [c['vector'] for c in chunks],dtype=float)
    sample=pairs[:min(20,len(pairs))]
    manual=cosine_sim(sample,sample); reference=cosine_similarity(sample,sample); cosine_max_diff=float(np.max(np.abs(manual-reference)))
    report={'min_score':MIN_SCORE,'cosine_verification_pairs':int(sample.shape[0]**2),'cosine_max_abs_difference':cosine_max_diff,'section_chunk_count':len(chunks),'fixed_200_char_chunk_count':len(fixed),'embedding_backend':backend,'embedding_dimension':len(chunks[0]['vector']),'hit_at_1':hit1,'hit_at_1_pct':hit1/12*100,'hit_at_3':hit3,'hit_at_3_pct':hit3/12*100,'fixed_chunk_hit_at_1':fixed_hit,'keyword_baseline_hits':keyword_hit,'results':rows,'out_of_scope':[answer(q) for q in ['What is the weather in Paris?','Who won the cricket match yesterday?','Can you book me a flight?']]}
    (ROOT/'models'/'rag_results.json').write_text(json.dumps(report,indent=2)); return report
if __name__=='__main__': print(json.dumps(evaluate_rag(),indent=2))
