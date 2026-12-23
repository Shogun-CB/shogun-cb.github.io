import sys,io,json,collections,pickle,csv
sys.path.insert(0,'tech-samurai')
from update import get
import pandas as pd, numpy as np
class Stub:
    def __init__(s,*a,**k): pass
    def __setstate__(s,x): pass
    def __call__(s,*a,**k): return Stub()
class U(pickle.Unpickler):
    def find_class(s,m,n):
        if m.startswith('plotly'): return Stub
        if m.split('.')[0] in('pandas','numpy') or (m,n) in(('builtins','slice'),('datetime','datetime')): return super().find_class(m,n)
        raise pickle.UnpicklingError(m+'.'+n)
B="https://huggingface.co/spaces/lmarena-ai/chatbot-arena-leaderboard/resolve/main/"
t=[f['path'] for f in json.loads(get("https://huggingface.co/api/spaces/lmarena-ai/chatbot-arena-leaderboard/tree/main?limit=1000"))]
pk=sorted(f[12:20] for f in t if f.startswith('elo_results_') and f.endswith('.pkl')); cs=sorted(f[18:26] for f in t if f.startswith('leaderboard_table_2'))
last={}
for d in pk:
    if '20231201'<=d<'20250901': last[d[:6]]=d
K=[(('gpt','o1','o3','o4','chatgpt'),'오픈AI'),(('claude',),'앤트로픽'),(('gemini','bard','palm'),'구글'),(('grok',),'xAI'),(('deepseek',),'딥시크'),(('qwen','qwq'),'알리바바')]
def walk(o,p=()):
    if isinstance(o,pd.DataFrame): yield p,o
    elif isinstance(o,dict):
        for k,v in o.items(): yield from walk(v,p+(str(k),))
out={}
for m,d in sorted(last.items()):
    o=U(io.BytesIO(get(B+'elo_results_%s.pkl'%d,timeout=120))).load()
    fr=[(p,f) for p,f in walk(o) if 'rating' in f.columns]
    pick=[(p,f) for p,f in fr if p[-2:]==('full','leaderboard_table_df') and 'vision' not in p] or [(p,f) for p,f in fr if 'leaderboard_table_df' in p and not any('vision' in q for q in p)]
    if m in('202312','202401','202405','202412','202506'): print(m,[p for p,_ in fr][:12])
    if not pick: print(m,'없음',type(o),list(o)[:9] if isinstance(o,dict) else ''); continue
    p,f=pick[0]
    k=[c for c in cs if c<=d][-1]; keys={r['key'] for r in csv.DictReader(io.StringIO(get(B+'leaderboard_table_%s.csv'%k).decode()))}
    b={}
    for n,v in f['rating'].items():
        for pre,l in K:
            if str(n).lower().startswith(pre): b.setdefault(l,[]).append((round(float(v)),n,n in keys))
    out[m]={l:sorted(v,reverse=True)[:3] for l,v in b.items()}; print(m,d,k,p,len(f),json.dumps(out[m],ensure_ascii=False))
