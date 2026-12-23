import sys,io,json,collections
sys.path.insert(0,'tech-samurai')
from update import get
import pyarrow.parquet as pq
b=get("https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/resolve/main/text/full-00000-of-00001.parquet",timeout=240)
r=[q for q in pq.read_table(io.BytesIO(b)).to_pylist() if q.get('category','overall')=='overall']
K={'gpt':'openai','o1':'openai','o3':'openai','o4':'openai','chatgpt':'openai','claude':'anthropic','gemini':'google','bard':'google','palm':'google','grok':'xai','deepseek':'deepseek','qwen':'alibaba'}
bad=collections.defaultdict(set)
for q in r:
    n=q['model_name'].lower(); o=str(q['organization']).lower()
    for k,v in K.items():
        if n.startswith(k) and o!=v: bad[(q['model_name'],o)].add(str(q['leaderboard_publish_date'])[:10])
for k,v in sorted(bad.items()): print(k,len(v),min(v),max(v))
by=collections.defaultdict(list)
for q in r: by[str(q['leaderboard_publish_date'])[:10]].append((round(q['rating']),q['model_name'],q['organization']))
last={}
for k in sorted(by): last[k[:7]]=k
for m,k in last.items():
    if m<'2025-09': print(k,len(by[k]),sorted(by[k],reverse=True)[:7])
print([ (k,len(by[k]),max(by[k])) for k in sorted(by) if '2025-04-10'<k<'2025-08-10'])
