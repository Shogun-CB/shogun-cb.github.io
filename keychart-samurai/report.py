"""딸깍리포트: 키차트사무라이의 지금 틀(template.html·key.js)을 그대로 써서 회사 하나짜리 HTML 파일을 만든다.
사이트 틀이 바뀌면 리포트도 같이 바뀐다. 차트 코드를 따로 베껴 두지 않는다.

  python3 report.py us:NET 나온파일.html              사이트에 있는 회사
  python3 report.py --dir 폴더 나온파일.html           사이트에 없는 회사
    폴더: data.json(사이트 data와 같은 모양, cos 하나) · story.js(PG['키']=…) · css.txt · pxs.js(주가, 없어도 됨)
    story.js 안에서 순서를 직접 정한다: A.root() A.moat() wallV(A,A.mch) capV(A) extV(A) callV(A) toneV(A)
"""
import base64
import json
import re
import sys
from pathlib import Path

H = Path(__file__).resolve().parent


def rep(t, a, b):
    if t.count(a) != 1:
        raise SystemExit(f"틀이 바뀜, 고칠 곳: {a[:80]} ({t.count(a)}번)")
    return t.replace(a, b)


def main(v):
    t = (H / "template.html").read_text(encoding="utf-8")
    css = pxs = ""
    if v[0] == "--dir":
        d = Path(v[1])
        D = json.loads((d / "data.json").read_text(encoding="utf-8"))
        story = (d / "story.js").read_text(encoding="utf-8")
        css = (d / "css.txt").read_text(encoding="utf-8") if (d / "css.txt").exists() else ""
        pxs = (d / "pxs.js").read_text(encoding="utf-8") if (d / "pxs.js").exists() else ""
        D["rep"] = 1
    else:
        D = json.loads(re.search(r'<script id="data"[^>]*>(.*?)</script>', (H / "index.html").read_text(encoding="utf-8"), re.S)[1])
        D["cos"] = [c for c in D["cos"] if c["k"] == v[0]]
        if not D["cos"]:
            raise SystemExit("사이트에 없는 회사: " + v[0])
        p = H / "story" / (v[0].replace(":", "-") + ".js")
        story = p.read_text(encoding="utf-8") if p.exists() else ""
    c, dj = D["cos"][0], json.dumps(D, ensure_ascii=False, separators=(",", ":"))
    im = {p.stem: p for p in (H / "img").glob("*.jpg")}
    use = {n for n in re.findall(r"[\w\-.]+", dj + story) if n in im}
    IMG = {n: "data:image/jpeg;base64," + base64.b64encode(im[n].read_bytes()).decode() for n in sorted(use)}
    t = re.sub(r"<title>.*?</title>", f"<title>{c['name']} 분석리포트</title>", t, count=1)
    t = re.sub(r'<a class="brand".*?</a>', '<span class="brand">분석리포트</span>', t, count=1, flags=re.S)
    t = re.sub(r'<nav class="nav">.*?</nav>\n?', "", t, count=1, flags=re.S)
    t = rep(t, "c?page(c):list();scrollTo(0,0)}", "page(c||D.cos[0]);scrollTo(0,0)}")
    t = t.replace("location.hash.slice(1).replace('-',':')", json.dumps(c["k"]))       # 파일로 열면 주소에 회사가 없음
    t = re.sub(r"</style>", lambda m: css + "\n</style>", t, count=1)
    t = re.sub(r"<link[^>]*(?:googleapis|gstatic)[^>]*>\n?", "", t)       # 글꼴은 fontfix 로 파일 안에 넣음
    if pxs:
        t, n = re.subn(r"PXS=\{\}", lambda m: "PXS=" + pxs, t, count=1)
        if n != 1:
            raise SystemExit("틀이 바뀜: PXS")
    if IMG:
        t = rep(t, "const PG={};", "const PG={},IMG=" + json.dumps(IMG) + ";new MutationObserver(()=>document.querySelectorAll('img,image').forEach(e=>{const a=e.tagName=='img'||e.tagName=='IMG'?'src':'href',m=/^img\\/(.+)\\.jpg$/.exec(e.getAttribute(a)||'');if(m&&IMG[m[1]])e.setAttribute(a,IMG[m[1]])})).observe(document.documentElement,{childList:true,subtree:true});")
    t = t.replace("__STORY__", story).replace("__KEY__", (H / "key.js").read_text(encoding="utf-8")).replace("__DATA__", dj.replace("</", "<\\/"))
    Path(v[-1]).write_text(t, encoding="utf-8")
    print(c["name"], len(t) // 1024, "KB, 사진", len(IMG))


main(sys.argv[1:])
