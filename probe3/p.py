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

def cp():
    L=[]
    for k in ("2","3"): L+=re.findall(r"<loc>(https://blog\.checkpoint\.com/[^<]+)</loc>",get("https://blog.checkpoint.com/post-sitemap%s.xml"%k).decode())
    W=("weekly-cyber-attacks-increased-by-32","38-increase-in-2022","global-cyberattacks-continue-to-rise","average-weekly-global-cyberattacks-peak","shifting-attack-landscapes","30-increase-in-q2-2024","a-closer-look-at-q3-2024","q1-2025-global","surge-21-in-q2-2025","july-snapshot","threats-august-2025","threats-september-2025","surge-in-october-2025","increase-in-november-2025","in-december-2025","rise-in-january-2026","in-february-2026","march-2026-cyber","april-2026-as","ease-in-may-2026","june-2026-attack","july-2026-cyber","august-2026-cyber","september-2026-cyber","october-2026-cyber","november-2026-cyber")
    for w in W[int(sys.argv[2])::3]:
        for u in [u for u in L if w in u]:
            b=get(u).decode("utf-8","replace");t=re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",b)))
            g=[t[max(0,m.start()-110):m.end()+100] for m in re.finditer(r"\b\d[,.]?\d{3}\b",t) if re.search("week",t[max(0,m.start()-110):m.end()+90])]
            print("@@",u[28:90],len(b),re.findall(r"<title>([^<]*)",b)[:1],g[:3]);time.sleep(12)
def ts():
    sys.path.insert(0,"tech-samurai");import security as S
    d={};S.CPA=[S.CPA[0][:14],S.CPA[1][:14]]
    d["cpa"]={"x":["2025-%02d"%m for m in range(9,13)]+["2026-%02d"%m for m in range(1,11)],"v":list(S.CPA[0]),"y":list(S.CPA[1])}
    S.cpa(d);print("@@",d["cpa"])
    d=json.load(open("tech-samurai/security.json"));S.ransom(d);print("@@GROUP",json.dumps(d["group"],ensure_ascii=False))
def ft():
    j=J("https://data.sec.gov/api/xbrl/companyfacts/CIK0001262039.json",t=200)["facts"]
    for ns in j:
        for tag,v in j[ns].items():
            if re.search("PaymentsTo|Purchase",tag):
                r=[f for f in v["units"].get("USD",[]) if f.get("start") and "2021"<=f["end"][:4]<="2023"]
                if r: print(ns,tag,[(f["start"],f["end"],f["val"]) for f in r][-3:])
    import html as H
    for a in ("000147733323000028",): pass
    s=J("https://data.sec.gov/submissions/CIK0001477333.json")["filings"]["recent"]
    n=0
    for i,f in enumerate(s["form"]):
        if f in("10-Q","10-K") and n<14:
            n+=1
            if n not in (1,4,8,12,13,14): continue
            t=re.sub(r"\s+"," ",H.unescape(re.sub(r"<[^>]+>"," ",get("https://www.sec.gov/Archives/edgar/data/1477333/%s/%s"%(s["accessionNumber"][i].replace("-",""),s["primaryDocument"][i])).decode("utf-8","replace"))))
            print("@@",s["reportDate"][i],[t[max(0,m.start()-200):m.end()+200] for m in re.finditer(r"(?i)large customers|100,000",t)][:7])
def nv():
    r,i=[],0
    while 1:
        j=J("https://services.nvd.nist.gov/rest/json/cves/2.0/?hasKev&resultsPerPage=2000&startIndex=%d"%i,t=200)
        r+=[(v["cve"]["id"],v["cve"]["published"][:10],v["cve"].get("cisaExploitAdd")) for v in j["vulnerabilities"]];i+=2000;print(j["totalResults"],len(r))
        if i>=j["totalResults"]: break
        time.sleep(7)
    from datetime import date as d
    c=collections.defaultdict(list)
    for a,p,k in r:
        if k: c[k[:7]].append((d.fromisoformat(k)-d.fromisoformat(p)).days)
    for k in sorted(c): v=c[k];print(k,len(v),sum(x<=0 for x in v),sum(x<=7 for x in v),sum(x<=30 for x in v),sorted(v)[len(v)//2])
    for w in ("LLM","large language model","prompt injection","AI agent","Model Context Protocol","langchain","MCP server","machine learning"):
        time.sleep(7);j=J("https://services.nvd.nist.gov/rest/json/cves/2.0/?keywordSearch=%s&keywordExactMatch&noRejected&resultsPerPage=2000"%urllib.parse.quote(w),t=200)
        q=collections.Counter(v["cve"]["published"][:4]+"Q"+str((int(v["cve"]["published"][5:7])+2)//3) for v in j["vulnerabilities"])
        print(w,j["totalResults"],sorted(q.items())[-14:])
def zd():
    for u in ("https://docs.google.com/spreadsheets/d/1lkNJ0uQwbeC1ZTRrxdtuPLCIl7mlUreoKfSIgajnSyY/gviz/tq?tqx=out:csv&sheet=All","https://googleprojectzero.github.io/0days-in-the-wild/rca.html"):
        try:
            b=get(u).decode("utf-8","replace");R=list(csv.reader(io.StringIO(b)));print(len(R),R[:3]);print(collections.Counter(re.sub(r".*?(20\d\d).*",r"\1",x[4]) for x in R if len(x)>4))
            print([x[:6] for x in R[1:5]],[x[:6] for x in R[-3:]])
        except Exception as e: print("!!",u,repr(e)[:200])
def mal():
    for e in ("npm","PyPI"):
        q=urllib.request.Request("https://osv-vulnerabilities.storage.googleapis.com/%s/all.zip"%e,headers=UA);b=urllib.request.urlopen(q,timeout=600).read();print(e,len(b)/1e6,"MB")
        z=zipfile.ZipFile(io.BytesIO(b));c=collections.Counter();n=0;t=time.time();w=collections.Counter()
        for f in z.namelist():
            if f.startswith("MAL-"):
                j=json.loads(z.read(f));n+=1
                if j.get("withdrawn"): w["wd"]+=1;continue
                c[j["published"][:7]]+=1
        print(n,w,time.time()-t);print(sorted(c.items()))
def cnil():
    j=J("https://www.data.gouv.fr/api/1/datasets/5cd42a86634f4147a23df1be/");print(j["frequency"],j["license"],j["last_modified"])
    for r in j["resources"][:12]: print(r["title"],r["format"],r["url"],r["last_modified"])
    for r in j["resources"]:
        if r["format"]=="csv":
            b=get(r["url"]);t=b.decode("utf-8-sig","replace");R=list(csv.reader(io.StringIO(t),delimiter=";" if t[:300].count(";")>3 else ","));print(len(R),R[:3],R[-1]);
            for k in range(len(R[0])):
                c=collections.Counter(x[k][:7] for x in R[1:] if len(x)>k)
                if len(c)<120: print(R[0][k],sorted(c.items())[-90:])
            break
def usa():
    for psc in (["DJ01"],["DJ10"],["DJ01","DJ10"],["D310"]):
        body={"group":"month","filters":{"time_period":[{"start_date":"2017-10-01","end_date":"2026-12-23"}],"psc_codes":psc,"award_type_codes":["A","B","C","D"]}}
        j=J("https://api.usaspending.gov/api/v2/search/spending_over_time/",data=json.dumps(body).encode(),h={"Content-Type":"application/json"},t=200)
        s=collections.Counter()
        for a in j["results"]:
            y,m=int(a["time_period"]["fiscal_year"]),int(a["time_period"]["month"])+9
            y,m=(y-1,m) if m<=12 else (y,m-12);s["%d-Q%d"%(y,(m+2)//3)]+=a["aggregated_amount"]
        print(psc,[(k,round(v/1e6)) for k,v in sorted(s.items())])
    b={"filters":{"time_period":[{"start_date":"2025-10-01","end_date":"2026-12-23"}],"psc_codes":["DJ01","DJ10"],"award_type_codes":["A","B","C","D"]},"fields":["Recipient Name","Award Amount","Awarding Agency","Description"],"sort":"Award Amount","order":"desc","limit":15}
    for a in J("https://api.usaspending.gov/api/v2/search/spending_by_award/",data=json.dumps(b).encode(),h={"Content-Type":"application/json"},t=200)["results"]: print(a["Recipient Name"],a["Award Amount"],a["Awarding Agency"],(a["Description"] or "")[:100])
def rl():
    g=collections.defaultdict(collections.Counter)
    for y in (2023,2024,2025,2026):
        r=J("https://www.ransomlook.io/api/posts?from=%d-01-01&to=%d-12-31"%(y,y),t=200);r=r if isinstance(r,list) else r["posts"]
        if y==2023: print(r[:2])
        for a in r: g["%dQ%s"%((int(a["discovered"][5:7])+2)//3,a["discovered"][2:4])][a.get("group_name") or a.get("group")]+=1
    T=collections.Counter()
    for q,c in g.items(): T+=c;print(q,sum(c.values()),len(c),c.most_common(9))
    print(T.most_common(25))
def tws():
    b=get("https://data.gov.sg/api/action/datastore_search?resource_id=d_52926e784b63ebccae2a9819568b2f0e&limit=100");j=json.loads(b)["result"]
    for r in j["records"]:
        if re.search("Semic|Electronics$|Total",r["DataSeries"] if "DataSeries" in r else str(r)[:200]): print({k:r[k] for k in list(r)[:16]},[(k,r[k]) for k in list(r) if k.startswith(("2018","2019Jan"))][:12])
    for i in (236,256):
        b=get("https://www.moeaea.gov.tw/ECW/populace/opendata/wHandOpenData_File.ashx?set_id=%d"%i);t=b.decode("utf-8-sig","replace");R=list(csv.reader(io.StringIO(t)));print(len(R));
        for k,h in enumerate(R[0]):
            if re.search("電子|日期|總|電腦|工業",h): print(k,h,[r[k] for r in R[1:]][-30:])
def hc():
    import html as H
    P={"센티넬원":(1583708,r"(?:[Cc]ustomers with (?:ARR|annualized recurring revenue)[^.]{0,60}100,000[^.]{0,160})"),"클라우드플레어":(1477333,r"[^.]{0,120}(?:large customers|100,000)[^.]{0,160}"),"옥타":(1660134,r"[^.]{0,120}100,000[^.]{0,160}"),"루브릭":(1943896,r"[^.]{0,120}100,000[^.]{0,160}"),"지스케일러":(1713683,r"[^.]{0,120}(?:100,000|1,000,000|1 million)[^.]{0,160}"),"테너블":(1660280,r"[^.]{0,120}100,000[^.]{0,160}"),"바로니스":(1361113,r"[^.]{0,120}(?:100,000|customers with)[^.]{0,120}"),"래피드7":(1560327,r"[^.]{0,100}(?:[Cc]ustomers)[^.]{0,120}"),"넷스코프":(1734259,r"[^.]{0,120}100,000[^.]{0,160}"),"세일포인트":(2030781,r"[^.]{0,120}(?:250,000|1 million|100,000)[^.]{0,160}")}
    for n,(c,pat) in P.items():
        try:
            j=J("https://data.sec.gov/submissions/CIK%010d.json"%c);print("##",n,j["name"])
            ps=[j["filings"]["recent"]]+[J("https://data.sec.gov/submissions/"+f["name"]) for f in j["filings"]["files"] if f["filingTo"]>="2018-06-01"]
            L=sorted((r["filingDate"][i],r["accessionNumber"][i]) for r in ps for i in range(len(r["form"])) if r["form"][i]=="8-K" and "2.02" in r["items"][i] and r["filingDate"][i]>="2018-06-01")
            for day,acc in L[::max(1,len(L)//9)]+L[-2:]:
                a=acc.replace("-","");B="https://www.sec.gov/Archives/edgar/data/%d/%s/"%(c,a)
                x=[i["name"] for i in J(B+"index.json")["directory"]["item"] if re.search(r"\.htm$",i["name"]) and "index" not in i["name"] and not re.match(r"R\d",i["name"])]
                t=" ".join(re.sub(r"\s+"," ",H.unescape(re.sub(r"<[^>]+>"," ",get(B+f).decode("utf-8","replace")))) for f in x[:4])
                print(day,x[:3],[g[:330] for g in re.findall(pat,t)[:3]]);time.sleep(.3)
        except Exception as e: print("!!",n,repr(e)[:200])
def ord():
    import urllib.request,ssl,re
    def g(u):
        r=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"})
        c=ssl.create_default_context();c.verify_flags&=~ssl.VERIFY_X509_STRICT
        return urllib.request.urlopen(r,timeout=60,context=c).read()
    for n in (16362,16361):
        try:
            j=json.loads(g("https://data.gov.tw/api/v2/rest/dataset/%d"%n))["result"]
            print("@@",n,json.dumps({k:v for k,v in j.items() if k in("title","datasetId","license","notes","temporalCoverageFrom","updateFrequency","agencyName","modifiedDate")},ensure_ascii=False)[:900])
            for d in j.get("distribution",[]):
                u=d.get("resourceDownloadUrl");print("  U",u,d.get("resourceFormat"),d.get("resourceDescription"),d.get("resourceModifiedDate"))
                try:
                    b=g(urllib.parse.quote(u,safe=":/"));t=b.decode("utf-8-sig","replace");L=t.splitlines();print("  len",len(b),len(L));print("\n".join("   "+x[:900] for x in L[:4]+L[-14:]))
                except Exception as e: print("  ERR",e)
        except Exception as e: print("@@ERR",n,e)
import urllib.request,re
UA={'User-Agent':'Mozilla/5.0 (compatible; industry-data/1.0)'}
def g(u,m='GET'):
    r=urllib.request.Request(u,headers=UA,method=m)
    return urllib.request.urlopen(r,timeout=25)
import urllib.request,re,io
def g(u):
    r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; industry-data/1.0)'})
    return urllib.request.urlopen(r,timeout=25).read()
import urllib.request,re,io
def g(u):
    r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; industry-data/1.0)'})
    return urllib.request.urlopen(r,timeout=25).read()
import urllib.request,urllib.parse,json,time,collections
B='https://lda.gov/api/v1/'
def g(p,**q):
    time.sleep(4.3)
    u=B+p+('?'+urllib.parse.urlencode(q) if q else '')
    r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; industry-data/1.0)','Accept':'application/json'})
    return json.loads(urllib.request.urlopen(r,timeout=40).read())
import urllib.request,urllib.parse,json,time,collections,re
B='https://lda.gov/api/v1/'
def g(p,**q):
    time.sleep(4.1)
    u=B+p+('?'+urllib.parse.urlencode(q) if q else '')
    r=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; industry-data/1.0)','Accept':'application/json'})
    return json.loads(urllib.request.urlopen(r,timeout=40).read())
import urllib.request,urllib.parse,json,time,re,datetime
NOW=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9)))
def get(u,timeout=60,tries=1):
    return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; industry-data/1.0)','Accept':'application/json'}),timeout=timeout).read()
LDA = "https://lda.gov/api/v1/filings/"
LDAQ = 'AI OR "artificial intelligence" OR "data center" OR "data centers" OR datacenter OR datacenters'
LDAW = {"데이터센터": r"(?i:data[\s-]*cent(?:er|re)s?)\b", "AI": r"\bA\.?I\b(?!/AN)|(?i:artificial\s+intelligence)"}      # AI/AN 은 미국 원주민


def lda_page(q, n):
    """미국 상원 로비 공개 자료 한 쪽(25줄). 열쇠 없이는 1분에 15번까지라 천천히 받는다"""
    u = LDA + "?" + urllib.parse.urlencode({"filing_year": "20" + q[2:], "filing_type": "Q" + q[0], "filing_specific_lobbying_issues": LDAQ, "ordering": "-dt_posted", "page_size": 25, "page": n})
    for i in range(4):
        time.sleep(4.2)
        try: return json.loads(get(u, timeout=60, tries=1))
        except Exception as e:
            if i == 3 or getattr(e, "code", 0) in (400, 401, 403, 404): raise
            time.sleep(60)


def lobby(d, raw):
    """로비 분기 보고서 원본(Q1~Q4) 가운데 구체적 로비 내용에 데이터센터·AI를 적은 건수. 고친 신고(1A 등)와 종료 신고는 안 센다.
    검색 결과는 한 신고가 맞는 항목 수만큼 되풀이돼 나와(count 를 그대로 쓰면 부풀려짐) 신고 번호로 한 번만 센다. 최근 네 분기는 늦게 낸 신고가 있으면 더 받는다"""
    R = raw.setdefault("lobby", {})
    t = NOW - datetime.timedelta(days=23)                                                   # 신고 기한은 분기가 끝난 다음 달 20일
    y, k = (t.year, (t.month - 1) // 3) if t.month > 3 else (t.year - 1, 4)
    Q = ["%dQ%02d" % (b, a - 2000) for a in range(2018, y + 1) for b in range(1, 5) if (a, b) <= (y, k)]
    for q in Q:
        o = R.get(q)
        if o and q not in Q[-4:]: o.pop("ids", None); continue
        p = lda_page(q, 1)
        if o and o["rows"] == p["count"] and "ids" in o: continue
        ids = dict(o["ids"]) if o and "ids" in o and p["count"] > o["rows"] else {}
        full, got, n = not ids, 0, 1
        while True:
            new = 0
            for r in p["results"]:
                got += 1
                if r["filing_type"] != "Q" + q[0] or str(r["filing_year"]) != "20" + q[2:]: raise RuntimeError("로비 신고 %s: 다른 신고가 섞임" % q)
                if r["filing_uuid"][:13] in ids: continue
                s = " ".join(a["description"] or "" for a in r["lobbying_activities"])
                ids[r["filing_uuid"][:13]] = "".join(str(int(bool(re.search(w, s)))) for w in LDAW.values()); new += 1
            if not p["next"] or (not full and not new): break
            n += 1; p = lda_page(q, n)
        if full and abs(got - p["count"]) > 2: raise RuntimeError("로비 신고 %s: %d줄 가운데 %d줄만 받음" % (q, p["count"], got))
        R[q] = {"rows": p["count"], "n": [sum(v[i] == "1" for v in ids.values()) for i in range(len(LDAW))], "ids": ids}
        print("로비", q, p["count"], len(ids), R[q]["n"], flush=True)
    if any(q not in R or min(R[q]["n"]) < 1 for q in Q) or R[Q[-1]]["n"][1] < 300: raise RuntimeError("로비 신고: 값이 이상함 %s" % R[Q[-1]]["n"])
    d["lobby"] = {"x": Q, "v": {n: [R[q]["n"][i] for q in Q] for i, n in enumerate(LDAW)}, "at": NOW.strftime("%Y-%m-%d")}

def jp():
    import random,threading,calendar
    H={"Accept":"application/vnd.github+json","Authorization":"Bearer "+os.environ["GH_TOKEN"]}
    def get(u,h={}):
        for i in range(3):
            try: return urllib.request.urlopen(urllib.request.Request(u,headers={**UA,**h}),timeout=60).read()
            except urllib.error.HTTPError: raise
            except Exception:
                if i==2: raise
    def s(q,n=1):
        for i in range(5):
            time.sleep(2.1)
            try:
                j=json.loads(get("https://api.github.com/search/repositories?per_page=%d&q="%n+urllib.parse.quote(q),h=H));return j
            except urllib.error.HTTPError as e:
                print("  h",e.code,flush=True);time.sleep(30)
    def S():
        for y in range(2018,2027):
            for m in ((1,7,11) if y<2024 else range(1,13)):
                a="%d-%02d"%(y,m);j=s("created:%s-01T00:00:00Z..%s-01T00:00:%02dZ"%(a,a,59 if y<2025 else 20),30)
                ids=sorted(i["id"] for i in j["items"]) if j else []
                c=s("created:%s-01..%s-%02d"%(a,a,calendar.monthrange(y,m)[1]))
                print("@@",a,c["total_count"],c["incomplete_results"],len(ids),ids[:1],ids[len(ids)//2:len(ids)//2+1],ids[-1:],flush=True)
        for a in ("2023-11","2024-11","2025-11","2026-11"):
            r="created:%s-01..%s-30 "%(a,a)
            print("@@Q",a,{q:s(r+q)["total_count"] for q in ("size:0","size:>100","stars:>0","fork:only")},flush=True)
    def A(k):
        import gzip
        try:
            b=urllib.request.urlopen(urllib.request.Request("https://data.gharchive.org/%s.json.gz"%k,headers=UA),timeout=100)
            n=0;ids={};ty=collections.Counter()
            for l in gzip.open(b):
                n+=1
                if b'"CreateEvent"' in l:
                    ty[(re.findall(rb'"ref_type":\s*"(\w+)',l) or [l[:600]])[0]]+=1
                if b'"CreateEvent"' in l and b'"ref_type":"repository"' in l:
                    e=json.loads(l);ids[e["repo"]["id"]]=(e["repo"]["name"],e["created_at"])
            L=list(ids.items());random.seed(1);random.shuffle(L);L=L[:120];ok=0
            for i,_ in L:
                try: get("https://api.github.com/repositories/%d"%i,h=H);ok+=1
                except urllib.error.HTTPError as e:
                    if e.code not in(404,451,403): raise
            own=collections.Counter(v[0].split("/")[0] for v in ids.values())
            print("@@A",k,"events",n,ty.most_common(3),"newrepo",len(ids),"alive",ok,len(L),"owners",len(own),own.most_common(5),[v[0] for _,v in L[:12]],flush=True)
        except Exception as e: print("@@A",k,repr(e)[:200],flush=True)
    t=[threading.Thread(target=S)]+[threading.Thread(target=A,args=(k,)) for k in ("2022-11-16-15","2023-11-15-15","2024-11-13-15","2025-06-11-15","2025-09-10-15","2025-11-12-15","2026-06-10-15")]
    [x.start() for x in t];[x.join() for x in t]
import traceback
try: globals()[sys.argv[1]]()
except BaseException: print("PROBE FAIL",traceback.format_exc()[-1500:])
