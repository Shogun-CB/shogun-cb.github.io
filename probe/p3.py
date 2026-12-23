import re,json,io,urllib.request,urllib.parse
UA="Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"
def get(u,data=None,h=None,t=120): return urllib.request.urlopen(urllib.request.Request(u,data=data,headers={"User-Agent":UA,**(h or {})}),timeout=t).read()
def w(n,s): open("probe/out/"+n,"w").write(s)
def d():
    import openpyxl
    out=[]
    for u in("xls/december_generator2026.xlsx","xls/november_generator2026.xlsx","archive/xls/october_generator2026.xlsx","archive/xls/december_generator2022.xlsx","archive/xls/january_generator2018.xlsx"):
        try:
            raw=get("https://www.eia.gov/electricity/data/eia860m/"+u)
            wb=openpyxl.load_workbook(io.BytesIO(raw),read_only=True,data_only=True);out.append(u+" %d %s"%(len(raw),wb.sheetnames))
            for i,x in enumerate(wb["Planned"].iter_rows(values_only=True)):
                if i<5: out.append(str(x))
        except Exception as e: out.append(u+" ERR "+repr(e)[:200])
    w("eia860.txt","\n".join(out))
def a():
    H={"Content-Type":"application/x-www-form-urlencoded; charset=UTF-8","Referer":"https://tradedata.go.kr/cts/index.do"}
    s=get("https://tradedata.go.kr/cts/hmpg/openETS0100173Q.do",b"menuId=ETS_MNK_10500000",H).decode("utf-8","replace")
    w("td173.html",s[:200000])
def c():
    s=get("https://eiec.kdi.re.kr/policy/materialView.do?num=291724").decode("utf-8","replace");w("eiec.txt",re.sub(r"\s+"," ",re.sub(r"<script.*?</script>|<[^>]+>"," ",s,flags=re.S))[:3000]+"\n"+"\n".join(re.findall(r'href="([^"]*(?:down|file|callDown)[^"]*)"',s)))
for x in (d,a,c):
    try: x();print(x.__name__,"ok")
    except Exception as y: print(x.__name__,repr(y)[:300])
