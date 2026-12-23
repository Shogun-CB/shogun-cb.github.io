import urllib.request,urllib.parse,json,concurrent.futures as cf,re,os,time
UA="Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"
os.makedirs("probe/out",exist_ok=True)
def get(u,data=None,h=None,t=60):
    r=urllib.request.Request(u,data=data,headers={"User-Agent":UA,**(h or {})})
    x=urllib.request.urlopen(r,timeout=t);return x.read(),x.geturl()
def hs(code,kind="A",fr="202501",to="202611"):
    c="HS%d_SGN"%len(code)
    b=urllib.parse.urlencode({"priodKind":"MON","priodFr":fr,"priodTo":to,"statsBase":"acptDd","showPagingLine":"5000","sortColumn":"","sortOrder":"","tradeKind":"ETS_MNK_1020000"+kind,"ttwgTpcd":"1000","hsSgnGrpCol":c,"hsSgnWhrCol":c,"hsSgn":code}).encode()
    return get("https://tradedata.go.kr/cts/hmpg/retrieveTrade.do",b,{"Content-Type":"application/x-www-form-urlencoded; charset=UTF-8","X-Requested-With":"XMLHttpRequest","Referer":"https://tradedata.go.kr/cts/index.do"})
F="https://fred.stlouisfed.org/graph/fredgraph.csv?id="
U={ **{"fred_"+i:F+i for i in "PCU335311335311 PCU335313335313 WPU1174 PCU334413334413 PCU335921335921 PCU518210518210 A35SUO A35SNO A34KNO A34SNO IPG3344S IPG3341S CAPUTLG3344S PCOPPUSDM A679RC1Q027SBEA B935RC1Q027SBEA GDP IR21300 IR21320 TLPRVCONS".split()},
"eia860m":"https://www.eia.gov/electricity/data/eia860m/",
"cpuc":"https://www.cpuc.ca.gov/regulatory-services/licensing/transportation-licensing-and-analysis-branch/autonomous-vehicle-programs/quarterly-reporting",
"llmprices":"https://www.llm-prices.com/historical-v1.json",
"litellm":"https://api.github.com/repos/BerriAI/litellm/commits?path=model_prices_and_context_window.json&per_page=3",
"epochprice":"https://epoch.ai/data/llm-inference-price-trends",
"ormodels":"https://openrouter.ai/api/v1/models",
"eurostat":"https://ec.europa.eu/eurostat/api/comext/dissemination/sdmx/2.1/data/DS-045409/M.NL.KR+TW+CN+US+JP.848620.2.VALUE_IN_EUROS?format=SDMX-CSV&startPeriod=2026-01",
"censusapi":"https://api.census.gov/data/timeseries/intltrade/imports/hs?get=GEN_VAL_MO,CTY_CODE,CTY_NAME&COMM_LVL=HS6&I_COMMODITY=847150&time=2026-10",
"censuszip":"https://www.census.gov/trade/downloads/2026/Merch/im_m/IMDB2610.ZIP",
"pink":"https://www.worldbank.org/en/research/commodity-markets",
"meti":"https://www.meti.go.jp/statistics/tyo/seidou/result/ichiran/08_seidou.html",
"meti_sokuho":"https://www.meti.go.jp/statistics/tyo/seidou/index.html",
"seaj":"https://www.seaj.or.jp/statistics/",
"jeita":"https://www.jeita.or.jp/japanese/stat/electronic/2026/index.htm",
"mops":"https://mopsov.twse.com.tw/nas/t21/sii/t21sc03_115_11_0.html",
"twsemi":"https://openapi.twse.com.tw/v1/opendata/t187ap05_L",
"twcustoms":"https://web02.mof.gov.tw/njswww/WebMain.aspx?sys=100&funid=defjsptgl",
"twmoea":"https://dmz26.moea.gov.tw/GA/visualize/VisDashboard.aspx?d=1",
"nbs":"https://data.stats.gov.cn/english/easyquery.htm?cn=A01",
"twtrend":"https://insights.trendforce.com/feed",
"nvda":"https://data.sec.gov/api/xbrl/companyfacts/CIK0001045810.json",
"msft":"https://data.sec.gov/api/xbrl/companyfacts/CIK0000789019.json",
"meta":"https://data.sec.gov/api/xbrl/companyfacts/CIK0001326801.json",
"googl":"https://data.sec.gov/api/xbrl/companyfacts/CIK0001652044.json",
"amzn":"https://data.sec.gov/api/xbrl/companyfacts/CIK0001018724.json",
"orcl":"https://data.sec.gov/api/xbrl/companyfacts/CIK0001341439.json",
}
def run(k,u):
    for i in range(2):
        try:
            b,g=get(u)
            s=b.decode("utf-8","replace")
            if k in("nvda","msft","meta","googl","amzn","orcl"):
                j=json.loads(b);o=[]
                for ns,d in j["facts"].items():
                    for t,v in d.items():
                        if re.search("Commit|Obligat|NotYetCommenc|Inventory|Purchase|Depreciation|NetCashProvidedByUsedInOperating|CustomerDeposit|ContractWithCustomerLiab",t):
                            for un,a in v["units"].items(): o.append("%s:%s %s %s"%(ns,t,un,[(x["end"],x["val"],x["form"]) for x in a[-2:]]))
                s="\n".join(o)
            elif k.startswith("fred_"): s=s[:60]+"\n...\n"+s[-160:]
            elif k.startswith("censuszip"): s="len %d"%len(b)
            elif k in("cpuc","eia860m","seaj","meti","jeita","pink"): s="\n".join(re.findall(r'href="([^"]+)"',s))[:60000]
            else: s=s[:20000]
            return k,"OK %d %s"%(len(b),g),s
        except Exception as e: err=repr(e)[:200];time.sleep(3)
    return k,"ERR "+err,""
HS=["8542321010","8542323000","8542321030","8542324000","848620","848640","848630","848690","854442","854460","850423","850422","850421","850434","741011","741021","853400","853224","850760","851762","854470","900110","847150","847180","847330","852351","854231","381800","903082","903141","848071","850239","841199"]
def runhs(c,kind):
    for i in range(3):
        try:
            b,_=hs(c,kind,"202510" if kind=="E" else "202506");j=json.loads(b)
            it=j["items"]
            if kind=="E": 
                it=[x for x in it if "2026.11" in str(x.get("priodTitle"))]
                return "hs_%s_E"%c,"OK",json.dumps([(x["cntyNm"].strip(),x.get("expUsdAmt"),x.get("expTtwg"),x.get("impUsdAmt")) for x in it],ensure_ascii=False)
            return "hs_%s_A"%c,"OK %s"%list(it[0]),json.dumps([(x["priodTitle"],x.get("expUsdAmt"),x.get("expTtwg"),x.get("impUsdAmt")) for x in it],ensure_ascii=False)
        except Exception as e: err=repr(e)[:200];time.sleep(4)
    return "hs_%s_%s"%(c,kind),"ERR "+err,""
sm=[]
with cf.ThreadPoolExecutor(8) as ex, cf.ThreadPoolExecutor(2) as e2:
    fs=[ex.submit(run,k,u) for k,u in U.items()]+[e2.submit(runhs,c,"A") for c in HS]+[e2.submit(runhs,c,"E") for c in ("8542323000","848620","850423")]
    for f in fs:
        k,st,s=f.result();sm.append(k+"\t"+st)
        if s:open("probe/out/%s.txt"%k,"w").write(s)
open("probe/out/_summary.txt","w").write("\n".join(sm));print("\n".join(sm))
