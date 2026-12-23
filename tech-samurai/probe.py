import urllib.request,re,json,os,datetime,time,sys,gzip
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140 Safari/537.36"
def g(u,h=None,n=None):
    r=urllib.request.Request(u,headers={"User-Agent":UA,**(h or {})})
    try:
        with urllib.request.urlopen(r,timeout=90) as f:
            b=f.read(n) if n else f.read(); return f.status,b
    except urllib.error.HTTPError as e: return e.code,e.read()[:300]
    except Exception as e: return 0,repr(e).encode()
def show(n,u,k=700,h=None,lim=None,tail=0):
    s,b=g(u,h,lim); t=b.decode('utf8','replace'); print('=====',n,s,len(b),u); print(t[:k]); 
    if tail: print('...',t[-tail:])
    return t
t=show('or-api','https://openrouter.ai/api/v1/datasets/rankings-daily')
t=show('or-page','https://openrouter.ai/rankings',50)
open('/tmp/or.html','w').write(t)
u=t.replace('\\"','"')
for m in list(re.finditer(r'"x":"20\d\d-\d\d-\d\d',u))[:3]: print(u[max(0,m.start()-300):m.start()+900]); print('--')
print('dates',sorted(set(re.findall(r'"(?:x|date)":"(20\d\d-\d\d-\d\d)',u)))[:3],sorted(set(re.findall(r'"(?:x|date)":"(20\d\d-\d\d-\d\d)',u)))[-3:])
show('getdep','https://getdeploying.com/dataset/gpu-prices/nvidia-h100.csv',700,tail=300)
show('uc-page','https://www.unitedcompute.ai/gpu-price-tracker',200)
for a in ('https://raw.githubusercontent.com/United-Compute/gpu-price-tracker/main/README.md','https://huggingface.co/api/datasets?search=gpu-price','https://api.github.com/search/repositories?q=united+compute+gpu+price','https://mcpservers.org/servers/united-compute/gpu-price-tracker'):
    x=show('uc',a,300)
    print(set(re.findall(r'(?:github\.com|huggingface\.co)/[\w./-]*(?:gpu|GPU|compute)[\w./-]*',x)), re.findall(r'"(?:id|full_name)":\s*"([^"]+)"',x)[:12])
show('spheron','https://www.spheron.network/gpu-price-index/index.csv',400,tail=300)
show('pypi','https://pypistats.org/api/packages/anthropic/overall?mirrors=false',300,tail=200)
show('wiki','https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/Claude_(language_model)/daily/20230101/20261222',300,tail=250)
for a in ('ChatGPT','Google_Gemini','Claude_(AI)','Claude_Code','DeepSeek','Grok_(chatbot)','OpenAI','Anthropic'): show('wiki '+a,'https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/%s/daily/20261201/20261222'%a,0,tail=180)
show('st-oai','https://status.openai.com/api/v2/incidents.json',400)
show('st-cl','https://status.claude.com/api/v2/incidents.json',400)
show('st-cl-h','https://status.claude.com/history.json?page=1',400)
show('eia','https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_SUBREGION_2026_Jul_Dec.csv',500,h={"User-Agent":"python"},tail=300)
show('arena','https://huggingface.co/api/datasets/lmarena-ai/leaderboard-dataset',500)
show('ormodels','https://openrouter.ai/api/v1/models',500)
H={"Authorization":"Bearer "+os.environ["GH_TOKEN"],"Accept":"application/vnd.github+json"}
import urllib.parse as P
for q in ('is:pr head:codex/ created:%s','is:pr head:claude/ created:%s','is:pr head:cursor/ created:%s','is:pr head:copilot/ created:%s','is:pr author:app/copilot-swe-agent created:%s','is:pr created:%s'):
    for d in ('2025-06-10','2026-03-10','2026-12-15'):
        s,b=g('https://api.github.com/search/issues?per_page=1&q='+P.quote(q%d),H); j=json.loads(b) if s==200 else b; print(q,d,s,(j['total_count'],j['incomplete_results']) if s==200 else j); time.sleep(2.2)
for q in ('"Co-Authored-By: Claude" author-date:%s','"noreply@anthropic.com" author-date:%s','author-date:%s','"Co-authored-by: Cursor" author-date:%s','"Co-authored-by: Codex" author-date:%s','"Co-authored-by: Copilot" author-date:%s'):
    for d in ('2025-06-10','2026-03-10','2026-12-15','2026-12-15'):
        s,b=g('https://api.github.com/search/commits?per_page=1&q='+P.quote(q%d),H); j=json.loads(b) if s==200 else b; print(q,d,s,(j['total_count'],j['incomplete_results']) if s==200 else j); time.sleep(2.2)
