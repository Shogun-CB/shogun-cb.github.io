#!/usr/bin/env python3
"""회사 밖에서 먼저 보이는 숫자(ext/) 가운데 키 없이 받는 것만 새로 붙인다. GitHub Actions 가 build.py 앞에서 돌린다.
대만거래소 월매출(폭스콘·TSMC), 미국 인구조사국 데이터센터 건설, 미국 연준 자료실 인디드 공고.
한 곳을 못 받아도 옛 값을 두고 다음 곳으로 간다."""
import csv
import io
import json
import re
import time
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


def npm():
    """개발자 도구 다운로드(npm 공개 집계). 받은 달의 하루 평균을 통째로 바꿔 넣는다. 이번 달은 열흘이 지나야 붙인다."""
    today = date.today()
    for f, h, pkg, yoy in (("us-NET.json", "랭글러 다운로드, 일평균", "wrangler", 0),
                           ("us-PLTR.json", "앱 개발 도구 다운로드, 일평균", "@osdk/client", 0),
                           ("us-SHOP.json", "쇼피파이 개발 도구 다운로드, 일평균", "@shopify/cli", 0),
                           ("us-APP.json", "앱러빈 광고 연결 도구 다운로드, 일평균", "react-native-applovin-max", 0),
                           ("us-SNOW.json", "자바스크립트용 연결 도구 다운로드 YoY", "snowflake-sdk", 1)):
        try:
            D = {}
            for a, b in ((800, 401), (400, 1)):
                u = f"https://api.npmjs.org/downloads/range/{today - timedelta(a)}:{today - timedelta(b)}/{pkg}"
                for x in json.loads(get(u))["downloads"]:
                    if x["downloads"]:
                        D[tuple(map(int, x["day"].split("-")))] = x["downloads"]
            if yoy:
                merge(f, h, {q: v for q, v in qyoy(D).items() if qkey(q) >= qkey(f"{(today.month + 2) // 3}Q{today.year % 100:02d}") - 3}, qkey, 60)
                continue
            p = HERE / "ext" / f
            j = json.loads(p.read_text())
            x = next(x for x in j["x"] if x["h"] == h)
            R, S = dict(map(tuple, x["r"])), defaultdict(list)
            for (y, m, _), v in D.items():
                S[f"{y}-{m:02d}"].append(v)
            for ym, v in S.items():
                if len(v) >= 10 and ym >= f"{today.year - 1}-{today.month:02d}":
                    n = sum(v) / len(v) / x["m"]
                    R[ym] = round(n) if n >= 9.95 else round(n, 1)
            r = [[k, R[k]] for k in sorted(R)]
            if r != x["r"]:
                x["r"] = r
                p.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")))
                print("고침", f, h, r[-1])
        except Exception as e:
            print("못 받음 npm", pkg, repr(e)[:150])


def quarter():
    """mo(달마다 [올해, 작년 같은 달])가 있는 파일: 새 달을 붙이고 분기 YoY 와 회사 매출 YoY(data/site.json)를 다시 셈. x.q 가 자료 이름(L 대만 종목번호, F 연준 자료실 이름)."""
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
        kind, code = x["q"].split(" ")
        try:
            if kind == "L":
                r = T[code]
                j["mo"][f"{int(r['資料年月'][:-2]) + 1911}-{r['資料年月'][-2:]}"] = [round(float(r["營業收入-當月營收"]) / 1e6, 3), round(float(r["營業收入-去年當月營收"]) / 1e6, 3)]
            else:
                if code not in FD:
                    D = defaultdict(list)
                    for a, v in list(csv.reader(io.StringIO(get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={code}&cosd=2020-01-01").decode())))[1:]:
                        if v and v != ".":
                            D[a[:7]].append(float(v))
                    FD[code] = {m: sum(v) / len(v) for m, v in D.items()}
                for m, v in FD[code].items():
                    w = FD[code].get(f"{int(m[:4]) - 1}{m[4:]}")
                    if w and m >= "2021-01":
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
            if len(v) >= len(x["v"]["r"]):
                x["v"]["r"] = v
        if json.dumps(j) != old:
            p.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")))
            print("고침", p.name, x["r"][-1])


for f in (taiwan, census, indeed, npm, quarter):
    try:
        f()
    except Exception as e:               # 한 곳이 막혀도 화면은 만들어야 한다
        print("못 받음", f.__name__, repr(e)[:150])
