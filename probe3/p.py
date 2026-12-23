import json,sys,re,urllib.request,urllib.parse,io,zipfile,collections,time
UA={"User-Agent":"tech-samurai-bot (+https://github.com/Shogun-CB/shogun-cb.github.io)"}
def get(u,data=None,h={},t=60):
    r=urllib.request.Request(u,data=data,headers={**UA,**h});return urllib.request.urlopen(r,timeout=t).read()
def J(u,**k): return json.loads(get(u,**k))
def sec():
    for q in ('"Material Cybersecurity Incidents"','"Item 1.05"'):
        for a,b in (("2024-06-01","2024-06-30"),("2026-11-01","2026-11-30"),("2026-12-01","2026-12-22")):
            j=J("https://efts.sec.gov/LATEST/search-index?"+urllib.parse.urlencode(dict(q=q,forms="8-K",startdt=a,enddt=b,dateRange="custom")))
            h=j["hits"]["hits"];print(q,a,j["hits"]["total"],[ (x["_source"]["display_names"][0][:30],x["_source"].get("items")) for x in h[:6]], sum("1.05" in (x["_source"].get("items") or []) for x in h));time.sleep(.3)
def msrc():
    j=J("https://api.msrc.microsoft.com/cvrf/v3.0/updates",h={"Accept":"application/json"});v=j["value"];print(len(v),v[0]["ID"],v[-1]["ID"])
    for i in ("2024-Jan","2026-Nov","2026-Dec"):
        d=J("https://api.msrc.microsoft.com/cvrf/v3.0/cvrf/"+i,h={"Accept":"application/json"});V=d["Vulnerability"]
        ex=[x["CVE"] for x in V if any("Exploited:Yes" in (t.get("Description",{}).get("Value") or "") for t in x["Threats"])]
        c=collections.Counter((t.get("Description",{}).get("Value")) for x in V for t in x["Threats"] if t["Type"]==3)
        print(i,len(V),len(ex),collections.Counter(x["CVE"][:3] for x in V),c.most_common(5),V[0].get("RevisionHistory"),str(V[0].get("Notes"))[:300])
def osv():
    for e in ("npm","PyPI"):
        b=get("https://osv-vulnerabilities.storage.googleapis.com/%s/all.zip"%e,t=600);z=zipfile.ZipFile(io.BytesIO(b));n=[x for x in z.namelist() if x.startswith("MAL-")];c=collections.Counter()
        for x in n: c[json.loads(z.read(x))["published"][:7]]+=1
        print(e,len(b),len(n),sorted(c.items())[-48:],flush=True)
def wa():
    j=J("https://data.wa.gov/api/catalog/v1?q=data%20breach%20notifications&limit=8")
    for r in j["results"]: print(r["resource"]["name"],r["resource"]["id"],r["resource"]["updatedAt"],r["resource"]["columns_field_name"][:30])
def usa():
    U="https://api.usaspending.gov/api/v2/search/spending_over_time/"
    def q(f,g="quarter"):
        return J(U,data=json.dumps({"group":g,"filters":{"time_period":[{"start_date":"2022-10-01","end_date":"2026-12-22"}],"award_type_codes":["A","B","C","D","IDV_A","IDV_B","IDV_B_A","IDV_B_B","IDV_B_C","IDV_C","IDV_D","IDV_E"],**f}}).encode(),h={"Content-Type":"application/json"},t=120)["results"]
    for n,f in {"팔란티어 받은 회사":{"recipient_search_text":["PALANTIR"]},"crowdstrike":{"keywords":["CrowdStrike"]},"palo alto":{"keywords":["Palo Alto Networks"]},"zscaler":{"keywords":["Zscaler"]},"fortinet":{"keywords":["Fortinet"]},"okta":{"keywords":["Okta"]},"cyber":{"keywords":["cybersecurity"]},"ai":{"keywords":["artificial intelligence"]}}.items():
        try: print(n,[(r["time_period"].get("fiscal_year"),r["time_period"].get("quarter"),round(r["aggregated_amount"]/1e6,1)) for r in q(f)],flush=True)
        except Exception as e: print(n,repr(e),getattr(e,"read",lambda:b"")()[:300])
def fred():
    for s in "CES5051800001 CES5051320001 CES5051300001 CES6054150001 CES6056142001 CES6056140001 CES5051900001 A679RC1Q027SBEA B985RC1Q027SBEA Y001RC1Q027SBEA GDP PCU518210518210 PCU5182105182105 IPG3344S CAPUTLG3344S APU000072610 LES1252881600Q CES6054120001 CES6054181001 USINFO PAYEMS".split():
        try:
            t=get("https://fred.stlouisfed.org/graph/fredgraph.csv?id="+s).decode().strip().split("\n");print(s,t[1],t[-3:],len(t))
        except Exception as e: print(s,repr(e))
        time.sleep(.4)
def chal():
    for u in ("https://www.challengergray.com/blog/","https://www.challengergray.com/feed/","https://www.challengergray.com/robots.txt","https://www.challengergray.com/blog/category/job-cut-report/","https://www.challengergray.com/wp-json/wp/v2/posts?per_page=5&search=job+cuts"):
        try:
            b=get(u).decode("utf8","replace");print(u,len(b),re.findall(r'href="(https://www.challengergray.com/blog/[^"]+)"',b)[:12],b[:300] if "robots" in u or "json" in u else "")
        except Exception as e: print(u,repr(e))
def metr():
    for u in ("https://metr.org/assets/benchmark_results_1_1.yaml","https://metr.org/assets/benchmark_results.yaml","https://metr.org/assets/benchmark_results_1_0.yaml","https://metr.org/time-horizons/","https://metr.org/robots.txt"):
        try:
            b=get(u).decode("utf8","replace");print(u,len(b),re.findall(r'[\w/.-]+\.(?:yaml|json|csv)',b)[:10],re.findall(r"release_date: *'?([\d-]+)",b)[-8:],b[:600] if "yaml" in u else b[:200])
        except Exception as e: print(u,repr(e))
def debt():
    for n,c in {"아마존":1018724,"마이크로소프트":789019,"구글":1652044,"메타":1326801,"오라클":1341439,"코어위브":1769628}.items():
        g=J("https://data.sec.gov/api/xbrl/companyfacts/CIK%010d.json"%c)["facts"]["us-gaap"]
        for k in g:
            if re.fullmatch(r"(LongTermDebt.*|DebtInstrumentCarryingAmount|NotesPayable.*|DebtLongtermAndShorttermCombinedAmount|DebtCurrent|CommercialPaper|OtherLongTermDebt.*|ConvertibleNotes.*|OperatingLeaseLiability|FinanceLeaseLiability|UnrecordedUnconditionalPurchaseObligation.*|LesseeOperatingLeaseLeaseNotYetCommenced.*|LongTermNotesAndLoans|DebtInstrumentFaceAmount)",k):
                v=[x for x in g[k]["units"].get("USD",[]) if x["end"]>="2025-06"];v={x["end"]:round(x["val"]/1e9,1) for x in v}
                if v: print(n,k,sorted(v.items())[-6:])
def eia():
    import openpyxl
    w=openpyxl.load_workbook(io.BytesIO(get("https://www.eia.gov/electricity/data/eia861m/xls/sales_revenue.xlsx")),read_only=True,data_only=True)
    for s in w.sheetnames:
        r=list(w[s].iter_rows(values_only=True));print(s,len(r));[print(x) for x in r[:5]]
def rl():
    for u in ("https://api.ransomware.live/v2/info","https://api.ransomware.live/v2/countryvictims/KR","https://www.ransomware.live/robots.txt","https://www.ransomware.live/about"):
        try: b=get(u);print(u,len(b),b[:900])
        except Exception as e: print(u,repr(e))
def arxiv():
    for a,b in (("202311","202312"),("202611","202612")):
        t=get("https://export.arxiv.org/api/query?max_results=0&search_query="+urllib.parse.quote("cat:cs.AI AND submittedDate:[%s010000 TO %s010000]"%(a,b))).decode();print(a,re.findall(r"totalResults[^>]*>(\d+)",t));time.sleep(3)
globals()[sys.argv[1]]()
