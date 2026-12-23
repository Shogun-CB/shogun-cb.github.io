import urllib.request,urllib.parse,re,json,sys,io,zipfile
UA={"User-Agent":"Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"}
def g(u,data=None,h={},t=60):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers={**UA,**h}),timeout=t);b=r.read();print("##",r.status,len(b),r.headers.get("content-type"),r.url);return b
    except Exception as e: print("## 실패",u,type(e).__name__,str(e)[:200],(e.read()[:200] if hasattr(e,'read') else ''));return b""
import time,builtins
b=g("https://www.e-stat.go.jp/stat-search/files?toukei=00550300&tstat=000001022877&page=1").decode("utf-8","replace")
A=[(h.replace("&amp;","&"),re.sub(r"<[^>]+>|\s+"," ",a).strip()[:110]) for h,a in re.findall(r'<a[^>]+href="([^"]*)"[^>]*>(.*?)</a>',b,re.S)]
print([a for a in A if "tclass" in a[0] or "file-download" in a[0]][:60])
seen=set()
for h,a in A:
    if "tclass" in h and h not in seen and re.search("2020|令和2|月次|品目|時系列",a) and len(seen)<6:
        seen.add(h);c=g(urllib.parse.urljoin("https://www.e-stat.go.jp",h)).decode("utf-8","replace")
        t=re.sub(r"\s+"," ",re.sub(r"<script.*?</script>|<[^>]+>"," ",c,flags=re.S));i=t.find("品目別");print(a,t[i-300:i+900])
        print([(x.replace("&amp;","&"),re.sub(r"<[^>]+>|\s+"," ",y).strip()[:80]) for x,y in re.findall(r'<a[^>]+href="([^"]*(?:tclass|file-download)[^"]*)"[^>]*>(.*?)</a>',c,re.S)][:50])
pr=builtins.print; hit=[];bad=0
builtins.print=lambda *a,**k:None
for n in range(1,564):
    b=g(f"https://api-production.data.gov.sg/v2/public/api/datasets?page={n}",t=20)
    if not b: bad+=1; time.sleep(6); b=g(f"https://api-production.data.gov.sg/v2/public/api/datasets?page={n}",t=20)
    if not b: continue
    for q in json.loads(b)["data"]["datasets"]:
        if re.search("industrial production|semiconductor",q["name"],re.I): hit.append((q["datasetId"],q["name"],q["lastUpdatedAt"][:10]))
    time.sleep(.15)
builtins.print=pr
print("실패",bad); [print(h) for h in sorted(set(hit),key=lambda a:a[1])]
