"""키차트사무라이 — 회사마다 주가를 움직이는 것만 차트 몇 장으로.

실적·사업부·수주·주가는 어닝사무라이가 이미 모아 사이트에 올려 둔 것을 그대로 읽는다(새로 긁지 않는다, 키 없음).
재고와 설비투자만 여기서 받는다: 미국 = SEC, 일본 = TDnet 결산단신 첨부 재무상태표(완제품).
회사 추가는 companies.json 에 한 줄, 깊은 화면은 deep/회사.json.
"""
import hashlib
import io
import json
import os
import math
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
PEERS = {"us:MA", "us:DECK", "us:PANW", "us:ANET", "us:SN", "kr:278470", "us:NVO", "us:ONON", "kr:000660"}         # 깊은 화면에서 비교하는 회사
KST = timezone(timedelta(hours=9))


def once(url):
    """어닝사무라이 자료는 깃허브에서 한 번 올릴 때 mcap.py 와 이 파일이 같은 것을 두 번 읽는다. 처음 받은 것을 그 작업이 끝날 때까지 다시 쓴다."""
    t = os.environ.get("RUNNER_TEMP")
    p = t and Path(t) / ("es-" + hashlib.sha1(url.encode()).hexdigest())
    if p and p.exists():
        return p.read_text(encoding="utf-8")
    b = get(url)
    if p:
        q = p.with_suffix(f".{os.getpid()}")
        q.write_text(b, encoding="utf-8")
        q.replace(p)
    return b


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


def seen_rows(k, F):
    """소식별 주가 반영 정도. 지난 소식은 call/ 의 주가 사건과 px/ 주가로 셈(그날 움직인 폭이 지금 얼마나 남았나), 앞으로의 일(F)은 직접 판단한 것."""
    f = k.replace(":", "-") + ".json"
    pa, p = read_json("call/" + f, {}).get("pa", []), read_json("px/" + f, {})
    D, P, a, b = [], [], 0, 0
    for x, y in zip(p.get("d", []), p.get("c", [])):
        a, b = a + x, b + y
        D.append(a)
        P.append(b)
    R, lo = [], (datetime.now(KST).date() - timedelta(days=400)).isoformat()
    for d, m, n in sorted(pa)[-3:]:
        if d < lo:
            continue
        r = {"n": n, "c": "g" if m > 0 else "o", "m": m, "p": d, "e": 1}
        t = (date.fromisoformat(d) - date(1970, 1, 1)).days
        i = next((i for i, x in enumerate(D) if x >= t), 0)
        if i and P[i - 1] and P[i] and m:
            keep = (P[-1] / P[i - 1] - 1) * 100 / m
            r.update(k=max(0, min(5, round(keep * 5))), g=round((P[-1] / P[i] - 1) * 100))
        R.append(r)
    return {"r": R + [{**x, "fw": 1} for x in F], "s": "거래소 종가"}


def px_days(k):
    """px/ 에 줄여 둔 주가를 [날짜, 종가] 로 편다"""
    p, L, a, b = read_json("px/" + k.replace(":", "-") + ".json", {}), [], 0, 0
    for x, y in zip(p.get("d", []), p.get("c", [])):
        a, b = a + x, b + y
        L.append([(date(1970, 1, 1) + timedelta(days=a)).isoformat(), b / p["s"]])
    return L


def day_move(P, d):
    """d 또는 그 뒤 첫 거래일의 주가 변화(%)"""
    i = next((i for i, p in enumerate(P) if p[0] >= d), 0)
    return (P[i][1] / P[i - 1][1] - 1) * 100 if i and P[i - 1][1] else None


DIGCC = dict(us="미국", jp="일본", kr="한국", gb="영국", ca="캐나다", au="호주", de="독일", fr="프랑스", it="이탈리아", es="스페인", mx="멕시코", br="브라질", tw="대만", hk="홍콩", cn="중국", ph="필리핀", id="인도네시아", th="태국", vn="베트남", my="말레이시아", sg="싱가포르", sa="사우디", ae="아랍에미리트", tr="튀르키예", ie="아일랜드", at="오스트리아", ch="스위스", se="스웨덴", no="노르웨이", fi="핀란드", nl="네덜란드", pl="폴란드", nz="뉴질랜드", co="콜롬비아", ar="아르헨티나", cl="칠레", pe="페루", **{"in": "인도"})

DIGCT = (("미주", "us ca mx br"), ("유럽", "gb de fr it es nl"), ("아시아", "jp tw hk kr cn in id th vn ph sg my"), ("오세아니아·중동", "au sa ae tr"))


def dig(k):
    """소셜 트렌드, 고객의 목소리, 숫자 다시 보기, 현장 반응, 경영진 약속(dig/회사.json). 앱 순위와 별점(app/회사.json, appup.py)은 여기서 붙여 날마다 새로워진다."""
    w, a = read_json("dig/" + k.replace(":", "-") + ".json", None), read_json("app/" + k.replace(":", "-") + ".json", {})
    if not w:
        return None
    try:
        import dig as D0
        bad = D0.check(k.replace(":", "-"))
    except Exception as x:
        bad = [str(x)]
    if bad:  # 쓰다 만 파일이 화면을 깨지 않게 뺀다
        print("dig 뺌", k, bad[0])
        return None
    w = {x: v for x, v in w.items() if x in ("soc", "voc", "dbt", "ppl", "prm")}
    for p in reversed(w and read_json("dig/" + k.replace(":", "-") + ".json", {}).get("app", [])):
        o = a.get(str(p["id"]), {})
        rt = lambda c: f"별점 {L[-1][1]:.1f}, 평점 {L[-1][2] / 1e4:,.0f}만 개" if (L := o.get("rt", {}).get(c)) and L[-1][2] >= 1e4 else f"별점 {L[-1][1]:.1f}, 평점 {L[-1][2]:,}개" if L else ""
        for ch, nm in (("free", "다운로드"), ("grossing", "매출")):
            D = [(c, x) for c in p["cc"] if (x := o.get("rk", {}).get(c, {}).get(ch)) and sum(v is not None for v in x["v"][-120:]) >= 7]
            if D and "soc" in w and not (ch == "free" and p.get("no") == "free"):
                d1, n = max(x["d"] for _, x in D), max(len(x["v"][-120:]) for _, x in D)
                R = sorted(([DIGCC.get(c, c), x["v"][-120:], rt(c)] for c, x in D), key=lambda r: min(v for v in r[1] if v is not None))
                if len(R) > 8:  # 여러 나라에서 쓰는 앱은 대륙별로
                    R = [[*next(r for r in R if r[0] == DIGCC[c]), g] for g, s in DIGCT for c in s.split() if c in dict(D)]
                d0 = (date.fromisoformat(d1) - timedelta(days=n - 1)).isoformat()
                f = lambda d: f"{d[2:4]}년 {int(d[5:7])}월 {int(d[8:])}일"
                w["soc"]["x"].append({"f": "rk", "t": f"{p['n']} 아이폰 앱 {p.get('gn', '')}{' ' if p.get('gn') else ''}{nm} 순위, {f(d0)} → {f(d1)}", "r": R})
        # 누적 별점과 평점 수의 차이로 그 주에 새로 매긴 별점의 평균을 셈한다(후기 피드가 비는 앱이 많음)
        Z = {}
        for c in p["cc"]:
            L = [x for x in o.get("rt", {}).get(c, []) if x[0] > "2027-01-01"]
            for (_, a0, n0), (d, a1, n1) in zip(L, L[1:]):
                v = (a1 * n1 - a0 * n0) / (n1 - n0) if n1 - n0 >= max(100, n1 * 2e-4) else 0
                if 1 <= v <= 5:
                    Z.setdefault(c, {})[d] = round(v, 2)
        Z = sorted(((c, v) for c, v in Z.items() if len(v) >= 6), key=lambda q: -len(q[1]))[:3]
        if Z and "voc" in w:
            M = sorted({d for _, v in Z for d in v})
            w["voc"]["x"].insert(0, {"f": "l", "t": p["n"] + " 아이폰 앱에 한 주 동안 새로 매긴 별점 평균", "u": "5점 만점", "p": 1, "x": M, "L": [[DIGCC.get(c, c), [v.get(d) for d in M]] for c, v in Z]})
        S = {c: {m: v for m, v in o.get("st", {}).get(c, {}).items() if v[1] >= 20} for c in p["cc"]}
        S = sorted(((c, v) for c, v in S.items() if len(v) >= 4), key=lambda q: -len(q[1]))[:3]
        if S:
            M = sorted({m for _, v in S for m in v})
            M = [f"{i // 12}-{i % 12 + 1:02d}" for i in range(int(M[0][:4]) * 12 + int(M[0][5:]) - 1, int(M[-1][:4]) * 12 + int(M[-1][5:]))]
            w.setdefault("voc", {"h": p["n"] + " 앱 별점", "x": []})["x"].insert(0, {"f": "l", "t": p["n"] + " 아이폰 앱 후기의 월평균 별점", "u": "5점 만점", "p": 1, "x": M, "L": [[DIGCC.get(c, c), [v.get(m, [None])[0] for m in M]] for c, v in S]})
    return {x: v for x, v in w.items() if v["x"]}


def issue(k):
    """최근 이슈(issue/회사.json). 그날 주가와 주가 차트는 여기서 채워 날마다 새로워진다."""
    w, P = read_json("issue/" + k.replace(":", "-") + ".json", None), px_days(k)
    if not w:
        return None
    for x in w["x"]:
        if x.get("e") and P:
            r = day_move(P, x.pop("e"))
            if r and abs(r) >= 3:
                x["r"] = int(abs(r) + .5) * (1 if r > 0 else -1)
        g = x["g"]
        if g["f"] == "p":
            g["P"] = [[d, float(f"{v:.5g}")] for d, v in P if d >= g.get("a", (datetime.now(KST).date() - timedelta(days=180)).isoformat())]
            g["K"] = [[*q, int((day_move(P, q[0]) or 0) + 100.5) - 100] for q in g.pop("k", [])]
    return {z: w[z] for z in ("h", "d", "x")}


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
    t = once(ES)
    i = t.index(">", t.index('<script id="payload"')) + 1
    d = json.loads(t[i:t.index("</script>", i)])
    z = d.get("lz")
    if z:
        n = len(z["v"])
        for x in z["per"]:
            d[x] = {}
        with ThreadPoolExecutor(6) as ex:
            parts = list(ex.map(lambda j: json.loads(once(f"{ES}data/co/{j:02x}.json?v={z['v'][j]}")), sorted({lz_no(k, n) for k in keys})))
        for part in parts:
            for k, o in part.items():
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
        parts = ex.map(lambda i: json.loads(once(f"{RAW}px_s{i}.json"))["px"], range(6))
    return {k: v for p in parts for k, v in p.items() if k in keys}


PCUR = {"jp": "JPY", "us": "USD", "hk": "HKD", "tw": "TWD", "se": "SEK", "ch": "CHF", "be": "EUR", "au": "AUD"}      # 주가 통화


def taiwan(d, px, keys):
    """대만·유럽 회사와 일부 미국 회사는 어닝사무라이에 없어 tw/회사.json(공시로 채운 실적·예상)을 쓴다. 주가는 mcap.py 가 받아 둔 data/tw.json"""
    P, C = read_json("data/tw.json", {}), {}
    for k in sorted(k for k in keys if (HERE / f"tw/{k[3:]}.json").exists()):
        x = read_json(f"tw/{k[3:]}.json", None)
        if not x:
            continue
        d["fin"][k], a = x["fin"], {**x["ann"], "k": d["rates"]["KRW"] / d["rates"][x["fin"]["cur"]]}
        d["ann"][k], C[k] = a, x.get("cons")
        for y in x.get("days", []):
            d["rows"].append([y, k[3:], x["name"], *[""] * 6, k[:2], "", None])
        if k in P:
            px[k] = P[k]
    return C


# ── 분기 ───────────────────────────────────────────────────────
B0 = 16                                  # 모든 분기 배열의 첫 칸 = 2016년 1분기
YR = 4                                   # 한 해에 몇 번 실적을 내나. 반기만 내는 홍콩 회사는 2 (companies.json 의 "half")


def qn(label):
    m = re.fullmatch(r"([1-4])Q(\d\d)" if YR == 4 else r"([12])H(\d\d)", label)
    return (int(m[2]) - B0) * YR + int(m[1]) - 1 if m else None


def ql(n):
    return f"{n % YR + 1}{'Q' if YR == 4 else 'H'}{B0 + n // YR}"


def fxm(i):                              # 그 분기(반기)의 끝 달
    return f"{2000 + B0 + i // YR}-{(i % YR + 1) * 12 // YR:02d}"


def end_q(day):
    """결산 끝날 -> 그 석 달의 한가운데가 든 달력 분기."""
    if YR == 2:                          # 반기 회사: 그 반년의 한가운데
        d = date.fromisoformat(day) - timedelta(days=90)
        return (d.year - 2000 - B0) * 2 + (d.month > 6)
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


def ni_zip(blob):
    """결산단신 zip -> 분기 끝난 날·몇 번째 분기·누계 순이익(엔)."""
    z = zipfile.ZipFile(io.BytesIO(blob))
    end = next((m[1] for n in z.namelist() if (m := re.search(r"/Attachment/.*-(\d{4}-\d\d-\d\d)-\d\d-\d{4}-\d\d-\d\d-ixbrl", n))), None)
    for n in z.namelist():
        if end and "/Summary/" in n and n.endswith("ixbrl.htm"):
            for attrs, num in INV.findall(z.read(n).decode("utf-8", "replace")):
                a = dict(re.findall(r'([\w:-]+)="([^"]*)"', attrs))
                q = re.fullmatch(r"Current(?:Year|AccumulatedQ(\d))Duration_(?:Non)?ConsolidatedMember_ResultMember", a.get("contextRef", ""))
                if q and re.fullmatch(r"tse-ed-t:(ProfitAttributableToOwnersOfParent(IFRS|US)?|NetIncome(US)?)", a.get("name", "")):
                    return end, int(q[1] or 4), int(num.replace(",", "")) * 10 ** int(a.get("scale") or 0) * (-1 if a.get("sign") == "-" else 1)


def add_ni(e, end, nth, ytd):
    """누계 순이익에서 앞 분기들을 빼 이번 분기 값을 만든다. 앞 분기가 비었으면 그대로 둔다."""
    i, m = end_q(end), e["ni"]
    before = [m.get(ql(i - x)) for x in range(1, nth)]
    if None not in before and ql(i) not in m:
        m[ql(i)] = ytd - sum(before)
        print("순이익 새로 받음", ql(i), m[ql(i)])


def eps_us(cik, e):
    """새 분기의 순이익과 희석 주식 수(SEC). 4분기는 연간에서 앞 세 분기를 뺀다. 주식 수가 크게 튀면(분할) 옛 값을 맞춘다."""
    def rows(tag, unit):
        u = json.loads(get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik:010d}/us-gaap/{tag}.json"))["units"][unit]
        return sorted((r for r in u if r["form"][:2] in ("10", "20", "6-", "40") and r["val"]), key=lambda r: r["filed"])
    days = lambda r: (date.fromisoformat(r["end"]) - date.fromisoformat(r["start"])).days
    m, top = e["ni"], max(qn(q) for q in e["ni"])
    nm = (lambda s: ql((int(s[:4]) - 2000 - B0) * 4 + {11: 3, 12: 3, 2: 0, 5: 1, 6: 1, 8: 2, 9: 2}[int(s[5:7])])) if cik == 909832 else (lambda s: ql(end_q(s)))
    N = [r for r in rows("NetIncomeLoss", "USD") if r["end"] > "2026-06"]
    for r in N:
        if days(r) < 120 and qn(nm(r["end"])) > top:
            m[nm(r["end"])] = r["val"]
    for r in N:
        q = qn(nm(r["end"]))
        if days(r) > 340 and q > top and ql(q) not in m and None not in (v := [m.get(ql(q - x)) for x in (1, 2, 3)]):
            m[ql(q)] = r["val"] - sum(v)
    for r in rows("WeightedAverageNumberOfDilutedSharesOutstanding", "shares"):
        q = qn(nm(r["end"])) if r["end"] > "2026-06" else -1
        if q > top and ql(q) in m and (days(r) < 120 or ql(q) not in e["sh"]):
            f = r["val"] / e["sh"][max(e["sh"], key=qn)]
            if not .6 < f < 1.7:
                e["sh"] = {a: b * round(f) if f > 1 else b / round(1 / f) for a, b in e["sh"].items()}
            e["sh"][ql(q)] = r["val"]


def inv_jp(book, codes, eps):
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
                if c and z and "決算短信" in r and (c[1] in codes or "jp:" + c[1] in eps):
                    blob = get("https://www.release.tdnet.info/inbs/" + z[1], True)
                    if "ni" in eps.get("jp:" + c[1], {}) and (new := ni_zip(blob)):
                        add_ni(eps["jp:" + c[1]], *new)
                    got = inv_zip(blob) if c[1] in codes else None
                    if got:
                        book.setdefault("jp:" + c[1], {})[ql(end_q(got[0]))] = got[1]
                        if got[2]:
                            book.setdefault("cost_ytd", {}).setdefault("jp:" + c[1], {})[ql(end_q(got[0]))] = got[2]
                        print("재고 새로 받음", c[1], got)
            if f"I_list_{page + 1:03d}_" not in html:
                break
        book["seen"] = since.isoformat()
        since += timedelta(days=1)


# ── 회사 깊은 화면(deep/회사.json) ─────────────────────────────
def per_next(a, px, today, fx=1):
    """1년 뒤에 가장 가까운 결산의 증권사 예상 이익으로 본 PER."""
    if not a:
        return None
    y = [(e[0], e[4], e[3]) for e in a["y"] if e[5]]
    if a.get("n") and y:
        y.append((f"{int(y[-1][0][:4]) + 1}{y[-1][0][4:]}", a["n"][1], None))
    y += [(f"{b[0]}-12-31", None, b[3]) for b in a.get("b") or []]
    y = [e for e in y if e[1] or e[2]]
    if not y:
        return None
    far = date.fromisoformat(today) + timedelta(days=365)
    _, eps, ni = min(y, key=lambda e: abs((date.fromisoformat(e[0]) - far).days))
    return px[1] * fx / eps if eps and px else a["m"] / ni if ni and a.get("m") else None


CAPEX = {"마이크로소프트": (789019, "PaymentsToAcquirePropertyPlantAndEquipment"), "알파벳": (1652044, "PaymentsToAcquirePropertyPlantAndEquipment"),
         "아마존": (1018724, "PaymentsToAcquireProductiveAssets"), "메타": (1326801, "PaymentsToAcquirePropertyPlantAndEquipment"),
         "마이크론": (723125, "PaymentsToAcquirePropertyPlantAndEquipment")}


def capex_us(cik, tag):
    """현금흐름표 설비투자. 분기 값이 따로 없으면 누계끼리 뺀다."""
    rows = json.loads(get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik:010d}/us-gaap/{tag}.json"))["units"]["USD"]
    cum = {(r["start"], r["end"]): r["val"] for r in sorted(rows, key=lambda r: r["filed"]) if r["end"] > "2015-06"}
    days = lambda a, b: (date.fromisoformat(b) - date.fromisoformat(a)).days
    got = {}
    for (s, e), v in cum.items():
        if days(s, e) < 100:
            got[ql(end_q(e))] = v
        else:
            prev = [x for (s2, e2), x in cum.items() if s2 == s and 80 < days(e2, e) < 100]
            if prev and days(s, e) < 380:
                got.setdefault(ql(end_q(e)), v - prev[0])
    return {q: v for q, v in got.items() if qn(q) >= 0}


def deep(c, out, pts, d, inv, px, capex, today, old=None):
    """사람이 정리한 설명·공시에서 옮긴 숫자(s)에, 매일 받는 숫자(auto)를 얹는다. N = 오늘이 든 분기까지."""
    o = json.loads((HERE / f"deep/{c['k'].replace(':', '-')}.json").read_text(encoding="utf-8"))
    for _, blocks in o["sections"]:                         # 사업 그림은 회사마다 따로 그린 deep/회사.html
        for b in blocks:
            if b["t"] == "biz":
                b["html"] = re.sub(r"\s*\n\s*", " ", (HERE / f"deep/{c['k'].replace(':', '-')}.html").read_text(encoding="utf-8"))
    # 2018년보다 앞선 분기와 핵심 차트에만 쓰는 연간·월간 숫자는 hist/회사.json 에. 분기 값은 아래 s 에 합친다
    h = read_json(f"hist/{c['k'].replace(':', '-')}.json", {})
    hx = {}
    for x, v in h.get("s", {}).items():
        q, z = ({a: b for a, b in v.items() if b is not None and (qn(a) is not None) == w} for w in (True, False))
        if q:
            o["s"][x] = {**q, **{a: b for a, b in o["s"].get(x, {}).items() if b is not None}}
        if z:
            hx[x] = z
    o["hx"] = {**hx, **h.get("x", {})}
    k, n = c["k"], out["n"]
    N = max(n, (int(today[2:4]) - B0) * YR + (int(today[5:7]) - 1) * YR // 12 + 1)
    arr = lambda m: [m.get(ql(i)) for i in range(N)]
    rat = lambda a, b, m=100: [x / y * m if x is not None and y else None for x, y in zip(a, b)]
    yoy = lambda a: [(a[i] / a[i - YR] - 1) * 100 if i >= YR and a[i] is not None and (a[i - YR] or 0) > 0 and a[i] < a[i - YR] * 21 else None for i in range(N)]
    ttm = lambda a: [sum(a[i - YR + 1:i + 1]) if i >= YR - 1 and None not in a[i - YR + 1:i + 1] else None for i in range(N)]
    end = lambda a: next((v for v in reversed(a) if v is not None), None)
    S = {x: v if qn(next(iter(v))) is None else arr(v) for x, v in o["s"].items()}      # 분기가 아닌 시점 이름은 그대로 둔다
    mix = lambda a, b: [x if x is not None else y for x, y in zip(a or [None] * N, b)]   # 옮겨 적은 값(정정·재분류)이 먼저

    def table(kind, name):
        z = d[kind][k]
        return line(z["pts"], min((x != name, i) for i, x in enumerate(z["names"]) if x == name or x.startswith(name + "("))[1] + 1, N)

    def gm():
        a, g = [None] * N, d["fin"][k]["gpm"]                 # 글자 하나 = 0.5%p 단위
        for i, ch in enumerate(g[1], qn(g[0])):
            if ch != "." and 0 <= i < N:
                a[i] = (ord(ch) - 0x400) / 2
        return a

    def cogs():                                             # 새 결산단신에서 받은 누계 원가 - 앞 분기들
        a, ytd = S["cogs"], inv.get("cost_ytd", {}).get(k, {})
        for q in sorted(ytd, key=qn):
            i = qn(q)
            before = [a[i - x] for x in range(1, (i - o["fyq"]) % 4 + 1)]
            if a[i] is None and None not in before:
                a[i] = ytd[q] - sum(before)
        return a

    do = {"rev": lambda: line(pts, 1, N), "op": lambda: line(pts, 2, N), "gm": gm, "cogs": cogs, "inv": lambda: arr(inv[k]),
          "seg": lambda x: table("seg", x), "geo": lambda x: table("geo", x), "sop": lambda x: table("sop", x), "ord": lambda x: table("ord", x),
          "capex": lambda x: arr(capex[x]), "yoy": lambda x: yoy(S[x]), "ttm": lambda x: ttm(S[x]), "rat": lambda a, b, m=100: rat(S[a], S[b], m),
          "sum": lambda *x: [sum(v) if None not in (v := [S[y][i] for y in x]) else None for i in range(N)],
          "hide": lambda x, a, b: [None if qn(a) <= i <= qn(b) else v for i, v in enumerate(S[x])],      # 코로나처럼 비교가 안 되는 구간만 비움
          "mul": lambda x, m: [v * m if v is not None else None for v in S[x]],
          "aft": lambda q, f, *a: after(q, f, *a),      # 옮겨 적은 숫자 뒤로 새로 나온 분기만 어닝사무라이에서 이어받는다
          "less": lambda a, b: [x - y if x is not None and y is not None else None for x, y in zip(S[a], S[b])]}
    def after(q, f, *a):
        if f in ("seg", "geo", "sop", "ord") and not any(x == a[0] or x.startswith(a[0] + "(") for x in (d[f].get(k) or {}).get("names", [])):
            return [None] * N                                 # 회사가 구분을 바꿔 이름이 없어진 경우: 멈추지 않고 빈칸으로 두면 draft.py weak 이 잡는다
        return [v if i > qn(q) else None for i, v in enumerate(do[f](*a))]
    auto = {"rev": ["rev"], "op": ["op"], "revy": ["yoy", "rev"], "opm": ["rat", "op", "rev"], **o.pop("auto")}
    for x, (f, *a) in auto.items():
        S[x] = mix(S.get(x), do[f](*a))
    if out["cur"] != "USD":
        fx = d["fx"][out["cur"]]
        S["fxq"] = [fx.get(fxm(i)) for i in range(N)]
    # PER: 미국은 최근 네 분기 실제 EPS, 일본은 회사 예상 순이익 ÷ 주식 수
    a, e4 = d["ann"].get(k) or {}, ((d["fin"][k].get("eps") or {}).get("done") or [])[-4:]
    fc = d["fcst"].get(k) or {}
    eps = sum(e["actual"] for e in e4) if len(e4) == 4 else fc["ni"] / (a["m"] / a["p"]) if fc.get("ni") and a.get("p") else o.get("eps")
    if o.get("eps_at") and e4 and e4[-1].get("period") == o["eps_at"]["after"]:      # 새 분기 EPS가 아직 자료에 안 들어온 동안만
        eps = o["eps_at"]["v"]
    for x in ("px", "per", "psr", "pop"):                    # 분기가 바뀌면 지난 분기 마지막 값을 어제 화면에서 이어받는다
        for i, v in enumerate(((old or {}).get("s") or {}).get(x) or []):
            if x in S and i < N - 1 and S[x][i] is None:
                S[x][i] = v
    if out.get("px") and "px" in S:
        S["px"][N - 1] = out["px"]["p"]
        if "per" in S:
            S["per"][N - 1] = out["px"]["p"] / eps
        if "psr" in S:
            S["psr"][N - 1] = out["px"]["cap"] / end(ttm(S["rev"]))
        if "pop" in S:                                      # 투자 지분 평가이익이 순이익을 흔드는 회사: 시총 ÷ 최근 1년 영업이익
            S["pop"][N - 1] = out["px"]["cap"] / end(ttm(S["op"]))
    # 같은 유형 회사 표: 전부 어닝사무라이 값
    def adr(pk):                                            # 미국에 상장한 외국 회사: 주가는 달러, 예상 이익은 그 나라 돈
        cur = d["fin"][pk]["cur"]
        return end(list(d["fx"][cur].values())) if pk[:2] == "us" and cur != "USD" else 1
    o["val"] = []
    for name, pk, _ in o.get("peers", []):
        r, p = (line(d["fin"][pk]["points"], i, N) for i in (1, 2))
        o["val"].append([name, end(yoy(r)), end(rat(p, r)), per_next(d["ann"].get(pk), px.get(pk), today, adr(pk))])
    used = set(re.findall(r'"(\w+)"|\{(\w+)\|', json.dumps([o["sections"], o.get("stacks"), o.get("core"), o.get("mkt")])))
    used = {x for t in used for x in t}
    js = (HERE / "key.js").read_text(encoding="utf-8").split(f"KEY['{k}']=", 1)[-1].split("\nKEY['", 1)[0]      # 그 회사 핵심 차트가 쓰는 숫자
    used |= set(re.findall(r"\bS\.(\w+)|'(cx\d)'", js) and [x or y for x, y in re.findall(r"\bS\.(\w+)|'(cx\d)'", js)])
    ey = HERE / f"eye/{k.replace(':', '-')}.json"
    if ey.exists():
        used |= set(re.findall(r'"k":\s*"(\w+)"|\{(\w+)\|', ey.read_text(encoding="utf-8")) and [x or y for x, y in re.findall(r'"k":\s*"(\w+)"|\{(\w+)\|', ey.read_text(encoding="utf-8"))])
    bp = HERE / f"base/{k.replace(':', '-')}.json"
    if bp.exists():
        used |= set(re.findall(r'"k":\s*"(\w+)"', bp.read_text(encoding="utf-8")))
    sp = HERE / f"story/{k.replace(':', '-')}.js"                 # 회사마다 따로 짠 화면이 쓰는 숫자
    if sp.exists():
        used |= set(re.findall(r"\bS\.(\w+)|\{(\w+)\||'(\w+)'", sp.read_text(encoding="utf-8")) and [x for t in re.findall(r"\bS\.(\w+)|\{(\w+)\||'(\w+)'", sp.read_text(encoding="utf-8")) for x in t if x])
    used |= {x + "y" for x in used} | set(re.findall(r"\{(\w+)\|", json.dumps(o))) | {"rev", "op", "opm", "fxq", "px"}
    used |= {x + "y" for x in used}
    o["s"], o["N"] = {x: v for x, v in S.items() if x in used}, N
    return json.loads(json.dumps(o), parse_float=lambda v: round(float(v), 2))


def split(s, n, names):
    """사업별·지역별 표 -> 지금도 쓰는 구분만 색을 주고, 없어진 구분은 하나로 묶는다."""
    rows = {x: line(s["pts"], i + 1, n) for i, x in enumerate(s["names"])}
    last = max(i for i in range(n) if any(v[i] is not None for v in rows.values()))
    live = sorted((x for x in rows if rows[x][last] is not None), key=lambda x: -rows[x][last])
    keep = [x for x in live if not x.startswith("기타")][:6]
    add = lambda xs: [sum(v) if (v := [rows[x][i] for x in xs if rows[x][i] is not None]) else None for i in range(n)]
    seg = [[names.get(x, x), rows[x]] for x in s["names"] if x in keep]
    rest, old = [x for x in live if x not in keep], [x for x in rows if x not in live]
    if rest:
        seg.append(["기타", add(rest)])
    if any(v is not None for v in add(old)):
        seg.append(["옛 구분", add(old)])
    return seg


# ── 시장의 시선: 주간 주가 10년, 실적 발표 반응, 증권사 예상 이익, 지금 PER 의 위치 ──
def px_day(book, k, p, e):
    """어닝사무라이의 어제 종가를 주가 파일에 덧붙인다. 하루에 40% 넘게 뛰었는데 한 달 등락률은 잠잠하면 주식 분할로 보고 옛 값을 맞춘다."""
    if not p or p[0] <= e["d"][-1][0]:
        return
    r = p[1] / e["d"][-1][1]
    if not .6 < r < 1.7 and abs(p[2] or 0) < 30:
        e["w"] = [v and float(f"{v * r:.5g}") for v in e["w"]]
        e["d"] = [[a, float(f"{v * r:.5g}")] for a, v in e["d"]]
    e["d"].append([p[0], float(f"{p[1]:.5g}")])
    i = (date.fromisoformat(p[0]) - date.fromisoformat(e["w0"])).days // 7
    e["w"] += [None] * (i + 1 - len(e["w"]))
    e["w"][i] = float(f"{p[1]:.5g}")


def react(e, days, am=False, when=()):
    """실적 발표에 처음 반응한 하루의 주가 변화(%). when=[[발표일, pre|post|intra]](px/회사.json 의 ev): 장 마감 뒤 발표는 그날 종가 -> 다음 거래일 종가,
    장전·장중은 전날 종가 -> 그날 종가. 발표 시각을 모르면 전날 종가 -> 다음 거래일 종가. am=장 열기 전에 내는 유럽 회사."""
    out, D, W = [], e["d"], {}
    for d, t in when:
        for i in (1, -1, 0):
            W[(date.fromisoformat(d) + timedelta(days=i)).isoformat()] = (d, t)
    for x in sorted(days):
        d0, t = W.get(x, (x, "am" if am else None))
        a = next((v for d, v in reversed(D) if d < d0 or t == "post" and d == d0), None)
        b = next((v for d, v in D if d > d0 or t and t != "post" and d == d0), None)
        if a and b and D[0][0] < x:
            out.append([x, round((b / a - 1) * 100, 1)])
    return out


def unsplit(r):
    """시가총액을 잰 날 뒤로 주가가 몇 배가 됐나. 그 사이 주식 분할·병합으로 주가만 n분의 1(n배)이 됐으면 되돌린다(주식 수는 아직 옛것)."""
    return r * round(1 / r) if r < .6 else r / round(r) if r > 1.9 else r


def near_fx(d, cur, m=None):
    """1달러에 그 나라 돈 얼마. 유럽처럼 보고 통화(달러)와 주가 통화가 다른 회사용"""
    r = d["fx"][cur] if cur in ("SEK", "CHF", "EUR", "AUD") else {"": 1}
    return r.get(m) or r[max(r)]


def lanes(k, e, b, d, today):
    """최근 1년 주당순이익(적자가 길었던 회사는 주당매출)과 그것으로 나눈 주간 배수. -> 종류, [[쓸 수 있는 날, 값]], 주간 배수"""
    b, a, fin = b or {}, d["ann"].get(k) or {}, d["fin"][k]
    now = a["m"] / a["p"] if a.get("m") and a.get("p") else None
    if not now and a.get("m") and e:                         # 홍콩은 주식 수 자료에 주가가 없어 시총(위안) ÷ 주가(홍콩달러)로
        now = a["m"] / (d["fx"]["CNY"][max(d["fx"]["CNY"])] / 7.8) / e["d"][-1][1]
    ni, sh, t0 = b.get("ni", {}), b.get("sh", {}), b.get("t", {})
    top = max([qn(q) for q in ni] or [0])
    def shares(i):                                           # 그 분기 주식 수가 없으면 가장 가까운 분기 것
        q = min(sh, key=lambda q: abs(qn(q) - i), default=None)
        return sh[q] if q and abs(qn(q) - i) < 12 else now
    def ttm(m, i):
        v = [m.get(ql(i - x)) for x in range(YR)]
        return None if None in v else sum(v)
    eps = {}
    for i in range(-4, top + 1):
        v = t0.get(ql(i), ttm(ni, i)) if i >= 0 else ttm(ni, i)
        if v is not None and shares(i):
            eps[i] = v / shares(i)
    px_cur = PCUR[k[:2]]
    def fx(i, cur):
        if cur == px_cur:
            return 1
        r = d["fx"].get(cur) or {"": 1}
        r = r.get(fxm(i)) or r[max(r)]
        return r / (7.8 if px_cur == "HKD" else near_fx(d, px_cur, fxm(i)))
    ec = b.get("qcur") or b.get("cur") or px_cur
    for q, v in b.get("eps", {}).items():                    # 최근 1년 주당순이익을 바로 적어 둔 회사
        eps[qn(q)] = v / fx(qn(q), ec)
    if b.get("q"):                                           # 분기 EPS(시장 예상과 견주는 기준, 일회성 제외)를 적어 둔 회사
        eps = {i: v / fx(i, ec) for i in range(-4, 400) if (v := ttm(b["q"], i)) is not None and abs(v) > 1e-6}
        a0 = next((y for y in a.get("y", []) if not y[5] and y[0][5:7] == "12"), None)
        i0 = (int(a0[0][:4]) - 2000 - B0) * YR + YR - 1 if a0 else None
        if i0 is not None and i0 > max(eps) and a0[4]:       # 새 결산이 나오면 증권사 집계의 연간 실적으로 잇는다
            eps[i0] = a0[4] / fx(i0, fin["cur"])
    # 시장이 보는 대로 PER 이 기본. 지금 최근 1년이 적자이거나 흑자가 반년이 안 된 회사만 매출 배수(PSR)
    kind = "eps"
    ok = b.get("kind") != "sps" and eps and sum(v > 0 for v in eps.values()) >= len(eps) * .55
    if not ok and b.get("kind") != "sps" and eps:
        run = 0
        for i in sorted(eps, reverse=True):
            if eps[i] <= 0:
                break
            run += 1
        ok = run >= (3 if YR == 4 else 2)
    if ok and b.get("q"):                                    # 지금 적자이거나 이익이 0 근처라 배수가 뜻이 없으면 매출로
        x = eps[max(eps)]
        ok = x > 0 and e["d"][-1][1] / x < 400
    if not ok:
        kind, rev = "sps", {**{p[0]: p[1] for p in fin["points"] if p[1] is not None}, **b.get("rev", {})}
        cur = b.get("cur") or fin["cur"]
        eps = {}
        for i in range(-4, max([qn(q) for q in rev if qn(q) is not None] or [0]) + 1):
            v = ttm(rev, i)
            if v and shares(i):
                eps[i] = v / shares(i) / fx(i, cur)
    L = []
    for i in sorted(eps):                                    # 분기가 끝나고 약 40일 뒤부터 시장이 아는 숫자
        y, m = 2000 + B0 + i // YR, (i % YR + 1) * 12 // YR
        L.append([(date(y + m // 12, m % 12 + 1, 1) + timedelta(days=39)).isoformat(), float(f"{eps[i]:.4g}")])
    last = (date.fromisoformat(e["w0"]) + timedelta(days=7 * (len(e["w"]) - 1))).isoformat()
    if L and L[-1][0] > last:                                # 막 발표한 분기는 이번 주부터
        L[-1][0] = last
    W, j = [], 0
    for n, p in enumerate(e["w"]):
        day = (date.fromisoformat(e["w0"]) + timedelta(days=7 * n + 4)).isoformat()
        while j + 1 < len(L) and L[j + 1][0] <= day:
            j += 1
        ok = p and L and L[j][0] <= day and (date.fromisoformat(day) - date.fromisoformat(L[j][0])).days < 220 * 4 / YR and L[j][1] > 0
        W.append(float(f"{p / L[j][1]:.3g}") if ok else None)
    return kind, L, W


def op_lane(k, o, d, b, last, f="op"):
    """최근 1년 영업이익: [[시장이 아는 날, 그 나라 돈, 달러 환율]]. 앞쪽 분기는 eps.json 의 op(SEC)·op1y(연간)에서 채운다."""
    lab = lambda i: ql(i) if i >= 0 else f"{i % YR + 1}{'Q' if YR == 4 else 'H'}{B0 + i // YR}"
    V, old, one = o["s"][f], b.get(f, {}), b.get(f + "1y", {})
    at = lambda i: V[i] if 0 <= i < len(V) and V[i] is not None else old.get(lab(i))
    cur = d["fin"][k]["cur"]
    fx, L = d["fx"].get(cur) if cur != "USD" else None, []
    for i in range(-1, len(V)):
        v = [at(i - x) for x in range(YR)]
        s = one.get(lab(i)) if None in v else sum(v)
        if s is not None:
            y, m = 2000 + B0 + i // YR, (i % YR + 1) * 12 // YR
            day = (date(y + m // 12, m % 12 + 1, 1) + timedelta(days=39)).isoformat()
            L.append([min(day, last), float(f"{s:.4g}")] + ([fx.get(fxm(i)) or fx[max(fx)]] if fx else []))
    return L


def market(k, o, d, dates, px, est, eps, today, ert=None):
    m, e = o["mkt"], px.get(k)
    far = lambda a, b: abs((date.fromisoformat(a) - date.fromisoformat(b)).days)
    done = list(m.pop("rx", []))
    done += [x for x in dates if x < today and all(far(x, y) > 40 for y in done)]
    out = {}
    if e:
        kind, L, W = lanes(k, e, eps.get(k), d, today)
        out = {"w0": e["w0"], "w": e["w"], "rx": react(e, done, k[:2] in ("se", "ch", "be", "au"), [[x[0], (ert or {}).get(x[0], x[1])] for x in read_json(f"px/{k.replace(':', '-')}.json", {}).get("ev") or []])[-12:], "kind": kind, "e": L, "m": W}
        fc = d["fin"][k]["cur"]                              # 1년 뒤 결산의 예상 이익으로 본 PER
        r = d["fx"].get(fc) if fc != PCUR[k[:2]] else None
        r = (r[max(r)] if r else 1) / (1 if fc == PCUR[k[:2]] else 7.8 if k[:2] == "hk" else near_fx(d, PCUR[k[:2]]))
        v = per_next(d["ann"].get(k), [0, e["d"][-1][1]], today, r)
        v = v and {"us:TSM": v / 5, "hk:06160": v * d["fx"]["CNY"][max(d["fx"]["CNY"])]}.get(k, v)   # 예탁증서 5주, 위안 기준
        if (read_json("data/eps.json", {}).get(k) or {}).get("q"):
            out["adj"] = 1
        if v and 3 < v < 400:
            out["f"] = round(v, 1)
        wk = lambda s: min(len(e["w"]) - 1, max(0, (date.fromisoformat(s) - date.fromisoformat(e["w0"])).days // 7))
        P = [wk(v[0]) for v in m["wv"]] + [len(e["w"]) - 1]
        near = lambda a, i: next((a[j] for x in range(9) for j in (i + x, i - x) if 0 <= j < len(a) and a[j]), None)
        out["wv"] = []
        for v, a, b in zip(m["wv"], P, P[1:]):               # 구간마다 주가 = 이익 x 배수
            p, q, x, y = near(e["w"], a), near(e["w"], b), near(W, a), near(W, b)
            pc = lambda u, v: round((v / u - 1) * 100) if u and v else None
            out["wv"].append([a, b, pc(p, q), pc(p / x, q / y) if x and y else None, pc(x, y)])
        if op := op_lane(k, o, d, eps.get(k) or {}, (date.fromisoformat(e["w0"]) + timedelta(days=7 * (len(e["w"]) - 1))).isoformat()):  # 화면의 이익 줄은 영업이익. PER 은 순이익, PSR 은 매출 기준 그대로
            out["op"] = O = op
            when = lambda i: (date.fromisoformat(e["w0"]) + timedelta(days=7 * i + 4)).isoformat()
            val = lambda i: next((x[1] for x in reversed(O) if x[0] <= when(i)), None)
            for w in out["wv"] if kind == "eps" else []:
                x, y = val(w[0]), val(w[1])
                w[3] = round((y / x - 1) * 100) if x and y and x > 0 and y > 0 else None
        if kind != "eps":                                    # 적자 회사는 이익 대신 최근 1년 매출과 PSR
            out["sv"] = op_lane(k, o, d, eps.get(k) or {}, (date.fromisoformat(e["w0"]) + timedelta(days=7 * (len(e["w"]) - 1))).isoformat(), "rev")
        v = [x for x in W if x]
        if m.pop("nom", 0):                                 # 매출이 이제 막 생겨 PSR 이 뜻 없는 회사
            out["m"], v = [None] * len(W), []
        if len(v) > 100:
            out["pos"] = [v[-1], sorted(v)[len(v) // 2], round(sum(x <= v[-1] for x in v) / len(v) * 100)]
    a = d["ann"].get(k) or {}                                # 다음 결산(1년 앞) 증권사 예상 주당순이익
    y = next((x for x in a.get("y", []) if x[5]), None)
    b = est.setdefault(k, {})
    for v in m.pop("est", []):                               # [결산, {날짜: 값}] 처음 한 번 심어 둔 지난 값
        b[v[0]] = {**v[1], **b.get(v[0], {})}
    if y and a.get("n") and a["n"][1]:
        fy = f"{int(y[0][:4]) + 1}{y[0][4:7]}"
        h, v = b.setdefault(fy, {}), round(a["n"][1], 3)
        last = h[max(h)] if h else None
        if last is None or (abs(v / last - 1) > .002 if last else v):
            h[a.get("ts") or today] = v
        out["est"] = [fy, sorted(h.items())]
    o["mk"] = out


# ── 앞으로 석 분기 매출 전망(증권사 평균) ──
def ahead(rev, n, q):
    """[다음, 다다음, 그다음] 분기(반기) 매출 전망. 분기 전망이 없는 칸은 그 해 연간 전망에서 이미 아는 분기를 빼고, YoY 가 고르게 이어지도록 나눈다."""
    A = {i: v for i, v in enumerate(rev) if v is not None}
    if n - 1 not in A or n - 1 - YR not in A or A[n - 1 - YR] <= 0:
        return None
    Q = [(end_q(x["end"]), x["rev"]) for x in q.get("q", []) if x.get("rev")]
    if len(Q) == 2 and [i for i, _ in Q] != [n, n + 1]:      # 막 실적을 낸 회사는 날짜가 한 칸 밀려 온다. 순서(다음, 다다음)는 맞음
        Q = [(n, Q[0][1]), (n + 1, Q[1][1])]
    for i, v in Q:
        if n <= i < n + 3:
            A.setdefault(i, v)
    Y = [(end_q(y["end"]), y["rev"]) for y in sorted(q.get("y", []), key=lambda y: y["end"]) if y.get("rev")]
    if Y and Y[0][0] < n:                                    # 끝난 해로 적혀 있는데 실제 합과 다르면 다음 해 전망
        s = [A.get(i) for i in range(Y[0][0] - YR + 1, Y[0][0] + 1)]
        if None in s or abs(Y[0][1] / sum(s) - 1) > .04:
            Y = [(e + YR, v) for e, v in Y]
    for e, tot in Y:
        U = [i for i in range(e - YR + 1, e + 1) if i not in A]
        if not U or U[0] < n or e >= n + 3 + YR:
            continue
        p = U[0] - 1
        if p not in A or A.get(p - YR, 0) <= 0:
            continue
        g, left = A[p] / A[p - YR], tot - sum(A[i] for i in range(e - YR + 1, e + 1) if i in A)
        base = lambda i: A.get(i - YR)
        if any(not base(i) or base(i) <= 0 for i in U) or left <= 0:
            continue
        d = (left - sum(base(i) * g for i in U)) / sum(base(i) * (i - p) for i in U)
        v = {i: base(i) * (g + d * (i - p)) for i in U}
        if min(v.values()) <= 0 or len(U) == 1 and not .5 < v[U[0]] / A[p] / max(.2, base(U[0]) / A[p - YR]) * g < 9 * g:
            continue
        A.update(v)
    f = [A.get(i) for i in range(n, n + 3)]
    return [v and float(f"{v:.5g}") for v in f] if any(f) else None


# ── 회사 하나 ──────────────────────────────────────────────────
HOLD = json.loads((HERE / "info/holders.json").read_text(encoding="utf-8"))   # 어닝사무라이에 주주 표가 없는 회사
ALIAS = read_json("alias.json", {})                         # 첫 화면 검색용 영문·별칭
EQ = read_json("info/eq.json", {})
Y3 = json.loads((HERE / "info/y3.json").read_text(encoding="utf-8"))
WHO = json.loads((HERE / "info/who.json").read_text(encoding="utf-8"))        # 주주 이름: [화면 이름, 누구인지]


def info(c, d, out, root):
    """화면 맨 위 기본정보: 시가총액, 직전~차차기년도 실적과 PER·PBR·PSR, 주요 주주, 분기 GPM·OPM. 셈은 어닝사무라이 상세창과 같음"""
    k, n = c["k"], out["n"]
    F, fin, o = d["ann"].get(k), d["fin"][k], {}
    if F and F.get("y"):
        m, K = (out.get("px") or {}).get("cap") or F.get("m"), F["k"]
        if not m:
            cap = next((x[11] for x in d["rows"] if f"{x[9]}:{x[1]}" == k and x[11]), None)
            m = cap * 1e9 * d["rates"]["KRW"] / K if cap else None
        y = [[*x] for x in F["y"][:2]]
        z = Y3.get(k) or {}                                 # 방금 끝난 해의 실적이 연간 자료에 아직 없는 회사
        if z.get("act") and len(y) == 1 and y[0][0][:7] < z["act"][0][:7]:
            y = [z["act"]]
        a, b = y[0], y[1] if len(y) > 1 else None
        shares = F["m"] / F["p"] if F.get("p") and F.get("m") else b[3] / b[4] if b and b[3] and b[4] else None
        base, off = (b[0], 0) if b else (a[0], 1)
        end = lambda j: f"{int(base[:4]) + j}{base[4:]}"
        if b and shares and F.get("n") and F["n"][1] and b[3] and b[4] and b[4] > 0 and not .75 <= b[3] / (b[4] * shares) <= 1.33:
            b[3] = b[4] * shares                            # 당해만 일반 회계 순이익이고 차기부터 조정 EPS 인 회사: 차기와 같은 기준으로
        mo = lambda x: int(x[:4]) * 12 + int(x[5:7])
        col = [[a[0], a[1], a[2], a[3]], [b[0], b[1], b[2], b[3]] if b else [end(1), None, None, None]]
        near = lambda e: next((q[1] for q in F.get("q") or [] if abs(mo(q[0]) - mo(e)) <= 1), None)
        for j in (1, 2):
            e = end(j + off)
            eps = F["n"][1] if j == 1 and F.get("n") else None
            if eps is None:
                eps = near(e)
                v = near(col[2][0]) if j == 2 else None      # 차차기: 차기 예상이 표의 값과 비슷한(같은 기준의) 회사만, 그 증가율로 잇는다
                if j == 2:
                    ok = eps and v and eps > 0 and v > 0 and F.get("n") and F["n"][1] and .85 <= v / F["n"][1] <= 1.18
                    eps = F["n"][1] * eps / v if ok else None
            col.append([e, F["n"][0] if j == 1 and F.get("n") else None, None, eps * shares if eps is not None and shares else None])
        G = (d.get("fcst") or {}).get(k)
        if G and G.get("end") and G["end"][:7] == col[1][0][:7]:
            for i, x in ((1, "rev"), (2, "opi"), (3, "ni")):
                if col[1][i] is None:
                    col[1][i] = G.get(x)
        for x in F.get("b") or []:
            q = next((q for q in col[1:] if int(q[0][:4]) == x[0]), None)
            if q:
                for i in (1, 2, 3):
                    if x[i] is not None and (q is not col[1] or q[i] is None):
                        q[i] = x[i]
        z = Y3.get(k)                                       # 증권사 예상(당해~차차기): [매출, 영업이익, 순이익]. 매출이 표의 당해(없으면 차기)와 맞을 때만
        if z and z["cur"] in d["rates"]:
            fx = d["rates"][fin["cur"]] / d["rates"][z["cur"]]
            Z = [[None if v is None else v * fx for v in z["y"].get(q[0][:4]) or [None] * 3] for q in col]
            chk = next(((q[1], w[0]) for q, w in zip(col[1:], Z[1:]) if q[1] and w[0]), None)
            if z.get("f") or chk is None or .85 <= chk[1] / chk[0] <= 1.15:
                for j in (1, 2, 3):
                    for i in (1, 2, 3):
                        a0, v = col[j][i], Z[j][i - 1]
                        if v is not None and (j > 1 or z.get("f") or a0 is None or i > 1 and not .75 <= v / (a0 or 1e-9) <= 1.33):
                            col[j][i] = v
        eq, pbr = F.get("e") if F.get("e") is not None else EQ.get(k), []
        neg = eq is not None and eq <= 0                    # 지금 자본이 마이너스면 자본잠식
        for j, q in enumerate(col):                         # 앞날 자본 = 지금 자본 + 예상 순이익
            if j:
                eq = eq + q[3] if eq and q[3] is not None else None
            pbr.append(m / eq if m and eq and eq > 0 else "자본잠식" if neg else None)
        won = lambda v: None if v is None else round(v * K / 1e8)
        rt = lambda v: None if v is None else round(v, 1)
        rows = [["매출", [won(q[1]) for q in col]], ["영업이익", [won(q[2]) for q in col]], ["순이익", [won(q[3]) for q in col]]]
        if m:
            rows += [["PSR", [rt(m / q[1]) if q[1] else None for q in col]]] if F.get("psr") else [] if F.get("noper") else [["PER", [None if q[3] is None else "적자" if q[3] <= 0 else rt(m / q[3]) for q in col]], ["PBR", [v if isinstance(v, str) else rt(v) for v in pbr]],
                     ["PSR", [rt(m / q[1]) if q[1] else None for q in col]]]
            o["cap"] = round(m * K / 1e8)
        w = max(i for i in range(4) if any(x[1][i] is not None for x in rows)) + 1
        if w == 4 and col[3][1] is None and col[3][3] is None:
            w = 3
        ym = lambda x: divmod(mo(x) - 1 - (len(x) > 9 and int(x[8:10]) <= 7), 12)   # 52주 결산이 다음 달 첫 주에 끝나면 앞 달 결산
        o["y"] = ["%02d.%02d" % (ym(q[0])[0] % 100, ym(q[0])[1] + 1) for q in col[:w]]
        o["r"] = [[a, v[:w]] for a, v in rows if any(x is not None for x in v[:w])]
    H = (d.get("holders") or {}).get(k)
    H = H if H and H.get("rows") else HOLD.get(k)
    if H:
        L = []
        for x in H["rows"]:
            nm, sub = x["n"], x.get("s")
            if nm in WHO:
                nm, sub = WHO[nm][0], sub or WHO[nm][1]
            elif (q := re.match(r"(.+?)\((.+)\)(.*)$", nm)):
                nm, sub = q[1] + q[3], sub or q[2].replace("·", ", ").replace("CEO", "대표").replace("공동창업자", "공동 창업자")
            if len(WHO.get(nm, [])) > 2:                   # 셋째 값이 있으면 설명까지 바꿈
                nm, sub = WHO[nm][:2]
            if nm == "창업자 일가" and root:
                sub = (root.get("mp") or next((p for p in root["pp"] if "창업" in p["r"]), {"n": ""}))["n"]
            if x["p"] < 1 and L:                        # 1%가 안 되는 줄은 창업자·경영진이 따로 없을 때만
                if not x.get("f") or H.get("mg"):
                    continue
            sub = re.sub(r" 겸 CEO|·?CEO|, CEO", lambda q: "대표" if q.start() == 0 else ", 대표", sub or "")
            L.append([nm, sub, x["p"], "신규" if x.get("new") else x.get("d"), int(bool(x.get("f"))), x.get("v")])
        g = H.get("mg") or {}
        o["h"] = L[:5 if g.get("p") else 6]
        if g.get("p"):
            o["mg"] = [g["p"], g.get("n")]
        o["ha"] = (H.get("asof") or g["asof"])[2:7].replace("-", ".")
    op, rv = line([p for p in fin["points"] if qn(p[0]) is not None], 2, n), out["rev"]
    s = (out.get("deep") or {}).get("s") or {}
    if c.get("hq"):
        op = [a if a is not None else b for a, b in zip(op, out["x"])]
    o["o"] = s["opm"][:n] if s.get("opm") and len([v for v in s["opm"] if v is not None]) >= len([v for v in op if v is not None]) else [round(a / b * 100, 1) if a is not None and b else None for a, b in zip(op, rv)]
    g = fin.get("gpm")
    if g:
        v = [None] * n
        for i, ch in enumerate(g[1], qn(g[0])):
            if ch != "." and 0 <= i < n:
                v[i] = (ord(ch) - 0x400) / 2
        if c.get("hq"):
            v = [a if a is not None else b for a, b in zip(v, s.get("gmr") or s.get("gpm") or [None] * n)]
        if c.get("gfix"):                               # 원자료 GPM 에 틀린 분기가 있는 회사: hist 의 gpm 이 먼저
            v = [b if b is not None else a for a, b in zip(v, s.get("gpm") or [None] * n)]
        o["g"] = v
    f = HERE / f"ev/{k.replace(':', '-')}.json"         # 주가 차트에 표시할 큰 사건
    if f.exists():
        o["ev"] = json.loads(f.read_text(encoding="utf-8"))
    return o


def company(c, d, px, inv, names, capex, today, old=None):
    global YR
    YR = 2 if c.get("half") else 4
    k = c["k"]
    fin = d["fin"][k]
    pts = [p for p in fin["points"] if qn(p[0]) is not None and p[1] is not None]
    if c.get("from"):                    # 판매를 시작한 분기부터만 보여 줌
        pts = [p for p in pts if qn(p[0]) >= qn(c["from"])]
        fin = {**fin, "points": pts}
    n = max(qn(p[0]) for p in pts) + 1
    out = {"k": k, "name": c.get("name") or names[k][0], "desc": c.get("desc") or d["descKo"].get(k, ""), "cur": fin["cur"], "n": n,
           "rev": line(pts, 1, n), "third": c["third"], "g": c["g"], "img": c["img"], **({"a": ALIAS[c["k"]]} if c["k"] in ALIAS else {}), **({"ai": 1} if c.get("ai") else {}), **({"half": 1} if c.get("half") else {})}
    old_q = read_json(f"hist/{k.replace(':', '-')}.json", {}).get("s", {}) if c.get("hq") else {}      # hq: 원자료에 빠진 옛 분기를 hist 의 매출·영업이익·GPM 으로 채운다
    fill = lambda a, x: [v if v is not None else old_q.get(x, {}).get(ql(i)) for i, v in enumerate(a)]
    out["rev"] = fill(out["rev"], "rev")
    if c.get("ert"):                     # 원자료의 발표 시각(장전·장후)이 틀린 날
        out["ert"] = c["ert"]
    if c["by"] == "deep":                # 분기 자료가 어닝사무라이에 없으면 deep/회사.json 의 stacks["seg"]·s 에서 읽는다
        o = json.loads((HERE / f"deep/{k.replace(':', '-')}.json").read_text(encoding="utf-8"))
        L = [(x[0], o["s"][x[1]]) for x in o["stacks"]["seg"]]
        s = {"names": [x for x, _ in L], "pts": [[ql(i), *(v.get(ql(i)) for _, v in L)] for i in range(n)]}
    else:
        s = d[c["by"]][k]
        if c.get("from"):
            s = {**s, "pts": [p for p in s["pts"] if (qn(p[0]) or -1) >= qn(c["from"])]}
    out["seg"] = split(s, n, c.get("names", {}))
    for x in out["seg"]:
        if x[0] == "옛 구분" and c.get("old"):
            x[0] = c["old"]
    if k in d["geo"] and c["by"] != "geo" and any(0 <= (qn(q[0]) or -1) < n for q in d["geo"][k]["pts"]):   # 반기로만 나온 지역 자료는 분기 축에 못 얹음
        out["geo"] = split(d["geo"][k], n, c.get("names", {}))
    if c.get("sm"):                      # 지역별·사업별 이익률. "새 이름|옛 이름"은 이어서 한 줄로
        q, L = d["sop"][k], []
        if YR == 4 and all("H" in p[0] for p in q["m"]):     # 이익률만 반기로 내는 회사는 반기 끝 분기에
            q = {**q, "m": [[f"{int(p[0][0]) * 2}Q{p[0][2:]}", *p[1:]] for p in q["m"]]}
        year = YR == 4 and len([p for p in q["m"] if p[q["names"].index(c["sm"][0].split("|")[0]) + 1] is not None]) > 14 and q["m"] is d["sop"][k]["m"]
        def lane(x, year):
            v = [None] * n
            for r in x.split("|"):
                j = q["names"].index(r) + 1
                m, o = line(q["m"], j, n), line(q["pts"], j, n)
                if year:                 # 계절을 타서 최근 1년 이익 ÷ 최근 1년 매출
                    g = next((line(z["pts"], z["names"].index(r) + 1, n) for z in (d["seg"].get(k), d["geo"].get(k)) if z and r in z["names"]), [None] * n)
                    s = [None if a is None else a / b * 100 if b else c for a, b, c in zip(o, m, g)]
                    m = [sum(o[i - 3:i + 1]) / t * 100 if i > 2 and None not in s[i - 3:i + 1] and (t := sum(s[i - 3:i + 1])) > 0 else None for i in range(n)]
                v = [a if a is not None else b for a, b in zip(v, m)]
            return [c.get("names", {}).get(x.split("|")[0], x.split("|")[0]), [None if a is None else round(a, 1) for a in v]]
        L = [lane(x, year) for x in c["sm"]]
        if any(l[1][-1] is None for l in L):   # 최근 1년에 빠진 분기가 있으면 분기 값 그대로
            year, L = False, [lane(x, False) for x in c["sm"]]
        out["sm"] = {"g": int(L[0][0] in ("일본", "일본 지역", "중국", "미국")), "y": int(year), **({"a": qn(c["sm0"])} if "sm0" in c else {}),
                     "u": {"매출총이익": "GPM", "조정 EBITDA": "조정 EBITDA 마진", "공헌이익": "공헌이익률"}.get(q.get("b"), "OPM"), "L": L}
    if c["third"] == "opi":
        out["x"] = fill(line(pts, 2, n), "op")
    elif c["third"] == "ord":
        o = d["ord"][k]
        out["x"] = line(o["pts"], next(i for i, x in enumerate(o["names"]) if x.startswith("수주잔고")) + 1, n)
    else:
        out["x"] = [inv[k].get(ql(i)) for i in range(n)]
    if out["x"][n - 1] is None and out["x"][n - 2] is None and not c.get("noq"):   # noq: 분기 영업이익을 내지 않는 회사(와이즈)
        raise ValueError(f"세 번째 차트가 비었음: {c['third']}")
    if fin["cur"] != "USD":              # 분기 환율(1달러에 몇)
        fx = d["fx"][fin["cur"]]
        out["fx"] = [fx.get(fxm(i)) for i in range(n)]
    p, a = px.get(k), d["ann"].get(k)
    if p:
        out["px"] = {"d": p[0], "p": p[1], "hi": p[7]}
        if a and a.get("m") and a.get("p"):
            q = p[1] / near_fx(d, PCUR[k[:2]]) if k[:2] in ("ch", "se", "be") and fin["cur"] == "USD" else p[1]   # 주가 통화와 보고 통화가 다른 회사
            out["px"]["cap"] = a["m"] * unsplit(q / a["p"])
            e = next((y for y in a["y"] if y[5]), None)
            if e and e[4]:
                out["px"]["eps"], out["px"]["fy"] = e[4], e[0][:7]
    nxt = [x for x in names[k][1] if x >= today]
    if nxt:
        out["next"] = min(nxt)
    if (HERE / f"deep/{k.replace(':', '-')}.json").exists():
        out["deep"] = deep(c, out, pts, d, inv, px, capex, today, old)
        for i, v in enumerate(out["deep"]["s"].get("rev") or []):   # 원자료의 틀린 분기는 hist 에서 바로잡은 값으로 통일
            if v is not None and i < n and out["rev"][i] is not None:
                out["rev"][i] = v
        if (HERE / f"eye/{k.replace(':', '-')}.json").exists():   # 시장의 질문·기대·대화
            out["deep"]["eye"] = e = json.loads((HERE / f"eye/{k.replace(':', '-')}.json").read_text(encoding="utf-8"))
            out["deep"]["mkt"].update({x: e.pop(x) for x in ("n", "h", "path") if x in e})
        if (HERE / f"root/{k.replace(':', '-')}.json").exists():   # 창업 이야기·경영진·경쟁사가 누구인지
            out["deep"]["root"] = {x: v for x, v in json.loads((HERE / f"root/{k.replace(':', '-')}.json").read_text(encoding="utf-8")).items() if x != "src"}
        if (HERE / f"path/{k.replace(':', '-')}.json").exists():   # 창업 전에 하던 일과 회사가 걸어온 길
            out["deep"]["path"] = {x: v for x, v in json.loads((HERE / f"path/{k.replace(':', '-')}.json").read_text(encoding="utf-8")).items() if x not in ("src", "memo")}
        if (HERE / f"moat/{k.replace(':', '-')}.json").exists():   # 핵심 경쟁력
            out["deep"]["moat"] = {x: v for x, v in json.loads((HERE / f"moat/{k.replace(':', '-')}.json").read_text(encoding="utf-8")).items() if x != "src"}
        if (HERE / f"wall/{k.replace(':', '-')}.json").exists():   # 진입장벽
            out["deep"]["wall"] = {x: v for x, v in json.loads((HERE / f"wall/{k.replace(':', '-')}.json").read_text(encoding="utf-8")).items() if x not in ("src", "memo")}
        if (HERE / f"ext/{k.replace(':', '-')}.json").exists():   # 외부에서 먼저 보이는 숫자
            out["deep"]["ext"] = {x: v for x, v in json.loads((HERE / f"ext/{k.replace(':', '-')}.json").read_text(encoding="utf-8")).items() if x not in ("src", "memo", "mo")}
        for z in ("seen", "ins", "aix"):   # 소식별 주가 반영 정도, 경영진 매매(insup.py), AI 기대·걱정(유의미한 회사만)
            if (HERE / f"{z}/{k.replace(':', '-')}.json").exists():
                out["deep"][z] = {x: v for x, v in json.loads((HERE / f"{z}/{k.replace(':', '-')}.json").read_text(encoding="utf-8")).items() if x not in ("memo", "cik", "err", "pd") and (x != "src" or z == "ins") and (x != "f" or z == "seen")}
        if "f" in out["deep"].get("seen", {}):
            out["deep"]["seen"] = seen_rows(k, out["deep"]["seen"]["f"])
        if (HERE / f"tone/{k.replace(':', '-')}.json").exists():   # 컨콜 여러 분기를 이어 읽은 칸(말 바뀜, 전망 대 실제)
            out["deep"]["tone"] = {x: v for x, v in json.loads((HERE / f"tone/{k.replace(':', '-')}.json").read_text(encoding="utf-8")).items() if x not in ("src", "memo")}
        if (HERE / f"call/{k.replace(':', '-')}.json").exists():   # 최근 컨콜 핵심 발언, 다음에 확인할 기대와 걱정
            out["deep"]["call"] = {x: v for x, v in json.loads((HERE / f"call/{k.replace(':', '-')}.json").read_text(encoding="utf-8")).items() if x not in ("src", "memo")}
        if (w := dig(k)):                  # 깊이 보기에 붙는 다섯 꼭지
            out["deep"]["dig"] = w
        if (w := issue(k)):                # 최근 이슈
            out["deep"]["issue"] = w
        if (HERE / f"mk1/{k.replace(':', '-')}.json").exists():   # 시장이 보는 지표 하나와 그 10년
            out["deep"]["mk1"] = {x: v for x, v in json.loads((HERE / f"mk1/{k.replace(':', '-')}.json").read_text(encoding="utf-8")).items() if x != "src"}
        if (HERE / f"base/{k.replace(':', '-')}.json").exists():   # 사업의 핵심·경쟁·성장 방향
            out["deep"]["base"] = json.loads((HERE / f"base/{k.replace(':', '-')}.json").read_text(encoding="utf-8"))
        out["deep"]["inf"] = info(c, d, out, out["deep"].get("root"))
    return out


CH = "".join(chr(i) for i in range(35, 126) if chr(i) not in "\\<&")      # 88자


def caps(cos):
    """피어 시가총액(mcap.py 가 만든 주별 억 원)을 로그 눈금 두 글자로 줄여 담는다."""
    try:
        m = json.loads((HERE / "data/mcap.json").read_text(encoding="utf-8"))
        peers = json.loads((HERE / "mcap/peers.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None
    use, n = {}, len(CH) ** 2 - 1
    now = (datetime.now(KST).date() - date.fromisoformat(m["w0"])).days // 7
    for c in cos:                                            # 마지막 값은 기본정보의 시가총액과 같게. 많이 다르면 어느 한쪽이 틀린 것이라 로그에 남긴다
        v, x = m["s"].get(c["k"]), ((c.get("deep") or {}).get("inf") or {}).get("cap")
        if v and x and v[1][-1]:
            if .6 < x / v[1][-1] < 1.7:
                if v[0] + len(v[1]) - 1 >= now - 1:
                    v[1][-1] = x
            else:
                print("!! 시가총액이 다름", c["k"], "기본정보", x, "비교 차트", v[1][-1])
    for c in cos:
        L = [p for p in peers.get(c["k"], []) if p[0] in m["s"]]
        c.pop("pe", None)
        if L and c["k"] in m["s"]:
            c["pe"] = L
            for k in [c["k"]] + [p[0] for p in L]:
                i0, w = m["s"][k]
                v = [x for x in w if x]
                lo, hi = math.log(min(v)), math.log(max(v)) + 1e-9
                q = [None if not x else round((math.log(x) - lo) / (hi - lo) * n) for x in w]
                use[k] = [i0, round(lo, 5), round(hi, 5), "".join("  " if x is None else CH[x // len(CH)] + CH[x % len(CH)] for x in q)]
    return {"w0": m["w0"], "s": use}


def peer_fin(cos, d):
    """시가총액을 견주는 회사들의 최근 12개월 매출·영업이익(억 원). 어닝사무라이에 없는 곳은 mcap/fin.json 에서 읽는다."""
    own, out, won = read_json("mcap/fin.json", {}), {}, d["fx"]["KRW"]

    def qi(s):                                              # 1Q16 = 0, 반기는 그 반기의 마지막 분기
        y, n = (int(s[2:]) - 16) * 4, int(s[0])
        return y + (n - 1 if s[1] == "Q" else n * 2 - 1)

    def rate(cur, i):
        m = f"{2016 + i // 4}-{(i % 4 + 1) * 3:02d}"
        return won.get(m, 0) if cur == "USD" else won.get(m, 0) / fx if (fx := d["fx"].get(cur, {}).get(m)) else 0

    def one(k):
        z, r = own.get(k), []
        if z is None:
            F = d["fin"].get(k)
            if not F:
                return None
            z = {"cur": F["cur"], "pts": [q for q in F["points"] if re.fullmatch(r"[1-4]Q\d\d|[12]H\d\d", q[0])]}
        if "ttm" in z:
            P = [(qi(q), a, b, [rate(z["cur"], qi(q) - j) for j in range(4)]) for q, a, b in z["ttm"]]
            P = [(i, a, b, sum(w) / 4 if all(w) else rate(z["cur"], i)) for i, a, b, w in P]
            r = [[i, a * w, None if b is None else b * w] for i, a, b, w in P if w]
        else:
            M, half = {qi(q[0]): q for q in z["pts"]}, any(q[0][1] == "H" for q in z["pts"])
            for i in sorted(M):
                L = [i - j for j in (range(0, 4, 2) if half else range(4))]
                if all(j in M and M[j][1] is not None and rate(z["cur"], j) for j in L):
                    ok = all(M[j][2] is not None for j in L)
                    r.append([i, sum(M[j][1] * rate(z["cur"], j) for j in L), sum(M[j][2] * rate(z["cur"], j) for j in L) if ok else None])
        g = lambda v: None if v is None else (round(v / 1e8) if abs(v) >= 1e11 else round(v / 1e8, 1))
        return [[i, g(a), g(b)] for i, a, b in r if i >= 3] or None

    for c in cos:
        if c.get("pe"):
            for k in [c["k"]] + [p[0] for p in c["pe"]]:
                if k not in out:
                    out[k] = one(k)
            c["pe"] = [p for p in c["pe"] if out[p[0]]] if out[c["k"]] else []
            if not c["pe"]:
                del c["pe"]
    return {k: v for k, v in out.items() if v}


LITE = True          # False 면 예전처럼 모든 회사를 index.html 하나에 통째로 싣는다
LIST = ("k", "name", "desc", "a", "g", "img", "ai", "half", "n", "rev", "fw", "cur")     # 목록·찾기·매출 가속이 쓰는 칸. 거기서 새 칸을 쓰면 여기에도 적는다


def others(keys, story):
    """그림 코드가 다른 회사 자료를 꺼내 쓰는 회사: {회사: [먼저 받을 회사]}. D.cos.find(c=>c.k=='us:NVDA') 꼴만 알아보고, 다르게 꺼내면 모든 회사를 받게 한다."""
    code, js = dict(story), (HERE / "key.js").read_text(encoding="utf-8")
    for q in re.finditer(r"^KEY\['([^']+)'\]=.*?(?=^KEY\['|\Z)", js, re.S | re.M):
        code[q[1]] = code.get(q[1], "") + "\n" + q[0]
    out = {}
    for k, s in code.items():
        L = [x for _, x in re.findall(r"D\.cos\.find\((\w+)=>\1\.k===?'([^']+)'\)", s)]
        if k in keys and "D.cos" in s:
            out[k] = sorted((set(L) & keys if len(L) == s.count("D.cos") else keys) - {k})
    return out


def keys_of(js):
    """key.js -> (다 같이 쓰는 코드, {회사: 그 회사만 쓰는 KEY 그림}). 회사 그림은 co/회사.js 로 보내 첫 화면이 받을 글자를 줄인다"""
    own, rest, k = {}, [], None
    for x in js.split("\n"):
        if m := re.match(r"KEY\['([^']+)'\]=", x):
            k = m[1]
        elif re.match(r"(const|let|var|function)\b|/[*/]", x):
            k = None
        if k:
            own[k] = own.get(k, "") + x + "\n"
        else:
            rest.append(x)
    return "\n".join(rest), own


def pack(site, story, dump, own):
    """첫 화면을 가볍게: index.html 에는 목록에 쓰는 칸만 남기고, 나머지는 회사마다 co/회사.js 로 나눈다(누르거나 첫 화면이 뜬 뒤 받는다)."""
    D, out, small = HERE / "co", {}, read_json("img/s/src.json", {})      # small: 작은 사진을 만들 때의 큰 사진 지문(thumb.py)
    D.mkdir(exist_ok=True)
    cap, pf, cos, v = site.get("cap") or {"w0": None, "s": {}}, site["pf"], [], {}
    for c in site["cos"]:
        k, m = c["k"], c.get("deep") or {}
        use = [k] + [p[0] for p in c["pe"]] if c.get("pe") else []          # 시가총액을 견주는 회사 것까지 같이 담는다
        px = read_json(f"px/{k.replace(':', '-')}.json", None)               # 10년치 주가(px.py). 아직 없는 새 회사는 화면이 서버에 묻는다
        s = "coPut(%s,%s,%s%s);\n%s\n" % (dump(c), dump({x: cap["s"][x] for x in use if x in cap["s"]}), dump({x: pf[x] for x in use if x in pf}), "" if px is None else ",0" if "no" in px else "," + dump(px), own.get(k, "") + story.get(k, ""))
        f = k.replace(":", "-") + ".js"
        out[f], v[k] = s, hashlib.md5(s.encode()).hexdigest()[:8]
        cos.append({**{x: c[x] for x in LIST if x in c}, **({"th": 1} if (q := HERE / f"img/{c['img']}.jpg").exists() and small.get(c["img"]) == hashlib.md5(q.read_bytes()).hexdigest()[:12] else {}),
                    "deep": {"mkt": {"n": (m.get("mkt") or {}).get("n")}, **({"base": {"go": {"d": m["base"]["go"]["d"]}}} if m.get("base") else {})}})
    for f, s in out.items():
        if not (D / f).exists() or (D / f).read_text(encoding="utf-8") != s:
            (D / f).write_text(s, encoding="utf-8")
    for f in D.glob("*.js"):                                 # 빠진 회사
        if f.name not in out:
            f.unlink()
    return {"day": site["day"], "cos": cos, "cap": {"w0": cap["w0"], "s": {}}, "pf": {}, "v": v, "dep": others(set(v), story)}


def page(site, dump):
    """site(= data/site.json) -> index.html"""
    t = (HERE / "template.html").read_text(encoding="utf-8")
    st = {p.stem.replace("-", ":", 1): p.read_text(encoding="utf-8") for p in sorted((HERE / "story").glob("*.js"))}
    js = (HERE / "key.js").read_text(encoding="utf-8")
    rest, own = keys_of(js)
    d = dump(pack(site, st, dump, own) if LITE else site)
    (HERE / "index.html").write_text(t.replace("__STORY__", "" if LITE else "\n".join(st.values())).replace("__KEY__", rest if LITE else js).replace("__DATA__", d.replace("</", "<\\/")), encoding="utf-8")


def guide_src(keys):
    """어닝사무라이가 결산단신에서 모은 연간 전망(일본). 못 받으면 지난번 것."""
    old = read_json("data/guide.json", {})
    try:
        g = json.loads(get(RAW + "guide_site.json"))
        new = {k: g[k] for k in sorted(keys) if k.startswith("jp:") and k in g}
    except Exception as e:
        print("! 가이던스", e)
        return old
    if len(new) < len(old) * .8:
        return old
    (HERE / "data/guide.json").write_text(json.dumps(new, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return new


def guide(k, src, pts):
    """가이던스 추이. guide/회사.json 이 원자료보다 먼저. 칸 하나 = [결산 끝달, 이름(1Q26·11월 수정·실제), 종류(g 전망 r 수정 a 실제), 값...]"""
    h = read_json(f"guide/{k.replace(':', '-')}.json", {})
    if h.get("off"):
        return None
    if h.get("q"):                       # 다음 분기 전망만 내는 회사: {"4Q26": [전망, 실제], ...}
        return {"m": h["m"], "u": h.get("u"), "keep": h.get("keep"), "nt": h.get("nt"), "q": h["q"]}
    s, R = {f: dict(v) for f, v in (src.get(k) or {}).items() if f[0] != "_"}, dict((src.get(k) or {}).get("_r") or {})
    for f, v in (h.get("fy") or {}).items():
        s[f] = {**s.get(f, {}), **v}
    for f, v in (h.get("rv") or {}).items():
        R[f] = v
    for f, x in h.get("cut") or []:      # 원자료가 틀린 칸
        s.get(f, {}).pop(x, None)
    if not s:
        return None
    cnt = {}
    for f, v in s.items():
        cnt[f[5:]] = cnt.get(f[5:], 0) + len(v)
    mo = h.get("mo") or max(cnt, key=lambda m: (cnt[m], m))
    P = {p[0]: p for p in pts}
    out, ST, back = [], ["최초", "1Q", "2Q", "3Q"], {"최초": 12, "1Q": 9, "2Q": 6, "3Q": 3}
    F = [f for f in sorted(s) if f[5:] == mo or f in (h.get("fy") or {})]
    m = h.get("m") or ["매출", "영업이익"]
    while len(F) > 3 and sum(x in s[F[0]] for x in ST) < 2:      # 앞쪽에 전망 하나만 남은 해는 뺀다
        F.pop(0)
    for f in F:
        y, q = int(f[:4]), int(f[5:])
        it = [(i * 2, "", [f, x, "g", *s[f][x][:len(m)]]) for i, x in enumerate(ST) if s[f].get(x) and any(z is not None for z in s[f][x][:len(m)])]
        for d_, v in R.get(f) or []:
            away = y * 12 + q - int(d_[:4]) * 12 - int(d_[5:7])
            it.append((max([i for i, b in enumerate((10, 7, 4, 1)) if b >= away], default=-1) * 2 + 1, d_, [f, f"{int(d_[5:7])}월 수정", "r", *v[:len(m)]]))
        it.sort(key=lambda x: x[:2])
        it = [x[2] for x in it]
        prev = None
        for x in list(it):               # 결산단신과 같은 숫자를 다시 적은 수정 공시는 뺀다
            if x[2] == "r" and prev and x[3:] == prev:
                it.remove(x)
            prev = x[3:]
        for x in it:                     # 이름은 그 전망을 낸 실적 발표의 분기
            if x[2] == "g":
                e = y * 12 + q - 1 - back[x[1]]
                x[1] = ql4(date(e // 12, e % 12 + 1, 28).isoformat())
        a = (s[f].get("실제") or [None] * len(m))[:len(m)]
        if not h and m == ["매출", "영업이익"] or h.get("sum"):
            e = date(y, q, 28).isoformat()
            i = end_q(e)
            L = [P.get(ql(j)) for j in range(i - 3, i + 1)]
            if all(L) and all(p[1] is not None for p in L):
                b = [sum(p[1] for p in L), sum(p[2] for p in L) if all(p[2] is not None for p in L) else None]
                a = [x if x is not None else z for x, z in zip(a, b)]
        a += [None] * (len(m) - len(a))
        if it and any(x is not None for x in a):
            it.append([f, "실제", "a", *a])
        out += it
    if len(m) == 2 and out and all(x[4] is None for x in out if x[0] == out[-1][0] and x[2] != "a"):    # 영업이익 전망을 안 내는 회사는 매출만
        m, out = m[:1], [x[:4] for x in out]
    return {"m": m, "u": h.get("u"), "keep": h.get("keep"), "nt": h.get("nt"), "c": out} if sum(x[2] != "a" for x in out) > 1 else None


def ql4(day):
    d_ = date.fromisoformat(day) - timedelta(days=45)
    return f"{(d_.month - 1) // 3 + 1}Q{d_.year % 100:02d}"


def main():
    cfg = read_json("companies.json", [])
    keys = {c["k"] for c in cfg}
    today = datetime.now(KST).date().isoformat()
    more = {p[0] for v in read_json("mcap/peers.json", {}).values() for p in v}
    d, px = load_es(keys | PEERS | more), load_px(keys | PEERS)
    twc = taiwan(d, px, keys | more)
    for k, x in read_json("info/fix.json", {}).items():      # 원자료의 연간 칸이 틀린 회사. 원자료의 직전 결산이 "was" 와 달라지면 저절로 꺼진다
        F = d["ann"].get(k)
        if k in keys and (F["y"][0][0] if F and F.get("y") else None) == x["was"]:
            d["ann"][k] = {**(F or {}), **x.get("ann", {})}
            for i, v in enumerate(x.get("y0") or []):       # 직전 결산의 매출·영업이익·순이익만 바로잡기
                if v is not None:
                    d["ann"][k]["y"] = [[*d["ann"][k]["y"][0][:i + 1], v, *d["ann"][k]["y"][0][i + 2:]], *d["ann"][k]["y"][1:]]
    for k in keys:                                           # 분기 영업이익을 회사가 나중에 고쳐 낸 경우: hist/회사.json 의 fix.op
        for q, v in read_json(f"hist/{k.replace(':', '-')}.json", {}).get("fix", {}).get("op", {}).items():
            for i, p in enumerate(d["fin"][k]["points"]):
                if p[0] == q:
                    d["fin"][k]["points"][i] = [p[0], p[1], v, *p[3:]]
    names = {}
    for r in d["rows"]:
        k = f"{r[9]}:{r[1]}"
        if k in keys:
            names.setdefault(k, [r[2], []])[1].append(r[0])
    inv = read_json("data/inv.json", {})
    book, est, eps = read_json("data/px.json", {}), read_json("data/est.json", {}), read_json("data/eps.json", {})
    for c in cfg:
        if c["third"] == "inv" and c.get("cik"):
            try:
                inv.setdefault(c["k"], {}).update(inv_us(c["cik"]))
            except Exception as e:                      # 못 받으면 지난번 것으로
                print("! 재고(SEC)", c["k"], e)
    try:
        inv_jp(inv, {c["k"][3:] for c in cfg if c["third"] == "inv" and c["k"].startswith("jp:")}, eps)
    except Exception as e:
        print("! 재고(TDnet)", e)
    for k, e in eps.items():                             # 실적은 새로 나왔는데 순이익이 아직 없는 미국 회사만 묻는다
        p = [q[0] for q in d["fin"].get(k, {}).get("points", []) if qn(q[0]) is not None and q[1] is not None]
        if e.get("cik") and p and max(map(qn, p)) > max(map(qn, e["ni"])):
            try:
                eps_us(e["cik"], e)
            except Exception as x:
                print("! 순이익(SEC)", k, x)
    for k, e in book.items():
        px_day(book, k, px.get(k), e)
    capex = read_json("data/capex.json", {})
    for x, a in CAPEX.items():
        try:
            capex.setdefault(x, {}).update(capex_us(*a))
        except Exception as e:
            print("! 설비투자(SEC)", x, e)
    try:
        nq = json.loads(get(RAW + "nq_cons_auto.json"))["stocks"]
    except Exception as e:
        nq = {}
        print("! 매출 전망", e)
    nq.update({k: v for k, v in twc.items() if v})
    nq.update({k: x["cons"] for k, x in read_json("info/fix.json", {}).items() if x.get("cons") and (d["ann"].get(k) or {}).get("fixed")})
    prev = {c["k"]: c for c in read_json("data/site.json", {}).get("cos", [])}
    cos, bad, GS = [], 0, guide_src(keys)
    for c in cfg:
        try:
            o = company(c, d, px, inv, names, capex, today, (prev.get(c["k"]) or {}).get("deep"))
            if "deep" in o:
                o["deep"]["gd"] = guide(c["k"], GS, [] if c.get("half") else d["fin"][c["k"]]["points"])
            q = nq.get(c["k"])
            if c["k"] == "us:GMAB" and q and max([x["rev"] for x in q.get("q", []) if x.get("rev")] or [0]) > 3 * o["rev"][o["n"] - 1]:
                r = 6.952      # 자료가 덴마크 크로네를 달러로 적음. 2026.12.28 환율
                q = {**q, **{z: [{**x, "rev": x["rev"] / r} if x.get("rev") else x for x in q.get(z, [])] for z in "qy"}}
            if q and q.get("cur") == o["cur"]:
                o["fw"] = ahead(o["rev"], o["n"], q)
            if not o.get("fw") and (p := prev.get(c["k"]) or {}).get("fw") and p["n"] == o["n"]:
                o["fw"] = p["fw"]
            if not o.get("fw"):
                o.pop("fw", None)
            if "mkt" in o.get("deep", {}):
                market(c["k"], o["deep"], d, names[c["k"]][1], book, est, eps, today, c.get("ert"))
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
    global YR
    YR = 4
    dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"))
    cap = caps(cos)
    whole = {"day": today, "cos": cos, "cap": cap, "pf": peer_fin(cos, d)}
    site = dump(whole)
    (HERE / "data/inv.json").write_text(json.dumps(inv, ensure_ascii=False, indent=0), encoding="utf-8")
    (HERE / "data/px.json").write_text(json.dumps(book, separators=(",", ":")), encoding="utf-8")
    (HERE / "data/eps.json").write_text(json.dumps(eps, separators=(",", ":")), encoding="utf-8")
    (HERE / "data/est.json").write_text(json.dumps(est, ensure_ascii=False, indent=0), encoding="utf-8")
    (HERE / "data/capex.json").write_text(json.dumps(capex, ensure_ascii=False, indent=0), encoding="utf-8")
    (HERE / "data/site.json").write_text(site, encoding="utf-8")
    page(whole, dump)
    print(f"{len(cos)}개 회사, 실패 {bad}")


if __name__ == "__main__":
    if sys.argv[1:] == ["page"]:           # 자료는 새로 받지 않고 화면만 다시 만든다(template.html·key.js·story 를 고쳐 볼 때)
        page(read_json("data/site.json", {}), lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")))
    else:
        main()
