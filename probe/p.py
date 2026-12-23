import urllib.request,urllib.parse,re,json,sys,io,zipfile
UA={"User-Agent":"Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"}
def g(u,data=None,h={},t=60):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers={**UA,**h}),timeout=t);b=r.read();print("##",r.status,len(b),r.headers.get("content-type"),r.url);return b
    except Exception as e: print("## 실패",u,type(e).__name__,str(e)[:200],(e.read()[:200] if hasattr(e,'read') else ''));return b""
u="https://www.meti.go.jp/statistics/tyo/iip/b2020_result-2.html"
b=g(u);
for c in ("utf-8","cp932"):
    try: s=b.decode(c);break
    except: s=""
L=[urllib.parse.urljoin(u,x) for x in re.findall(r'href="([^"]+?(?:xlsx?|csv))"',s)];print(L)
for x in [l for l in L if re.search("h[so]m1j",l)]:
    z=g(x)
    if z:
        z=zipfile.ZipFile(io.BytesIO(z));print(z.namelist()[:20])
        ss=re.findall(r"<si>(.*?)</si>",z.read("xl/sharedStrings.xml").decode(),re.S);ss=[re.sub("<[^>]+>","",q) for q in ss]
        print([q for q in ss if re.search("集積|半導体|メモリ|ロジック|電子部品|デバイス",q)][:80]); print(ss[:30]); print(re.findall(r'<sheet [^>]+>',z.read("xl/workbook.xml").decode()))
b=g("https://tablebuilder.singstat.gov.sg/api/table/resourceid?keyword=industrial%20production&searchOption=all")
try:
    for r in json.loads(b)["Data"]["records"]: print(r.get("id"),r.get("title"),r.get("tableType"))
except Exception as e: print(e,b[:300])
b=g("https://open.dosm.gov.my/data-catalogue/ipi_5d").decode("utf-8","replace");print(set(re.findall(r'https://[^"\\ ]+?\.(?:csv|parquet)',b)))
for x in set(re.findall(r'https://[^"\\ ]+?\.csv',b)):
    c=g(x).decode("utf-8","replace").split("\n");print(c[:3],c[-3:]);
b=g("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sts_inpr_m?format=JSON&nace_r2=C261&s_adj=SCA&unit=I21&sinceTimePeriod=2026-01")
try:
    j=json.loads(b);G=j["dimension"]["geo"]["category"]["index"];T=j["dimension"]["time"]["category"]["index"];print(j["updated"],T)
    for k,i in sorted(G.items(),key=lambda a:a[1]): print(k,[j["value"].get(str(i*len(T)+q)) for q in range(len(T))])
except Exception as e: print(e,b[:300])
for u in ("https://service.moea.gov.tw/EE521/query/Query.aspx","https://service.moea.gov.tw/GA/common/Common.aspx","https://data.gov.tw/api/v2/rest/dataset?q=","https://nstatdb.dgbas.gov.tw/dgbasall/webMain.aspx?sys=210&funid=A046301010"):
    b=g(u).decode("utf-8","replace");print(re.sub(r"\s+"," ",re.sub("<script.*?</script>|<[^>]+>"," ",b,flags=re.S))[:1500]); print(re.findall(r'(?:href|src)="([^"]+)"',b)[:40])
b=g("https://data.stats.gov.cn/easyquery.htm?m=QueryData&dbcode=hgyd&rowcode=zb&colcode=sj&wds=%5B%5D&dfwds=%5B%7B%22wdcode%22%3A%22zb%22%2C%22valuecode%22%3A%22A0209%22%7D%5D&k1=1");print(b[:600])
g("https://www.stats.gov.cn/robots.txt"); print(g("https://data.stats.gov.cn/robots.txt")[:300])
