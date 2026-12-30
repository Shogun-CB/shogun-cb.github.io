#!/usr/bin/env python3
"""피어 시가총액 비교 data/mcap.json (주별, 억 원)을 갱신한다. GitHub Actions 가 build.py 앞에서 돌린다.
어닝사무라이에 있는 회사는 그쪽의 지금 시가총액을 이번 주 값으로 붙이고(요청 한 번),
거기 없는 유럽·중국 회사와 옛 자료가 없는 회사만 야후에서 천천히 받는다. 야후가 막으면(429) 바로 멈추고 다음 번에 이어서 받는다."""
import json
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

import build

HERE = Path(__file__).parent
Y = "https://query1.finance.yahoo.com"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
EU = {"ABBN": "ABBN.SW", "ADS": "ADS.DE", "BANB": "BANB.SW", "ENR": "ENR.DE", "HM.B": "HM-B.ST", "IFX": "IFX.DE", "ITX": "ITX.MC", "LONN": "LONN.SW", "SIE": "SIE.DE"}
KQ = {"196170"}
BAD = {"eu:ABBN"}                             # 스위스프랑 시총을 달러로 읽어 틀린 곳
W0 = date(2016, 12, 26)                       # 첫 주 월요일


def sym(k):
    m, c = k.split(":")
    return {"us": c.replace(".", "-"), "jp": c + ".T", "tw": c + ".TW", "se": c + ".ST", "ch": c + ".SW", "be": c + ".BR", "au": c + ".AX", "hk": c.lstrip("0").zfill(4) + ".HK", "kr": c + (".KQ" if c in KQ else ".KS"), "eu": EU.get(c), "y": {"ROG.SW": "RO.SW"}.get(c, c)}[m]


class Stop(Exception):
    """야후가 그만 받으라고 함"""


def get(u):
    time.sleep(2.5)
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        if e.code == 429:
            raise Stop from e
        raise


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


def taiwan():
    """대만·유럽 회사와 어닝사무라이에 없는 회사의 어제 종가를 data/tw.json 에 (어닝사무라이 주가 표와 같은 칸)"""
    f = HERE / "data/tw.json"
    T = json.loads(f.read_text()) if f.exists() else {}
    for k in [c["k"] for c in json.loads((HERE / "companies.json").read_text(encoding="utf-8")) if (HERE / f"tw/{c['k'][3:]}.json").exists()]:
        try:
            r = get(f"{Y}/v8/finance/chart/{sym(k)}?range=1y&interval=1d")["chart"]["result"][0]
            L = [((date(1970, 1, 1) + timedelta(seconds=t + 28800)).isoformat(), c) for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c]
            v = [c for _, c in L]
            ch = lambda n: round((v[-1] / v[max(0, len(v) - 1 - n)] - 1) * 100, 1)
            T[k] = [L[-1][0], round(v[-1], 2), ch(21), ch(63), ch(9999), ch(126), 0, round((1 - v[-1] / max(v)) * 100, 1), 0]
        except Stop:
            print("야후가 막아 대만 주가를 못 받음")
            break
        except Exception as e:
            print("못 받음", k, repr(e)[:90])
    f.write_text(json.dumps(T, separators=(",", ":")))


def main():
    taiwan()
    P = json.loads((HERE / "mcap/peers.json").read_text())
    SH = json.loads((HERE / "mcap/sh.json").read_text())
    f = HERE / "data/mcap.json"
    S = json.loads(f.read_text())["s"] if f.exists() else {}
    keys = sorted({k for k, v in P.items() if v} | {p[0] for v in P.values() for p in v})
    d = build.load_es(set(keys))
    cap = {k: v["m"] * v["k"] for k, v in (d.get("ann") or {}).items() if v.get("m") and v.get("k") and k not in BAD}      # 원
    for k, p in build.load_px(set(keys)).items():        # 시가총액을 잰 날 뒤로 움직인 주가만큼 맞춘다
        v = d["ann"].get(k) or {}
        if k in cap and v.get("p") and p[1] and k[:2] in ("us", "jp", "hk"):
            r = build.unsplit(p[1] / v["p"])
            if .5 < r < 2:
                cap[k] *= r
    now = (date.today() - W0).days // 7
    done = 0
    for k in keys:
        if k in S and k in cap:
            i0, w = S[k]
            v = float(f"{cap[k] / 1e8:.4g}")
            z = next((f for f in (10, 100, 1000, .1, .01, .001) if w[-1] and .8 < v / w[-1] / f < 1.25), 0)
            if z:                                        # 자릿수가 틀린 채 들어간 회사는 통째로 바로잡는다
                print("자릿수 고침", k, w[-1], v)
                w[:] = [x and float(f"{x * z:.4g}") for x in w]
            if w[-1] and not .4 < v / w[-1] < 2.5:       # 한 번에 이만큼 달라지면 원자료 오류로 보고 둔다
                print("안 붙임", k, w[-1], v)
                continue
            w += [None] * (now - i0 + 1 - len(w))
            w[now - i0] = v
            done += 1
    need = [k for k in keys if k not in S or k not in cap and S[k][0] + len(S[k][1]) - 1 < now]
    need.sort(key=lambda k: k in S)
    fx, new = {}, 0

    def rate(cur, i):                         # 그 주 1단위 = 몇 원
        def at(m):
            return next((m[x] for x in range(i, max(-1, i - 6), -1) if x in m), None) or m[min(m, key=lambda x: abs(x - i))]
        for c in {"KRW", cur} - {"USD"} - set(fx):
            fx[c] = chart(c + "=X")[0]
            for x in sorted(fx[c])[1:-1]:     # 한 주만 튄 틀린 환율
                a, b = fx[c].get(x - 1), fx[c].get(x + 1)
                if a and b and .9 < a / b < 1.1 and not .9 < fx[c][x] / a < 1.1:
                    fx[c][x] = (a + b) / 2
        return at(fx["KRW"]) / (1 if cur == "USD" else at(fx[cur]))
    try:
        for k in need:
            try:
                p, cur = chart(sym(k))
                for i in sorted(p)[1:-1]:     # 한 주만 튄 틀린 종가
                    a, b = p.get(i - 1), p.get(i + 1)
                    if a and b and .7 < a / b < 1.4 and not .4 < p[i] / a < 2.5:
                        p[i] = (a + b) / 2
                last, L, c = max(p), SH.get(k), cap.get(k)
                if k in S and not c:          # 옛 값은 두고 그 뒤 몇 주만 주가와 환율로 이어 붙인다
                    i0, w = S[k]
                    j = i0 + len(w) - 1
                    if j not in p or not w[-1]:
                        print("이을 주 없음", k)
                        continue
                    b = w[-1] / p[j] / rate(cur, j)
                    w += [float(f"{b * p.get(i, p.get(i - 1, p[last])) * rate(cur, i):.4g}") for i in range(j + 1, last + 1)]
                    new += 1
                    continue
                if not L or not c:
                    raw = shares(sym(k))
                    if not raw and not c:
                        print("주식 수 없음", k)
                        continue
                    L = L or [[a[:7], b / raw[-1][1]] for a, b in raw]
                    c = c or raw[-1][1] * p[last] * rate(cur, last)
                w = []
                for i in range(min(p), last + 1):
                    v = p.get(i, p.get(i - 1))
                    s, ym = 1, (W0 + timedelta(days=7 * i)).isoformat()[:7]
                    for a, x in L:
                        s = x
                        if a >= ym:
                            break
                    w.append(v and float(f"{c * v / p[last] * s * rate(cur, i) / rate(cur, last) / 1e8:.4g}"))
                S[k] = [min(p), w]
                new += 1
            except (KeyError, TypeError, IndexError, ValueError, OSError) as e:
                print("못 받음", k, repr(e)[:90])
    except Stop:
        print("야후가 막아 멈춤")
    f.write_text(json.dumps({"w0": W0.isoformat(), "s": S}, separators=(",", ":")))
    print(f"시가총액 {len(S)}/{len(keys)}, 이번 주 값 {done}, 야후 {new}/{len(need)}, 없음", [k for k in keys if k not in S])


main()
