"""보안 탭 자료(security.json) 갱신. GitHub Actions(.github/workflows/tech-security.yml)가 매일 돌린다.

ransom  랜섬룩: 해커 조직이 다크웹에 올린 피해 주장 글을 달별·주별로 센다 (올라온 날, 협정세계시 기준)
ai      AI 해킹 인시던트: AI를 쓴 해킹을 달별로 센다
stocks  어닝사무라이가 모아 둔 미국 보안주 분기 매출·영업이익
사용: python3 security.py [ransom ai stocks]   (없으면 전부). 실패한 자료는 기존 값을 둔다
"""
import collections, datetime, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from update import get

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "security.json")
NOW = datetime.datetime.now(datetime.timezone.utc)
CO = {"팔로알토": "PANW", "포티넷": "FTNT", "크라우드스트라이크": "CRWD", "지스케일러": "ZS", "옥타": "OKTA", "센티넬원": "S"}


def months():
    return ["%d-%02d" % (y, m) for y in range(2023, NOW.year + 1) for m in range(1, 13) if (y, m) <= (NOW.year, NOW.month)]


def ransom(d):
    m, w = collections.Counter(), collections.Counter()
    for y in range(2023, NOW.year + 1):
        rows = json.loads(get("https://www.ransomlook.io/api/posts?from=%d-01-01&to=%d-12-31" % (y, y), timeout=180))
        rows = rows if isinstance(rows, list) else rows["posts"]
        for r in rows:
            day = datetime.date.fromisoformat(r["discovered"][:10])
            m[day.isoformat()[:7]] += 1
            w[day - datetime.timedelta(days=day.weekday())] += 1
    x = months()
    v = [m[k] for k in x]
    old = d.get("ransom")
    if min(v[:-1]) < 50 or (old and sum(v) < .95 * sum(old["v"])):
        raise RuntimeError("건수가 전보다 크게 줄거나 빈 달이 있음: %s" % v)
    mon = datetime.date(2023, 1, 2)
    wx = [mon + datetime.timedelta(days=7 * i) for i in range((NOW.date() - mon).days // 7 + 1)]
    d["ransom"] = {"x": x, "v": v, "wx": [k.isoformat() for k in wx], "w": [w[k] for k in wx], "asof": NOW.strftime("%Y-%m-%d")}


def ai(d):
    err = None
    for url in ("https://hackingincidents.ai/incidents.json",
                "https://raw.githubusercontent.com/danielmiessler/Substrate/main/Data/AI-Hacking-Incidents/incidents.json"):
        try:
            rows = json.loads(get(url, tries=2))
            break
        except Exception as e:
            err = e
    else:
        raise err
    rows = rows if isinstance(rows, list) else next(v for v in rows.values() if isinstance(v, list))
    c = collections.Counter(str(r["date"])[:7] for r in rows)
    x = months()
    v = [c[k] for k in x]
    if sum(v) < .9 * max(300, sum(d.get("ai", {"v": [0]})["v"])):
        raise RuntimeError("사건 수가 크게 줄어듦: %d" % sum(v))
    d["ai"] = {"x": x, "v": v, "asof": NOW.strftime("%Y-%m-%d")}


def stocks(d):
    j = json.loads(get("https://raw.githubusercontent.com/CBturbomax/Earning-Samurai-Calendar/main/data/financials.json", timeout=180))["stocks"]
    qs = ["%dQ%02d" % (q, y % 100) for y in range(2018, NOW.year + 1) for q in (1, 2, 3, 4)]
    rev, op = {}, {}
    for n, t in CO.items():
        rev[n], op[n] = {}, {}
        for p in j[t]["points"]:
            y, m = int(p["mid"][:4]), int(p["mid"][5:7])      # 석 달의 가운데 날이 든 달력 분기
            k = "%dQ%02d" % ((m + 2) // 3, y % 100)
            for o, f in ((rev, "rev"), (op, "opi")):
                if p.get(f) is not None: o[n][k] = round(p[f] / 1e6, 1)
    last = max(i for i, q in enumerate(qs) if any(q in s for s in rev.values()))
    new = {"x": qs[:last + 1], **{k: {n: [s.get(q) for q in qs[:last + 1]] for n, s in o.items()} for k, o in (("rev", rev), ("op", op))}}
    for k in ("rev", "op"):
        for n, v in d.get("stocks", {}).get(k, {}).items():
            if sum(a is not None for a in new[k][n]) < sum(a is not None for a in v):
                raise RuntimeError("%s %s: 전보다 값이 줄어듦" % (k, n))
    d["stocks"] = new


def main():
    raw = open(DATA, encoding="utf-8").read() if os.path.exists(DATA) else "{}"
    bad = []
    for name in sys.argv[1:] or ["ransom", "ai", "stocks"]:
        d = json.loads(raw)
        try:
            globals()[name](d)
            raw = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
            print(name, "확인 완료")
        except Exception as e:
            bad.append(name); print("::error::%s 갱신 실패 (기존 값 유지): %s" % (name, e))
    open(DATA, "w", encoding="utf-8").write(raw)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
