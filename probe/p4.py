import re,json,urllib.request,urllib.parse
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36"
H={"User-Agent":UA,"Content-Type":"application/x-www-form-urlencoded; charset=UTF-8","X-Requested-With":"XMLHttpRequest","Referer":"https://tradedata.go.kr/cts/index.do"}
def get(u,data=None): return urllib.request.urlopen(urllib.request.Request(u,data=data,headers=H if data else {"User-Agent":UA}),timeout=60).read().decode("utf-8","replace")
out=[]
s=get("https://tradedata.go.kr/cts/hmpg/openETS0100173Q.do",b"menuId=ETS_MNK_10500000")
js=re.findall(r'src="([^"]+\.js[^"]*)"',s);out.append(str(js))
for j in js+["/cts/js/hmpg/ETS0100173Q.js","/cts/js/ets/hmpg/ETS0100173Q.js","/js/hmpg/ETS0100173Q.js"]:
    if "173" in j or "ETS01" in j:
        try:
            t=get("https://tradedata.go.kr"+(j if j.startswith("/") else "/"+j));out.append("== "+j+" %d"%len(t));out.append(t[:30000])
        except Exception as e: out.append("== %s %r"%(j,e))
i=get("https://tradedata.go.kr/cts/index.do")
for m in re.finditer(r"f_retrieveTradePprc|Pprc|173Q",i): out.append(i[max(0,m.start()-300):m.start()+900].replace("\t",""))
out.append(str(re.findall(r'src="([^"]+\.js[^"]*)"',i)))
open("probe/out/td.txt","w").write("\n".join(out))
