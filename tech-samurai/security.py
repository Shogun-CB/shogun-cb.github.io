"""보안 탭 자료(security.json) 갱신. GitHub Actions(.github/workflows/tech-security.yml)가 매일 돌린다.

ransom  랜섬룩: 해커 조직이 다크웹에 올린 피해 주장 글을 달별·주별로 센다 (올라온 날, 협정세계시 기준)
ai      AI 해킹 인시던트: AI를 쓴 해킹을 달별로 센다
stocks  어닝사무라이가 모아 둔 미국 보안주 분기 매출·영업이익·수주잔고, 포티넷 장비 매출
kev     미국 사이버보안청(CISA)이 실제 공격에 쓰였다고 확인한 취약점을 목록에 오른 달별로 센다
cve     미국 국립표준기술연구소(NIST) 취약점 데이터베이스에 새로 공개된 취약점 수
leak    해브아이빈폰드(HIBP)에 새로 등록된 개인정보 유출 사건 수와 계정 수
taiwan  대만 보안장비 제조사 란너·에이윈 월매출. 거래소 공개 자료에서 새 달을 붙인다
hand    사람이 보고서에서 옮긴 값(한국인터넷진흥원 반기 신고, 코브웨어 분기 몸값). 새 보고서가 나오면 아래 KR·COV 에 더한다
사용: python3 security.py [이름 ...]   (없으면 전부). 실패한 자료는 기존 값을 둔다
"""
import collections, datetime, json, os, sys, time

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
    ld = lambda n: json.loads(get("https://raw.githubusercontent.com/CBturbomax/Earning-Samurai-Calendar/main/data/" + n, timeout=180))["stocks"]
    def cal(end):
        m = datetime.date.fromisoformat(end) - datetime.timedelta(days=45)
        return "%dQ%02d" % ((m.month + 2) // 3, m.year % 100)
    r = ld("rpo_us.json")
    prod = {}
    for f in ("segments_sec.json", "segments_edgar.json"):
        t = ld(f)["FTNT"]
        i = t["names"].index("Product") + 1
        prod.update({cal(p[0]): p[i] for p in t["pts"] if p[i]})
    mil = lambda s: [None if s.get(q) is None else round(s[q] / 1e6, 1) for q in new["x"]]
    new["rpo"] = {n: mil({cal(e): v for e, v in r[t]["pts"]}) for n, t in CO.items()}
    new["prod"] = mil(prod)
    n0 = lambda v: sum(a is not None for a in v)
    if n0(new["prod"]) < max(30, n0(d.get("stocks", {}).get("prod", []))) or min(n0(v) for v in new["rpo"].values()) < 15:
        raise RuntimeError("포티넷 장비 매출이나 수주잔고가 전보다 줄어듦")
    d["stocks"] = new


def kev(d):
    v = json.loads(get("https://raw.githubusercontent.com/cisagov/kev-data/HEAD/known_exploited_vulnerabilities.json"))["vulnerabilities"]
    c = collections.Counter(r["dateAdded"][:7] for r in v)
    if len(v) < 1800:
        raise RuntimeError("목록이 줄어듦: %d" % len(v))
    x = months()
    d["kev"] = {"x": x, "v": [c[k] for k in x]}


def cve(d):
    x = months()
    old = dict(zip(d.get("cve", {}).get("x", []), d.get("cve", {}).get("v", [])))
    for k in x:
        if k in old and k not in x[-3:]:      # 지난 달은 최근 석 달만 다시 센다
            continue
        y, m = map(int, k.split("-"))
        e = datetime.date(y + m // 12, m % 12 + 1, 1) - datetime.timedelta(days=1)
        j = json.loads(get("https://services.nvd.nist.gov/rest/json/cves/2.0/?noRejected&resultsPerPage=1"
                           "&pubStartDate=%s-01T00:00:00.000&pubEndDate=%sT23:59:59.999" % (k, e), tries=6))
        old[k] = j["totalResults"]
        time.sleep(6.5)                       # 30초에 5번까지
    v = [old[k] for k in x]
    if min(v[:-1]) < 1000:
        raise RuntimeError("너무 적은 달이 있음: %s" % v)
    d["cve"] = {"x": x, "v": v}


def leak(d):
    r = [b for b in json.loads(get("https://haveibeenpwned.com/api/v3/breaches")) if not b["IsSpamList"] and not b["IsFabricated"]]
    n, a = collections.Counter(), collections.Counter()
    for b in r:
        n[b["AddedDate"][:7]] += 1
        a[b["AddedDate"][:7]] += b["PwnCount"]
    if len(r) < 800:
        raise RuntimeError("목록이 줄어듦: %d" % len(r))
    x = months()
    d["leak"] = {"x": x, "v": [n[k] for k in x], "a": [round(a[k] / 1e6, 1) for k in x]}


def taiwan(d):
    T = d["taiwan"]
    rows = json.loads(get("https://www.tpex.org.tw/openapi/v1/mopsfin_t187ap05_O"))
    for n, code in (("란너", "6245"), ("에이윈", "3564")):
        r = next((r for r in rows if r["公司代號"].strip() == code), None)
        if r is None:                         # 새 달 표에 아직 안 낸 회사는 빠져 있다
            continue
        ym = r["資料年月"].strip()
        k = "%d-%s" % (int(ym[:-2]) + 1911, ym[-2:])
        y, m = map(int, T["x"][-1].split("-"))
        if k == "%d-%02d" % (y + m // 12, m % 12 + 1):
            T["x"].append(k)
            for v in T["s"].values(): v.append(None)
        elif k not in T["x"]:
            raise RuntimeError("중간 달이 빠짐: %s" % k)
        T["s"][n][T["x"].index(k)] = round(int(r["營業收入-當月營收"].replace(",", "")) / 1e3)


# 반기, 침해사고 신고 전체, 랜섬웨어 신고 (한국인터넷진흥원 사이버 위협 동향 보고서)
KR = [("23.상", 664, 134), ("23.하", 613, 124), ("24.상", 899, 92), ("24.하", 988, 103), ("25.상", 1034, 82), ("25.하", 1349, 192), ("26.상", 1236, 145)]
# 분기, 낸 몸값 평균, 중간값 (달러, 코브웨어 분기 보고서)
COV = [("4Q24", 553959, 110890), ("1Q25", 552777, 200000), ("2Q25", 1130070, 400000), ("3Q25", 376941, 140000),
       ("4Q25", 591988, 325000), ("1Q26", 680081, 300750), ("2Q26", 1880612, 150000), ("3Q26", 1025278, 400000)]


def hand(d):
    d["kr"] = {"x": [r[0] for r in KR], "all": [r[1] for r in KR], "ransom": [r[2] for r in KR]}
    d["cov"] = {"x": [r[0] for r in COV], "avg": [round(r[1] / 1e4) for r in COV], "med": [round(r[2] / 1e4) for r in COV]}


def main():
    raw = open(DATA, encoding="utf-8").read() if os.path.exists(DATA) else "{}"
    bad = []
    for name in sys.argv[1:] or ["ransom", "ai", "stocks", "kev", "cve", "leak", "taiwan", "hand"]:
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
