import sys,os,io,re,json,zipfile
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from update import get
BR={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140 Safari/537.36","Accept":"*/*"}
def t(n,u,k=900,tail=300):
    try:
        b=get(u,headers=BR,tries=1);print("=====",n,len(b));
        if b[:2]==b"PK":
            import openpyxl
            w=openpyxl.load_workbook(io.BytesIO(b),read_only=True,data_only=True)
            for s in w: 
                rows=list(s.iter_rows(max_row=5,max_col=12,values_only=True));print(s.title,s.max_row,s.max_column);[print("  ",r) for r in rows]
        else:
            x=b.decode("utf-8","replace");print(x[:k]);print("...",x[-tail:])
    except Exception as e: print("=====",n,"실패",e)
t("npm","https://api.npmjs.org/downloads/range/2025-01-01:2025-01-03/openai")
t("npm codex","https://api.npmjs.org/downloads/range/2025-04-01:2025-04-10/@openai/codex")
t("epoch rev","https://epoch.ai/data/ai_companies_revenue_reports.csv",1500,800)
t("epoch usage","https://epoch.ai/data/ai_companies_usage_reports.csv",1500,800)
t("epoch staff","https://epoch.ai/data/ai_companies_staff_reports.csv",600)
t("epoch dc tl","https://epoch.ai/data/data_centers/data_center_timelines.csv",1800,600)
t("epoch dc","https://epoch.ai/data/data_centers/data_centers.csv",1200)
t("epoch chip","https://epoch.ai/data/ai_chip_sales_chip_types.csv",800)
t("epoch chips page","https://epoch.ai/data/ai-chip-sales",10,10)
t("btos","https://www.census.gov/hfp/btos/downloads/National.xlsx")
t("btos size","https://www.census.gov/hfp/btos/downloads/Employment%20Size%20Class.xlsx")
t("btos sector","https://www.census.gov/hfp/btos/downloads/Sector.xlsx")
t("eia","https://www.eia.gov/electricity/data/eia861m/xls/sales_revenue.xlsx")
t("stackex","https://api.stackexchange.com/2.3/questions?site=stackoverflow&filter=total&fromdate=1722470400&todate=1725148800")
t("bls","https://api.bls.gov/publicAPI/v1/timeseries/data/CES6054150001",400)
t("fred","https://fred.stlouisfed.org/graph/fredgraph.csv?id=GDP",200)
t("ramp","https://ramp.com/data/ai-index",10,10)
for r in ("ai-tracker","job_postings_tracker"):
    try: print(r,[x["path"] for x in json.loads(get("https://api.github.com/repos/hiring-lab/%s/git/trees/HEAD?recursive=1"%r))["tree"] if "US" in x["path"] or r=="ai-tracker"][:40])
    except Exception as e: print(r,e)
for u in ("https://epoch.ai/data/ai-chip-sales","https://ramp.com/data/ai-index","https://epoch.ai/data"):
    try: print(u,sorted(set(re.findall(r"[^\"'\s\\]+\.(?:csv|zip|json)",get(u,headers=BR,tries=1).decode("utf-8","replace"))))[:60])
    except Exception as e: print(u,e)
