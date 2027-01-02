#!/usr/bin/env python3
"""회사 밖에서 먼저 보이는 숫자(ext/) 가운데 키 없이 받는 것만 새로 붙인다. GitHub Actions 가 build.py 앞에서 돌린다.
대만거래소 월매출(폭스콘·TSMC), 미국 인구조사국 데이터센터 건설, 미국 연준 자료실 인디드 공고.
한 곳을 못 받아도 옛 값을 두고 다음 곳으로 간다."""
import calendar
import csv
import hashlib
import importlib.util
import io
import json
import os
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python-urllib"}), timeout=60) as r:
        return r.read()


def qkey(q):
    return int(q[2:]) * 4 + int(q[0])


def qyoy(D):
    """{(해, 자리): 값} -> 분기별 YoY. 아직 안 끝난 분기는 나온 달(날)만 지난해 같은 달(날)과 견준다."""
    a, b = defaultdict(float), defaultdict(float)
    for (y, *p), v in D.items():
        w = D.get((y - 1, *p))
        if w:
            q = f"{(p[0] + 2) // 3}Q{y % 100:02d}"
            a[q] += v
            b[q] += w
    return {q: round((a[q] / b[q] - 1) * 100, 1) for q in a}


def merge(f, h, new, key, cap):
    """이미 있는 칸은 가까울 때만(원자료 수정) 고치고, 새 칸은 이어지는 것만 붙인다."""
    p = HERE / "ext" / f
    j = json.loads(p.read_text())
    x = next(x for x in j["x"] if x["h"] == h)
    R = dict(map(tuple, x["r"]))
    last = max(R, key=key)
    for q in sorted(new, key=key)[-12:]:         # 최근 3년만
        if key(q) <= key(last):
            if q in R and abs(new[q] - R[q]) <= cap:
                R[q] = new[q]
            elif q in R:
                print("크게 달라 안 고침", f, q, R[q], new[q])
        elif key(q) == key(last) + 1:
            R[q], last = new[q], q
    r = [[q, R[q]] for q in sorted(R, key=key)]
    if r != x["r"]:
        x["r"] = r
        p.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")))
        print("고침", f, h, r[-1])


def mkey(s):
    return int(s[:4]) * 12 + int(s[5:])


def taiwan():
    J = json.loads(get("https://openapi.twse.com.tw/v1/opendata/t187ap05_L"))
    for code, f, name in (("2317", "us-NVDA.json", "폭스콘"), ("2330", "us-TSM.json", "TSMC"), ("3231", "us-DELL.json", "위스트론")):
        r = next(r for r in J if r["公司代號"] == code)
        ym = f"{int(r['資料年月'][:-2]) + 1911}-{r['資料年月'][-2:]}"
        v, w = float(r["營業收入-當月營收"]) / 1e6, float(r["營業收入-去年當月營收"]) / 1e6
        merge(f, f"{name} 월매출", {ym: round(v) if v >= 1000 or code in ("2317", "3231") else round(v, 1)}, mkey, 30)
        merge(f, f"{name} 월매출 YoY", {ym: round((v / w - 1) * 100, 1)}, mkey, 3)


def census():
    z = zipfile.ZipFile(io.BytesIO(get("https://www.census.gov/construction/c30/xlsx/privtime.xlsx")))
    ss = ["".join(t.text or "" for t in s.iter(N + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
    col, D = None, {}
    for r in ET.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(N + "row"):
        d = {}
        for c in r:
            v = c.find(N + "v")
            if v is not None:
                d[re.sub(r"\d", "", c.get("r"))] = ss[int(v.text)] if c.get("t") == "s" else v.text
        col = col or next((k for k, v in d.items() if v.strip() == "Data center"), None)
        m = re.match(r"([A-Z][a-z]{2})-(\d\d)", d.get("A", ""))
        if m and d.get(col):
            D[2000 + int(m[2]), MON.index(m[1]) + 1] = float(d[col])
    merge("us-POWL.json", "미국 데이터센터 건설 지출 YoY", qyoy(D), qkey, 12)


def indeed():
    D = {}
    for a, v in list(csv.reader(io.StringIO(get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=IHLIDXUS&cosd=2020-02-01").decode())))[1:]:
        if v and v != ".":
            D[int(a[:4]), int(a[5:7]), int(a[8:])] = float(v)
    merge("jp-6098.json", "미국 인디드 구인 공고 수 YoY", qyoy(D), qkey, 5)


def npmdays(pkg, today, full):
    """하루치 다운로드. 처음(full)은 2018년부터 전부, 그 뒤에는 최근 800일"""
    D, a = {}, (today - date(2018, 1, 1)).days if full else 800
    while a > 0:
        b = max(1, a - 399)
        try:
            for t in (5, 15, 30, 0):         # 잇따라 부르면 잠깐 막히므로 쉬었다가 다시
                try:
                    J = json.loads(get(f"https://api.npmjs.org/downloads/range/{today - timedelta(a)}:{today - timedelta(b)}/{pkg}"))["downloads"]
                    break
                except urllib.error.HTTPError as e:
                    if e.code in (400, 404) or not t:
                        raise
                    time.sleep(t)
            time.sleep(1)
        except urllib.error.HTTPError as e:
            if a <= 800 or e.code not in (400, 404):      # 도구가 나오기 전 기간은 없을 수 있음
                raise
            J = []
        D.update((x["day"], x["downloads"]) for x in J)
        a = b - 1
    return D


def steady(Y):
    """증가율이 튀는 첫 시기(바탕이 너무 작음)는 떼고, 뒤에서부터 이어지는 분기만"""
    o = {}
    for q in sorted(Y, key=qkey, reverse=True):
        if o and (qkey(q) != qkey(min(o, key=qkey)) - 1 or Y[q] > 500):
            break
        o[q] = Y[q]
    return o


def npm():
    """개발자 도구 다운로드(npm 공개 집계). 받은 달의 하루 평균을 통째로 바꿔 넣는다. 이번 달은 열흘이 지나야 붙인다."""
    today = date.today()
    for f, h, pkg, yoy in (("us-NET.json", "랭글러 다운로드, 일평균", "wrangler", 0),
                           ("us-PLTR.json", "앱 개발 도구 다운로드, 일평균", "@osdk/client", 0),
                           ("us-SHOP.json", "쇼피파이 개발 도구 다운로드, 일평균", "@shopify/cli", 0),
                           ("us-SNOW.json", "자바스크립트용 연결 도구 다운로드 YoY", "snowflake-sdk", 1)):
        try:
            p = HERE / "ext" / f
            j = json.loads(p.read_text())
            full = not j.get("full")
            D = {tuple(map(int, d.split("-"))): v for d, v in npmdays(pkg, today, full).items() if v}
            if yoy and full:
                x = next(x for x in j["x"] if x["h"] == h)
                R = steady(qyoy(D)) | dict(map(tuple, x["r"]))
                x["r"], j["full"] = [[q, R[q]] for q in sorted(R, key=qkey)], 1
                p.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")))
                print("고침", f, h, x["r"][0], x["r"][-1])
                continue
            if yoy:
                merge(f, h, {q: v for q, v in qyoy(D).items() if qkey(q) >= qkey(f"{(today.month + 2) // 3}Q{today.year % 100:02d}") - 3}, qkey, 60)
                continue
            x = next(x for x in j["x"] if x["h"] == h)
            R, S = dict(map(tuple, x["r"])), defaultdict(list)
            for (y, m, _), v in D.items():
                S[f"{y}-{m:02d}"].append(v)
            for ym, v in S.items():
                if len(v) >= 10 and (full or ym >= f"{today.year - 1}-{today.month:02d}"):
                    n = sum(v) / len(v) / x["m"]
                    if full and ym < x["r"][0][0] and n < .1:      # 거의 안 쓰이던 때는 뺌
                        continue
                    R[ym] = round(n) if n >= 9.95 else round(n, 1)
            r = [[k, R[k]] for k in sorted(R)]
            if r != x["r"] or full:
                x["r"], j["full"] = r, 1
                p.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")))
                print("고침", f, h, r[0], r[-1])
        except Exception as e:
            print("못 받음 npm", pkg, repr(e)[:150])


MAKE = {"엑스포": "expo", "캐패시터": "@capacitor/core"}      # 리액트 네이티브와 나란히 보는 앱 제작 도구
ADT = {"us-U.json": ("unity-levelplay-mediation", "ironsource-mediation"), "us-APP.json": ("react-native-applovin-max",)}   # 유니티는 새 도구와 옛 도구(25년 12월 종료)를 더함


def adtool():
    """유니티·앱러빈 광고 연결 도구: 주간 합계, 둘의 주간·월 합계(다 지난 달만)와 월 YoY, 앱 제작 도구 셋의 월 합계와 YoY, 앱 제작 도구 셋(리액트 네이티브, 엑스포, 캐패시터)과의 YoY 비교(npm 공개 집계)."""
    today, W = date.today(), {}
    full = not all(json.loads((HERE / "ext" / f).read_text()).get("full") for f in ADT)
    for pkg in ("react-native", *MAKE.values(), *(x for v in ADT.values() for x in v)):
        W[pkg] = npmdays(pkg, today, full)
    adfill(W, today, full)


def adfill(W, today, full=False):
    ok = sorted(d for d, v in W["react-native"].items() if v)        # 전체가 0인 날은 집계가 아직 안 나온 날
    Y = {"all": {d: W["react-native"][d] for d in ok}}
    for f, v in ADT.items():
        Y[f] = {d: sum(W[x].get(d, 0) for x in v) for d in ok}
    Y |= {n: {d: W[x].get(d, 0) for d in ok} for n, x in MAKE.items()}
    lo = f"{(today.month + 2) // 3}Q{today.year % 100:02d}"
    wk, mo, my, yy, cut = {}, {}, {}, {}, f"{today.year - 1}-{today.month:02d}"
    for f, D in Y.items():
        w, m = defaultdict(list), defaultdict(list)
        for d, v in D.items():
            t = date.fromisoformat(d)
            w[(t + timedelta((2 - t.weekday()) % 7)).isoformat()].append(v)       # 목~수 7일, 끝나는 수요일로 적음
            m[d[:7]].append(v)
        wk[f] = {k: sum(v) for k, v in w.items() if len(v) == 7}
        M = {k: sum(v) for k, v in m.items() if len(v) >= calendar.monthrange(int(k[:4]), int(k[5:]))[1] - 2}
        mo[f] = {k: n for k, n in M.items() if full or k >= cut}
        ly = lambda k: sum(D.get(f"{int(d[:4]) - 1}{d[4:]}", 0) for d in D if d[:7] == k)      # 지난해 같은 날짜끼리. 너무 적으면(광고 도구 2천, 제작 도구 10만 건) 비움
        my[f] = {k: round((n / b - 1) * 100) for k, n in mo[f].items() if (b := ly(k)) >= (2000 if f in ADT else 1e5)}
        yy[f] = {q: round(v) for q, v in qyoy({tuple(map(int, d.split("-"))): v for d, v in D.items()}).items() if full or qkey(q) >= qkey(lo) - 3}
        if full:                              # 아직 아무도 안 쓰던 때(0)와 증가율이 튀는 첫 시기는 뺌
            wk[f], mo[f] = ({k: n for k, n in Z.items() if k >= next((a for a in sorted(Z) if Z[a] >= 10), "")} for Z in (wk[f], mo[f]))
            yy[f] = steady(yy[f])
    man, key = lambda n: round(n / 1e4) if n >= 99500 else round(n / 1e4, 1), lambda s: s["n"] if s["n"] in MAKE else "all"
    for f in ADT:
        o = next(x for x in ADT if x != f)
        p = HERE / "ext" / f
        j = json.loads(p.read_text())
        old = json.dumps(j)
        X = {x["a"]: x for x in j["x"] if "a" in x}
        for r, n in ((X["wk"]["r"], wk[f]), (X["wv"]["r"], wk[f]), (X["wv"]["v"]["r"], wk[o]), (X["mo"]["r"], mo[f]), (X["mo"]["v"]["r"], mo[o]), (X["my"]["r"], my[f]), (X["my"]["v"]["r"], my[o]),
                     *((s["r"], {k: man(n) for k, n in mo[key(s)].items()}) for s in (X["mk"], *X["mk"]["w"])), *((s["r"], my[key(s)]) for s in (X["mky"], *X["mky"]["w"])), (X["yy"]["r"], yy[f]), (X["yy"]["v"]["r"], yy["all"]), *((s["r"], yy[s["n"]]) for s in X["yy"]["w"])):
            R = dict(map(tuple, r)) | n
            r[:] = [[k, R[k]] for k in sorted(R, key=lambda k: (qkey(k), "") if "Q" in k else (0, k))]
        for a, b in (("my", "mo"), ("mky", "mk")):        # 증가율 차트의 날짜 줄을 원숫자 차트와 맞춤
            if X[a]["r"][0][0] > (s := X[b]["r"][0][0]):
                X[a]["r"].insert(0, [s, None])
        if full:                              # 둘 다 있는 때부터
            for k in ("wv", "mo", "yy"):
                K = (lambda a: (qkey(a), "")) if k == "yy" else (lambda a: (0, a))
                s = max((X[k]["r"][0][0], X[k]["v"]["r"][0][0]), key=K)
                for o in (X[k], X[k]["v"], *X[k].get("w", ())):
                    o["r"] = [r for r in o["r"] if K(r[0]) >= K(s)]
            j["full"] = 1
        if json.dumps(j) != old:
            p.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")))
            print("고침", f, X["wk"]["r"][-1])



UPM = {"유니티 광고": "unity", "앱러빈 광고": "applovin", "메타 광고": "metaaudiencenetwork"}
NET = {"유니티 광고": ("unity", "unity"), "앱러빈 광고": ("applovin", "applovin"), "메타 광고": ("meta", "facebook")}      # 같은 도구의 플러터(펍데브) 이름, 리액트 네이티브(npm) 이름


def gametool():
    """유니티로 만든 게임에 구글 광고를 쓰면서 유니티·앱러빈·메타 광고도 받으려고 까는 도구: 월 합계, YoY, 구글 광고 도구 100건당(오픈유피엠 공개 집계)."""
    today, M, G = date.today(), {}, {}
    for n, x in {"": "", **{n: ".mediation." + x for n, x in UPM.items()}}.items():
        D = {x["day"]: x["downloads"] for x in json.loads(get(f"https://package.openupm.com/downloads/range/2024-01-01:{today}/com.google.ads.mobile{x}"))["downloads"]}
        M[n], G[n] = defaultdict(int), D
        for d, v in D.items():
            if d[:7] < max(D)[:7]:             # 다음 달 숫자가 나온 달만 = 다 지난 달
                M[n][d[:7]] += v
    ga_fill(M)
    net_fill({n: (pubweeks("gma_mediation_" + a), npmdays("@react-native-google-mobile-ads/" + b, today, False), G[n]) for n, (a, b) in NET.items()})


def pubweeks(pkg):
    """플러터 도구의 주간 다운로드 {끝나는 날: 건}. 펍데브는 최근 52주만 보여 주므로 지난 달 숫자는 ext/ 에 쌓아 둔 것을 쓴다"""
    def find(o):
        if isinstance(o, dict):
            return o.get("weeklyVersionDownloads") or next((r for v in o.values() if (r := find(v))), None)
    w = find(json.loads(get(f"https://pub.dev/api/packages/{pkg}/metrics")))
    e = date.fromisoformat(w["newestDate"][:10])
    return {(e - timedelta(7 * i)).isoformat(): v for i, v in enumerate(w["totalWeeklyDownloads"])}


def net_fill(S):
    """광고 네트워크 연동 도구 월 다운로드 = 플러터 + 리액트 네이티브 + 유니티 엔진. 플러터는 주 합계를 7일로 나눠 달에 넣는다.
    1일부터 있고 끝이 이틀 넘게 비지 않은 달만 적고, 빈 날은 다음 주에 채워진다."""
    Z = {}
    for n, (F, R, G) in S.items():
        m, c = defaultdict(float), defaultdict(list)
        for e, v in F.items():
            for i in range(7):
                d = (date.fromisoformat(e) - timedelta(i)).isoformat()
                m[d[:7]] += v / 7 + R.get(d, 0) + G.get(d, 0)
                c[d[:7]].append(d)
        Z[n] = {k: round(v) for k, v in m.items() if k + "-01" in c[k] and len(c[k]) >= calendar.monthrange(int(k[:4]), int(k[5:]))[1] - 2}
    for f in ADT:
        p = HERE / "ext" / f
        j = json.loads(p.read_text())
        x = next(x for x in j["x"] if x.get("a") == "net")
        old = json.dumps(j)
        for s in (x, x["v"], *x["w"]):
            R = dict(map(tuple, s["r"])) | Z[s["n"]]
            s["r"] = [[k, R[k]] for k in sorted(R)]
        if json.dumps(j) != old:
            p.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")))
            print("고침", f, "연동 도구", x["r"][-1])


def ga_fill(M):
    one = lambda v: round(v) if v >= 9.95 else round(v, 1)
    ly = lambda m, k: m.get(f"{int(k[:4]) - 1}{k[4:]}", 0)
    Z = {n: {"gm": {k: v for k, v in m.items() if k >= "2024-09"},
             "gy": {"2024-09": None, **{k: round((v / ly(m, k) - 1) * 100) for k, v in m.items() if k >= "2025-01" and ly(m, k) >= 150}},      # 지난해 같은 달이 150건도 안 되면 비움
             "gr": {k: one(v / M[""][k] * 100) for k, v in m.items() if k >= "2024-09" and M[""].get(k)}} for n, m in M.items() if n}
    for f in ADT:
        p = HERE / "ext" / f
        j = json.loads(p.read_text())
        old = json.dumps(j)
        for x in j["x"]:
            if x.get("a") in ("gm", "gy", "gr"):
                for s in (x, x["v"], *x["w"]):
                    R = dict(map(tuple, s["r"])) | Z[s["n"]][x["a"]]
                    s["r"] = [[k, R[k]] for k in sorted(R)]
        if json.dumps(j) != old:
            p.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")))
            print("고침", f, next(x for x in j["x"] if x.get("a") == "gm")["r"][-1])


def own(code):
    """일본 회사가 매달 자기 사이트에 올리는 매출. {달: [올해, 작년]} (전년비만 주는 곳은 작년 = 100)"""
    out, t = {}, date.today()
    if code == "3563":                        # 스시로 국내 기존점. 회계연도는 10월에 시작
        h = get("https://xml.irpocket.com/3563/JS/custom-monthly00a.js").decode("utf-8", "ignore")
        L = [re.findall(r'"([^"]*)"|(?<=,)\s*(?=,)', x) for x in re.findall(r"'cols': \[(.*?)\]", h)]
        head, row = L[0], next(x for x in L if x[0] == "既存店売上高")
        head = [x for x in head if x]
        y0 = t.year if t.month >= 11 else t.year - 1          # 10월분은 11월에 나온다
        for m, v in zip(head, row[1:]):
            k = re.fullmatch(r"(\d+)月", m)
            if k and v:
                out[f"{y0 + (int(k[1]) < 10)}-{int(k[1]):02d}"] = [float(v), 100.0]
    elif code == "9983":                      # 유니클로 일본 기존점과 온라인
        h = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", get("https://www.fastretailing.com/jp/ir/monthly/").decode("utf-8", "ignore")))
        m = re.search(r"(\d{4})年8月期（(\d+)月度）の売上推移速報", h)
        v = re.search(r"売上高 (\d+\.\d) \d+\.\d \d+\.\d", h)
        y, k = int(m[1]), int(m[2])
        out[f"{y - (k >= 9)}-{k:02d}"] = [float(v[1]), 100.0]
    elif code == "4680":                      # 라운드원 일본 매출. 공시는 백만 엔, 여기는 엔
        from pypdf import PdfReader
        h = get("https://www.round1-group.co.jp/ir/financial-affairs/sales").decode("utf-8", "ignore")
        for u in re.findall(r'href="([^"]+uriage[^"]*\.pdf)"', h)[:2]:
            x = re.sub(r"\s+", " ", PdfReader(io.BytesIO(get(urllib.parse.urljoin("https://www.round1-group.co.jp/ir/financial-affairs/", u)))).pages[0].extract_text())
            m = re.search(r"（(\d{4}) ?年 ?[3３] ?月期） ?(\d+) ?月の売上", x)
            v = re.search(r"総売上 ?([\d,]+) ?[+＋△-]", x)
            y, k = int(m[1]), int(m[2])
            out[f"{y - (k >= 4)}-{k:02d}"] = [float(v[1].replace(",", "")) * 1e6, None]
    return out


def hiring(name, C={}):
    """인디드 채용 공고(업종별, 2020년 2월 = 100). 인디드 하이어링랩이 깃허브에 올리는 파일"""
    if not C:
        S = defaultdict(list)
        for r in csv.DictReader(io.StringIO(get("https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/master/US/job_postings_by_sector_US.csv").decode())):
            if r["variable"] == "total postings":
                S[r["display_name"], r["date"][:7]].append(float(r["indeed_job_postings_index"]))
        for (n, m), v in S.items():
            C.setdefault(n, {})[m] = sum(v) / len(v)
    return C[name]


def brazil(code):
    """브라질 중앙은행 시계열"""
    return {f"{r['data'][6:]}-{r['data'][3:5]}": float(r["valor"]) for r in json.loads(get(f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{code}/dados?formato=json&dataInicial=01/01/2016"))}


def launches():
    """스페이스엑스 분기 발사 횟수(더 스페이스 데브스 공개 목록). 이번 분기와 지난 분기만 다시 센다"""
    p, t = HERE / "ext/us-SPCX.json", date.today()
    j = json.loads(p.read_text())
    x, k = j["x"][0], t.year * 4 + (t.month - 1) // 3
    R, day = dict(map(tuple, x["r"])), lambda q: f"{q // 4}-{q % 4 * 3 + 1:02d}-01"
    for q in (k - 1, k):
        n = json.loads(get(f"https://ll.thespacedevs.com/2.2.0/launch/previous/?lsp__id=121&net__gte={day(q)}&net__lt={day(q + 1)}&limit=1&mode=list"))["count"]
        if n:
            R[f"{q % 4 + 1}Q{q // 4 % 100:02d}"] = n
    x["r"] = [[q, R[q]] for q in sorted(R, key=qkey)]
    rev = next(c["rev"] for c in json.loads((HERE / "data/site.json").read_text())["cos"] if c["k"] == "us:SPCX")
    x["v"]["r"] = [[f"{i % 4 + 1}Q{(8064 + i) // 4 % 100:02d}", round(v / 1e9, 1)] for i, v in enumerate(rev) if v]
    p.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")))
    print("스페이스엑스", x["r"][-1])


def quarter():
    """mo(달마다 [올해, 작년 같은 달])가 있는 파일: 새 달을 붙이고 분기 YoY 와 회사 매출 YoY(data/site.json)를 다시 셈. x.q 가 자료 이름(L 대만 종목번호, F 연준 자료실 이름, H 인디드 채용 업종, B 브라질 중앙은행 번호, J 일본 회사 자체 월매출)."""
    T, FD = {}, {}
    for u in ("https://openapi.twse.com.tw/v1/opendata/t187ap05_L", "https://www.tpex.org.tw/openapi/v1/mopsfin_t187ap05_O"):
        for i in range(3):                    # 대만 장외 거래소는 가끔 끊긴다
            try:
                for r in json.loads(get(u)):
                    T[r["公司代號"]] = r
                break
            except Exception as e:
                print("못 받음", u[:40], repr(e)[:150])
                time.sleep(8)
    site = HERE / "data/site.json"
    rev = {c["k"].replace(":", "-"): c["rev"] for c in json.loads(site.read_text())["cos"]} if site.exists() else {}
    for p in sorted((HERE / "ext").glob("*.json")):
        j = json.loads(p.read_text())
        if "mo" not in j:
            continue
        x, old = j["x"][0], json.dumps(j)
        kind, code = x["q"].split(" ", 1)
        try:
            if kind == "L":
                r = T[code]
                j["mo"][f"{int(r['資料年月'][:-2]) + 1911}-{r['資料年月'][-2:]}"] = [round(float(r["營業收入-當月營收"]) / 1e6, 3), round(float(r["營業收入-去年當月營收"]) / 1e6, 3)]
            elif kind == "J":
                for m, (v, w) in own(code).items():
                    w = w or j["mo"].get(f"{int(m[:4]) - 1}{m[4:]}", [None])[0]
                    if w:
                        j["mo"][m] = [v, w]
            else:
                if code not in FD and kind in "HB":
                    FD[code] = (hiring if kind == "H" else brazil)(code)
                if code not in FD:
                    D = defaultdict(list)
                    for a, v in list(csv.reader(io.StringIO(get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={code}&cosd=2016-01-01").decode())))[1:]:
                        if v and v != ".":
                            D[a[:7]].append(float(v))
                    FD[code] = {m: sum(v) / len(v) for m, v in D.items()}
                for m, v in FD[code].items():
                    w = FD[code].get(f"{int(m[:4]) - 1}{m[4:]}")
                    if w and m >= j.get("lo", "2017-01"):        # lo: 이 달부터만 그림
                        j["mo"][m] = [round(v, 3), round(w, 3)]
        except Exception as e:
            print("못 받음", p.name, repr(e)[:150])
        Q = {}
        for m, (v, w) in sorted(j["mo"].items()):
            a = Q.setdefault(int(m[:4]) * 4 + (int(m[5:]) - 1) // 3, [0, 0])
            a[0] += v
            a[1] += w
        nm = lambda q: f"{q % 4 + 1}Q{q // 4 % 100:02d}"
        x["r"] = [[nm(q), round((a / b - 1) * 100, 1)] for q, (a, b) in sorted(Q.items())]
        R = rev.get(p.stem)
        if R:
            v = [[nm(8064 + i), round((R[i] / R[i - 4] - 1) * 100, 1)] for i in range(4, len(R)) if 8064 + i >= min(Q) and R[i] and R[i - 4]]
            if len(v) >= len(x["v"]["r"]) and not j.get("kv"):        # kv: 회사 전체 매출이 아닌 선(수주 등)은 그대로
                x["v"]["r"] = v
        if json.dumps(j) != old:
            p.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")))
            print("고침", p.name, x["r"][-1])


def jpexport():
    """일본 재무성 무역통계(e-Stat, 키 없음)의 월별 수출액. 파일에 hs {"이름": ["세번 앞자리", ...]}, tr {"이름": {"2026-11": bil JPY}} 가 있으면 올해·작년을 다시 받아
    달마다 금액 차트(x 의 tq)와 분기 YoY 차트(x 의 tqy, 선이 둘이면 w 에 잇는다)를 다시 만든다. 후지필름의 자기테이프·즉석필름(2027-01-02)."""
    L = [(p, j) for p in sorted((HERE / "ext").glob("*.json")) for j in [json.loads(p.read_text())] if "hs" in j]
    if not L:
        return
    spec = importlib.util.spec_from_file_location("jpx", HERE.parent / "consumer-samurai/scripts/jp_exports.py")
    J = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(J)
    ym = [(int(y), int(m[-2:])) for y, m in re.findall(r"year=(\d{4})0(?:&amp;|&).*?month=(\d{8})", J.html.unescape(J.listing()))]
    Y, M = max(ym)
    mon = J.MON
    for y, upto in ((Y - 1, 12), (Y, M)):
        w = J.files(J.listing(y, upto))
        assert len(w) == 1, (y, "세계 합계 파일 수", len(w))
        t = J.fetch(f"https://www.e-stat.go.jp/stat-search/file-download?statInfId={w[0][1]}&fileKind=1").decode("utf-8-sig")
        R = list(csv.DictReader(io.StringIO(t)))
        assert R and all(r["Exp or Imp"] == "1" and int(r["Year"]) == y for r in R[:50]), "방향·연도가 다름"
        for _, j in L:
            for n, pre in j["hs"].items():
                S = [r for r in R if r["HS"].strip("' ").startswith(tuple(pre))]
                assert S, (n, y, "세번을 찾지 못함")
                for m in range(1, upto + 1):
                    j["tr"][n][f"{y}-{m:02}"] = round(sum(int(r["Value-" + mon[m - 1]]) for r in S) / 1e6, 2)
    for p, j in L:
        Q = {}
        for n, d in j["tr"].items():
            o = Q.setdefault(n, {})
            for m, v in d.items():
                o.setdefault(int(m[:4]) * 4 + (int(m[5:]) - 1) // 3, []).append(v)
        nm = lambda q: f"{q % 4 + 1}Q{q // 4 % 100:02d}"
        yo = lambda n: [[nm(q), round((sum(v) / sum(Q[n][q - 4]) - 1) * 100, 1)] for q, v in sorted(Q[n].items()) if len(v) == 3 and len(Q[n].get(q - 4, [])) == 3]
        for x in j["x"]:
            if x.get("tq"):
                x["r"] = [[m, v] for m, v in sorted(j["tr"][x["tq"]].items())]
            if x.get("tqy"):
                x["r"] = yo(x["tqy"])
                for s in x.get("w", []):
                    s["r"] = yo(s["tqy"])
        s = json.dumps(j, ensure_ascii=False, separators=(",", ":"))
        if s != p.read_text():
            p.write_text(s)
            print("고침", p.name, f"{Y}-{M:02}", {n: d[f"{Y}-{M:02}"] for n, d in j["tr"].items()})


def skip():
    """회사를 올릴 때(push)는 쉰다. 전부 새로 받는 일은 하루 두 번 정해진 시간에 한다. 이 파일을 고쳤을 때는 올릴 때도 돈다"""
    p, h = HERE / "data/ran-extup.txt", hashlib.sha1(Path(__file__).read_bytes()).hexdigest()
    if os.environ.get("GITHUB_EVENT_NAME") == "push" and p.exists() and p.read_text() == h:
        return True
    p.write_text(h)


for f in () if skip() else (taiwan, census, indeed, npm, adtool, gametool, launches, quarter, jpexport):
    try:
        f()
    except Exception as e:               # 한 곳이 막혀도 화면은 만들어야 한다
        print("못 받음", f.__name__, repr(e)[:150])
