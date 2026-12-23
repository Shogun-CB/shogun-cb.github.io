import re,os,json,sys,urllib.request,urllib.parse,concurrent.futures as cf,io,zipfile
sys.path.insert(0,"probe")
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140 Safari/537.36"
def get(u,data=None,h=None,t=90):
    x=urllib.request.urlopen(urllib.request.Request(u,data=data,headers={"User-Agent":UA,**(h or {})}),timeout=t);return x.read()
def w(n,s): open("probe/out/"+n,"w").write(s)
def a():
    s=get("https://tradedata.go.kr/cts/index.do").decode("utf-8","replace")
    m=re.findall(r'[^\n]*(?:잠정|10일)[^\n]*',s); w("td_index.txt","\n".join(m[:200])+"\n----\n"+"\n".join(sorted(set(re.findall(r'[\w/]+\.do[^"\'\s]*',s)))))
def b():
    s=get("https://www.seaj.or.jp/statistics/").decode("utf-8","replace"); t=re.sub(r"<script.*?</script>|<[^>]+>"," ",s,flags=re.S); w("seaj_text.txt",re.sub(r"\s+"," ",t)[:8000])
    s=get("https://www.jeita.or.jp/japanese/stat/electronic/2026/index.htm");t=s.decode("shift_jis","replace") if b"shift" in s[:2000].lower() else s.decode("utf-8","replace");w("jeita_text.txt",re.sub(r"\s+"," ",re.sub(r"<[^>]+>"," ",t))[:5000]+"\n".join(re.findall(r'href="([^"]+)"',t)))
def c():
    import openpyxl
    u="https://thedocs.worldbank.org/en/doc/74e8be41ceb20fa0da750cda2f6b9e4e-0050012026/related/CMO-Historical-Data-Monthly.xlsx"
    ws=openpyxl.load_workbook(io.BytesIO(get(u)),data_only=True,read_only=True)["Monthly Prices"];r=[list(x) for x in ws.iter_rows(values_only=True)]
    hi=[i for i,x in enumerate(r) if any("Copper" in str(c) for c in x)];ci=[str(c) for c in r[hi[0]]].index(next(str(c) for c in r[hi[0]] if "Copper" in str(c)))
    w("pink.json",json.dumps([(x[0],x[ci]) for x in r[hi[0]:hi[0]+4]+r[-6:]]))
def d():
    import openpyxl
    out=[]
    for u in("xls/december_generator2026.xlsx","xls/november_generator2026.xlsx","archive/xls/december_generator2022.xlsx","archive/xls/january_generator2018.xlsx"):
        try:
            raw=get("https://www.eia.gov/electricity/data/eia860m/"+u,t=200)
            wb=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True);out.append(u+" %d %s"%(len(raw),wb.sheetnames))
            ws=wb["Planned"]
            for i,x in enumerate(ws.iter_rows(values_only=True)):
                if i<5: out.append(str(x))
        except Exception as e: out.append(u+" ERR "+repr(e)[:200])
    w("eia860.txt","\n".join(out))
def e():
    out=[]
    for u in ("https://web02.mof.gov.tw/njswww/WebMain.aspx?sys=100&funid=defjsptgl","https://web02.mof.gov.tw/njswww/webMain.aspx?sys=220&funid=i8301","https://portal.sw.nat.gov.tw/APGA/GA30E","https://service.mof.gov.tw/public/Data/statistic/trade/news/","https://www.mof.gov.tw/singlehtml/384fb3077bb349ea973e7fc6f13b6974?cntId=1"):
        try: s=get(u).decode("utf-8","replace");out.append("== %s %d\n%s"%(u,len(s),s[:1500]))
        except Exception as x: out.append("== %s ERR %r"%(u,x))
    w("tw.txt","\n".join(out))
def f():
    out=[]
    for u in ("https://www.customs.go.kr/kcs/na/ntt/selectNttList.do?mi=2891&bbsId=1362","https://www.korea.kr/briefing/pressReleaseList.do?srchKeyword="+urllib.parse.quote("수출입 현황")+"&srchCompanyCode=A00036","https://www.korea.kr/rss/dept_customs.xml","https://eiec.kdi.re.kr/policy/materialList.do?pg=&pp=20&topic=O"):
        try: s=get(u).decode("utf-8","replace");out.append("== %s %d\n%s"%(u,len(s),"\n".join(re.findall(r'[^\n]*수출입[^\n]*',s)[:30])))
        except Exception as x: out.append("== %s ERR %r"%(u,x))
    w("kcs.txt","\n".join(out))
def g():
    # 회사 공시 태그
    C={"MU":723125,"NVDA":1045810,"AMD":2488,"INTC":50863,"AVGO":1730168,"QCOM":804328,"SNDK":2023554,"AMZN":1018724,"CRWV":1769628,"MSFT":789019,"GOOGL":1652044,"META":1326801,"ORCL":1341439}
    out={}
    for n,cik in C.items():
        try:
            j=json.loads(get("https://data.sec.gov/api/xbrl/companyfacts/CIK%010d.json"%cik,h={"User-Agent":"Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"}))["facts"]["us-gaap"]
            out[n]={t:[(x.get("start"),x["end"],x["val"],x["form"]) for x in j[t]["units"]["USD"][-4:]]+[len(j[t]["units"]["USD"]),j[t]["units"]["USD"][0]["end"]] for t in ("InventoryNet","CostOfRevenue","CostOfGoodsAndServicesSold","CostOfGoodsSold","RevenueRemainingPerformanceObligation","Depreciation","DepreciationDepletionAndAmortization","NetCashProvidedByUsedInOperatingActivities","ContractualObligation","LongTermPurchaseCommitmentAmount","LesseeOperatingLeaseLeaseNotYetCommencedAmount") if t in j}
        except Exception as x: out[n]=repr(x)
    w("sec.json",json.dumps(out,indent=0))
for x in (a,b,c,d,e,f,g):
    try: x();print(x.__name__,"ok")
    except Exception as y: print(x.__name__,repr(y)[:300])
