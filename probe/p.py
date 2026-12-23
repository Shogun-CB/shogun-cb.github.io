import urllib.request,urllib.parse,re,json,sys,io,zipfile
UA={"User-Agent":"Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"}
def g(u,data=None,h={},t=60):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers={**UA,**h}),timeout=t);b=r.read();print("##",r.status,len(b),r.headers.get("content-type"),r.url);return b
    except Exception as e: print("## 실패",u,type(e).__name__,str(e)[:200],(e.read()[:200] if hasattr(e,'read') else ''));return b""
import csv,collections,time
b=g("https://service.moea.gov.tw/EE520/opendata/d.csv");R=list(csv.reader(io.StringIO(b.decode("utf-8-sig"))))
print(collections.Counter(r[0] for r in R)); print([r[2:5] for r in R if r[1].strip()=="2611" and r[3]>="11401"])
for l in "abcefghijk": 
    b=g(f"https://service.moea.gov.tw/EE520/opendata/{l}.csv")
    if b: print(l,b.decode("utf-8-sig","replace")[:300])
b=g("https://www.e-stat.go.jp/stat-search/files?toukei=00550300").decode("utf-8","replace")
A=[(h,re.sub(r"<[^>]+>|\s+"," ",a)[:90]) for h,a in re.findall(r'<a[^>]+href="([^"]*)"[^>]*>(.*?)</a>',b,re.S)];print([a for a in A if "tstat" in a[0] or "指数" in a[1]][:40])
P={}
for n in range(1,40):
    u="https://www.stats.gov.cn/sj/zxfb/index%s.html"%("" if n==1 else "_%d"%(n-1))
    b=g(u)
    if not b: break
    t=b.decode("utf-8","replace")
    for h,a in re.findall(r'<a[^>]+href="([^"]+)"[^>]*title=.([^"\']*规模以上工业增加值[^"\']*)',t): P[urllib.parse.urljoin(u,h)]=a
    if n in(1,2): print(re.findall(r"createPageHTML\([^)]*\)|countPage[^;]*",t)[:3])
    time.sleep(.5)
print(len(P)); [print(k,v) for k,v in P.items()]
b=g("https://api-production.data.gov.sg/v2/public/api/collections/60/metadata");print(b[:600])
j=json.loads(g("https://api-production.data.gov.sg/v2/public/api/datasets?page=1"));print(j["data"].get("pages"),len(j["data"]["datasets"]))
