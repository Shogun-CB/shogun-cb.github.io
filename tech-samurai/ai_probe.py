import sys,os,io,re,json,csv,collections
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from update import get
BR={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140 Safari/537.36","Accept":"*/*"}
def T(n,f):
    try: print("=====",n); f()
    except Exception as e: print("실패",repr(e)[:300])
def C(u): return list(csv.DictReader(io.StringIO(get(u,headers=BR,tries=1).decode("utf-8-sig"))))
def ramp():
    h=get("https://ramp.com/data/ai-index",headers=BR,tries=1).decode("utf-8","replace").replace('\\"','"')
    for k in ("2023-01","2024-06","Jan 2023","adoption_rate","\"date\"","2026-11-01","csv","/api/"):
        i=[m.start() for m in re.finditer(re.escape(k),h)];print(k,len(i),[h[max(0,j-150):j+250] for j in i[:2]])
T("ramp",ramp)
def fred():
    for u,h in (("https://fred.stlouisfed.org/graph/fredgraph.csv?id=RAMPAIALL",None),("https://fred.stlouisfed.org/data/RAMPAIALL",None),("https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=RAMPAIALL",None)):
        try: x=get(u,headers=h,tries=1,timeout=25).decode("utf-8","replace");print(u,len(x),x[:200],x[-300:])
        except Exception as e: print(u,repr(e)[:150])
T("fred",fred)
def eia():
    for h in (None,{"User-Agent":"curl/8.5.0"}):
        try: print(len(get("https://www.eia.gov/electricity/data/eia861m/xls/sales_revenue.xlsx",headers=h,tries=1)))
        except Exception as e: print(repr(e)[:150])
T("eia",eia)
def chips():
    r=C("https://epoch.ai/data/ai_chip_sales_timelines_by_chip.csv");print(len(r),r[0],r[-1]);print(collections.Counter(x.get("Chip manufacturer") or x.get("Designer") for x in r))
    print([ (x.get("Name"),x.get("Start date"),x.get("End date")) for x in r[::max(1,len(r)//25)]])
    r=C("https://epoch.ai/data/ai_chip_sales_organizations.csv");print(r[:3])
T("chips",chips)
def usage():
    for x in C("https://epoch.ai/data/ai_companies_usage_reports.csv"): print([x[k] for k in ("Company","Product","Active users","Active users time period","Date","Confidence","Exclude from graph view")])
T("usage",usage)
def rev():
    for x in C("https://epoch.ai/data/ai_companies_revenue_reports.csv"): print([x[k][:30] for k in ("Company","Date","Annualized revenue (USD)","Annualized revenue type","Scope","Period type","Confidence","Graph note")])
T("rev",rev)
def staff():
    for x in C("https://epoch.ai/data/ai_companies_staff_reports.csv"): print([x[k][:30] for k in ("Company","Staff count","Date","Type","Division name","Confidence","Exclude from graph view")])
T("staff",staff)
def dc():
    r=C("https://epoch.ai/data/data_centers/data_center_timelines.csv");s=collections.defaultdict(list)
    for x in r:
        if x["Power (MW)"]: s[x["Data center"]].append((x["Date"],float(x["Power (MW)"])))
    ds=sorted({d for v in s.values() for d,_ in v});print(len(s),ds[0],ds[-1])
    for m in ["%d-%02d-28"%(y,m) for y in range(2022,2030) for m in (3,6,9,12)]:
        print(m,round(sum(max([(d,p) for d,p in v if d<=m],default=("",0))[1] for v in s.values())),end=" | ")
    o=C("https://epoch.ai/data/data_centers/data_centers.csv");print(collections.Counter(x["Owner"] for x in o))
T("dc",dc)
def old():
    import openpyxl
    for u in ("AI%20Core%20Questions","Employment%20Size%20Class"):
        w=openpyxl.load_workbook(io.BytesIO(get("https://www.census.gov/hfp/btos/downloads/%s.xlsx"%u,headers=BR)),read_only=True,data_only=True)
        for s in w:
            r=list(s.iter_rows(values_only=True));print(u,s.title,len(r),[str(c)[:20] for c in r[0][:7]],sorted({str(q[0]) for q in r})[:60])
            if s.title=="Data Dictionary":[print(q[:3]) for q in r]
T("old",old)
def npm():
    for p in ("openai","@anthropic-ai/sdk","@anthropic-ai/claude-code","@openai/codex","@google/gemini-cli","@google/genai","ai","@modelcontextprotocol/sdk","opencode-ai","@github/copilot"):
        c=collections.Counter()
        for a,b in (("2023-01-01","2024-06-30"),("2024-07-01","2025-12-31"),("2026-01-01","2026-12-22")):
            try:
                for d in json.loads(get("https://api.npmjs.org/downloads/range/%s:%s/%s"%(a,b,p),tries=1))["downloads"]: c[d["day"][:7]]+=d["downloads"]
            except Exception as e: print(p,a,repr(e)[:100])
        print(p,[round(c[k]/1e6,2) for k in sorted(c)])
T("npm",npm)
