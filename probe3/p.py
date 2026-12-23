import json,sys,re,urllib.request,urllib.parse,io,zipfile,collections,time,html
UA={"User-Agent":"Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"}
def get(u,data=None,h={},t=60):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u,data=data,headers={**UA,**h}),timeout=t).read()
        except urllib.error.HTTPError as e:
            if e.code<500 or i==3: raise
        time.sleep(3)
def J(u,**k): return json.loads(get(u,**k))
def sec():
    for a,b in (("2023-12-18","2024-01-31"),("2024-06-01","2024-06-30"),("2025-09-01","2025-09-30"),("2026-11-01","2026-11-30"),("2026-12-01","2026-12-22")):
      for q in ('"Material Cybersecurity Incidents"','"Material Cybersecurity Incident"'):
        j=J("https://efts.sec.gov/LATEST/search-index?"+urllib.parse.urlencode(dict(q=q,forms="8-K",startdt=a,enddt=b,dateRange="custom")))
        h=j["hits"]["hits"];print(q,a,j["hits"]["total"],[ (x["_source"]["display_names"][0][:30],x["_source"].get("items"),x["_source"]["form"],x["_source"]["file_date"]) for x in h[:4]], sum("1.05" in (x["_source"].get("items") or []) for x in h));time.sleep(.3)
def debt():
    for n,c in {"아마존":1018724,"마이크로소프트":789019,"구글":1652044,"메타":1326801,"오라클":1341439,"코어위브":1769628}.items():
        g=J("https://data.sec.gov/api/xbrl/companyfacts/CIK%010d.json"%c)["facts"]["us-gaap"]
        for k in g:
            if re.fullmatch(r"(LongTermDebt.*|DebtInstrumentCarryingAmount|NotesPayable.*|DebtLongtermAndShorttermCombinedAmount|DebtCurrent|CommercialPaper|OtherLongTermDebt.*|OperatingLeaseLiability|FinanceLeaseLiability|LongTermNotesAndLoans|ShortTermBorrowings|InterestExpense.*|LongTermNotesPayable)",k):
                v=[x for x in g[k]["units"].get("USD",[]) if x["end"]>="2025-03" ];v={x["end"]:round(x["val"]/1e9,1) for x in v}
                if v: print(n,k,sorted(v.items())[-8:],min(x["end"] for x in g[k]["units"]["USD"]))
def chal():
    P=[]
    for p in range(1,9):
        try: b=J("https://www.challengergray.com/wp-json/wp/v2/posts?per_page=50&page=%d&_fields=id,date,slug,content&after=2023-05-15T00:00:00&search=job+cuts"%p)
        except Exception as e: print(repr(e));break
        P+=b
    for q in sorted({x["id"]:x for x in P}.values(),key=lambda x:x["date"]):
        t=re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",q["content"]["rendered"])))
        h=re.search(r"announced ([\d,]+) (?:job )?cuts in (\w+)",t)
        if not h: continue
        m=[x.strip()[:330] for x in re.split(r"(?<=[a-z\d%)])\. ",t) if re.search(r"Artificial Intelligence|artificial intelligence|\bAI\b",x) and re.search(r"\d{2,}",x) and re.search("cut|layoff|led to",x)]
        print("#",q["date"][:10],q["slug"][:60],h.group(1),h.group(2));[print("   ",x) for x in m[:7]]
def msrc():
    for i in ("2023-Jan","2024-Jan","2025-Jun","2025-Dec","2026-Mar","2026-Jun","2026-Sep","2026-Oct","2026-Nov","2026-Dec"):
        d=J("https://api.msrc.microsoft.com/cvrf/v3.0/cvrf/"+i,h={"Accept":"application/json"},t=120);V=d["Vulnerability"]
        tag=lambda x:next((n.get("Value") for n in x.get("Notes",[]) if n.get("Type")==7),None)
        c=collections.Counter("mar" if (tag(x) or "").lower() in("mariner","azure linux") else "chrome" if "Chromium" in (tag(x) or "") else "ms" for x in V)
        ms=[x for x in V if (tag(x) or "").lower() not in("mariner","azure linux") and "Chromium" not in (tag(x) or "")]
        ex=lambda L:[x["CVE"] for x in L if any("Exploited:Yes" in (t.get("Description",{}).get("Value") or "") for t in x["Threats"])]
        cr=sum(any(t["Type"]==3 and t.get("Description",{}).get("Value")=="Critical" for t in x["Threats"]) for x in ms)
        print(i,dict(c),"exploited",len(ex(V)),len(ex(ms)),"critical",cr,collections.Counter(tag(x) for x in ms).most_common(6),collections.Counter(n["Value"] for x in ms for n in x["Notes"] if n.get("Type")==8).most_common(4),flush=True)
def osv():
    for e in ("PyPI","npm"):
        b=get("https://osv-vulnerabilities.storage.googleapis.com/%s/all.zip"%e,t=600);z=zipfile.ZipFile(io.BytesIO(b));n=[x for x in z.namelist() if x.startswith("MAL-")];c=collections.Counter()
        for x in n: c[json.loads(z.read(x))["published"][:7]]+=1
        print(e,len(n),[v for v in sorted(c.items())[-30:]],flush=True)
def usa():
    U="https://api.usaspending.gov/api/v2/search/spending_over_time/"
    T=["A","B","C","D","IDV_A","IDV_B","IDV_B_A","IDV_B_B","IDV_B_C","IDV_C","IDV_D","IDV_E"]
    def q(f,g="month"): return J(U,data=json.dumps({"group":g,"filters":{"time_period":[{"start_date":"2017-10-01","end_date":"2026-12-22"}],"award_type_codes":T,**f}}).encode(),h={"Content-Type":"application/json"},t=120)["results"]
    r=q({"recipient_search_text":["PALANTIR"]});print([(a["time_period"]["fiscal_year"],a["time_period"]["month"],round(a["aggregated_amount"]/1e6)) for a in r])
    j=J("https://api.usaspending.gov/api/v2/search/spending_by_category/recipient/",data=json.dumps({"filters":{"time_period":[{"start_date":"2022-10-01","end_date":"2026-12-22"}],"award_type_codes":T,"recipient_search_text":["PALANTIR"]},"limit":20}).encode(),h={"Content-Type":"application/json"});print([(a["name"],round(a["amount"]/1e6)) for a in j["results"]])
    j=J("https://api.usaspending.gov/api/v2/search/spending_by_award/",data=json.dumps({"filters":{"time_period":[{"start_date":"2026-07-01","end_date":"2026-09-30"}],"award_type_codes":["A","B","C","D"],"recipient_search_text":["PALANTIR"]},"fields":["Award ID","Recipient Name","Award Amount","Awarding Agency","Description"],"limit":8,"sort":"Award Amount"}).encode(),h={"Content-Type":"application/json"});print([(a["Recipient Name"],round(a["Award Amount"]/1e6),a["Awarding Agency"],(a["Description"] or "")[:80]) for a in j["results"]])
def arxiv():
    for a,b in (("202311","202312"),("202511","202512"),("202611","202612")):
        t=get("https://export.arxiv.org/api/query?max_results=1&search_query="+urllib.parse.quote("cat:cs.AI AND submittedDate:[%s010000 TO %s010000]"%(a,b),safe=":")).decode();print(a,re.findall(r"totalResults[^>]*>(\d+)",t));time.sleep(3)
def sec2():
    c=collections.Counter()
    for a,b in (("2024-01-01","2024-03-31"),("2026-10-01","2026-12-22")):
        n=0;S=set()
        while True:
            j=J("https://efts.sec.gov/LATEST/search-index?"+urllib.parse.urlencode({"q":"cybersecurity incident","forms":"8-K","startdt":a,"enddt":b,"dateRange":"custom","from":n}));h=j["hits"]["hits"]
            for x in h:
                if "1.05" in (x["_source"].get("items") or []): S.add((x["_source"]["file_date"],x["_source"]["form"],x["_source"]["display_names"][0][:30]))
            n+=len(h)
            if not h or n>=min(j["hits"]["total"]["value"],1500): break
            time.sleep(.15)
        print(a,j["hits"]["total"],n,len(S),sorted(S))
globals()[sys.argv[1]]()
