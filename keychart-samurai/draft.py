#!/usr/bin/env python3
"""새 회사 칸을 채우기 전에 숫자 초안을 뽑는다. 화면에 찍기만 하고 사이트 파일은 하나도 고치지 않는다.
  python3 keychart-samurai/draft.py us:OKTA                 주가가 크게 움직인 날, 분기 실적, 외부 지표 후보
  python3 keychart-samurai/draft.py us:NEW --px 주가.csv     아직 px/ 에 없는 회사. 한 줄에 날짜,종가
  python3 keychart-samurai/draft.py check [us:OKTA ...]     call/ 에 적힌 주가 사건의 %가 실제 주가와 맞는지 (안 적으면 전부)
  python3 keychart-samurai/draft.py weak [us:OKTA ...]      매출 구성과 수주잔고가 부실한 회사 (안 적으면 전부)
왜 움직였는지, 톤이 어떻게 바뀌었는지, 시장이 무엇을 기대하고 걱정하는지는 여기서 정하지 않는다. 컨콜을 읽고 직접 쓴다."""
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
fn = lambda k: k.replace(":", "-") + ".json"
rd = lambda p, d=None: json.loads((HERE / p).read_text(encoding="utf-8")) if (HERE / p).exists() else d
qn = lambda q: f"{q % 4 + 1}Q{q // 4 % 100:02d}"
Q0 = 2016 * 4                                  # site.json 분기 배열의 첫 칸 = 1Q16


def prices(k, f=None):
    """[(날짜, 종가)]"""
    if f:
        return sorted((m[1], float(m[2])) for m in re.finditer(r"(\d{4}-\d\d-\d\d)[\"',\s]+([\d.]+)", Path(f).read_text()))
    p, out, a, b = rd("px/" + fn(k), {}), [], 0, 0
    for x, y in zip(p.get("d", []), p.get("c", [])):
        a, b = a + x, b + y
        out.append(((date(1970, 1, 1) + timedelta(days=a)).isoformat(), b / p.get("s", 1)))
    return out


def moves(P):
    """[(날짜, 하루 %)]. 날짜가 열흘 넘게 빈 곳은 하루 움직임이 아니라서 뺀다"""
    gap = lambda a, b: (date.fromisoformat(b) - date.fromisoformat(a)).days
    return [(b[0], (b[1] / a[1] - 1) * 100) for a, b in zip(P, P[1:]) if a[1] and gap(a[0], b[0]) <= 10]


def cor(a, b, lag=0, lo=2023 * 4):
    """자료 YoY 와 매출 YoY 의 상관. lag=1 이면 자료가 한 분기 먼저. (상관, 분기 수)"""
    X = [(a[q - lag], v) for q, v in b.items() if q >= lo and q - lag in a]
    n = len(X)
    if n < 8:
        return None, n
    mx, my = sum(x for x, _ in X) / n, sum(y for _, y in X) / n
    s = (sum((x - mx) ** 2 for x, _ in X) * sum((y - my) ** 2 for _, y in X)) ** .5
    return (sum((x - mx) * (y - my) for x, y in X) / s if s else None), n


def library():
    """이미 쓰고 있는 외부 자료 {자료 이름: (설명, {분기: YoY})}"""
    L = {}
    for p in sorted((HERE / "ext").glob("*.json")):
        j = json.loads(p.read_text(encoding="utf-8"))
        x = j["x"][0]
        if not j.get("mo") or not x.get("q") or x["q"].startswith("J "):
            continue
        Q = {}
        for m, (v, w) in j["mo"].items():
            a = Q.setdefault(int(m[:4]) * 4 + (int(m[5:]) - 1) // 3, [0, 0, 0])
            a[0], a[1], a[2] = a[0] + v, a[1] + w, a[2] + 1
        Q = {q: (a / b - 1) * 100 for q, (a, b, n) in Q.items() if b and n == 3}
        if len(Q) > len(L.get(x["q"], ("", {}))[1]):
            L[x["q"]] = (x["n"], Q)
    return L


def draft(k, f):
    P = prices(k, f)
    M = moves(P)
    if M:
        lo = (date.fromisoformat(P[-1][0]) - timedelta(days=400)).isoformat()
        print(f"\n■ 최근 400일 큰 움직임 (call 의 pa 후보, 까닭은 직접) — 주가 {P[-1][0]}까지")
        for d, m in sorted(sorted((x for x in M if x[0] >= lo), key=lambda x: -abs(x[1]))[:8]):
            print(f"  {d} {m:+.0f}%")
        print("■ 10년 큰 움직임 (ev 후보, 까닭은 직접)")
        for d, m in sorted(sorted(M, key=lambda x: -abs(x[1]))[:14]):
            print(f"  {d} {m:+.0f}%")
    else:
        print("\n■ 주가 없음: --px 로 넣거나, 회사를 올린 뒤 px/ 가 생기면 다시")
    c = next((c for c in rd("data/site.json")["cos"] if c["k"] == k), None)
    if not c:
        print("■ 분기 실적 없음: 회사를 올린 뒤 data/site.json 이 생기면 다시")
        return
    R = {Q0 + i: v for i, v in enumerate(c["rev"]) if v is not None}
    o, (d, u) = c.get("x") or [], (1e6, "mil") if c["cur"] in ("USD", "EUR", "CHF", "AUD") else (1e9, "bil")
    if c["third"] != "opi":
        o = []
    Y = {q: (v / R[q - 4] - 1) * 100 for q, v in R.items() if R.get(q - 4, 0) > 0}
    print(f"■ 분기 실적 ({u} {c['cur']}, tone 의 전망 대비 실제에 쓸 실제 값)")
    for q in sorted(R)[-9:]:
        i = q - Q0
        op = o[i] if i < len(o) else None
        print(f"  {qn(q)} 매출 {R[q] / d:,.1f}" + (f" YoY {Y[q]:+.0f}%" if q in Y else "") + (f" 영업이익 {op / d:,.1f}" if op is not None else ""))
    print("■ 외부 지표 후보 (이미 받고 있는 자료 중 기준을 넘은 것. 회사와 이어지는 까닭이 있을 때만 쓴다. 여러 개를 맞춰 본 것이라 우연도 섞여 있다)")
    S = []
    for n, (t, X) in library().items():
        for g in (0, 1):
            (a, m), (b, _) = cor(X, Y, g), cor(X, Y, g, 2021 * 4)
            if a is not None and (a >= .7 or b is not None and b >= .8 and a >= .4):
                S.append((a, f"  {n} {t}{' (한 분기 먼저)' if g else ''}: 23년부터 {a:.2f} ({m}개 분기)" + (f", 21년부터 {b:.2f}" if b is not None else "")))
    print("\n".join(x for _, x in sorted(S, reverse=True)[:10]) or "  없음")


def check(keys):
    bad = n = 0
    for k in keys or [p.stem.replace("-", ":", 1) for p in sorted((HERE / "call").glob("*.json"))]:
        P, D = prices(k), None
        M = dict(moves(P))
        for d, m, t in (rd("call/" + fn(k), {}).get("pa") or []):
            if not P or d < P[0][0] or d > P[-1][0]:
                continue
            n += 1
            r = M.get(d)
            if r is None or abs(r - m) > 1.5:
                bad += 1
                near = [f"{x} {v:+.0f}%" for x, v in M.items() if abs((date.fromisoformat(x) - date.fromisoformat(d)).days) <= 4 and abs(v - m) <= 1.5]
                print(f"{k} {d} '{t}' 적힌 값 {m:+}% / 실제", "거래 없음" if r is None else f"{r:+.1f}%", "| 맞는 날", ", ".join(near) or "없음")
    print(f"주가 사건 {n}개 중 안 맞는 것 {bad}개")


def backlog(keys):
    """어닝사무라이에는 있는데 화면에 안 쓰는 수주잔고 {회사: 최근 1년 매출의 몇 배}. 1년 매출의 35% 가 안 되면 볼 게 없어서 뺀다"""
    import build
    base, get = build.ES, build.get
    build.ES = build.RAW.removesuffix("data/")                # 깃허브 원본. 막힌 곳이 없어 어디서 돌려도 받아진다
    build.get = lambda u, b=False: get(u + "index.html" if u == build.ES else u, b)
    try:
        d = build.load_es(set(keys))
    finally:
        build.ES, build.get = base, get
    out = {}
    for k in keys:
        s = d.get("ord", {}).get(k)
        i = next((i for i, x in enumerate(s["names"]) if "잔고" in x), None) if s else None
        r = [p[1] for p in d["fin"].get(k, {}).get("points", []) if p[1] is not None][-4:]
        v = [p[i + 1] for p in s["pts"]] if i is not None else []
        if len(r) == 4 and sum(r) > 0 and sum(x is not None for x in v) >= 8 and any(v[-2:]):
            out[k] = next(x for x in reversed(v) if x is not None) / sum(r)
    return {k: x for k, x in out.items() if x >= .35}


def weak(keys):
    """매출 구성이 없거나, 최근 분기가 빠졌거나, 과거가 매출 기록의 절반도 안 되는 회사. 수주잔고는 그리는 회사의 빈 곳과,
    어닝사무라이에 있는데 화면에 안 쓰는 회사를 본다. 찾아봐도 없던 곳은 info/none.json 의 seg·ord 에 이유를 적으면 다시 안 나온다"""
    cnt, last = lambda v: sum(x is not None for x in v), lambda v: max((i for i, x in enumerate(v) if x is not None), default=-1)
    n, none, C = 0, rd("info/none.json", {}), [c for c in rd("data/site.json")["cos"] if not keys or c["k"] in keys]
    try:
        more = backlog([c["k"] for c in C])
    except Exception as e:
        more = {}
        print("어닝사무라이 수주잔고는 못 봄:", e)
    for c in C:
        R, T, f = c["rev"], [], fn(c["k"])[:-5]
        L = [("매출 구성", [v for _, v in c.get("seg") or []])] if f not in none.get("seg", {}) else []
        L += [("수주잔고", [c.get("x") or []])] if c["third"] == "ord" else []
        for t, V in L:
            if not V or t == "매출 구성" and len(V) < 2:
                T.append(t + " 없음(사업이 하나뿐인지 확인)")
            elif max(map(last, V)) < last(R):
                T.append(f"{t} 최근 분기 빠짐({qn(Q0 + max(map(last, V)))}까지)")
            elif max(map(cnt, V)) < cnt(R) * .5:
                T.append(f"{t} 과거가 짧음({max(map(cnt, V))}/{cnt(R)}개 분기)")
        w = json.dumps([rd("deep/" + fn(c["k"]), {}), rd("eye/" + fn(c["k"]), {}), rd("base/" + fn(c["k"]), {})], ensure_ascii=False)
        if c["k"] in more and c["third"] != "ord" and '"ord", "수주잔고' not in w and f not in none.get("ord", {}):
            T.append(f"수주잔고가 1년 매출의 {more[c['k']]:.1f}배인데 화면에 없음(README 의 수주잔고 넣기 참고)")
        if T:
            n += 1
            print(c["k"], c["name"], "|", ", ".join(T))
    print("부실한 회사", n, "곳")


a = sys.argv[1:]
if not a:
    sys.exit(__doc__)
if a[0] == "check":
    check(a[1:])
elif a[0] == "weak":
    weak(a[1:])
else:
    draft(a[0], a[a.index("--px") + 1] if "--px" in a else None)
