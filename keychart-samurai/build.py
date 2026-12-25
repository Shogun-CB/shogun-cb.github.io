"""키차트사무라이 — 회사 하나를 차트 세 장으로.

실적·사업부·수주·주가는 어닝사무라이가 이미 모아 사이트에 올려 둔 것을 그대로 읽는다(새로 긁지 않는다, 키 없음).
재고만 여기서 받는다: 미국 = SEC, 일본 = TDnet 결산단신 첨부 재무상태표(완제품).
회사 추가는 companies.json 에 한 줄.
"""
import calendar
import csv
import io
import json
import re
import sys
import time
import gzip
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).parent
ES = "https://cbturbomax.github.io/Earning-Samurai-Calendar/"
RAW = "https://raw.githubusercontent.com/CBturbomax/Earning-Samurai-Calendar/main/data/"
PEERS = {"jp:6630"}                     # 깊은 화면에서 비교하는 경쟁사
KST = timezone(timedelta(hours=9))


def get(url, binary=False):
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept-Encoding": "gzip"})
            with urllib.request.urlopen(req, timeout=90) as r:
                b = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    b = gzip.decompress(b)
                return b if binary else b.decode("utf-8")
        except Exception as e:                 # 없는 주소(404)는 바로 넘기고, 잠깐 막힌 것은 1분 반까지 기다린다
            if i == 4 or getattr(e, "code", 0) == 404:
                raise
            time.sleep((3, 10, 25, 50)[i])


def read_json(p, default):
    p = HERE / p
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else default


# ── 어닝사무라이 ────────────────────────────────────────────────
def lz_no(key, n):                       # 어닝사무라이 realtime/pack.py 의 lz_no 와 같은 셈
    h = 0
    for c in key:
        h = (h * 31 + ord(c)) % 65521
    return h % n


def load_es(keys):
    """어닝사무라이 페이지 속 자료. 통짜로 실린 판과 회사별 조각(data/co)으로 나뉜 판을 둘 다 읽는다."""
    t = get(ES)
    i = t.index(">", t.index('<script id="payload"')) + 1
    d = json.loads(t[i:t.index("</script>", i)])
    z = d.get("lz")
    if z:
        n = len(z["v"])
        for x in z["per"]:
            d[x] = {}
        for j in sorted({lz_no(k, n) for k in keys}):
            for k, o in json.loads(get(f"{ES}data/co/{j:02x}.json?v={z['v'][j]}")).items():
                for x, v in o.items():
                    d[x][k] = v
    if "rowz" in d:                      # 캘린더 줄: 칸별 배열로 접힌 것을 편다
        z, n = d["rowz"], len(d["rowz"]["ref"])
        cols = [None if c is None else [c["u"][x] for x in c["i"]] if isinstance(c, dict) else c for c in z["r"]]
        for j, c in zip(z["k"], z["co"]):
            cols[j] = [c[r] for r in z["ref"]]
        d["rows"] = [[c[r] for c in cols] for r in range(n)]
    return d


def load_px(keys):
    """{종목: [기준일, 종가, …, 52주 고점보다 몇 % 아래, …]}"""
    with ThreadPoolExecutor(6) as ex:
        parts = ex.map(lambda i: json.loads(get(f"{RAW}px_s{i}.json"))["px"], range(6))
    return {k: v for p in parts for k, v in p.items() if k in keys}


# ── 분기 ───────────────────────────────────────────────────────
def qn(label):
    m = re.fullmatch(r"([1-4])Q(\d\d)", label)
    return (int(m[2]) - 18) * 4 + int(m[1]) - 1 if m else None


def ql(n):
    return f"{n % 4 + 1}Q{18 + n // 4}"


def end_q(day):
    """결산 끝날 -> 그 석 달의 한가운데가 든 달력 분기."""
    d = date.fromisoformat(day) - timedelta(days=45)
    return qn(f"{(d.month - 1) // 3 + 1}Q{d.year % 100:02d}")


def line(pts, col, n):
    out = [None] * n
    for p in pts:
        i = qn(p[0])
        if i is not None and 0 <= i < n and len(p) > col:
            out[i] = p[col]
    return out


# ── 재고 ───────────────────────────────────────────────────────
def inv_us(cik):
    d = json.loads(get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik:010d}/us-gaap/InventoryNet.json"))
    got = {}
    for r in sorted(d["units"]["USD"], key=lambda r: r["filed"]):       # 나중에 낸 값이 이긴다
        q = end_q(r["end"])
        if q >= 0:
            got[ql(q)] = r["val"]
    return got


INV = re.compile(r"<ix:nonFraction\b([^>]*)>([\d,]+)</ix:nonFraction>", re.S)
INV_TAG = "jppfs_cor:MerchandiseAndFinishedGoods"


def inv_zip(blob):
    """결산단신 zip -> 완제품 재고(엔)·매출원가 누계. 연결이 먼저, 없으면 None."""
    z, inv, cost = zipfile.ZipFile(io.BytesIO(blob)), None, None
    for n in z.namelist():
        if "/Attachment/" not in n or not n.endswith("ixbrl.htm"):
            continue
        for attrs, num in INV.findall(z.read(n).decode("utf-8", "replace")):
            a = dict(re.findall(r'([\w:-]+)="([^"]*)"', attrs))
            val = int(num.replace(",", "")) * 10 ** int(a.get("scale") or 0)
            if a.get("name") == "jppfs_cor:CostOfSales" and re.fullmatch(r"(CurrentYear|CurrentYTD|Interim)Duration", a.get("contextRef", "")):
                cost = val
            if not inv and a.get("name") == INV_TAG and re.fullmatch(r"Current(Year|Quarter)Instant", a.get("contextRef", "")):
                end = re.search(r"-(\d{4}-\d\d-\d\d)-\d\d-\d{4}-\d\d-\d\d-ixbrl", n)
                if end:
                    inv = end[1], val
    return inv and (*inv, cost)


def inv_jp(book, codes):
    """TDnet 은 한 달쯤만 두므로 지난번에 본 날부터 오늘까지 목록을 훑어 새 결산단신만 연다."""
    today = datetime.now(KST).date()
    since = max(date.fromisoformat(book.get("seen", "2026-11-26")), today - timedelta(days=30))
    while since <= today:
        for page in range(1, 40):
            url = f"https://www.release.tdnet.info/inbs/I_list_{page:03d}_{since:%Y%m%d}.html"
            try:
                html = get(url)
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    break
                raise
            rows = re.findall(r"<tr>.*?</tr>", html, re.S)
            for r in rows:
                c = re.search(r'kjCode[^>]*>\s*(\w{4})', r)
                z = re.search(r'href="([^"]+\.zip)"', r)
                if c and z and c[1] in codes and "決算短信" in r:
                    got = inv_zip(get("https://www.release.tdnet.info/inbs/" + z[1], True))
                    if got:
                        book.setdefault("jp:" + c[1], {})[ql(end_q(got[0]))] = got[1]
                        if got[2]:
                            book.setdefault("cost_ytd", {}).setdefault("jp:" + c[1], {})[ql(end_q(got[0]))] = got[2]
                        print("재고 새로 받음", c[1], got)
            if f"I_list_{page + 1:03d}_" not in html:
                break
        book["seen"] = since.isoformat()
        since += timedelta(days=1)


# ── 드라이어 수입(재무성 무역통계, e-Stat 파일, 키 없음) ─────────
TRADE = "https://www.e-stat.go.jp/stat-search/files?page=1&layout=datalist&toukei=00350300&tstat=000001013141&cycle=1&metadata=1&data=1&tclass3val=0&tclass1=000001013183&tclass2=000001013185"


def dryer(book, today):
    """{연-월: [엔, 대]} — 올해와 작년 파일을 다시 받아 덮는다(확정치가 뒤늦게 온다)."""
    ym = [(int(y), int(m)) for y, m in re.findall(r"year=(\d{4})0(?:&amp;|&)month=\d{6}(\d\d)", get(TRADE))]
    y1, m1 = max(ym)
    for y, m in ((y1, m1), (y1 - 1, 12)):
        month = ("110103", "120406", "230709", "241012")[(m - 1) // 3] + f"{m:02}"
        page = get(f"{TRADE}&year={y}0&month={month}")
        fid = re.findall(r"file-download\?statInfId=(\d+)&(?:amp;)?fileKind=1", page)
        t = get(f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={fid[0]}&fileKind=1", True).decode("utf-8-sig")
        for r in csv.DictReader(io.StringIO(t)):
            if r["HS"].strip("' ") == "851631000" and r["Exp or Imp"] == "2" and int(r["Year"]) == y:
                for i in range(1, m + 1):
                    mon = calendar.month_abbr[i]
                    book[f"{y}-{i:02}"] = [int(r["Value-" + mon]) * 1000, int(r["Quantity1-" + mon])]


# ── 회사 깊은 화면(deep/회사.json) ─────────────────────────────
def deep(c, out, pts, d, inv, imp, today):
    """사람이 정리한 설명·연 1회 자료에, 매일 받는 숫자를 얹는다. N = 오늘이 든 분기까지."""
    o = json.loads((HERE / f"deep/{c['k'].replace(':', '-')}.json").read_text(encoding="utf-8"))
    k, n, s = c["k"], out["n"], o["s"]
    N = max(n, qn(f"{(int(today[5:7]) - 1) // 3 + 1}Q{today[2:4]}") + 1)
    arr = lambda m: [m.get(ql(i)) for i in range(N)]
    rat = lambda a, b, m=100: [x / y * m if x is not None and y else None for x, y in zip(a, b)]
    yoy = lambda a: [(a[i] / a[i - 4] - 1) * 100 if i > 3 and a[i] is not None and (a[i - 4] or 0) > 0 else None for i in range(N)]
    fyk = ("newn", "newr", "opg", "opa")
    S = {x: v if x in fyk else arr(v) for x, v in s.items()}
    fixed = S.get("op", [None] * N)            # 회사가 나중에 정정한 분기는 정정값이 먼저
    S["rev"], S["op"] = line(pts, 1, N), [a if a is not None else b for a, b in zip(fixed, line(pts, 2, N))]
    ytd = inv.get("cost_ytd", {}).get(k, {})
    for q in sorted(ytd, key=qn):
        i = qn(q)
        before = [S["cogs"][i - j] for j in range(1, (i - o["fyq"]) % 4 + 1)]
        if S["cogs"][i] is None and None not in before:
            S["cogs"][i] = ytd[q] - sum(before)
    S["inv"] = arr(inv[k])
    S["revy"], S["opm"], S["invm"], S["cr"] = yoy(S["rev"]), rat(S["op"], S["rev"]), rat(S["inv"], S["cogs"], 3), rat(S["cogs"], S["rev"])
    S["gm"], S["refay"] = [None if v is None else 100 - v for v in S["cr"]], yoy(S["refa"])
    m = {}
    for ym, (v, _) in imp.items():
        m.setdefault(f"{(int(ym[5:]) - 1) // 3 + 1}Q{ym[2:4]}", []).append(v)
    S["dry"] = arr({q: sum(v) for q, v in m.items() if len(v) == 3})
    S["dryy"], last = yoy(S["dry"]), max(imp)
    S["drym"] = [(imp[last][0] / imp[f"{int(last[:4]) - 1}{last[4:]}"][0] - 1) * 100]
    fx = d["fx"]["JPY"]
    S["fxq"] = [fx.get(f"{2018 + i // 4}-{i % 4 * 3 + 3:02d}") for i in range(N)]
    if out.get("px"):
        S["px"][N - 1] = out["px"]["p"]
        S["per"][N - 1] = out["px"]["p"] / o["eps"]
    # 경쟁사: 정리해 둔 분기가 먼저, 그 뒤로 새로 나온 분기는 어닝사무라이 값
    for name, pk, sh, col in o["peers"]:
        r, p, g = S.get(sh + "_r", [None] * N), S.get(sh + "_o", [None] * N), S.get(sh + "_c")
        if not sh:
            r, p, g = S["rev"], S["op"], S["cogs"]
        elif pk and pk in d["fin"]:
            f = d["fin"][pk]["points"]
            r, p = [[a if a is not None else b for a, b in zip(x, line(f, j, N))] for j, x in ((1, r), (2, p))]
        y = yoy(r)
        if sh == "yam":
            y[qn("4Q25")] = None
            if N > qn("4Q26"):
                y[qn("4Q26")] = None
        o.setdefault("cmp", {})[name] = {"_ry": y, "_om": rat(p, r), "_gm": [None if v is None else 100 - v for v in rat(g, r)]}
    o["search"] = [[x, arr(v)] for x, v in o["search"]]
    o["cats"] = [[x, arr(v)] for x, v in o["cats"]]
    for x in list(S):
        if x[:4] in ("ine_", "yam_", "ten_"):
            del S[x]
    o["s"], o["N"] = S, N
    return json.loads(json.dumps(o), parse_float=lambda v: round(float(v), 2))


# ── 회사 하나 ──────────────────────────────────────────────────
def company(c, d, px, inv, names, today, imp):
    k = c["k"]
    fin = d["fin"][k]
    pts = [p for p in fin["points"] if qn(p[0]) is not None and p[1] is not None]
    n = max(qn(p[0]) for p in pts) + 1
    out = {"k": k, "name": c.get("name") or names[k][0], "desc": c.get("desc") or d["descKo"].get(k, ""), "cur": fin["cur"], "n": n,
           "rev": line(pts, 1, n), "third": c["third"]}
    # 뭐가 끌고 가나: 지금도 쓰는 구분만 색을 주고, 없어진 구분은 하나로 묶는다
    s = d[c["by"]][k]
    rows = {x: line(s["pts"], i + 1, n) for i, x in enumerate(s["names"])}
    last = max(i for i in range(n) if any(v[i] is not None for v in rows.values()))
    live = sorted((x for x in rows if rows[x][last] is not None), key=lambda x: -rows[x][last])
    keep = [x for x in live if not x.startswith("기타")][:6]
    add = lambda xs: [sum(v) if (v := [rows[x][i] for x in xs if rows[x][i] is not None]) else None for i in range(n)]
    out["seg"] = [[c.get("names", {}).get(x, x), rows[x]] for x in s["names"] if x in keep]
    rest, old = [x for x in live if x not in keep], [x for x in rows if x not in live]
    if rest:
        out["seg"].append(["기타", add(rest)])
    if any(v is not None for v in add(old)):
        out["seg"].append(["옛 구분", add(old)])
    if c["third"] == "opi":
        out["x"] = line(pts, 2, n)
    elif c["third"] == "ord":
        o = d["ord"][k]
        out["x"] = line(o["pts"], next(i for i, x in enumerate(o["names"]) if x.startswith("수주잔고")) + 1, n)
    else:
        out["x"] = [inv[k].get(ql(i)) for i in range(n)]
    if out["x"][n - 1] is None and out["x"][n - 2] is None:
        raise ValueError(f"세 번째 차트가 비었음: {c['third']}")
    if fin["cur"] != "USD":              # 분기 환율(1달러에 몇)
        fx = d["fx"][fin["cur"]]
        out["fx"] = [fx.get(f"{2018 + i // 4}-{i % 4 * 3 + 3:02d}") for i in range(n)]
    p, a = px.get(k), d["ann"].get(k)
    if p:
        out["px"] = {"d": p[0], "p": p[1], "hi": p[7]}
        if a and a.get("m") and a.get("p"):
            out["px"]["cap"] = a["m"] * p[1] / a["p"]
            e = next((y for y in a["y"] if y[5]), None)
            if e and e[4]:
                out["px"]["eps"], out["px"]["fy"] = e[4], e[0][:7]
    nxt = [x for x in names[k][1] if x >= today]
    if nxt:
        out["next"] = min(nxt)
    if (HERE / f"deep/{k.replace(':', '-')}.json").exists():
        out["deep"] = deep(c, out, pts, d, inv, imp, today)
    return out


def main():
    cfg = read_json("companies.json", [])
    keys = {c["k"] for c in cfg}
    today = datetime.now(KST).date().isoformat()
    d, px = load_es(keys | PEERS), load_px(keys)
    names = {}
    for r in d["rows"]:
        k = f"{r[9]}:{r[1]}"
        if k in keys:
            names.setdefault(k, [r[2], []])[1].append(r[0])
    inv = read_json("data/inv.json", {})
    for c in cfg:
        if c["third"] == "inv" and c.get("cik"):
            try:
                inv.setdefault(c["k"], {}).update(inv_us(c["cik"]))
            except Exception as e:                      # 못 받으면 지난번 것으로
                print("! 재고(SEC)", c["k"], e)
    try:
        inv_jp(inv, {c["k"][3:] for c in cfg if c["third"] == "inv" and c["k"].startswith("jp:")})
    except Exception as e:
        print("! 재고(TDnet)", e)
    imp = read_json("data/dryer.json", {})
    try:
        dryer(imp, today)
    except Exception as e:                              # 못 받으면 지난번 것으로
        print("! 드라이어 수입", repr(e))
    (HERE / "data/dryer.json").write_text(json.dumps(imp, indent=0), encoding="utf-8")
    prev = {c["k"]: c for c in read_json("data/site.json", {}).get("cos", [])}
    cos, bad = [], 0
    for c in cfg:
        try:
            o = company(c, d, px, inv, names, today, imp)
            if c["k"] in prev and prev[c["k"]]["n"] > o["n"]:
                raise ValueError("분기가 지난번보다 줄었음")
        except Exception as e:                          # 한 회사가 깨져도 나머지는 갱신, 그 회사는 지난번 화면 그대로
            bad += 1
            print("!!", c["k"], repr(e))
            o = prev.get(c["k"])
        if o:
            cos.append(o)
    if bad > len(cfg) / 2:
        sys.exit("절반 넘게 실패 — 지난 화면을 그대로 둔다")
    dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    site = dump({"day": today, "cos": cos})
    (HERE / "data/inv.json").write_text(json.dumps(inv, ensure_ascii=False, indent=0), encoding="utf-8")
    (HERE / "data/site.json").write_text(site, encoding="utf-8")
    t = (HERE / "template.html").read_text(encoding="utf-8")
    (HERE / "index.html").write_text(t.replace("__DATA__", site.replace("</", "<\\/")), encoding="utf-8")
    print(f"{len(cos)}개 회사, 실패 {bad}")


if __name__ == "__main__":
    main()
