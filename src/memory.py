import re
import numpy as np
from src.text import get_embeddings
MAX_CONTEXT_TOKENS=150
class Memory:
    def __init__(self): self.history=[]; self.key_facts={}; self.vector_turns=[]; self.last_order_id=None; self.user_turn_count=0
    def add(self,role,text):
        if role=='user': self.user_turn_count += 1
        self.history.append({'role':role,'text':text,'turn':self.user_turn_count})
        if role=='user':
            m=re.search(r'\bORD\d{6}\b',text,re.I)
            if m: self.last_order_id=m.group(0).upper(); self.key_facts['last_order_id']=self.last_order_id
            m=re.search(r"\bI am ([A-Z][a-z]+)",text)
            if m: self.key_facts['name']=m.group(1)
            m=re.search(r'\bfrom ([A-Z][a-z]+)',text)
            if m: self.key_facts['city']=m.group(1)
            vec,backend=get_embeddings([text]); self.vector_turns.append({'turn':self.user_turn_count,'text':text,'vector':vec[0],'backend':backend})
    def context_view(self):
        selected=[]; tokens=0; dropped=0
        for item in reversed(self.history):
            n=len(item['text'].split())+1
            if tokens+n>MAX_CONTEXT_TOKENS:
                dropped=len(self.history)-len(selected)
                break
            selected.append(item); tokens+=n
        selected.reverse()
        return {'messages':selected,'tokens':tokens,'dropped_turns':dropped}
    def recall(self,query,k=2):
        if not self.vector_turns:return []
        q,_=get_embeddings([query]); mat=np.stack([x['vector'] for x in self.vector_turns]); sims=mat@q[0]/(np.linalg.norm(mat,axis=1)*max(np.linalg.norm(q[0]),1e-9))
        ids=np.argsort(sims)[::-1][:k]
        return [{'turn':self.vector_turns[i]['turn'],'text':self.vector_turns[i]['text'],'similarity':float(sims[i])} for i in ids]
