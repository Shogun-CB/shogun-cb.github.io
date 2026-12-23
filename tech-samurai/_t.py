import re,urllib.request,html
UA={"User-Agent":"Mozilla/5.0"}
def g(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=25);return r.status,r.read().decode("utf-8","replace")
    except Exception as e: return repr(e),""
for u in ["https://www.trendforce.com/robots.txt","https://www.trendforce.com/news/feed/","https://www.trendforce.com/news/category/memory/feed/","https://www.trendforce.com/news/tag/dram/","https://www.trendforce.com/news/wp-json/wp/v2/posts?search=wafers&per_page=20&_fields=date,link,title","https://www.trendforce.com/presscenter/rss"]:
    s,t=g(u); print("=====",u,s,len(t)); print(t[:900])
    for x in re.findall(r"<title>(.*?)</title>",t)[:12]: print(" -",html.unescape(x)[:140])
