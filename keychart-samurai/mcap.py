#!/usr/bin/env python3
"""피어 시가총액 비교: 야후 주별 주가 x 그때 주식 수 x 그 주 환율 → data/mcap.json (억 원). GitHub Actions 가 build.py 앞에서 돌린다."""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import build

HERE = Path(__file__).parent
Y = "https://query1.finance.yahoo.com"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
EU = {"ABBN": "ABBN.SW", "ADS": "ADS.DE", "BANB": "BANB.SW", "ENR": "ENR.DE", "HM.B": "HM-B.ST", "IFX": "IFX.DE", "ITX": "ITX.MC", "LONN": "LONN.SW", "SIE": "SIE.DE"}
KQ = {"196170"}
W0 = date(2016, 12, 26)                       # 첫 주 월요일


def sym(k):
    m, c = k.split(":")
    return {"us": c.replace(".", "-"), "jp": c + ".T", "hk": c.lstrip("0").zfill(4) + ".HK", "kr": c + (".KQ" if c in KQ else ".KS"), "eu": EU.get(c), "y": c}[m]


def get(u):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30) as r:
                return json.loads(r.read())
        except Exception as e:                # noqa: BLE001
            if i == 3 or "404" in str(e):
                raise
            time.sleep(3 * (i + 1))


def chart(s):
    """주 번호 -> 그 주 종가, 통화"""
    r = get(f"{Y}/v8/finance/chart/{urllib.parse.quote(s)}?range=11y&interval=1wk&events=split")["chart"]["result"][0]
    out = {}
    for t, c in zip(r.get("timestamp") or [], r["indicators"]["quote"][0].get("close") or []):
        d = date(1970, 1, 1) + timedelta(seconds=t + (r["meta"].get("gmtoffset") or 0))
        i = (d - W0).days // 7
        if c and i >= 0:
            out[i] = c
    return out, r["meta"]["currency"]


def norm(L):
    """액면분할로 생긴 배수를 없앤다. 뒤에서부터 견준다."""
    L = [list(x) for x in L]
    for i in range(len(L) - 2, -1, -1):
        r = L[i + 1][1] / L[i][1]
        if .72 < r < 1.4:
            continue
        c = [f for n in (2, 3, 4, 5, 6, 8, 10, 15, 20, 25, 50, 1000) for f in (n, 1 / n) if abs(r / f - 1) < .12]
        if c:
            L[i][1] *= min(c, key=lambda f: abs(r / f - 1))
    return L


def shares(s):
    n = int(time.time())
    t = "annualOrdinarySharesNumber,quarterlyOrdinarySharesNumber"
    j = get(f"{Y}/ws/fundamentals-timeseries/v1/finance/timeseries/{urllib.parse.quote(s)}?symbol={urllib.parse.quote(s)}&type={t}&period1=1420070400&period2={n}")
    a = {}
    for r in j["timeseries"]["result"]:
        for k, v in r.items():
            if k.endswith("OrdinarySharesNumber"):
                for x in v:
                    if x and x["reportedValue"]["raw"]:
                        a[x["asOfDate"]] = x["reportedValue"]["raw"]
    return norm(sorted(a.items()))


def main():
    P = json.loads((HERE / "mcap/peers.json").read_text())
    SH = json.loads((HERE / "mcap/sh.json").read_text())
    f = HERE / "data/mcap.json"
    old = json.loads(f.read_text()) if f.exists() else {}
    keys = sorted({k for k, v in P.items() if v} | {p[0] for v in P.values() for p in v})
    t = build.get(build.ES)
    i = t.index(">", t.index('<script id="payload"')) + 1
    d = json.loads(t[i:t.index("</script>", i)])
    cap = {k: v["m"] * v["k"] for k, v in (d.get("ann") or {}).items() if v.get("m") and v.get("k")}      # 원

    def one(k):
        try:
            p, cur = chart(sym(k))
            L = SH.get(k)
            raw = None
            if not L or k not in cap:
                raw = shares(sym(k))
                L = L or [[a[:7], b / raw[-1][1]] for a, b in raw] if raw else L
            return k, p, cur, L or [], raw[-1][1] if raw else None
        except Exception as e:                # noqa: BLE001
            print("못 받음", k, repr(e)[:90])
            return k, None, None, None, None
    with ThreadPoolExecutor(4) as ex:
        R = list(ex.map(one, keys))
    fx = {"USD": None}
    for c in {r[2] for r in R if r[2]} | {"KRW"}:
        if c != "USD":
            fx[c] = chart(c + "=X")[0]
    n = max(max(r[1]) for r in R if r[1])

    def at(m, w):                             # 그 주 값, 없으면 앞 주
        return next((m[x] for x in range(w, max(-1, w - 6), -1) if x in m), None) or m[min(m, key=lambda x: abs(x - w))]
    out = {}
    for k, p, cur, L, now in R:
        if not p:
            continue
        for i in sorted(p)[1:-1]:             # 한 주만 튄 틀린 종가
            a, b = p.get(i - 1), p.get(i + 1)
            if a and b and .7 < a / b < 1.4 and not .4 < p[i] / a < 2.5:
                p[i] = (a + b) / 2
        last = max(p)
        rate = lambda i: at(fx["KRW"], i) / (1 if cur == "USD" else at(fx[cur], i))      # 그 주 1단위 = 몇 원
        c = cap.get(k)
        if not c:
            if not now:
                print("주식 수 없음", k)
                continue
            c = now * p[last] * rate(last)
        w, i0 = [], min(p)
        for i in range(i0, n + 1):
            if i not in p and (i > last + 3 or i - 1 not in p):
                w.append(None)
                continue
            s, ym = 1, (W0 + timedelta(days=7 * i)).isoformat()[:7]
            for a, v in L:                    # 그 달에 가장 가까운 앞뒤 값
                s = v
                if a >= ym:
                    break
            v = c * p.get(i, p.get(i - 1, 0)) / p[last] * s * rate(i) / rate(last) / 1e8
            w.append(float(f"{v:.4g}"))
        out[k] = [i0, w]
    lost = [k for k in old.get("s", {}) if k not in out and k in keys]
    for k in lost:
        out[k] = old["s"][k]
    if len(out) < len(keys) * .8:
        sys.exit(f"너무 많이 못 받음: {len(out)}/{len(keys)}")
    f.write_text(json.dumps({"w0": W0.isoformat(), "s": out}, separators=(",", ":")))
    print("시가총액", len(out), "/", len(keys), "옛 값 유지", lost)


main()
