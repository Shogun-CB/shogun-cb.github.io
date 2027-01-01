"""AI 산업 탭 자료(ai.json) 갱신. GitHub Actions(.github/workflows/tech-ai.yml)가 매일 돌린다.

btos   미국 인구조사국 기업 조사(2주마다): AI 를 쓰는 기업 비중. 전체·직원 수별·업종별. 달마다 그 달에 끝난 마지막 조사를 쓴다
       2025년 11월 17일 조사부터 질문이 바뀌어 옛 파일(AI Core Questions)과 새 파일을 이어 붙이고, 끊긴 자리(cut)를 남긴다
ramp   램프 AI 지수(매달): 램프 카드·송금 자료로 본 AI 유료 결제 기업 비중. 화면에 박힌 자료를 읽는다
npm    npm 공식 집계: AI 개발 라이브러리 월 내려받기 수
jobs   인디드 하이어링 랩: AI 언급 채용공고 비중, 소프트웨어 개발자 채용공고 지수(2020년 2월 1일 = 100)
stack  스택오버플로에 새로 올라온 질문 수
epoch  에포크 AI: AI 회사 연 환산 매출·챗GPT 이용자, AI 데이터센터 전력, AI 칩 판매
est    06.ai: 오픈AI·앤트로픽 연 환산 매출 추정. 아직 보도가 없는 최근 달을 점선으로 잇는 데 쓴다
power  미국 에너지정보청: 주별 상업용 전력 판매량
사용: python3 ai.py [이름 ...]   (없으면 전부). 실패한 자료는 기존 값을 둔다
"""
import collections, csv, datetime, io, json, os, re, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from update import get

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ai.json")
NOW = datetime.datetime.now(datetime.timezone.utc)
TODAY = NOW.date().isoformat()


def months(y0, m0=1, last=None):
    last = last or TODAY[:7]
    return [k for k in ("%d-%02d" % (y, m) for y in range(y0, int(last[:4]) + 1) for m in range(1, 13)) if "%d-%02d" % (y0, m0) <= k <= last]


def rows(url):
    return list(csv.DictReader(io.StringIO(get(url, timeout=180).decode("utf-8-sig"))))


def book(url):
    import openpyxl
    return openpyxl.load_workbook(io.BytesIO(get(url, timeout=180)), read_only=True, data_only=True)


def n0(v):
    return sum(a is not None for a in v)


def keep(old, new, name):
    """새로 받은 값의 개수가 전보다 줄었으면 자료 모양이 바뀐 것으로 보고 멈춘다"""
    if old and n0(new) < n0(old):
        raise RuntimeError("%s: 전보다 값이 줄어듦 %d → %d" % (name, n0(old), n0(new)))
    return new


# ---------- 미국 인구조사국 ----------
B = "https://www.census.gov/hfp/btos/downloads/"
SIZE = {"A": "1~4명", "B": "5~9명", "C": "10~19명", "D": "20~49명", "E": "50~99명", "F": "100~249명", "G": "250명 이상"}
SECTOR = {"51": "정보·미디어", "54": "전문 서비스", "52": "금융·보험", "61": "교육", "62": "의료", "31": "제조", "44": "소매", "23": "건설", "72": "숙박·음식"}


def btos(d):
    def ends(w):
        o = {}
        for r in w["Collection and Reference Dates"].iter_rows(values_only=True):
            for i, c in enumerate(r[:4]):
                if re.fullmatch(r"20\d{4}", str(c)):
                    o[str(c)] = [x for x in r[i + 1:i + 3]][1].date().isoformat()
        return o

    def read(w, sheet, key, e):
        """{(묶음, 'use'|'exp'): {조사 끝난 날: %}}"""
        it = w[sheet].iter_rows(values_only=True)
        h = [str(c) for c in next(it)]
        o = collections.defaultdict(dict)
        qi, ai = h.index("Question"), h.index("Answer")
        for r in it:
            q = str(r[qi] or "")
            if r[ai] != "Yes" or "in any of its business functions" not in q and "in producing goods or services" not in q:
                continue
            kind = "use" if q.startswith("In the last two weeks") else "exp" if q.startswith("During the next six months") else None
            if not kind:
                continue
            g = str(r[h.index(key)]) if key else ""
            for c, v in zip(h, r):
                if c in e and re.fullmatch(r"[\d.]+%", str(v)):
                    o[g, kind][e[c]] = float(str(v)[:-1])
        return o

    old = book(B + "AI%20Core%20Questions.xlsx")
    P = [("all", "National", "National Estimates", None), ("size", "Employment%20Size%20Class", "Employment Size Estimates", "Empsize"), ("sector", "Sector", "Sector Estimates", "Sector")]
    CUT, res, E0 = "2025-11", {}, None
    for name, f, sh, key in P:
        w = book(B + f + ".xlsx")
        E0 = E0 or ends(w)                    # 옛 파일의 날짜 표는 글자라 새 파일 것을 같이 쓴다
        a, b = read(old, sh, key, E0), read(w, "Response Estimates", key, E0)
        for k in set(a) | set(b):
            m = {}
            for day, v in sorted({**a.get(k, {}), **b.get(k, {})}.items()):
                m[day[:7]] = v
            res[name, k[0], k[1]] = m
            if k == ("", "use"):
                last = max(b[k]); latest = b[k][last]
    x = months(2023, 9, last[:7])
    al = lambda m: [m.get(k) for k in x]
    o, t = d.get("btos", {}), {"x": x, "cut": x.index(CUT), "last": last, "lastv": latest}
    t["use"], t["exp"] = al(res["all", "", "use"]), al(res["all", "", "exp"])
    t["size"] = {n: al(res["size", c, "use"]) for c, n in SIZE.items()}
    t["sector"] = {n: al(res["sector", c, "use"]) for c, n in SECTOR.items()}
    if None in t["use"] or min(n0(v) for v in t["size"].values()) < 30 or min(n0(v) for v in t["sector"].values()) < 20:
        raise RuntimeError("빈 달이 있음")
    if t["use"][0] != 3.7 or t["use"][x.index("2025-10")] != 10.0:
        raise RuntimeError("지난 값이 바뀜: %s" % t["use"][:3])
    keep(o.get("use"), t["use"], "btos")
    d["btos"] = t


# ---------- 램프 ----------
def ramp(d):
    h = get("https://ramp.com/data/ai-index", headers={"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140 Safari/537.36"}).decode("utf-8", "replace").replace('\\"', '"')
    arr = lambda k: json.loads(re.search(r'"%s":(\[\{.*?\}\])' % k, h, re.S)[1])
    a = {r["date_month"][:7]: r["adoption_rate_pct"] for r in arr("adoptionOverall")}
    v = collections.defaultdict(dict)
    for r in arr("adoptionVendor"):
        v[r["vendor"]][r["date_month"][:7]] = r["adoption_rate_pct"]
    x = months(2023, 7, max(a))
    r1 = lambda s: [None if s.get(k) is None else round(s[k], 1) for k in x]
    t = {"x": x, "all": r1(a), "v": {n: r1(v[e]) for n, e in {"앤트로픽": "Anthropic", "오픈AI": "OpenAI", "구글": "Google", "xAI": "xAI"}.items() if v.get(e)}}
    if None in t["all"] or not {"앤트로픽", "오픈AI"} <= set(t["v"]):
        raise RuntimeError("빈 달이 있음")
    keep(d.get("ramp", {}).get("all"), t["all"], "ramp")
    d["ramp"] = t


# ---------- npm ----------
LIB = {"오픈AI": "openai", "앤트로픽": "@anthropic-ai/sdk", "구글": "@google/genai"}


def npm(d):
    def down(p, a, b):
        c = collections.Counter()
        j = json.loads(get("https://api.npmjs.org/downloads/range/%s:%s/%s" % (a, b, p), tries=6))
        for r in j["downloads"]:
            c[r["day"][:7]] += r["downloads"]
        time.sleep(4)                         # 연달아 부르면 막힌다
        return c
    o, t = d.get("npm", {}), {}
    end = (NOW.date() - datetime.timedelta(days=1)).isoformat()
    for g, items, y0 in (("lib", LIB, 2023),):
        x, s = months(y0, 1, end[:7]), {}
        for n, p in items.items():
            old = dict(zip(o[g]["x"], o[g]["v"].get(n, []))) if o.get(g, {}).get("unit") == "100회" else {}
            c = {k: v * 1e6 if v is not None else 0 for k, v in old.items()}
            frm = x[max(0, len(x) - 3)] if old else x[0]      # 지난 달은 최근 석 달만 다시 센다
            y, m = map(int, frm.split("-"))
            while "%d-%02d" % (y, m) <= x[-1]:                # 한 번에 1년씩
                y2, m2 = (y + 1, m) if (y + 1, m) <= (NOW.year, NOW.month) else (NOW.year + NOW.month // 12, NOW.month % 12 + 1)
                b = min(end, (datetime.date(y2, m2, 1) - datetime.timedelta(days=1)).isoformat())
                c.update(dict.fromkeys([k for k in x if "%d-%02d" % (y, m) <= k <= b[:7]], 0))
                for k, v in down(p, "%d-%02d-01" % (y, m), b).items(): c[k] = v
                y, m = y2, m2
            s[n] = [round(c[k] / 1e6, 4) if c.get(k, 0) > 5000 else None for k in x]
            if n0(s[n]) < 8:
                raise RuntimeError("%s 값이 너무 적음" % n)
        t[g] = {"x": x, "v": s, "asof": end, "unit": "100회"}
    d["npm"] = t


# ---------- 인디드 ----------
CTRY = {"미국": "US", "영국": "GB", "캐나다": "CA", "독일": "DE", "프랑스": "FR", "호주": "AU"}


def jobs(d):
    G = "https://raw.githubusercontent.com/hiring-lab/"

    def mean(it):
        s = collections.defaultdict(list)
        for k, v in it: s[k[:7]].append(float(v))
        return {k: sum(v) / len(v) for k, v in s.items()}
    r = rows(G + "ai-tracker/main/AI_posting.csv")
    c = {n: mean((q["date"], q["AI_share_postings"]) for q in r if q["jobcountry"] == e and q["AI_share_postings"]) for n, e in CTRY.items()}
    x = months(2019, 1, max(c["미국"]))
    al = lambda m, x, k: [None if q not in m else round(m[q], k) for q in x]
    ai = {"x": x, "v": {n: al(m, x, 2) for n, m in c.items() if m}}
    r = rows(G + "job_postings_tracker/master/US/job_postings_by_sector_US.csv")
    f = lambda n: mean((q["date"], q["indeed_job_postings_index"]) for q in r if q["display_name"] == n and q["variable"] == "total postings")
    s = {"소프트웨어 개발자": f("Software Development")}
    r = rows(G + "job_postings_tracker/master/US/aggregate_job_postings_US.csv")
    s["전체 직종"] = mean((q["date"], q["indeed_job_postings_index_SA"]) for q in r if q["variable"] == "total postings")
    x = months(2020, 2, max(s["소프트웨어 개발자"]))
    dev = {"x": x, "v": {n: al(m, x, 1) for n, m in s.items()}}
    for k, n in (("aijob", ai), ("dev", dev)):
        for a, v in n["v"].items():
            if n0(v) < 60:
                raise RuntimeError("%s 값이 너무 적음" % a)
            keep(d.get(k, {}).get("v", {}).get(a), v, a)
    d["aijob"], d["dev"] = ai, dev


# ---------- 스택오버플로 ----------
def stack(d):
    x = months(2018)
    o = dict(zip(d.get("stack", {}).get("x", []), d.get("stack", {}).get("v", [])))
    for k in x:
        if k in o and k not in x[-3:]:
            continue
        y, m = map(int, k.split("-"))
        a, b = (int(datetime.datetime(*t, 1, tzinfo=datetime.timezone.utc).timestamp()) for t in ((y, m), (y + m // 12, m % 12 + 1)))
        z = get("https://api.stackexchange.com/2.3/questions?site=stackoverflow&filter=total&fromdate=%d&todate=%d" % (a, b - 1))
        if z[:2] == b"\x1f\x8b":
            import gzip; z = gzip.decompress(z)
        o[k] = json.loads(z)["total"]
        time.sleep(.4)
    v = [o[k] for k in x]
    if v[0] < 100000:
        raise RuntimeError("지난 값이 이상함: %s" % v[:3])
    d["stack"] = {"x": x, "v": v}


# ---------- 에포크 AI ----------
E = "https://epoch.ai/data/"
FIRM = {"앤트로픽": "Anthropic", "오픈AI": "OpenAI"}
SMALL = {"즈푸(Z.ai)": "Z.ai (Zhipu)", "딥시크": "DeepSeek", "미스트랄": "Mistral AI", "문샷(키미)": "Moonshot AI", "미니맥스": "MiniMax", "코히어": "Cohere"}


def last_of_month(pts, y0, m0=1):
    """[(날짜, 값)] → 달마다 마지막 값. 값이 없는 달은 None"""
    m = {}
    for day, v in sorted(pts): m[day[:7]] = v
    x = months(y0, m0, max(k for k in m))
    return x, m


def epoch(d):
    t = {}
    r = [q for q in rows(E + "ai_companies_revenue_reports.csv") if q["Scope"] == "Full company" and q["Annualized revenue (USD)"] and q["Date"] and q["Confidence"] in ("Confident", "Likely")]
    for g, items, y0 in (("rev", FIRM, 2023), ("rev2", SMALL, 2024)):
        m = {}
        for n, e in items.items():
            m[n] = last_of_month([(q["Date"], round(float(q["Annualized revenue (USD)"]) / 1e6, 1)) for q in r if q["Company"] == e], y0)[1]
        x = months(y0, 1, max(max(v) for v in m.values()))
        t[g] = {"x": x, "v": {n: [v.get(k) for k in x] for n, v in m.items()}}
    r = [q for q in rows(E + "ai_companies_usage_reports.csv") if q["Active users"] and q["Date"] and q["Exclude from graph view"] != "True" and q["Confidence"] in ("Confident", "Likely")]
    m = last_of_month([(q["Date"], round(float(q["Active users"]) / 1e6)) for q in r if (q["Product"], q["Active users time period"]) == ("ChatGPT", "Weekly")], 2023)[1]
    x = months(2023, 3, max(m))
    t["wau"] = {"x": x, "v": {"챗GPT": [m.get(k) for k in x]}}

    # 데이터센터: 분기 말에 돌아가는 전력(설비 전체, MW). 오늘 뒤는 에포크의 공사 일정 추정
    own = {q["Name"]: re.split(r"\s*#|,", q["Owner"])[0].strip() for q in rows(E + "data_centers/data_centers.csv")}
    KO = {"Google": "구글", "Meta": "메타", "Microsoft": "마이크로소프트", "Amazon": "아마존", "Oracle": "오라클", "CoreWeave": "코어위브", "SpaceXAI": "스페이스X"}

    def who(n):
        """소유 회사 이름. 스페이스X 는 xAI 를 합친 회사라 표기가 자주 바뀐다(26년 12월 31일에 바뀌어 0 으로 나온 적이 있음)"""
        o = own.get(n, "")
        if re.search(r"space\s*x|\bx\.?ai\b", o, re.I) or (o not in KO and re.search(r"colossus|\bxai\b", n, re.I)): return "스페이스X"
        return KO.get(o, "기타")
    s = collections.defaultdict(list)
    for q in rows(E + "data_centers/data_center_timelines.csv"):
        if q["Power (MW)"] and q["Date"]: s[q["Data center"]].append((q["Date"], float(q["Power (MW)"])))
    if len(s) < 90:
        raise RuntimeError("데이터센터 수가 줄어듦: %d" % len(s))
    qs, tot, by = [], [], {n: [] for n in list(KO.values()) + ["기타"]}
    for y in range(2023, NOW.year + 3):
        for k in (1, 2, 3, 4):
            e = (datetime.date(y + k // 4, k * 3 % 12 + 1, 1) - datetime.timedelta(days=1)).isoformat()
            c = collections.Counter()
            for n, v in s.items():
                p = [a for a in sorted(v) if a[0] <= e]
                if p: c[who(n)] += p[-1][1]
            qs.append("%dQ%02d" % (k, y % 100)); tot.append(round(sum(c.values())))
            for n in by: by[n].append(round(c[n]))
    fc = next(i for i, q in enumerate(qs) if (int(q[2:]) + 2000, int(q[0])) == (NOW.year, (NOW.month + 2) // 3))
    # 회사 이름 표기가 바뀌면 그 회사 몫이 기타로 넘어간다. 이번 분기 값이 전의 절반 밑이면 멈추고 전 값을 둔다
    was = d.get("dc")
    if was and qs[fc] in was["x"]:
        j = was["x"].index(qs[fc])
        for n, v in was["v"].items():
            if n != "기타" and v[j] and by.get(n, [0] * len(qs))[fc] < v[j] / 2:
                raise RuntimeError("데이터센터 %s: %d → %d MW, 회사 이름 표기가 바뀐 듯" % (n, v[j], by.get(n, [0] * len(qs))[fc]))
    t["dc"] = {"x": qs, "fc": fc, "all": tot, "v": by, "n": len(s)}

    # 칩: 분기 판매량(H100 환산, 만 개). 아직 덜 모인 분기는 뺀다
    c, bad = collections.defaultdict(collections.Counter), set()
    for q in rows(E + "ai_chip_sales_timelines_by_chip.csv"):
        a = datetime.date.fromisoformat(q["Start date"]) + datetime.timedelta(days=45)
        k = "%dQ%02d" % ((a.month + 2) // 3, a.year % 100)
        if q["Incomplete"] == "True": bad.add((q["Chip manufacturer"], k))
        if q["Compute estimate in H100e (median)"]: c[q["Chip manufacturer"]][k] += float(q["Compute estimate in H100e (median)"])
    x = ["%dQ%02d" % (k, y % 100) for y in range(2022, NOW.year + 1) for k in (1, 2, 3, 4)]
    M = {"엔비디아": "Nvidia", "구글": "Google", "아마존": "Amazon", "AMD": "AMD", "화웨이": "Huawei"}
    v = {n: [round(c[e][k] / 1e4, 1) if c[e][k] and (e, k) not in bad else None for k in x] for n, e in M.items()}
    L = max(i for i in range(len(x)) if any(s[i] is not None for s in v.values())) + 1
    t["chip"] = {"x": x[:L], "v": {n: s[:L] for n, s in v.items()}}
    for g in ("rev", "wau", "chip"):
        for n, v in t[g]["v"].items():
            if n0(v) < 5 or n0(v) < .8 * n0(d.get(g, {}).get("v", {}).get(n, [])):
                raise RuntimeError("%s %s: 값이 너무 적음" % (g, n))
    for g in ("mau", "staff"): d.pop(g, None)
    d.update(t)


# ---------- 06.ai 추정 ----------
Z = "https://06.ai/data/openai-anthropic-"
HOUSE = {"GF Securities": "GF증권", "SemiAnalysis": "세미애널리시스", "YipitData": "이핏데이터"}


def est(d):
    """에포크 보도 뒤의 달만 담는다. 달마다 그 달의 마지막 추정(이번 달은 오늘까지), 이번 달 말 80% 범위, 같은 달을 다르게 본 다른 조사기관 값"""
    rev = d["rev"]
    t = {"v": {}, "end": {}, "etc": []}
    r = rows(Z + "run-rate.csv")
    for n, e in FIRM.items():
        i = max(i for i, v in enumerate(rev["v"][n]) if v is not None)
        last, real = rev["x"][i], rev["v"][n][i] / 1e3
        p = sorted((q["date"], float(q["run_rate_usd_b"])) for q in r if q["lab"] == e and q["type"] == "estimate" and q["date"] <= TODAY)
        if not p or p[-1][0] < (NOW.date() - datetime.timedelta(days=14)).isoformat():
            raise RuntimeError("%s 추정이 멈춤: %s" % (n, p[-1:]))
        at = last_of_month(p, 2024)[1]
        if abs(at[last] / real - 1) > .12:        # 보도된 달과 안 맞으면 기준이 다른 추정이다
            raise RuntimeError("%s %s 추정 %.1f 이 보도 %.1f 과 다름" % (n, last, at[last], real))
        t["v"][n] = {k: round(v, 1) for k, v in at.items() if k > last}
        if any(not .6 < v / real < 2 for v in t["v"][n].values()):
            raise RuntimeError("%s 추정이 튐: %s" % (n, t["v"][n]))
        for q in r:
            if q["lab"] == e and q["type"] == "forecast" and q["date"][:7] == TODAY[:7] and q["low_80"]:
                t["end"][n] = [round(float(q["low_80"])), round(float(q["high_80"]))]
        t["day"] = p[-1][0]
    for q in rows(Z + "reported.csv"):
        n = {e: n for n, e in FIRM.items()}.get(q["lab"])
        h = HOUSE.get(q["source"].split(",")[0].strip())
        if n and h and q["kind"] == "rr" and q["quality"] == "tp" and q["period"][:7] in t["v"][n]:
            t["etc"].append([n, h, q["period"][:7], round(float(q["value_usd_b"]), 1)])
    d["est"] = t


# ---------- 미국 에너지정보청 ----------
def power(d):
    w = book("https://www.eia.gov/electricity/data/eia861m/xls/sales_revenue.xlsx")["Monthly-States"]
    s = collections.defaultdict(collections.Counter)
    it = w.iter_rows(values_only=True)
    top, sub = next(it), next(it)
    i = next(j for j, c in enumerate(top) if c == "COMMERCIAL")
    j = next(k for k in range(i, i + 5) if sub[k] == "Sales")
    if next(it)[j] != "Megawatthours":
        raise RuntimeError("표 모양이 바뀜")
    for r in it:
        if isinstance(r[0], (int, float)) and r[0] >= 2017 and isinstance(r[j], (int, float)):
            k = "%d-%02d" % (r[0], r[1])
            for n in ("미국 전체", {"VA": "버지니아", "TX": "텍사스"}.get(r[2])):
                if n: s[n][k] += r[j]
    x = months(2017, 1, max(s["버지니아"]))
    v = {n: [round(s[n][k] / 1e6, 2) if s[n][k] else None for k in x] for n in ("버지니아", "텍사스", "미국 전체")}
    if any(None in a for a in v.values()):
        raise RuntimeError("빈 달이 있음")
    keep(d.get("power", {}).get("v", {}).get("버지니아"), v["버지니아"], "power")
    d["power"] = {"x": x, "v": v}


def main():
    raw = open(DATA, encoding="utf-8").read() if os.path.exists(DATA) else "{}"
    bad = []
    for name in sys.argv[1:] or ["btos", "ramp", "npm", "jobs", "stack", "epoch", "est", "power"]:
        d = json.loads(raw)
        try:
            globals()[name](d)
            raw = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
            print(name, "확인 완료")
        except Exception as e:
            bad.append(name); print("::error::%s 갱신 실패 (기존 값 유지): %r" % (name, e))
    open(DATA, "w", encoding="utf-8").write(raw)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
