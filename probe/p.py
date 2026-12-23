import urllib.request,urllib.parse,re,json,sys,io,zipfile
UA={"User-Agent":"Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"}
def g(u,data=None,h={},t=60):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers={**UA,**h}),timeout=t);b=r.read();print("##",r.status,len(b),r.headers.get("content-type"),r.url);return b
    except Exception as e: print("## 실패",u,type(e).__name__,str(e)[:200],(e.read()[:200] if hasattr(e,'read') else ''));return b""

import csv,collections
b=g("https://service.moea.gov.tw/EE520/opendata/d.csv");t=b.decode("utf-8-sig","replace")
R=list(csv.reader(io.StringIO(t)));print(R[:3],R[-2:],len(R))
C=collections.Counter((r[0],r[1],r[2]) for r in R[1:] if len(r)>3 and re.search("積體|半導體|電子零組件|電腦|印刷電路|記憶",r[2]));print(C)
for k in C:
    if "積體" in k[2] or "半導體" in k[2]:
        q=[r for r in R if tuple(r[:3])==k];print(k,q[0],q[-3:])
t=g("https://storage.dosm.gov.my/ipi/ipi_5d.csv").decode();print(sorted({l.split(",")[2] for l in t.split("\n")[1:] if l.count(",")==3 and l.split(",")[2].startswith("26")}))
for i in ("26111","26112","26113","26120","26104","26101","26109","26103"): print([l for l in t.split("\n") if l.startswith("abs,") and f",{i}," in l][-3:])
b=g("https://www.stats.gov.cn/sj/zxfb/202612/t20261215_1966083.html").decode("utf-8","replace");x=re.sub(r"\s+"," ",re.sub("<[^>]+>"," ",b))
i=x.find("集成电路");print(x[i-200:i+200]); print([x[m.start()-60:m.end()+80] for m in re.finditer("版权",x)])
b=g("https://www.stats.gov.cn/wzgl/202302/t20230217_1912857.html").decode("utf-8","replace");print(re.sub(r"\s+"," ",re.sub("<script.*?</script>|<[^>]+>"," ",b,flags=re.S))[:2500])
b=g("https://www.e-stat.go.jp/stat-search/files?toukei=00550300").decode("utf-8","replace");print([ (h,re.sub("<[^>]+>|\s+"," ",a)[:80]) for h,a in re.findall(r'<a[^>]+href="([^"]*stat-search/files[^"]*)"[^>]*>(.*?)</a>',b,re.S)][:60])
b=g("https://data.gov.sg/api/action/datastore_search?resource_id=d_1542bea404763e82c30a61fad0368834&limit=2");print(b[:300])
b=g("https://data.gov.sg/collections/60/view").decode("utf-8","replace");print(set(re.findall(r'd_[0-9a-f]{32}',b)), re.findall(r"Index Of Industrial[^\"<\\]{0,120}",b)[:20])
b=g("https://api-production.data.gov.sg/v2/public/api/datasets?page=1&query=index%20of%20industrial%20production");print(b[:1500])
