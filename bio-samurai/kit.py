"""바이오사무라이 수집기 파일들(update, korea, firm, trial, money, trade, medai, paper)이 같이 쓰는 도구"""
import datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tech-samurai"))
import industry as I                                     # 공시·통관 파일 읽는 법은 테크사무라이 것을 같이 쓴다

KST = datetime.timezone(datetime.timedelta(hours=9))
TODAY = datetime.datetime.now(KST).date()
get, cal, qkey = I.get, I.cal, I.qkey
ES = "https://raw.githubusercontent.com/CBturbomax/Earning-Samurai-Calendar/main/data/"          # 어닝사무라이 공개 자료
CT = "https://clinicaltrials.gov/api/v2/studies?"


def load(n, d):
    p = os.path.join(HERE, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d


def save(n, d):
    p = os.path.join(HERE, n)
    json.dump(d, open(p + ".t", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); os.replace(p + ".t", p)


def quarters(a, b):
    """'1Q18' 부터 b 까지 빠짐없이"""
    out, (y, q) = [], (int(a[2:]), int(a[0]))
    while True:
        out.append("%dQ%02d" % (q, y))
        if out[-1] == b: return out
        q += 1
        if q > 4: q, y = 1, y + 1


def done(days):
    """분기가 끝나고 days 일이 지난 가장 최근 분기"""
    t = TODAY - datetime.timedelta(days=days); q, y = (t.month - 1) // 3, t.year
    return "%dQ%02d" % ((q, y % 100) if q else (4, y % 100 - 1))


def ends(q):
    """분기의 첫날과 마지막 날"""
    y, m = 2000 + int(q[2:]), int(q[0]) * 3
    return datetime.date(y, m - 2, 1), datetime.date(y + m // 12, m % 12 + 1, 1) - datetime.timedelta(days=1)


def back(q, n=1):
    """n 분기 앞"""
    k = int(q[2:]) * 4 + int(q[0]) - 1 - n
    return "%dQ%02d" % (k % 4 + 1, k // 4)


def qof(day):
    """2026-09 이나 2026-09-30 → 3Q26"""
    return "%dQ%s" % ((int(day[5:7]) + 2) // 3, day[2:4])


grow = lambda v: [round(100 * (x / v[i - 4] - 1), 1) if i > 3 and x is not None and v[i - 4] else None for i, x in enumerate(v)]


def kr_stocks():
    """국내 회사 실적 {'kr:종목코드': {cur, points: [{label, end, rev, opi, y}]}}. 전자공시 연결 실적(korea.py)이고, 거기 아직 없는 최근 분기만 어닝사무라이 자료(사람이 돌려야 갱신됨)에서 잇는다. 삼성바이오로직스는 약을 파는 자회사를 뺀 별도 실적"""
    V, E, O = load("raw/korea.json", {}).get("krx", {}).get("v", {}), json.loads(get(ES + "financials_kr.json", timeout=240))["stocks"], {}
    if not V: return E
    for c in {k[:6] for k in V}:
        C = {} if c == "207940" else V.get(c + "c", {}); T = {q: [None if a is None else a * 1e6 for a in (v + [None])[:3]] for q, v in {**V.get(c + "s", {}), **C}.items()}          # 연결을 내기 전 분기는 별도. [매출, 영업이익, 이듬해 고쳐 낸 1년 전 매출]
        if not T: continue
        z = max(T, key=qkey); e = E.get("kr:" + c, {})
        if e.get("basis") == ("CFS" if z in C else "OFS"): T.update({p["label"]: [p["rev"], p.get("opi"), None] for p in e["points"] if p.get("rev") is not None and p["label"][1] == "Q" and qkey(p["label"]) > qkey(z)})
        y = lambda q, b: round(100 * (T[q][0] / b - 1), 3) if T[q][0] is not None and (b or 0) > 0 else None
        O["kr:" + c] = {"cur": "KRW", "points": [{"label": q, "end": ends(q)[1].isoformat(), "rev": T[q][0], "opi": T[q][1], "y": y(q, T[q][2] or (T.get(back(q, 4)) or [None])[0])} for q in sorted(T, key=qkey)]}
    return O


def phase(s):
    """1·2상을 묶은 시험은 2상, 2·3상을 묶은 시험은 3상"""
    ph = s.get("designModule", {}).get("phases", []); return 3 if "PHASE3" in ph or "PHASE4" in ph else 2 if "PHASE2" in ph else 1
