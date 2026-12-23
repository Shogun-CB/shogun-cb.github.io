import urllib.request,urllib.parse,re,json,sys,io,zipfile
UA={"User-Agent":"Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"}
def g(u,data=None,h={},t=60):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers={**UA,**h}),timeout=t);b=r.read();print("##",r.status,len(b),r.headers.get("content-type"),r.url);return b
    except Exception as e: print("## 실패",u,type(e).__name__,str(e)[:200],(e.read()[:200] if hasattr(e,'read') else ''));return b""
sys.path.insert(0,"tech-samurai");import world as W,html
t=W.get("https://www.e-stat.go.jp/stat-search/files?page=1&toukei=00550300&tstat=000001022877&cycle=0&tclass1=000001205860&layout=datalist&tclass2val=0").decode()
L={re.sub(r"<[^>]+>|\s","",b):re.search(r"stat_infid=(\d+)",h)[1] for h,b in re.findall(r'<a[^>]+href="([^"]*stat_infid=[^"]+)"[^>]*>(.*?)</a>',t,re.S)}
for k,pat in (("品目別／月次／原指数","ＩＣ|集積"),("業種別／月次／原指数","電子|集積|半導体|デバイス")):
    z=zipfile.ZipFile(io.BytesIO(g("https://www.e-stat.go.jp/stat-search/file-download?statInfId=%s&fileKind=0"%L[k])))
    ss=[html.unescape("".join(re.findall(r"<t[^>]*>(.*?)</t>",re.sub(r"<rPh.*?</rPh>","",q,flags=re.S),re.S))) for q in re.findall(r"<si>(.*?)</si>",z.read("xl/sharedStrings.xml").decode(),re.S)]
    for f in sorted(n for n in z.namelist() if "worksheets/sheet" in n and n.endswith("xml")):
        for r in W.sheet(z,ss,f):
            if "項目：" in str(r.get("A")): print(f,r["A"])
            if re.search(pat,str(r.get("B",""))): print("  ",r.get("A"),r["B"],r.get("C"),list(r.values())[-14:])
