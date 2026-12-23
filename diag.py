import sys,io,json,collections,pickle,pickletools
sys.path.insert(0,'tech-samurai')
from update import get
for s in ('lmarena-ai/chatbot-arena-leaderboard','lmarena-ai/arena-leaderboard'):
    try: t=json.loads(get("https://huggingface.co/api/spaces/%s/tree/main?limit=1000"%s,tries=1))
    except Exception as e: print(s,e); continue
    fs=[(f['path'],f['size']) for f in t]; print(s,len(fs),fs)
    base=s
    pk=sorted(f for f,_ in fs if f.startswith('elo_results_') and f.endswith('.pkl'))
    for f in (pk[0:1]+pk[len(pk)//2:len(pk)//2+1]+pk[-1:]):
        b=get("https://huggingface.co/spaces/%s/resolve/main/%s"%(base,f),timeout=120)
        g=collections.Counter()
        prev=[]
        for op,arg,_ in pickletools.genops(b):
            if op.name in('SHORT_BINUNICODE','BINUNICODE','UNICODE'): prev=(prev+[arg])[-2:]
            if op.name=='STACK_GLOBAL': g[tuple(a[:60] for a in prev)]+=1
            if op.name=='GLOBAL': g[arg]+=1
        print(f,len(b),g)
