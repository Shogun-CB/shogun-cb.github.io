import sys,json,re,time,os,csv,io,collections
sys.path.insert(0,'tech-samurai')
from update import get
def T(n,f):
    try: print('=====',n); f()
    except Exception as e: print('ERR',repr(e)[:400])
def wiki():
    W={"User-Agent":"TechSamurai/1.0 (https://shogun-cb.github.io/tech-samurai/; https://github.com/Shogun-CB/shogun-cb.github.io)"}
    for a in ('ChatGPT','Google_Gemini','Claude_(language_model)','Claude_(AI)','Claude_Code','Codex_(AI_agent)','OpenAI_Codex','DeepSeek','DeepSeek_(chatbot)','Grok_(chatbot)','Microsoft_Copilot','Perplexity_AI','Kimi_(chatbot)'):
        try:
            j=json.loads(get('https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/%s/daily/20221101/20261222'%a,headers=W))['items']; print(a,len(j),j[0]['timestamp'],[x['views'] for x in j[-4:]],max((x['views'],x['timestamp']) for x in j))
        except Exception as e: print(a,repr(e)[:200])
        time.sleep(1)
T('wiki',wiki)
def eia():
    for u in ('https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_SUBREGION_2026_Jul_Dec.csv',):
        b=get(u,timeout=240); r=list(csv.reader(io.StringIO(b.decode('utf-8-sig')))); print(len(b),r[0]); print([x for x in r if 'DOM' in x][:1],[x for x in r if 'DOM' in x][-2:]); print(collections.Counter((x[0],x[1]) for x in r).most_common(90))
T('eia',eia)
def st():
    j=json.loads(get('https://status.claude.com/history.json?page=1')); print(json.dumps(j['months'])[:1500]); 
    j=json.loads(get('https://status.claude.com/history.json?page=4')); print([(m['name'],m['year'],len(m['incidents'])) for m in j['months']])
    h=get('https://status.openai.com/history').decode('utf8','replace'); print(len(h)); print(set(re.findall(r'/proxy/[\w./?=&%-]+',h)))
    for u in ('https://status.openai.com/proxy/status.openai.com/incidents','https://status.openai.com/proxy/status.openai.com/component_impacts?start_at=2026-01-01T00:00:00Z&end_at=2026-12-22T00:00:00Z','https://status.openai.com/history.json?page=1'):
        try: b=get(u); print(u,len(b),b[:900])
        except Exception as e: print(u,repr(e)[:150])
T('status',st)
def ar():
    j=json.loads(get('https://huggingface.co/api/datasets/lmarena-ai/leaderboard-dataset')); print(j.get('cardData')); print([s['rfilename'] for s in j['siblings']][:60])
T('arena',ar)
def dc():
    for k in ('nvidia-h200','nvidia-b200','nvidia-gb200','nvidia-a100','nvidia-b300','nvidia-gb300'):
        try:
            r=[x for x in csv.DictReader(io.StringIO(get('https://getdeploying.com/dataset/gpu-prices/%s.csv'%k).decode())) if x['billing_type']=='ON_DEMAND']; print(k,len(r),[(x['date'],x['median_price'],x['provider_count']) for x in (r[0],r[-1])])
        except Exception as e: print(k,repr(e)[:150])
T('getdep',dc)
def pp():
    for k in ('openai','claude-agent-sdk','google-genai','vllm','langchain','mcp','torch'):
        j=json.loads(get('https://pypistats.org/api/packages/%s/overall?mirrors=false'%k))['data']; j.sort(key=lambda x:x['date']); print(k,len(j),j[0],j[-1]); time.sleep(1.5)
T('pypi',pp)
