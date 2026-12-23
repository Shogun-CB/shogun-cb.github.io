import urllib.request,urllib.parse,re,json,sys,io,zipfile
UA={"User-Agent":"Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"}
def g(u,data=None,h={},t=60):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers={**UA,**h}),timeout=t);b=r.read();print("##",r.status,len(b),r.headers.get("content-type"),r.url);return b
    except Exception as e: print("## 실패",u,type(e).__name__,str(e)[:200],(e.read()[:200] if hasattr(e,'read') else ''));return b""
import time
for i in ("000040172368",):
    z=zipfile.ZipFile(io.BytesIO(g(f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={i}&fileKind=0")))
    print(z.namelist());print(re.findall(r'<sheet [^>]+>',z.read("xl/workbook.xml").decode()))
    ss=[re.sub("<[^>]+>","",q) for q in re.findall(r"<si>(.*?)</si>",z.read("xl/sharedStrings.xml").decode(),re.S)]
    print([q for q in ss if re.search("集積|半導体|メモリ|ロジック|アナログ|マイコン|ＣＣＤ|電子部品|製造装置|IC|ＩＣ",q)])
    for f in [n for n in z.namelist() if "worksheets/sheet" in n]:
        x=z.read(f).decode();rows=re.findall(r"<row[^>]*>(.*?)</row>",x,re.S);print(f,len(rows))
        def row(r): return [(c,ss[int(v)] if 't="s"' in a else v) for c,a,v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*)>.*?<v>(.*?)</v>',r,re.S)]
        for r in rows[:4]: print(row(r)[:9],row(r)[-2:])
        for r in rows:
            q=row(r)
            if any(re.search("集積|半導体",str(v)) for c,v in q[:4]): print(q[:6],q[-2:])
b=g("https://www.e-stat.go.jp/terms-of-use").decode("utf-8","replace");t=re.sub(r"\s+"," ",re.sub("<script.*?</script>|<[^>]+>"," ",b,flags=re.S));i=t.find("商用");print(t[i-600:i+300])
j=json.loads(g("https://data.gov.sg/api/action/datastore_search?resource_id=d_52926e784b63ebccae2a9819568b2f0e&limit=60"))["result"];print([f["id"] for f in j["fields"]][:4],[f["id"] for f in j["fields"]][-2:]);
for r in j["records"]:
    print(r["DataSeries"],[r[f["id"]] for f in j["fields"][1:5]])
b=g("https://www.stats.gov.cn/sj/zxfb/index_66.html").decode("utf-8","replace");print(re.findall(r'title=.([^"\']+)',b)[-5:],re.findall(r"20\d\d-\d\d-\d\d",b)[-2:])
for u in ("202603/t20260316_1962782","202605/t20260518_1963731","202403/t20240322_1948129"):
    x=re.sub(r"\s+"," ",re.sub("<[^>]+>"," ",g(f"https://www.stats.gov.cn/sj/zxfb/{u}.html").decode("utf-8","replace")));i=x.find("集成电路（");print(x[i-120:i+90])
