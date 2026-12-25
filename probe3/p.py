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
def jp():
    import io, re, json, csv, zipfile, collections, urllib.request
    def g(u, t=300): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=t).read()
    e = list(csv.DictReader(io.StringIO(g("https://epoch.ai/data/cve/cve_monthly_by_cna.csv").decode())))
    print("EPOCH", len(e), sorted({r["cna"] for r in e}))
    E = collections.Counter()
    for r in e: E[r["cna"], r["month"], r["severity"]] += int(r["count"])
    cn = sorted({r["cna"] for r in e}); ms = sorted({r["month"] for r in e})
    for m in ms:
        if m >= "2024-06": print("E", m, " ".join("%s:%d/%d/%d" % (c[:9], E[c, m, "CRITICAL"] + E[c, m, "HIGH"], sum(E[c, m, s] for s in ("CRITICAL", "HIGH", "MEDIUM", "LOW", "NONE", "UNKNOWN")), E[c, m, "UNKNOWN"]) for c in cn))
    j = json.loads(g("https://api.github.com/repos/CVEProject/cvelistV5/releases/latest"))
    u = [a["browser_download_url"] for a in j["assets"] if "all_CVEs" in a["name"]]
    z = zipfile.ZipFile(io.BytesIO(g(u[0])))
    if z.namelist()[0].endswith(".zip"): z = zipfile.ZipFile(io.BytesIO(z.read(z.namelist()[0])))
    A, src, nm = collections.Counter(), collections.Counter(), collections.Counter()
    def sev(ms):
        for v in ("cvssV4_0", "cvssV3_1", "cvssV3_0"):
            for m in ms or []:
                if v in m and m[v].get("baseScore") is not None: return float(m[v]["baseScore"]), v
        return None, None
    for f in z.namelist():
        if not re.search(r"cves/20(?:2[0-9]|3\d)/.*CVE-.*\.json$", f): continue
        r = json.loads(z.read(f)); m = r["cveMetadata"]; k = m.get("datePublished", "")[:7]
        if m["state"] != "PUBLISHED" or k < "2024-06": continue
        c = r["containers"]; n = m.get("assignerShortName", "?"); s, v = sev(c.get("cna", {}).get("metrics")); w = "cna"
        if s is None:
            for a in c.get("adp", []):
                s, v = sev(a.get("metrics"))
                if s is not None: w = "adp"; break
        nm[n] += 1
        b = "U" if s is None else "HC" if s >= 7 else "ML"
        A[n, k, b, w if s is not None else "-"] += 1; src[k, b, w if s is not None else "-", v] += 1
    print("TOP", nm.most_common(45))
    big = ["microsoft", "Chrome", "google_android", "apple", "adobe", "oracle", "cisco", "ibm", "redhat", "Linux", "mozilla", "apache", "vmware", "nvidia", "qualcomm", "intel", "sap", "samsung.mobile", "AMD", "GitHub_M", "AMZN"]
    for k in sorted({q[1] for q in A}): print("M", k, " ".join("%s:%s" % (n, "/".join(str(A[n, k, b, w]) for b, w in (("HC", "cna"), ("HC", "adp"), ("ML", "cna"), ("ML", "adp"), ("U", "-")))) for n in big), "ALL", {"%s-%s" % (b, w): sum(v for q, v in A.items() if q[1] == k and q[2] == b and q[3] == w) for b, w in (("HC", "cna"), ("HC", "adp"), ("ML", "cna"), ("ML", "adp"), ("U", "-"))})
    for k in sorted({q[0] for q in src}): print("V", k, {"%s-%s" % (q[1], q[3]): v for q, v in src.items() if q[0] == k})
globals()[sys.argv[1]]()
