from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SYSTEM_PROMPT=(ROOT/'prompts/system_prompt.md')
def build_prompt(goal,context,constraint='Use only supplied policy evidence; cite policy IDs; refuse unsupported questions.',format='Concise customer-care answer with source tag.',example='If no relevant policy evidence exists, respond exactly: No policy found for this question.'):
    return f'Goal:\n{goal}\n\nContext:\n{context}\n\nConstraint:\n{constraint}\n\nFormat:\n{format}\n\nExample:\n{example}'
def mock_llm(prompt, context_chunks, query):
    if not context_chunks: return 'No policy found for this question.'
    c=context_chunks[0]; text=c['text']; pid=c['id']
    # Deterministic extractive response grounded in the retrieved policy.
    sentences=[s.strip() for s in text.replace('\n',' ').split('.') if s.strip()]
    q=query.lower(); keywords=[w for w in q.split() if len(w)>3]
    ranked=sorted(sentences,key=lambda s:sum(w in s.lower() for w in keywords),reverse=True)
    answer=ranked[0] if ranked else sentences[0]
    return f'{answer}. [{pid}]'
