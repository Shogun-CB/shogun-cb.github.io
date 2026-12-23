import datetime,json,sys,re,urllib.request,urllib.parse,io,zipfile,collections,time,html,csv,os
UA={"User-Agent":"Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"}
def get(u,data=None,h={},t=60):
    for i in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,data=data,headers={**UA,**h}),timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code<500 or i==2: raise
        except Exception:
            if i==2: raise
        time.sleep(3)
def J(u,**k): return json.loads(get(u,**k))
def T(f,*a):
    try: f(*a)
    except Exception as e: print("!!",a,repr(e)[:300])
def xb():
    import xml.etree.ElementTree as E
    for n,c in (("NVDA",1045810),("AMAT",6951),("LRCX",707549),("KLAC",319201),("CAT",18230),("CMI",26172),("MRVL",1835632),("TER",97210),("GEV",1996810),("AVGO",1730168),("MU",723125),("DLR",1297996),("EQIX",1101239),("STX",1137789),("SNDK",2023554),("PLTR",1321655),("MSFT",789019),("BE",1664703),("GLW",24741),("APH",820313)):
        try:
            r=J("https://data.sec.gov/submissions/CIK%010d.json"%c)["filings"]["recent"]
            i=next(i for i,f in enumerate(r["form"]) if f=="10-Q");acc=r["accessionNumber"][i].replace("-","");rep=r["reportDate"][i]
            L=J("https://www.sec.gov/Archives/edgar/data/%d/%s/index.json"%(c,acc))["directory"]["item"]
            x=[a["name"] for a in L if a["name"].endswith("_htm.xml")][0]
            b=get("https://www.sec.gov/Archives/edgar/data/%d/%s/%s"%(c,acc,x));t=E.fromstring(b)
            X="{http://www.xbrl.org/2003/instance}";D="{http://xbrl.org/2006/xbrldi}"
            C={}
            for k in t.iter(X+"context"):
                p=k.find(X+"period");s=p.findtext(X+"startDate");e=p.findtext(X+"endDate");m={a.get("dimension").split(":")[1]:a.text.split(":")[1] for a in k.iter(D+"explicitMember")}
                C[k.get("id")]=(s,e,m)
            print("##",n,rep,len(b))
            seen=set()
            for a in t:
                tag=a.tag.split("}")[1];q=C.get(a.get("contextRef"))
                if q and q[1]==rep and q[0] and q[2] and re.search("Revenue|Sales",tag) and not re.search("Cost|Tax|Percent",tag) and a.text:
                    from datetime import date as d
                    if 80<(d.fromisoformat(q[1])-d.fromisoformat(q[0])).days<100:
                        z=(tag[:30],"|".join("%s=%s"%(k.replace("Axis","")[-22:],v.replace("Member","")) for k,v in q[2].items()),a.text[:-6])
                        if z not in seen: seen.add(z);print("  ",*z)
            time.sleep(.3)
        except Exception as e: print("!!",n,repr(e)[:200])
def kc():
    sys.path.insert(0,"tech-samurai");import industry as I
    for n,c in (("서버 847150","847150"),("847180","847180"),("847330","847330"),("프로세서 854231","854231"),("광 851762","851762"),("광섬유 854470","854470"),("웨이퍼 381800","381800"),("가스터빈 841182","841182"),("발전기 850213","850213"),("이차 850760","850760"),("테스터 903082","903082"),("SSD 852351","852351"),("냉각 841869","841869")):
        try:
            for y in ("2018","2026"):
                r=I.hs(c,"A",y+"-01",y+"-11");print(n,y,[(a["priodTitle"].strip()[-2:],round(I.num(a["expUsdAmt"])/1e3),round(I.num(a["impUsdAmt"])/1e3)) for a in r][:12])
        except Exception as e: print("!!",n,repr(e)[:200])
def hf():
    os.system("pip install -q duckdb")
    print(json.dumps(J("https://huggingface.co/api/datasets/cfahlgren1/hub-stats"))[:1500])
    import duckdb
    U="https://huggingface.co/datasets/cfahlgren1/hub-stats/resolve/main/models.parquet"
    c=duckdb.connect();c.execute("install httpfs;load httpfs;set enable_progress_bar=false")
    for a in c.execute("describe select * from read_parquet('%s')"%U).fetchall(): print(a[:2])
    t=time.time()
    print(c.execute("select baseModels from read_parquet('%s') where baseModels is not null limit 5"%U).fetchall());print(time.time()-t)
    q=c.execute("""select strftime(createdAt,'%%Y-%%m') m, lower(split_part(cast(baseModels.models[1].id as varchar),'/',1)) o, count(*) n from read_parquet('%s') where baseModels is not null and createdAt>='2024-01-01' group by 1,2"""%U).fetchall();print(time.time()-t)
    S=collections.defaultdict(dict)
    for m,o,n in q:S[m][o]=n
    for m in sorted(S): print(m,sum(S[m].values()),sorted(S[m].items(),key=lambda a:-a[1])[:14])
def ep3():
    for n in ("cps-swe-employment-all-ages","uk-data-breach-reports-cyber-attacks-quarterly","cloudflare-internet-outages-daily"):
        try:
            r=get("https://epoch.ai/data/ai-impacts/series/%s.csv"%n).decode().splitlines();print("@",n,len(r),r[0]);print(*r[1:4],*r[-3:],sep="\n   ")
        except Exception as e: print("!!",n,repr(e)[:200])
    r=list(csv.DictReader(io.StringIO(get("https://epoch.ai/data/ai_research_use_monthly.csv").decode())))
    F=collections.Counter((a["source"],a["field"]) for a in r if not a["subfield"]);print(F)
    for k in F: print(k,[(a["period"][2:],a["examined"],a["acknowledged"]) for a in r if (a["source"],a["field"])==k and not a["subfield"]][-16:])
    z=zipfile.ZipFile(io.BytesIO(get("https://epoch.ai/data/frontier_lab_hiring.zip")))
    r=list(csv.DictReader(io.StringIO(z.read("frontier_lab_hiring_open_roles_by_category.csv").decode())))
    D=sorted({a["date"] for a in r});print(len(D),D[:6],D[-6:])
    for k in ("lab","category"):
        S=collections.defaultdict(collections.Counter)
        for a in r: S[a["date"]][a[k]]+=int(a["open_postings"])
        for d in D[::max(1,len(D)//12)]+D[-1:]: print(d,dict(S[d]))
    print(z.read("README.md").decode()[:6000])
def eia():
    import openpyxl
    w=openpyxl.load_workbook(io.BytesIO(get("https://www.eia.gov/electricity/data/eia861m/xls/sales_revenue.xlsx",t=180)),read_only=True,data_only=True)["Monthly-States"]
    S={}
    for r in w.iter_rows(values_only=True):
        if isinstance(r[0],(int,float)) and r[0]>=2017: S[r[2],"%d-%02d"%(r[0],r[1])]=r[9]
    M=sorted({m for _,m in S});print(M[-1])
    for st in "VA TX OH AZ GA IA OR NV IN PA NC ND NM WI IL UT WY MS TN LA CA NE SC MO KS".split():
        y=lambda m:sum(S[st,"%d-%02d"%(int(m[:4])-k//12,int(m[5:]))] or 0 for k in (0,));L=M[-12:]
        a=sum(S[st,m] for m in L);b=sum(S[st,"%d%s"%(int(m[:4])-1,m[4:])] for m in L);c=sum(S[st,"%d%s"%(int(m[:4])-3,m[4:])] for m in L);print(st,round(a/1e6,1),"TWh 1y",round((a/b-1)*100,1),"3y",round((a/c-1)*100,1))
def tw():
    for u in ("https://web02.mof.gov.tw/njswww/webMain.aspx?sys=220&ym=9000&kind=21&type=4&funid=i8121&cycle=41&outmode=12&compmode=00&outkind=1&fld0=1&codlst0=1101111010100011110111100111110110100&utf=1",):
        r=get(u).decode("utf-8-sig","replace").splitlines();print(len(r));print(*[a[:900] for a in r[:3]+r[-14:]],sep="\n")
    def g(u):
        b=get(u,t=40);print("==",u,len(b),b[:700].decode("utf8","replace"))
    for u in ("https://data.gov.tw/api/v2/rest/dataset/6026","https://data.gov.tw/api/v2/rest/dataset/8303","https://service.moea.gov.tw/EE521/common/Common.aspx?code=G&no=1","https://dmz26.moea.gov.tw/GMWeb/common/CommonQuery.aspx"): T(g,u)
def fts():
    U="https://efts.sec.gov/LATEST/search-index?"
    for q in ('"memory prices"','"AI agents"','"agentic"','"ransomware"','"power constraints"','"hyperscaler"','"memory shortage"','"DRAM"','"zero-day"'):
        o=[]
        for y in range(2022,2027):
            for a,b,k in (("01-01","03-31",1),("04-01","06-30",2),("07-01","09-30",3),("10-01","12-31",4)):
                try: o.append(("%dQ%02d"%(k,y%100),J(U+urllib.parse.urlencode({"q":q,"forms":"10-Q,10-K","dateRange":"custom","startdt":"%d-%s"%(y,a),"enddt":"%d-%s"%(y,b)}))["hits"]["total"]["value"]))
                except Exception as e: o.append((y,k,repr(e)[:60]))
                time.sleep(.15)
        print(q,o)
def oth():
    def g(u,n=700):
        b=get(u,t=40);print("==",u,len(b),re.sub(r"\s+"," ",b[:n].decode("utf8","replace")))
    for i in ("IR213","IR21320","PCU3341113341115","IPG3344S","CAPUTLG3344S","MHHNGSP","PURANUSDM","A34SNO","PCU333611333611","WPU1178","IPG334111S","IPG3341S","CES3133440001","PCU334413334413","PCU517311517311","WPU117","DGORDER","CUSR0000SEEE01","PCU5182105182105","PCU54151154151103"):
        try:
            r=[a for a in get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=%s&cosd=1990-01-01"%i).decode().splitlines()[1:] if a.split(",")[1] not in("",".")];print(i,len(r),r[0],r[-13],r[-3:])
        except Exception as e: print("!!",i,repr(e)[:100])
    for u in ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/all-access/en.wikipedia/user/monthly/en.wikipedia.org/2022010100/2026120100",):T(g,u)
def titles():
    for i in ("IR213","IR21320","IR21300","IR21301","WPU1178","PCU3341113341115","IPG3344S","IPG3341S","CAPUTLG3344S","CUSR0000SEEE01","PURANUSDM","MHHNGSP","IR21380","IR40700"):
        try: print(i,re.search(r"<title>(.*?)</title>",get("https://fred.stlouisfed.org/series/"+i).decode("utf8","replace"),re.S)[1].strip()[:200])
        except Exception as e: print("!!",i,repr(e)[:80])
def xb2():
    import xml.etree.ElementTree as E
    from datetime import date as d
    for n,c in (("AMAT",6951),("LRCX",707549),("KLAC",319201),("CMI",26172),("APH",820313),("GEV",1996810),("MRVL",1835632),("AVGO",1730168),("MU",723125),("STX",1137789),("SNDK",2023554),("COHR",820318),("LITE",1633978),("CIEN",936395),("ETN",1551182),("VRT",1674101),("PWR",1050915),("ORCL",1341439),("EQIX",1101239)):
        try:
            r=J("https://data.sec.gov/submissions/CIK%010d.json"%c)["filings"]["recent"]
            i=next(i for i,f in enumerate(r["form"]) if f=="10-Q");acc=r["accessionNumber"][i].replace("-","");rep=r["reportDate"][i]
            L=J("https://www.sec.gov/Archives/edgar/data/%d/%s/index.json"%(c,acc))["directory"]["item"]
            x=[a["name"] for a in L if a["name"].endswith("_htm.xml")][0]
            b=get("https://www.sec.gov/Archives/edgar/data/%d/%s/%s"%(c,acc,x));t=E.fromstring(b)
            X="{http://www.xbrl.org/2003/instance}";D="{http://xbrl.org/2006/xbrldi}";C={}
            for k in t.iter(X+"context"):
                p=k.find(X+"period");C[k.get("id")]=(p.findtext(X+"startDate"),p.findtext(X+"endDate"),{a.get("dimension").split(":")[1]:a.text.split(":")[1] for a in k.iter(D+"explicitMember")})
            print("@@",n,rep,len(b));seen=set()
            for a in t:
                tag=a.tag.split("}")[1];q=C.get(a.get("contextRef"))
                if q and q[1]==rep and q[0] and len(q[2])<3 and tag in ("Revenues","RevenueFromContractWithCustomerExcludingAssessedTax","RevenueFromContractWithCustomerIncludingAssessedTax","SalesRevenueNet") and a.text and 80<(d.fromisoformat(q[1])-d.fromisoformat(q[0])).days<100:
                    z=("|".join("%s=%s"%(k.replace("Axis","")[-16:],v.replace("Member","")) for k,v in q[2].items()),a.text[:-6])
                    if z not in seen: seen.add(z);print(" ",*z)
        except Exception as e: print("!!",n,repr(e)[:200])
def xs():
    sys.path.insert(0,"tech-samurai");import industry as I,concurrent.futures as cf
    c=int(sys.argv[2]);docs=I.sec_docs(c,("10-Q","10-K"));S=collections.defaultdict(dict)
    def g(t):
        try: return t,I.xfacts(c,t[3])
        except Exception as e: return t,repr(e)[:80]
    with cf.ThreadPoolExecutor(3) as ex:
        for t,f in ex.map(g,docs):
            if not f or isinstance(f,str): print("없음",t[:3],f);continue
            for a,b,m,v in f:
                n=(datetime.date.fromisoformat(b)-datetime.date.fromisoformat(a)).days
                if 80<n<100 and b==t[2]: S[m][I.cal(b)]=v
    print("공시",len(docs))
    for m in sorted(S,key=lambda m:-len(S[m])):
        q=sorted(S[m],key=I.qkey)
        if len(q)>2 or q[-1][2:]=="26": print(len(q),m[:80],q[0],round(S[m][q[0]]/1e6),q[-1],round(S[m][q[-1]]/1e6))
def rl():
    for y in range(2019,2024):
        r=J("https://www.ransomlook.io/api/posts?from=%d-01-01&to=%d-12-31"%(y,y),t=180);r=r if isinstance(r,list) else r["posts"];print(y,len(r),sorted(collections.Counter(a["discovered"][:7] for a in r).items()))
def sc():
    k=sys.argv[2];os.system("python3 -u tech-samurai/security.py "+k);print("JSON"+json.dumps(json.load(open("tech-samurai/security.json"))[k],ensure_ascii=False,separators=(",",":")))
def amd():
    import xml.etree.ElementTree as E
    sys.path.insert(0,"tech-samurai");import industry as I
    for c,rep in ((2488,"2023-04-01"),(2488,"2023-07-01"),(50863,"2023-04-01"),(50863,"2024-03-30")):
        t=[t for t in I.sec_docs(c,("10-Q",)) if t[2]==rep][0];B="https://www.sec.gov/Archives/edgar/data/%d/%s/"%(c,t[3].replace("-",""))
        f=[a["name"] for a in J(B+"index.json")["directory"]["item"] if a["name"].endswith("_htm.xml")][0];r=E.fromstring(get(B+f))
        X="{http://www.xbrl.org/2003/instance}";D="{http://xbrl.org/2006/xbrldi}";C={}
        for k in r.iter(X+"context"):
            p=k.find(X+"period");C[k.get("id")]=(p.findtext(X+"startDate"),p.findtext(X+"endDate"),[(e.get("dimension"),e.text) for e in k.iter(D+"explicitMember")])
        print("##",c,rep)
        for e in r:
            q=C.get(e.get("contextRef"));g=e.tag.split("}")[1]
            if q and q[0] and g in I.TAGS and any(re.search("DataCenter|Datacenter|Gaming",b) for a,b in q[2]): print(g[:12],q,e.text)
globals()[sys.argv[1]]()
