import sys,io,json,collections,time,os,urllib.request,urllib.parse,urllib.error,threading
sys.path.insert(0,'tech-samurai')
from update import get
part=sys.argv[1]
if part=='arena':
    import pyarrow.parquet as pq
    for cfg in ('text','text_style_control'):
        b=get("https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/resolve/main/%s/full-00000-of-00001.parquet"%cfg,timeout=240)
        t=pq.read_table(io.BytesIO(b)); print(cfg,t.schema.names,t.num_rows)
        r=[q for q in t.to_pylist() if q.get('category','overall')=='overall']
        ds=sorted({str(q['leaderboard_publish_date'])[:10] for q in r}); print(len(ds),ds[:60],ds[-3:])
        print(collections.Counter(str(q['organization']) for q in r if str(q['leaderboard_publish_date'])<'2024-07').most_common(40))
        by=collections.defaultdict(lambda:collections.defaultdict(lambda:(0,'')))
        for q in r:
            k=str(q['leaderboard_publish_date'])[:10]; o=str(q['organization']).lower()
            by[k][o]=max(by[k][o],(round(float(q['rating'])),q['model_name']))
        last={}
        for k in ds: last[k[:7]]=k
        for m,k in last.items(): print(k,{o:by[k][o] for o in ('openai','anthropic','google','xai','deepseek','alibaba') if by[k][o][0]})
        near=[k for k in ds if '2025-04-20'<k<'2025-08-20']
        for k in near: print('  near',k,{o:by[k][o][0] for o in ('openai','anthropic','google','xai','deepseek','alibaba')})
if part=='pypi':
    def ck(q): return json.loads(get("https://sql-clickhouse.clickhouse.com/?user=demo&query="+urllib.parse.quote(q+" FORMAT JSONCompact"),timeout=240,tries=2))['data']
    P=['openai','anthropic','google-genai','google-generativeai']
    print(ck("SELECT project,min(date),max(date),sum(count) FROM pypi.pypi_downloads_per_day WHERE project IN ('openai','anthropic','google-genai','google-generativeai') GROUP BY project"))
    print(ck("SELECT installer,sum(count) c FROM pypi.pypi_downloads_per_day_by_version_by_installer_by_type WHERE project='openai' GROUP BY installer ORDER BY c DESC LIMIT 20"))
    for p in P:
        c=dict(ck("SELECT toString(date),sum(count) FROM pypi.pypi_downloads_per_day_by_version_by_installer_by_type WHERE project='%s' AND date>='2023-11-01' AND installer NOT IN ('bandersnatch','z3c.pypimirror','Artifactory','devpi') GROUP BY date ORDER BY date"%p))
        s={r['date']:r['downloads'] for r in json.loads(get("https://pypistats.org/api/packages/%s/overall?mirrors=false"%p,tries=6))['data']}
        k=sorted(set(c)&set(s)); print(p,len(c),min(c),max(c),'ratio',[(d,round(int(c[d])/s[d],3)) for d in k[::12]+k[-5:]])
        m=collections.defaultdict(list)
        for d,v in c.items(): m[d[:7]].append(int(v))
        print({a:(len(v),round(sum(v)/len(v))) for a,v in sorted(m.items())}); time.sleep(3)
if part=='jump':
    H={"Accept":"application/vnd.github+json","User-Agent":"tech-samurai","Authorization":"Bearer "+os.environ['GH_TOKEN']}
    def q(x,extra='per_page=1'):
        for i in range(6):
            time.sleep(6.2)
            try:
                j=json.load(urllib.request.urlopen(urllib.request.Request("https://api.github.com/search/issues?%s&q=%s"%(extra,urllib.parse.quote(x)),headers=H),timeout=60))
                if not j['incomplete_results']: return j
            except urllib.error.HTTPError as e: print('err',e.code); time.sleep(60)
    for d in ('2026-12-21','2026-12-22','2026-12-23'):
        for h in range(0,24,3):
            r='%sT%02d:00:00Z..%sT%02d:59:59Z'%(d,h,d,h+2)
            print(d,h,q('is:pr head:claude/ created:'+r)['total_count'],q('is:pr created:'+r)['total_count'],flush=True)
    for d in ('2026-12-15','2026-12-22'):
        rp,us,ti,st=[collections.Counter() for _ in range(4)]; n=0
        for h in range(1,24,3):
            j=q('is:pr head:claude/ created:%sT%02d:20:00Z..%sT%02d:20:20Z'%(d,h,d,h),'per_page=100')
            for i in j['items']:
                n+=1; rp[i['repository_url'][29:]]+=1; us[i['user']['login']]+=1; ti[' '.join(i['title'].split()[:3])]+=1; st[i['state']]+=1
        print(d,'n',n,'repos',len(rp),'users',len(us),st,[c for _,c in rp.most_common(12)],[c for _,c in us.most_common(12)],ti.most_common(8),flush=True)
