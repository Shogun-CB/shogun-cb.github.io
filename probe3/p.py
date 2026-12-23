import json,sys,re,urllib.request,urllib.parse,io,zipfile,collections,time,html,csv
UA={"User-Agent":"Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"}
def get(u,data=None,h={},t=60):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,data=data,headers={**UA,**h}),timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code<500 or i==2: raise
        time.sleep(3)
def J(u,**k): return json.loads(get(u,**k))
def T(f):
    try: f()
    except Exception as e: print("!!",repr(e)[:300])
def epoch():
    b=get("https://epoch.ai/topics/ai-impacts").decode("utf8","replace");L=sorted(set(re.findall(r'href="(/data/[^"#?]+)"',b)));print(len(L),L)
    S=set(re.findall(r'/data/ai-impacts/series/[\w./-]+?\.csv',b));print(S)
    for u in L[:80]:
        try: S|=set(re.findall(r'/data/ai-impacts/series/[\w./-]+?\.csv',get("https://epoch.ai"+u).decode("utf8","replace")))
        except Exception as e: print(u,repr(e)[:80])
    for s in sorted(S):
        try: t=get("https://epoch.ai"+s).decode("utf8","replace").strip().split("\n");print("@",s.split("/")[-1],len(t),"|",t[0][:200],"|",t[1][:120],"|",t[-1][:160])
        except Exception as e: print(s,repr(e)[:80])
def fred():
    for s in "MHHNGSP PNGASUSUSDM PURANUSDM PALUMUSDM IPG3344S CAPUTLG3344S IPG334S IR213 IR21320 IQ213 PCU334413334413 PCU3344133344131 PCU3341113341115 WPU1178 A34SNO AMTMNO PCU335312335312 WPU117409 PCU333611333611 PCU3336113336111 DGORDER A33SNO CES4348400001 CES2023800001 CES2023821001 WPU3911 CUSR0000SEHF01 TTLCONS PCU221110221110 NEWORDER U34SNO U33SNO UMTMNO CES3133440001 CES3133410001 WPSFD41312 JTSJOL PCU5112105112105 PCU511210511210 PCU518210518210 BUSAPPWNSAUS".split():
        try:
            t=get("https://fred.stlouisfed.org/graph/fredgraph.csv?id="+s).decode().strip().split("\n");print(s,t[1],t[-13] if len(t)>14 else '',t[-3:],len(t))
        except Exception as e: print(s,repr(e)[:60])
        time.sleep(.3)
def crunch():
    print(get("https://news.crunchbase.com/robots.txt").decode()[:600])
    P=J("https://news.crunchbase.com/wp-json/wp/v2/posts?per_page=50&search=global+funding+month+recap&_fields=date,slug,title,content&after=2023-01-01T00:00:00")
    for q in sorted(P,key=lambda x:x["date"]):
        t=re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",q["content"]["rendered"])));m=[x[:260] for x in re.split(r"(?<=[a-z\d%”])\. ",t) if re.search(r"global (?:venture|startup)|AI",x) and "$" in x and "illion" in x][:4]
        print("#",q["date"][:10],q["slug"][:70]);[print("   ",x) for x in m]
def aiid():
    b=get("https://incidentdatabase.ai/research/snapshots/").decode("utf8","replace");print(re.findall(r'https?://[^"\s]+\.(?:tar\.bz2|zip|csv)',b)[:5],len(b))
    q={"query":"query{incidents(pagination:{limit:3,skip:0},sort:{incident_id:DESC}){incident_id date title}}"}
    print(get("https://incidentdatabase.ai/api/graphql",data=json.dumps(q).encode(),h={"Content-Type":"application/json"})[:600])
def sing():
    j=J("https://tablebuilder.singstat.gov.sg/api/table/resourceid?keyword=non-oil%20domestic%20exports&searchOption=all");print(json.dumps(j)[:3000])
def mof():
    b=get("https://web02.mof.gov.tw/njswww/webMain.aspx?sys=220&ym=9000&kind=21&type=4&funid=i8121&cycle=41&outmode=12&compmode=00&outkind=1&fld0=1&codlst0=1101111010100011110111100111110110100&utf=1",t=120);t=b.decode("utf-8-sig","replace").split("\n");print(len(b),len(t));[print(x[:1500]) for x in t[:3]];[print(x[:900]) for x in t[-5:]]
def hf():
    import subprocess;subprocess.run([sys.executable,"-m","pip","install","-q","duckdb"],check=True)
    import duckdb;c=duckdb.connect();c.execute("install httpfs;load httpfs")
    u="https://huggingface.co/datasets/cfahlgren1/hub-stats/resolve/main/models.parquet"
    print(c.execute(f"describe select * from read_parquet('{u}')").fetchall())
    print(c.execute(f"select strftime(createdAt,'%Y-%m') m,count(*) from read_parquet('{u}') group by 1 order by 1").fetchall())
def ico():
    b=get("https://ico.org.uk/action-weve-taken/complaints-and-concerns-data-sets/data-security-incident-trends/").decode("utf8","replace");print(len(b),re.findall(r'href="([^"]+\.(?:csv|xlsx|zip)[^"]*)"',b))
def eprice():
    for u in ("https://epoch.ai/data/llm-inference-price-trends","https://epoch.ai/data/ai-models","https://epoch.ai/data/ai-companies","https://epoch.ai/data"):
        def f():
            b=get(u).decode("utf8","replace");print(u,len(b),sorted(set(re.findall(r'[\w./:-]+\.(?:csv|zip|parquet)',b)))[:40],sorted(set(re.findall(r'href="(/data/[\w/-]+)"',b)))[:80])
        T(f)
def dram():
    j=J("https://api.epoch.ai/") 
def ep2():
    E="https://epoch.ai/data/"
    def show(n,t,k=3):
        r=list(csv.reader(io.StringIO(t)));print("@",n,len(r),r[0]);[print("    ",[c[:40] for c in x][:22]) for x in r[1:1+k]+r[-k:]]
    for u in "ai_chip_trade/ai_chip_trade_by_country.csv ai_chip_trade/ai_chip_trade_by_country_breakdown.csv ai_chip_owners_cumulative_by_designer.csv ai_chip_users_year_end_by_lab.csv ai_research_use_monthly.csv math_acknowledgment_trends_monthly.csv.gz".split():
        def f():
            b=get(E+u,t=120)
            if u.endswith("gz"): import gzip;b=gzip.decompress(b)
            show(u,b.decode("utf8","replace"))
        T(f)
    for u in "ai_chip_components.zip frontier_lab_hiring.zip ai_chip_trade/ai_chip_trade.zip benchmark_data.zip ai_chip_owners.zip".split():
        def f():
            z=zipfile.ZipFile(io.BytesIO(get(E+u,t=180)));print("Z",u,[(i.filename,i.file_size) for i in z.infolist()][:90])
            for i in z.infolist():
                if i.filename.endswith(".csv") and (u!="benchmark_data.zip" or "metr" in i.filename.lower() or "eci" in i.filename.lower() or "capabilit" in i.filename.lower()): show(i.filename,z.read(i).decode("utf8","replace"),2)
        T(f)
    for u in ("https://epoch.ai/data/cve","https://epoch.ai/data/robots-built","https://epoch.ai/data/cps-swe-employment","https://epoch.ai/data/frontier-lab-hiring","https://epoch.ai/eci"):
        def f():
            b=get(u).decode("utf8","replace");print(u,sorted(set(re.findall(r'[\\w./:-]+\\.(?:csv|zip|parquet|json)',b)))[:30])
        T(f)
globals()[sys.argv[1]]()
