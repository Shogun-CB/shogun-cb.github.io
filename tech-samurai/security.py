"""보안 탭 자료(security.json) 갱신. GitHub Actions(.github/workflows/tech-security.yml)가 매일 돌린다.

ransom  랜섬룩: 해커 조직이 다크웹에 올린 피해 게시글을 달별·주별, 조직별로 센다 (올라온 날, 협정세계시 기준)
ai      AI 해킹 인시던트: AI를 쓴 해킹을 달별로 센다
stocks  어닝사무라이가 모아 둔 미국 보안주 분기 매출·영업이익·수주잔고, 포티넷 장비 매출
kev     미국 사이버보안청(CISA)이 실제 공격에 쓰였다고 확인한 취약점을 목록에 오른 달별로 센다
cve     미국 국립표준기술연구소(NIST) 취약점 데이터베이스에 새로 공개된 취약점 수
aicve   AI가 찾았다고 적힌 취약점 (CVE 원본의 발견자 칸)
short   보안주 공매도 잔고 비중 (미국 금융산업규제국, 증권거래위원회)
npm     깃허브가 막은 npm 악성 패키지 (아워월드인데이터)
leak    해브아이빈폰드(HIBP)에 새로 등록된 개인정보 유출 사건 수와 계정 수
taiwan  대만 보안장비 제조사 란너·에이윈 월매출. 거래소 공개 자료에서 새 달을 붙인다
health  미국 보건복지부에 신고된 의료정보 유출(500명 이상). 신고한 달별 건수와 피해자 수. 사이트가 화면으로만 자료를 줘서 플레이라이트로 받는다
fund    핀포인트: 보안 스타트업 투자금(mil USD)과 인수 건수, 달별
cyins   마시 글로벌 보험지수: 사이버 보험료 등락률(YoY). 첫 화면이 새 분기로 바뀌면 붙인다
coin    디파이라마: 가상자산 해킹 건수와 피해액(mil USD), 달별
kevco   kev 목록을 회사별·분기별로 센다
kr      과기정통부·한국인터넷진흥원 반기 사이버위협 동향 보도자료의 첨부 원문에서 침해사고·랜섬웨어 신고 건수를 읽는다
jpcert  일본 JPCERT/CC 분기 보고서(PDF)의 표에서 웹사이트 변조 신고 건수를 달별로 읽는다. 18년 1월부터
cov     코브웨어 분기 보고서(빔 블로그)에서 낸 몸값 평균·중간값을 읽는다
covpay  코브웨어 분기 보고서의 그림에서 몸값을 낸 비중을 읽는다. 그림이 SVG 면 글자를, 사진이면 선 높이를 잰다(지난 분기가 모두 맞을 때만)
cpa     체크포인트 월간 보고서에서 조직 한 곳이 일주일에 받는 사이버 공격 수(세계 평균)를 읽는다
ddos    클라우드플레어 분기 디도스 보고서에서 막은 네트워크 공격 수를 읽는다
arr_*   실적 보도자료 전문에서 연간 반복 매출을 읽는다 (팔로알토, 크라우드스트라이크, 지스케일러, 센티넬원)
        KR·COV·DDOS·ARR·NNEW 상수는 자동으로 바꾸기 전까지의 값. 새 분기는 security.json 에 바로 붙으니 손댈 일이 없다
사용: python3 security.py [이름 ...]   (없으면 전부). 실패한 자료는 기존 값을 둔다
"""
import collections, csv, datetime, io, json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from update import get

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "security.json")
OK = DATA.replace(".json", "_ok.json")            # 자료마다 마지막으로 성공한 날
NOW = datetime.datetime.now(datetime.timezone.utc)
BR = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140 Safari/537.36", "Accept": "text/html,application/pdf,*/*"}
CO = {"팔로알토": "PANW", "포티넷": "FTNT", "크라우드스트라이크": "CRWD", "지스케일러": "ZS", "옥타": "OKTA", "센티넬원": "S"}


# 체크포인트 월간 보고서 25년 9월~26년 11월(자동으로 바꾸기 전까지의 값)
CPA = [[1900, 1938, 2003, 2027, 2090, 2086, 1995, 2201, 2055, 2270, 2336, 2422, 2803, 2550, 2332], [None, 5, 4, 9, 17, 10, -5, 8, 2, 17, 16, 22, 48, 32, 16]]
# 월간 보고서가 나오기 전의 분기 값(세계 평균). 같은 회사가 같은 기준으로 이어 온 숫자다(25년 1·2분기 보고서가 21년부터 같은 차트에 숫자를 적음)
# 분기 숫자를 따로 적지 않은 다섯은 회사가 적은 증가율·연평균·월 숫자로 나눈 값: 3Q21=1130/1.28, 3Q23=1876/1.75, 4Q23=1308/1.28, 4Q24=연평균 1673×4-앞 세 분기, 3Q25=7·8·9월 평균
CPAQ = {"1Q21": 702, "2Q21": 818, "3Q21": 883, "4Q21": 925, "1Q22": 1160, "2Q22": 1163, "3Q22": 1130, "4Q22": 1168, "1Q23": 1248, "2Q23": 1258, "3Q23": 1072, "4Q23": 1022,
        "1Q24": 1308, "2Q24": 1636, "3Q24": 1876, "4Q24": 1872, "1Q25": 1925, "2Q25": 1984, "3Q25": 1967}


def months(start=2023):
    return ["%d-%02d" % (y, m) for y in range(start, NOW.year + 1) for m in range(1, 13) if (y, m) <= (NOW.year, NOW.month)]


def ransom(d):
    m, w, g = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
    for y in range(2023, NOW.year + 1):
        rows = json.loads(get("https://www.ransomlook.io/api/posts?from=%d-01-01&to=%d-12-31" % (y, y), timeout=180))
        rows = rows if isinstance(rows, list) else rows["posts"]
        for r in rows:
            day = datetime.date.fromisoformat(r["discovered"][:10])
            m[day.isoformat()[:7]] += 1
            w[day - datetime.timedelta(days=day.weekday())] += 1
            g[(r.get("group_name") or "?").replace("clop torrents", "clop").strip()]["%dQ%02d" % ((day.month + 2) // 3, day.year % 100)] += 1
    x = months()
    v = [m[k] for k in x]
    old = d.get("ransom")
    if min(v[:-1]) < 50 or (old and sum(v) < .95 * sum(old["v"])):
        raise RuntimeError("건수가 전보다 크게 줄거나 빈 달이 있음: %s" % v)
    mon = datetime.date(2023, 1, 2)
    wx = [mon + datetime.timedelta(days=7 * i) for i in range((NOW.date() - mon).days // 7 + 1)]
    d["ransom"] = {"x": x, "v": v, "wx": [k.isoformat() for k in wx], "w": [w[k] for k in wx], "asof": NOW.strftime("%Y-%m-%d")}
    # 조직별: 최근 네 분기에 가장 많은 다섯 곳과, 통틀어 가장 많았던 세 곳
    qx = sorted({q for c in g.values() for q in c}, key=lambda q: (q[2:], q[0]))
    top = lambda f, n: sorted(g, key=f)[:n]
    ns = list(dict.fromkeys(top(lambda k: -sum(g[k][q] for q in qx[-4:]), 5) + top(lambda k: -sum(g[k].values()), 3)))
    d["group"] = {"x": qx, "v": {n: [g[n][q] or None for q in qx] for n in ns}}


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
    x = months(2022)
    d["kev"] = {"x": x, "v": [c[k] for k in x]}


def cve(d):
    x = months(2018)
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
    if min(v[:-1]) < 500:
        raise RuntimeError("너무 적은 달이 있음: %s" % v)
    d["cve"] = {"x": x, "v": v}


def npm(d):
    """깃허브가 악성으로 판정해 npm 에서 막은 패키지. 원자료(OpenSSF)를 아워월드인데이터가 매달 세어 올린다"""
    r = list(csv.DictReader(io.StringIO(get("https://ourworldindata.org/grapher/malicious-npm-packages.csv?csvType=full&useColumnShortNames=true").decode())))
    c = {a["month"]: int(float(a["malicious_packages_reported"])) for a in r if a["month"] < NOW.strftime("%Y-%m")}
    x = [k for k in months(2023) if min(c) <= k <= max(c)]
    old = d.get("npm", {}).get("x", [])
    if len(x) < max(40, len(old)):
        raise RuntimeError("달 수가 줄어듦: %d" % len(x))
    y, m = map(int, x[-1].split("-"))
    if (NOW.year - y) * 12 + NOW.month - m > 3:
        raise RuntimeError("석 달 넘게 새 숫자가 없음: %s" % x[-1])
    d["npm"] = {"x": x, "v": [c.get(k, 0) for k in x]}


# 취약점을 찾은 사람 칸에 적힌 AI. 회사 이름에 .ai 가 붙었을 뿐인 곳(Horizon3.ai 등)은 세지 않는다
AIS = (("앤트로픽", r"(?<![-\w])Claude(?! (?!Opus|Sonnet|Haiku|Fable|Mythos|Code|Security|AI\b)[A-Z][a-z])\b|\bAnthropic\b|\bMythos\b"),
       ("오픈AI", r"\bOpenAI\b|\bChatGPT\b|\bGPT-?\d|\bCodex\b|\bAardvark\b"),
       ("에이슬", r"\bAISLE\b"),
       ("기타", r"\bBig ?Sleep\b|\bCodeMender\b|\bGoogle DeepMind\b|\bXBOW\b|\bdepthfirst\b|\bXint\b|\bZeroPath\b|\bRunSybil\b|\bHacktron\b|\bVulnhuntr\b|\bDeepSeek\b|\bGemini Cyber\b"
                r"|\bAI[- ](?:security )?agent\b|\bLLM\b|^Artificial Intelligence$"))


def aicve(d):
    """CVE 원본(cvelistV5)의 발견자 칸에 AI 나 AI 회사가 적힌 취약점. 공개된 달 기준"""
    import re, zipfile
    k = os.environ.get("GH_TOKEN")            # 이름 없이 부르면 시간당 횟수가 적어 자주 막힌다
    j = json.loads(get("https://api.github.com/repos/CVEProject/cvelistV5/releases/latest", headers={"Authorization": "Bearer " + k} if k else {}))
    u = [a["browser_download_url"] for a in j["assets"] if "all_CVEs" in a["name"]]
    z = zipfile.ZipFile(io.BytesIO(get(u[0], timeout=300)))
    if z.namelist()[0].endswith(".zip"):      # 압축 안에 압축이 한 번 더 있다
        z = zipfile.ZipFile(io.BytesIO(z.read(z.namelist()[0])))
    x, pat = months(2025), [(n, re.compile(r, re.I)) for n, r in AIS]
    t, c, seen = collections.Counter(), {n: collections.Counter() for n, _ in AIS}, 0
    for f in z.namelist():
        if not re.search(r"cves/20(?:2[4-9]|3\d)/.*CVE-.*\.json$", f):
            continue
        r = json.loads(z.read(f)); m = r["cveMetadata"]; k = m.get("datePublished", "")[:7]
        if m["state"] != "PUBLISHED" or k < x[0]:
            continue
        seen += 1
        w = [a.get("value", "") for a in r["containers"].get("cna", {}).get("credits", []) if not (a.get("type") or "").startswith(("sponsor", "remediation"))]
        hit = [n for n, q in pat if any(q.search(v) for v in w)]
        t[k] += bool(hit)
        for n in hit:
            c[n][k] += 1
    old = sum(d.get("aicve", {}).get("v", []))
    if seen < 60000 or sum(t.values()) < max(1200, old * .9):
        raise RuntimeError("수가 줄어듦: 취약점 %d, AI %d (전 %d)" % (seen, sum(t.values()), old))
    d["aicve"] = {"x": x, "v": [t[k] for k in x], "w": {n: [c[n][k] for k in x] for n in c}}


def short(d):
    """미국 금융산업규제국(FINRA)이 한 달에 두 번 내는 공매도 잔고를 발행 주식 수(증권거래위원회 공시)로 나눈다. 달마다 마지막 값"""
    CIK = {"팔로알토": ("PANW", 1327567), "크라우드스트라이크": ("CRWD", 1535527), "포티넷": ("FTNT", 1262039), "지스케일러": ("ZS", 1713683), "옥타": ("OKTA", 1660134), "센티넬원": ("S", 1583708)}
    day = datetime.date.fromisoformat
    x, v = months(2023), {}
    for n, (s, cik) in CIK.items():
        q = {"limit": 5000, "compareFilters": [{"compareType": "EQUAL", "fieldName": "symbolCode", "fieldValue": s}]}
        r = json.loads(get("https://api.finra.org/data/group/otcMarket/name/consolidatedShortInterest", json.dumps(q).encode(), {"Content-Type": "application/json", "Accept": "application/json"}))
        r = sorted((a["settlementDate"], a["currentShortPositionQuantity"], a["stockSplitFlag"]) for a in r)
        split = [t for t, _, f in r if f]
        first = {}                            # 분기마다 처음 신고한 주식 수
        for a in json.loads(get("https://data.sec.gov/api/xbrl/companyconcept/CIK%010d/us-gaap/WeightedAverageNumberOfSharesOutstandingBasic.json" % cik))["units"]["shares"]:
            if 80 <= (day(a["end"]) - day(a["start"])).days <= 100 and a["filed"] < first.get(a["end"], ("9",))[0]:
                first[a["end"]] = (a["filed"], a["val"])
        o = {}
        for t, k, _ in r:
            if t[:7] < x[0]:
                continue
            # 주식 분할을 사이에 두지 않은 신고 가운데 가장 가까운 분기의 주식 수
            ok = [(abs((day(t) - day(e)).days), w) for e, (f, w) in first.items() if not any(min(f, t) < g <= max(f, t) for g in split)]
            o[t[:7]] = round(k / min(ok)[1] * 100, 1) if ok and min(ok)[0] < 200 else None
        if len(o) < 40 or not all(0 < z < 40 for z in o.values() if z is not None):
            raise RuntimeError("%s 값이 이상함: %s" % (n, list(o.items())[-5:]))
        v[n] = o
    x = [k for k in x if any(k in o for o in v.values())]
    if (NOW.date() - day(x[-1] + "-01")).days > 75:
        raise RuntimeError("새 숫자가 끊김: %s" % x[-1])
    d["short"] = {"x": x, "v": {n: [o.get(k) for k in x] for n, o in v.items()}}


def leak(d):
    r = [b for b in json.loads(get("https://haveibeenpwned.com/api/v3/breaches")) if not b["IsSpamList"] and not b["IsFabricated"]]
    n, a = collections.Counter(), collections.Counter()
    for b in r:
        n[b["AddedDate"][:7]] += 1
        a[b["AddedDate"][:7]] += b["PwnCount"]
    if len(r) < 800:
        raise RuntimeError("목록이 줄어듦: %d" % len(r))
    x = months(2018)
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
KR = [("1H22", 473, None), ("2H22", 669, None), ("1H23", 664, 134), ("2H23", 613, 124), ("1H24", 899, 92), ("2H24", 988, 103), ("1H25", 1034, 82), ("2H25", 1349, 192), ("1H26", 1236, 145)]
# 분기, 낸 몸값 평균, 중간값 (달러, 코브웨어 분기 보고서)
# 코브웨어 분기 보고서 원문 값(달러): 분기, 평균, 중간값. 19년 3분기까지는 중간값을 밝히지 않았다
# 코브웨어 사이트는 약관이 자동 수집을 막으므로 열지 않는다. 같은 보고서가 모회사 빔의 블로그에 올라온다
VEEAM = "https://www.veeam.com/blog/cyber-extortion-payment-trends-q%d-%d.html"
COV = [("4Q18", 6733, None), ("1Q19", 12762, None), ("2Q19", 36295, None), ("3Q19", 41198, None),
       ("4Q19", 84116, 41179), ("1Q20", 111605, 44021), ("2Q20", 178254, 108597), ("3Q20", 233817, 110532),
       ("4Q20", 154108, 49450), ("1Q21", 220298, 78398), ("2Q21", 136576, 47008), ("3Q21", 139739, 71674),
       ("4Q21", 322168, 117116), ("1Q22", 211529, 73906), ("2Q22", 228125, 36360), ("3Q22", 258143, 41987),
       ("4Q22", 408644, 185972), ("1Q23", 327883, 158076), ("2Q23", 740144, 190424), ("3Q23", 850700, 200000),
       ("4Q23", 568705, 200000), ("1Q24", 381980, 250000), ("2Q24", 391015, 170000), ("3Q24", 479237, 200000),
       ("4Q24", 553959, 110890), ("1Q25", 552777, 200000), ("2Q25", 1130070, 400000), ("3Q25", 376941, 140000),
       ("4Q25", 591988, 325000), ("1Q26", 680081, 300750), ("2Q26", 1880612, 150000), ("3Q26", 1025278, 400000)]


def man(v):
    """달러를 만 달러로. 10만 달러가 안 되는 옛 값은 소수 한 자리까지"""
    return None if v is None else round(v / 1e4, 1) if v < 1e5 else round(v / 1e4)


MON = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}


def text(b):
    import html, re
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<(script|style).*?</\1>|<[^>]+>", " ", b.decode("utf-8", "replace"), flags=re.S)))


def fund(d):
    import re
    t = text(get("https://pinpointsearchgroup.com/cybersecurity-industry-reports/", headers=BR))
    m = {"%s-%02d" % (y, MON[n]): (round(float(a.replace(",", "")) * (1000 if u == "B" else 1), 1), int(k))
         for n, y, a, u, k in re.findall(r"(%s) (20\d\d) \$([\d.,]+)([BM]) raised · \d+ rounds · (\d+) M&A" % "|".join(MON), t)}
    old = d.get("fund", {})
    m = {**{k: (a, b) for k, a, b in zip(old.get("x", []), old.get("v", []), old.get("m", []))}, **m}
    x = sorted(k for k in m if k >= "2021")
    if len(x) < 71 or len(x) != (int(x[-1][:4]) - 2021) * 12 + int(x[-1][5:]):
        raise RuntimeError("빠진 달이 있음: %d" % len(x))
    d["fund"] = {"x": x, "v": [m[k][0] for k in x], "m": [m[k][1] for k in x]}


def cyins(d):
    import re
    old = d.get("cyins") or {"x": [q for q, _ in CYINS], "v": [v for _, v in CYINS]}
    t = text(get("https://www.marsh.com/en/services/international-placement-services/insights/global-insurance-market-index.html", headers=BR))
    q = re.search(r"Global product line trends, Q([1-4]) 20(\d\d)", t)
    c = re.search(r"Cyber insurance rates (?:(declin|decreas|fell|increas|rose)\w*(?: by)? (\d+)%|(?:were|remained) (flat))", t)
    if not q or not c:
        raise RuntimeError("보험료 문장을 못 찾음")
    k, v = "%sQ%s" % q.groups(), 0 if c.group(3) else int(c.group(2)) * (1 if c.group(1) in ("increas", "rose") else -1)
    if k in old["x"]:
        old["v"][old["x"].index(k)] = v
    else:
        n = "%dQ%02d" % (int(old["x"][-1][0]) % 4 + 1, int(old["x"][-1][2:]) + (old["x"][-1][0] == "4"))
        if k != n:
            raise RuntimeError("건너뛴 분기가 있음: %s 다음 %s" % (old["x"][-1], k))
        old["x"].append(k); old["v"].append(v)
    d["cyins"] = old


def coin(d):
    j = json.loads(get("https://api.llama.fi/hacks"))
    if len(j) < 1300:
        raise RuntimeError("목록이 줄어듦: %d" % len(j))
    n, a = collections.Counter(), collections.Counter()
    for r in j:
        k = datetime.datetime.fromtimestamp(r["date"], datetime.timezone.utc).strftime("%Y-%m")
        n[k] += 1
        a[k] += float(r.get("amount") or 0) / 1e6
    x = months(2018)
    d["coin"] = {"x": x, "v": [n[k] for k in x], "a": [round(a[k], 1) for k in x]}


def kevco(d):
    v = json.loads(get("https://raw.githubusercontent.com/cisagov/kev-data/HEAD/known_exploited_vulnerabilities.json"))["vulnerabilities"]
    co = {"마이크로소프트": "Microsoft", "시스코": "Cisco", "포티넷": "Fortinet", "이반티": "Ivanti", "팔로알토": "Palo Alto Networks"}
    qs = ["%dQ%02d" % (q, y % 100) for y in range(2022, NOW.year + 1) for q in (1, 2, 3, 4) if (y, q) <= (NOW.year, (NOW.month + 2) // 3)]
    c = collections.Counter((r["vendorProject"].strip(), "%dQ%s" % ((int(r["dateAdded"][5:7]) + 2) // 3, r["dateAdded"][2:4])) for r in v)
    if not all(any(c[e, q] for q in qs) for e in co.values()):
        raise RuntimeError("회사 이름 표기가 바뀜")
    d["kevco"] = {"x": qs, "v": {n: [c[e, q] for q in qs] for n, e in co.items()}}


# 클라우드플레어가 막은 네트워크 디도스 공격, 만 건. 3Q24~3Q26 은 분기 보고서 값.
# 1Q24·2Q24 는 1Q25 보고서의 YoY 509%, 3Q24 보고서의 QoQ 51% 로, 4Q25 는 25년 연간 3,440만에서 앞 세 분기를 빼서 구했다
# 23년은 1Q24 보고서와 23년 네 보고서의 전 분기 대비 증가율(-14%, +14%, +25%, +5%)로 거꾸로 계산. 네 분기 합 874 가 회사가 밝힌 23년 합계 870(만 건)과 맞는다
DDOS = [("1Q23", 216), ("2Q23", 185), ("3Q23", 210), ("4Q23", 263), ("1Q24", 276), ("2Q24", 199), ("3Q24", 300), ("4Q24", 340), ("1Q25", 1680), ("2Q25", 320), ("3Q25", 590), ("4Q25", 850),
        ("1Q26", 1004), ("2Q26", 1317), ("3Q26", 1820)]
# 연간 반복 매출(mil USD)과 회사가 발표한 YoY(%). 분기는 달력 분기(10월 말 결산 = 3Q). 팔로알토는 차세대 보안 부문만
ARR = {
    "팔로알토": {"2Q22": (1890, 60), "3Q22": (2110, 67), "4Q22": (2330, 63), "1Q23": (2570, 60), "2Q23": (2950, 56), "3Q23": (3230, 53), "4Q23": (3490, 50),
             "1Q24": (3790, 47), "2Q24": (4220, 43), "3Q24": (4500, 40), "4Q24": (4800, 37), "1Q25": (5100, 34), "2Q25": (5600, 32), "3Q25": (5850, 29),
             "4Q25": (6300, 33), "1Q26": (8100, 60), "2Q26": (9100, 63), "3Q26": (9730, 66)},
    "크라우드스트라이크": {"4Q21": (1730, 65), "1Q22": (1920, 61), "2Q22": (2140, 59), "3Q22": (2340, 54), "4Q22": (2560, 48), "1Q23": (2730, 42), "2Q23": (2930, 37),
                "3Q23": (3150, 35), "4Q23": (3440, 34), "1Q24": (3650, 33), "2Q24": (3860, 32), "3Q24": (4020, 27), "4Q24": (4240, 23), "1Q25": (4440, 22),
                "2Q25": (4660, 20), "3Q25": (4920, 23), "4Q25": (5250, 24), "1Q26": (5510, 24), "2Q26": (5840, 25), "3Q26": (6260, 27)},
    "지스케일러": {"2Q25": (3015, 22), "3Q25": (3204, 26), "4Q25": (3359, 25), "1Q26": (3525, 25), "2Q26": (3771, 25), "3Q26": (3882, 21)},
    "센티넬원": {"4Q21": (292.3, 123), "1Q22": (339, 110), "2Q22": (438.6, 122), "3Q22": (487.4, 106), "4Q22": (548.7, 88), "1Q23": (563.6, 75), "2Q23": (612.2, 47),
             "3Q23": (663.9, 43), "4Q23": (724.4, 39), "1Q24": (762, 35), "2Q24": (806, 32), "3Q24": (859.7, 29), "4Q24": (920.1, 27), "1Q25": (948.1, 24),
             "2Q25": (1000, 24), "3Q25": (1055.3, 23), "4Q25": (1119.1, 22), "1Q26": (1163, 23), "2Q26": (1218, 22), "3Q26": (1276.1, 21)}}
# 크라우드스트라이크가 그 분기에 새로 늘린 연간 반복 매출, mil USD (4Q21 부터)
NNEW = [216.9, 190.5, 218.1, 198.1, 221.7, 174.2, 196.2, 223.1, 281.9, 211.7, 217.6, 153.0, 224.3, 193.8, 221.1, 265.3, 330.7, 255.8, 332.8, 419.2]


def health(d):
    """진행 중(최근 24개월)과 보관 목록을 표 내려받기로 받아 합친다"""
    import csv, io
    from playwright.sync_api import sync_playwright
    u, rows = "https://ocrportal.hhs.gov/ocr/breach/breach_report_hip.jsf", []
    with sync_playwright() as p:
        b = p.chromium.launch()
        g = b.new_page()
        for tab in (None, "Archive"):
            g.goto(u, timeout=90000)
            if tab:
                g.get_by_role("tab", name=tab).click()
                g.wait_for_timeout(15000)
            with g.expect_download(timeout=180000) as dl:
                g.locator('img[alt="CSV"]').first.click()
            r = list(csv.reader(io.StringIO(open(dl.value.path(), encoding="utf-8", errors="replace").read())))
            if r[0][3:5] != ["Individuals Affected", "Breach Submission Date"]:
                raise RuntimeError("표 모양이 바뀜: %s" % r[0])
            print("health", tab or "진행 중", len(r) - 1)
            rows.append({tuple(x[:7]) for x in r[1:] if len(x) > 6})
        b.close()
    if len(rows[1]) < 7000 or not rows[0]:
        raise RuntimeError("목록이 줄어듦: %s" % [len(r) for r in rows])
    n, a = collections.Counter(), collections.Counter()
    for x in rows[0] | rows[1]:
        m, _, y = x[4].split("/")
        n[y + "-" + m] += 1
        a[y + "-" + m] += int(x[3] or 0)
    x = months(2018)
    while not n[x[-1]]:                       # 신고가 공개되기까지 몇 주 걸린다. 아직 하나도 없는 달은 뺀다
        x.pop()
    d["health"] = {"x": x, "v": [n[k] for k in x], "a": [round(a[k] / 1e4) for k in x]}


def nxt(k):
    """다음 분기: 4Q26 → 1Q27"""
    return "%dQ%02d" % (int(k[0]) % 4 + 1, int(k[2:]) + (k[0] == "4"))


def days(k):
    """분기가 끝나고 지난 날 수"""
    q, y = int(k[0]), 2000 + int(k[2:])
    return (NOW.date() - datetime.date(y + q // 4, q * 3 % 12 + 1, 1)).days


def wait(name, k, limit):
    """아직 안 나온 보고서는 기다리고, 나올 때가 한참 지났으면 실패로 알린다"""
    if days(k) > limit:
        raise RuntimeError("%s 값을 못 찾음 (분기 끝나고 %d일)" % (k, days(k)))
    print(name, k, "아직 없음")


def first(name, urls, read):
    """앞에서부터 열어 보고 read(글) 이 값을 준 첫 주소를 쓴다"""
    for u in urls:
        try:
            r = read(text(get(u, headers=BR, timeout=25, tries=2)))
        except Exception as e:
            print(name, u, str(e)[:80]); continue
        if r:
            print(name, r, u); return r


def ddos(d):
    import re
    m = dict(zip(d["ddos"]["x"], d["ddos"]["v"])) if d.get("ddos") else dict(DDOS)
    k = nxt(list(m)[-1])
    d["ddos"] = {"x": list(m), "v": list(m.values())}
    if days(k) <= 0:                          # 다음 분기가 아직 안 끝났다
        return
    raw = get("https://blog.cloudflare.com/tag/ddos/", headers=BR, timeout=40, tries=2).decode("utf-8", "replace")
    slugs = sorted(set(re.findall(r'/([a-z0-9-]*ddos[a-z0-9-]*20\d\d[a-z0-9-]*)/?["<]', raw)))
    if not slugs:
        raise RuntimeError("보고서 목록을 못 찾음")
    url = lambda a: ["https://blog.cloudflare.com/%s/" % u for u in a]
    N = r"([\d.]+) million (?:network-layer|L3/4|layer 3/4)"
    while days(k) > 0:
        q, y, v = k[0], "20" + k[2:], None

        def read(t):
            for p in (N + r" DDoS attacks in (?:Q%s %s|%s Q%s)" % (q, y, y, q), r"([\d.]+) million were network-layer DDoS attacks",
                      r"Network-layer DDoS attacks, accounting for [^.]{0,60}?or ([\d.]+) million", r"L3/4\) DDoS attacks [^.]{0,60}?to ([\d.]+) million"):
                f = re.search(p, t)
                if f:
                    return {k: float(f[1]) * 100}
            f = re.search(N + r" DDoS attacks in %s\b" % y, t)
            if q == "4" and f:                # 4분기 보고서는 연간 합계만 적을 때가 있다
                return {k: float(f[1]) * 100 - sum(m["%dQ%s" % (n, k[2:])] for n in (1, 2, 3))}

        def half(t):
            f = re.search(r"mitigated " + N, t)
            return f and float(f[1])

        v = first("ddos", url(u for u in slugs if re.search("%s-q%s|q%s-%s" % (y, q, q, y), u)), read)
        if not v and q == "1":
            # 26년처럼 1·2분기를 묶어 내면 보고서에는 합계만 있다. 분기 숫자를 실은 기사를 찾아 합이 맞을 때만 쓴다
            h = first("ddos", url(u for u in slugs if y in u and "h1" in u), half)
            if h:
                news = []
                for u in ("https://www.bleepingcomputer.com/tag/cloudflare/", "https://www.techzine.eu/tag/ddos/"):
                    try:
                        r = get(u, headers=BR, timeout=25, tries=2).decode("utf-8", "replace")
                        news += dict.fromkeys(re.findall(r'href="(https://[^"#?]*/news/[^"#?]*ddos[^"#?]*)"', r))
                    except Exception as e:
                        print("ddos", u, str(e)[:80])

                def split(t):
                    for p, o in ((r"from ([\d.]+) million[^.$]{0,60} to ([\d.]+) million", 1), (r"([\d.]+) million network-layer[^$]{0,80}?(?:from|with) ([\d.]+) million", -1)):
                        for f in re.finditer(p, t):
                            a, b = [float(x.rstrip(".")) for x in f.groups()][::o]
                            if abs(a + b - h) < 0.06:
                                return {k: a * 100, nxt(k): b * 100}
                v = first("ddos", news[:30], split)
        if not v:
            wait("ddos", k, 330 if q == "1" else 130); break
        if not all(50 < x < 20000 for x in v.values()):
            raise RuntimeError("값이 이상함: %s" % v)
        m.update({a: round(x) for a, x in v.items()})
        k = nxt(list(m)[-1])
    d["ddos"] = {"x": list(m), "v": list(m.values())}


def cpaq(a):
    """화면에 그리는 분기 값: 옛 분기 값 뒤에 월 숫자의 평균을 잇는다. 달이 덜 모인 분기는 part 이고 YoY 는 같은 달끼리 비교한다"""
    q = dict(CPAQ); m = dict(zip(a["x"], a["v"])); g = {}
    for k in a["x"]:
        n = "%dQ%s" % ((int(k[5:]) + 2) // 3, k[2:4])
        if n not in CPAQ: g.setdefault(n, []).append(k)
    y = {}
    for n, ks in g.items():
        q[n] = round(sum(m[k] for k in ks) / len(ks))
        old = [m.get("%d%s" % (int(k[:4]) - 1, k[4:])) for k in ks]
        if all(old): y[n] = round((sum(m[k] for k in ks) / sum(old) - 1) * 100)
    x = sorted(q, key=lambda n: (n[2:], n[0]))
    for n in x:
        p = q.get("%sQ%02d" % (n[0], int(n[2:]) - 1))
        if n not in y: y[n] = round((q[n] / p - 1) * 100) if p and not (n in g and len(g[n]) < 3) else None
    a["q"] = {"x": x, "v": [q[n] for n in x], "y": [y[n] for n in x], "part": len(x) - 1 if len(g.get(x[-1], [1] * 3)) < 3 else -1}


def cpa(d):
    try:
        cpam(d)
    finally:
        if d.get("cpa"): cpaq(d["cpa"])


def cpam(d):
    """체크포인트 월간 보고서: 조직 한 곳이 일주일에 받는 사이버 공격 수(세계 평균)와 회사가 밝힌 YoY"""
    import re
    if not d.get("cpa"):
        d["cpa"] = {"x": ["2025-%02d" % m for m in range(9, 13)] + ["2026-%02d" % m for m in range(1, 12)], "v": list(CPA[0]), "y": list(CPA[1])}
    a = d["cpa"]
    while True:
        y, m = map(int, a["x"][-1].split("-")); y, m = (y, m + 1) if m < 12 else (y + 1, 1)
        end = datetime.date(y + m // 12, m % 12 + 1, 1)
        if end > NOW.date(): return
        name = datetime.date(y, m, 1).strftime("%B").lower()
        raw = "".join(get(u, headers=BR, tries=2).decode("utf-8", "replace") for u in ("https://blog.checkpoint.com/research/", "https://blog.checkpoint.com/feed/"))
        urls = [u for u in dict.fromkeys(re.findall(r"https://blog\.checkpoint\.com/[a-z-]+/[a-z0-9-]+/", raw)) if "%s-%d" % (name, y) in u and re.search("threat|attack", u)]
        ref = a["v"][a["x"].index("%d-%02d" % (y - 1, m))]
        got = None
        for u in urls[:2]:
            t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", get(u, headers=BR, tries=2).decode("utf-8", "replace")))
            for g in re.finditer(r"\b(\d,\d{3})\b", t):
                c = t[max(0, g.start() - 120):g.end() + 260]; v = int(g[1].replace(",", ""))
                if "week" not in c or "rganization" not in c or not .6 < v / a["v"][-1] < 1.6: continue
                p = [int(float(k)) for k in re.findall(r"(\d+(?:\.\d+)?)%", c)]
                r = (v / ref - 1) * 100
                if any(abs(abs(r) - k) <= 1.2 for k in p):         # 회사가 적은 YoY 와 맞는 숫자만
                    got = (v, round(r)); break
            if got: break
            print("cpa", u, "숫자를 못 찾음")
        if not got:
            if (NOW.date() - end).days > 45: raise RuntimeError("%d-%02d 보고서를 못 읽음 %s" % (y, m, urls))
            return
        a["x"].append("%d-%02d" % (y, m)); a["v"].append(got[0]); a["y"].append(got[1])


def cov(d):
    import re
    o = d.get("cov") or {"x": [r[0] for r in COV], "avg": [man(r[1]) for r in COV], "med": [man(r[2]) for r in COV]}
    while days(nxt(o["x"][-1])) > 0:
        k = nxt(o["x"][-1]); q, y = int(k[0]), 2000 + int(k[2:])
        def read(t):
            c = collections.Counter(re.findall(r"Q[1-4] 20\d\d", t))
            if not c or max(c, key=c.get) != "Q%d %d" % (q, y):
                return None                   # 다른 분기 얘기가 더 많은 글
            # "Average Ransom Payment $1,025,278" 처럼 바로 붙은 것을 먼저, 없으면 문장에서
            f = [next(filter(None, (re.search(r"%s (?:ransom )?payment[^$]{0,%d}\$([\d,]{6,})" % (w, n), t, re.I) for n in (4, 80))), None) for w in ("average", "median")]
            return all(f) and tuple(int(g[1].replace(",", "")) for g in f)
        r = first("cov", [VEEAM % (q, y)], read)
        if not r:
            wait("cov", k, 130); break
        if not 1e4 < r[1] < r[0] < 2e7:
            raise RuntimeError("값이 이상함: %s" % (r,))
        o["x"].append(k); o["avg"].append(man(r[0])); o["med"].append(man(r[1]))
    d["cov"] = o


def paysvg(t):
    """글자가 살아 있는 그림(SVG): 분기와 붉은 숫자(낸 비중)를 그대로 읽는다"""
    import re
    x = ["%sQ%s" % k for k in re.findall(r">Q([1-4]) 20(\d\d)<", t)]
    v = [int(k) for k in re.findall(r'<text[^>]*fill="#ea4335"[^>]*>(\d+)%<', t)]
    if len(x) != len(v) or len(x) < 8 or any(nxt(a) != b for a, b in zip(x, x[1:])) or not all(0 <= k <= 100 for k in v):
        return None
    return x, v


def paybmp(b, old):
    """사진 그림: 파란 칸(안 냄)과 붉은 칸(냄) 사이 선의 높이를 분기마다 잰다.
    old 는 이미 가진 지난 분기 값. 그 값에 맞춰 눈금을 잡고, 지난 값이 모두 맞을 때만 새 분기 값을 돌려준다.
    1%p 안에서 어긋날 수 있다(지난 보고서 그림 10장으로 시험). 다음에 글자 그림이 나오면 그 값으로 바로잡힌다"""
    from PIL import Image
    im = Image.open(io.BytesIO(b)).convert("RGB"); w, h = im.size; p = im.load(); n = len(old) + 1
    if w < 600 or not 2.2 < w / h < 2.6:
        return None
    pink = lambda c: c[0] > 225 and 170 < c[1] < 215 and 165 < c[2] < 210
    blue = lambda c: 180 < c[0] < 212 and 200 < c[1] < 228 and c[2] > 230
    on = lambda c: pink(c) or blue(c)
    xs = [x for x in range(w) if sum(on(p[x, y]) for y in range(0, h, 3)) > h / 3 * .4]
    if len(xs) < w * .7:
        return None
    l, r = xs[0], xs[-1]
    ys = [y for y in range(h) if sum(on(p[x, y]) for x in range(l, r, 7)) > (r - l) / 7 * .5]

    def line(x):
        z = max((y for y in ys if blue(p[x, y])), default=None)
        f = z and next((y for y in range(z, ys[-1] + 1) if pink(p[x, y])), None)
        if not f:
            return None
        g = [(y, max(0, p[x, y][0] - p[x, y][2] - 60)) for y in range(z - 1, f + 2)]
        q = sum(k for _, k in g)
        return sum(y * k for y, k in g) / q if q else (z + f) / 2

    st, o = (r - l) / (n - 1), []
    for i in range(n):                        # 앞 분기에서 오는 선분을 여러 곳에서 재어 그 분기 자리까지 잇는다
        c = l + st * i; j = l + st * (i - 1 if i else 1)
        m = [(x, line(x)) for x in range(int(min(c, j) + st * .15), int(max(c, j) - st * .1) + 1)]
        m = [k for k in m if k[1] is not None]
        if len(m) < 5:
            return None
        u, v = sum(x for x, _ in m) / len(m), sum(y for _, y in m) / len(m)
        o.append(v + sum((x - u) * (y - v) for x, y in m) / sum((x - u) ** 2 for x, _ in m) * (c - u))
    u, v = sum(o[:-1]) / (n - 1), sum(old) / (n - 1)
    a = sum((y - u) * (k - v) for y, k in zip(o, old)) / (sum((y - u) ** 2 for y in o[:-1]) or 1)
    e = [v + a * (y - u) for y in o]
    if a >= 0 or max(abs(y - k) for y, k in zip(e, old)) > 1.3 or not 0 <= e[-1] <= 100:
        return None
    return round(e[-1])


def covpay(d):
    """코브웨어가 맡은 사건 가운데 몸값을 낸 비중. 보고서 그림 두 장(전체, 자료만 훔친 사건)에서 읽는다"""
    import re
    o = d.get("covpay") or {}
    while True:
        k = nxt(o["x"][-1]) if o else "3Q26"
        if days(k) <= 0:
            break
        q, y = int(k[0]), 2000 + int(k[2:]); new, est = {}, False
        try:
            t = get(VEEAM % (q, y), headers=BR, timeout=40, tries=2).decode("utf-8", "replace")
        except Exception as x:
            print("covpay", str(x)[:80]); t = ""
        for g in dict.fromkeys(re.findall(r'src="(https://(?:www|img)\.veeam\.com/blog/[^"\s]*/uploads/[^"\s]+\.(?:svg|png|jpe?g|webp))"', t)):
            if len(new) == 2:
                break
            try:
                b = get(re.sub(r"-\d+x\d+(?=\.\w+$)", "", g), headers=BR, timeout=25, tries=2)      # 줄인 그림 말고 원래 크기
                if g.endswith(".svg"):
                    s = b.decode("utf-8", "replace"); r = "Payment Resolution Rates" in s and paysvg(s)
                    if r and r[0][-1] == k:
                        new["dxf" if "DXF" in s else "all"] = r
                elif o:
                    for m in ("all", "dxf"):
                        v = [c for c in o[m] if c is not None]
                        r = m not in new and paybmp(b, v)
                        if r:
                            new[m] = (o["x"][-len(v):] + [k], v + [r]); est = True; break
            except Exception as x:
                print("covpay", g, str(x)[:80])
        if len(new) < 2:
            wait("covpay", k, 130); break
        x = new["all"][0]
        if o and max(abs(a - b) for a, b in zip(new["all"][1], o["all"])) > 5:
            raise RuntimeError("지난 값이 크게 바뀜")
        z = dict(zip(*new["dxf"]))
        o = {"x": x, "all": new["all"][1], "dxf": [z.get(c) for c in x], "est": o.get("est", []) + [k] if est else []}
        print("covpay", k, o["all"][-1], o["dxf"][-1], "그림에서 잼" if est else "글자")
    d["covpay"] = o


def kr(d):
    """과기정통부 보도자료(1월 말 연간, 7월 말 상반기)에 붙은 원문 파일에서 읽는다.
    이미 가진 지난 값과 이어지는 숫자만 받는다"""
    import re, urllib.parse
    o = d.get("kr") or {"x": [r[0] for r in KR], "all": [r[1] for r in KR], "ransom": [r[2] for r in KR]}
    B = "https://www.msit.go.kr"
    while True:
        l = o["x"][-1]; y = int(l[2:]) + (l[0] == "2"); h = "상" if l[0] == "2" else "하"
        end = datetime.date(2000 + y, 7, 1) if h == "상" else datetime.date(2001 + y, 1, 1)
        age = (NOW.date() - end).days
        if age < 0:
            break
        raw = get(B + "/bbs/list.do?sCode=user&mPid=208&mId=307&searchOpt=ALL&searchTxt=" + urllib.parse.quote("사이버위협 동향"), headers=BR, timeout=40, tries=2).decode("utf-8", "replace")
        ids = [n for n, t in re.findall(r'nttSeqNo=(\d+)".*?"pstg_bgng_dt":"(20\d\d-\d\d-\d\d)', raw, re.S) if 0 <= (datetime.date.fromisoformat(t) - end).days < 75]
        r = None
        for n in ids:
            page = get(B + "/bbs/view.do?sCode=user&mId=307&mPid=208&bbsSeqNo=94&nttSeqNo=" + n, headers=BR, timeout=40, tries=2).decode("utf-8", "replace")
            for u, ext in re.findall(r'href="(/ssm/file/fileDown\.do[^"]*)"[^>]*data-ext="(md|pdf)"', page):
                b = get(B + u.replace("&amp;", "&"), headers=BR, timeout=40, tries=2)
                if ext == "pdf":
                    import io
                    from pypdf import PdfReader
                    t = " ".join(g.extract_text() or "" for g in PdfReader(io.BytesIO(b)).pages[:8])
                else:
                    t = b.decode("utf-8", "replace")
                t = re.sub(r"(?<=\d),(?=\d{3})", "", re.sub(r"[\s*|]+", " ", t))
                num = {int(v) for v in re.findall(r"\d+(?= ?건)", t)} | {int(v) for v in re.findall(r"(?<![\d.])\d{2,4}(?![\d.%])", t)}
                pct = {float(v) for v in re.findall(r"(\d+(?:\.\d+)?) ?%", t)}
                i = {k: v for v, k in enumerate(o["x"])}
                # 표 먼저: 연간 자료는 (올해 상, 올해 하, 종합), 상반기 자료는 (작년 상, 작년 하, 올해 상)이 차례로 적힌 줄
                out = []
                for s, w in (("all", "합 ?계"), ("ransom", "랜섬웨어")):
                    c = set()
                    for f in re.finditer(w, t):
                        n = [int(v) for v in re.findall(r"(?<![\d.])\d+(?![\d.%])", re.sub(r"\d+(?:\.\d+)? ?%|\d+\.\d+", " ", t[f.end():f.end() + 300]))]
                        if h == "하":
                            c |= {q for p, q, z in zip(n, n[1:], n[2:]) if p == o[s][i["1H%d" % y]] and p + q == z}
                        else:
                            a = [o[s][i["%dH%d" % (g, y - 1)]] for g in (1, 2)]
                            for e in range(len(n) - 2):
                                if n[e:e + 2] == a:
                                    z = e + 2 + (n[e + 2] == sum(a))      # 종합 칸이 끼어 있으면 건너뛴다
                                    c |= set(n[z:z + 1])
                    out.append(c)
                print("kr", l, "다음", ext, "표", out)
                if all(len(c) == 1 for c in out):
                    r = [c.pop() for c in out]; break
                if h == "하":
                    continue
                # 표를 못 읽으면 문장에서: 작년 값과 발표된 증가율이 서로 맞아떨어지는 숫자
                out = []
                for s, lo in (("all", 300), ("ransom", 40)):
                    base = o[s][i["1H%d" % (y - 1)]]
                    c = {v for v in num if v > lo and v != base and round(abs(v / base - 1) * 100, 1) in pct}
                    # 침해사고 전체는 '침해사고', 랜섬웨어는 '랜섬웨어' 가까이에 적힌 것만
                    w = {"all": "침해사고", "ransom": "랜섬웨어"}[s]
                    c = {v for v in c if re.search(r"%s.{0,160}?(?<!\d)%d(?!\d)" % (w, v), t)}
                    out.append(c)
                print("kr", l, "다음", ext, out)
                if all(len(c) == 1 for c in out):
                    r = [c.pop() for c in out]; break
            if r:
                break
        if not r:
            if age > 75:
                raise RuntimeError("%d년 %s반기 신고 건수를 못 찾음" % (y, h))
            print("kr %d년 %s반기 아직 없음" % (y, h)); break
        o["x"].append("%dH%d" % (1 + (h == "하"), y)); o["all"].append(r[0]); o["ransom"].append(r[1])
    d["kr"] = o


def jpcert(d):
    """분기 보고서의 '카테고리별 인시던트 건수' 표에서 'Web サイト改ざん' 줄(석 달, 합계)을 읽는다.
    석 달을 더해 합계와 같고 표의 달 이름이 그 분기와 맞을 때만 넣는다. 보고서는 분기가 끝나고 2~6주 뒤에 나온다"""
    import re, subprocess, tempfile, unicodedata, urllib.parse
    o = d.get("jpcert") or {"x": [], "v": []}
    B, urls = "https://www.jpcert.or.jp", None
    while True:
        y, m = map(int, o["x"][-1].split("-")) if o["x"] else (2017, 12)
        y, m = y + m // 12, m % 12 + 1            # 다음 분기의 첫 달
        q = "%dQ%02d" % ((m + 2) // 3, y % 100)
        if days(q) < 0:
            break
        if urls is None:
            urls = {}
            for page in ("/qr/", "/ir/report.html"):       # 25년 4월부터는 앞의 것, 그 전은 뒤의 것
                h = get(B + page, headers=BR, timeout=40, tries=3).decode("utf-8", "replace")
                for t in re.findall(r"<tr.*?</tr>", h, re.S):
                    a, u = re.search(r"(20\d\d)年(\d+)月1日", t), re.search(r'href="([^"]+\.pdf)"', t)
                    if a and u:
                        urls.setdefault((int(a[1]), int(a[2])), urllib.parse.urljoin(B + page, u[1]))
            if len(urls) < 30:
                raise RuntimeError("보고서 목록이 %d개뿐" % len(urls))
        if (y, m) not in urls:
            wait("jpcert", q, 50); break
        with tempfile.NamedTemporaryFile(suffix=".pdf") as f:      # pypdf 는 24년 2분기부터의 보고서에서 일본어를 못 읽는다
            f.write(get(urls[y, m], headers=BR, timeout=90, tries=3)); f.flush()
            t = subprocess.run(["pdftotext", "-layout", "-l", "20", f.name, "-"], capture_output=True, text=True, check=True).stdout
        t = re.sub(r"\s+", " ", unicodedata.normalize("NFKC", t))
        r = None
        for f in re.finditer(r"Web ?サイト改ざん ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+)", t):
            n = [int(v.replace(",", "")) for v in f.groups()]
            h = re.findall(r"(\d+) ?月 ?(\d+) ?月 ?(\d+) ?月", t[max(0, f.start() - 300):f.start()])
            if sum(n[:3]) == n[3] and h and [int(v) for v in h[-1]] == [m, m + 1, m + 2]:
                r = n[:3]; break
        if not r:
            raise RuntimeError("%s 표를 못 읽음: %s %r" % (q, urls[y, m], t[max(0, t.find("DoS/DDoS") - 300):][:330]))
        print("jpcert", q, r, flush=True)
        o["x"] += ["%d-%02d" % (y, m + i) for i in range(3)]; o["v"] += r
    d["jpcert"] = o


def arr(d, n):
    """실적 보도자료 전문에서 연간 반복 매출과 회사 발표 YoY 를 읽는다. 회사 투자자 사이트·배포처를 먼저, 안 되면 실적 모음 사이트"""
    import re
    if not d.get("arr"):
        x = ["4Q21"]
        while x[-1] != "3Q26":
            x.append(nxt(x[-1]))
        d["arr"] = {"x": x, "v": {c: [s.get(k, (None, None))[0] for k in x] for c, s in ARR.items()},
                    "y": {c: [s.get(k, (None, None))[1] for k in x] for c, s in ARR.items()}, "n": list(NNEW)}
    a = d["arr"]
    have = [k for k, v in zip(a["x"], a["v"][n]) if v is not None]
    while days(nxt(have[-1])) > 0:
        k = nxt(have[-1]); q, y = int(k[0]), 2000 + int(k[2:])
        # 회계 분기는 한 달 늦게 끝난다: 4Q = 1월 31일
        end = "%s, %d" % (("April 30", "July 31", "October 31", "January 31")[q - 1], y + q // 4)
        def read(t):
            if end not in t[:9000]:
                return None
            f = re.search({"팔로알토": r"Next-Generation Security ARR for the fiscal [^.]{0,40}grew (\d+)% year over year to \$([\d.,]+) (billion|million)",
                           "크라우드스트라이크": r"(?:Annual Recurring Revenue \(ARR\)|Ending ARR):? (?:[Ii]ncreased|[Gg]rew) (\d+)% year.over.year to \$([\d.,]+) (billion|million)",
                           "지스케일러": r"(?:Annual Recurring Revenue[^.$]{0,30}?|\bARR: ?)(?:[Gg]rew|[Ii]ncreased|[Gg]rows) (\d+)% (?:year.over.year )?to \$([\d.,]+) (billion|million)",
                           "센티넬원": r"nnualized recurring revenue \(ARR\) (?:grew|increased) (\d+)%(?: year-over-year)? to \$([\d.,]+) (billion|million)"}[n], t)
            if not f:
                return None
            v = float(f[2].rstrip(".,").replace(",", "")) * (1000 if f[3] == "billion" else 1)
            w = re.search(r"of which \$([\d.]+) million was net new ARR", t) if n == "크라우드스트라이크" else None
            return (round(v, 1), int(f[1]), float(w[1]) if w else None)
        def listing(u, pat, base=""):
            try:
                raw = get(u, headers=BR, timeout=25, tries=2).decode("utf-8", "replace").replace("\\/", "/")
            except Exception as e:
                print("arr", n, u, str(e)[:80]); return []
            return [base + v for v in dict.fromkeys(re.findall(pat, raw))][:3]
        urls = {"팔로알토": lambda: listing("https://www.prnewswire.com/news/palo-alto-networks%2C-inc./", r'href="(/news-releases/palo-alto-networks-reports-fiscal[^"]*results[^"]*)"', "https://www.prnewswire.com"),
                "지스케일러": lambda: listing("https://mfn.se/all/a/zscaler-inc", r'href="(/one/a/zscaler-inc/zscaler-[^"]*quarter[^"]*results[^"]*)"', "https://mfn.se"),
                "센티넬원": lambda: listing("https://investors.sentinelone.com/feed/PressRelease.svc/GetPressReleaseList?LanguageId=1&bodyType=0&pressReleaseDateFilter=3&categoryId=1cb807d2-208f-4bc3-9133-6a9ad45ac3b0&pageSize=-1&pageNumber=0&tagList=&includeTags=true&year=-1&excludeSelection=1",
                                          r'"(/press-releases/news-details/[^"]*Announces-(?:First|Second|Third|Fourth)-Quarter[^"]*)"', "https://investors.sentinelone.com"),
                "크라우드스트라이크": lambda: listing("https://www.stocktitan.net/news/CRWD/", r'href="(?:https://www\.stocktitan\.net)?(/news/CRWD/crowd-strike-reports-[^"]*quarter[^"]*)"', "https://www.stocktitan.net")}[n]()
        r = first("arr " + n, urls + ["https://www.earningswhispers.com/epsdetails/" + CO[n]], read)
        if not r:
            wait("arr " + n, k, 170); break
        p = a["v"][n][a["x"].index("%dQ%02d" % (q, y % 100 - 1))]
        if p and abs((r[0] / p - 1) * 100 - r[1]) > 1.6:
            raise RuntimeError("%s 금액과 YoY 가 안 맞음: %s" % (k, r))
        if k not in a["x"]:
            a["x"].append(k); a["n"].append(None)
            for m in (a["v"], a["y"]):
                for c in m.values():
                    c.append(None)
        i = a["x"].index(k)
        a["v"][n][i], a["y"][n][i] = (int(r[0]) if r[0] == int(r[0]) else r[0]), r[1]
        if n == "크라우드스트라이크":
            if r[2] is None:
                raise RuntimeError("신규 연간 반복 매출을 못 찾음")
            a["n"][i] = r[2]
        have.append(k)


# 회사 하나가 막혀도 나머지는 들어가게 따로 돌린다
def arr_panw(d): arr(d, "팔로알토")
def arr_crwd(d): arr(d, "크라우드스트라이크")
def arr_zs(d): arr(d, "지스케일러")
def arr_s(d): arr(d, "센티넬원")


ALL = ["ransom", "ai", "stocks", "kev", "cve", "aicve", "npm", "leak", "taiwan", "health", "fund", "short", "cyins", "coin", "kevco", "kr", "jpcert", "cov", "covpay", "ddos", "cpa", "arr_panw", "arr_crwd", "arr_zs", "arr_s"]


def main():
    """잠깐 끊긴 곳은 1분 뒤 한 번 더 받는다. 그래도 안 되면 마지막 성공에서 이틀까지는 경고로만 남기고 다음 날 다시 받는다. 더 길거나 다른 까닭이면 실패다"""
    import re
    raw = open(DATA, encoding="utf-8").read() if os.path.exists(DATA) else "{}"
    ok = json.load(open(OK, encoding="utf-8")) if os.path.exists(OK) else {}
    bad, todo = [], sys.argv[1:] or ALL
    for turn in (1, 2):
        again = []
        for name in todo:
            d = json.loads(raw)
            try:
                globals()[name](d)
                raw = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
                ok[name] = NOW.strftime("%Y-%m-%d")
                print(name, "확인 완료", flush=True)
            except Exception as e:
                net = re.search(r"timed out|urlopen|Connection|RemoteDisconnected|HTTP Error 5\d\d|rate limit exceeded|Timeout \d+ms", "%r %s" % (e, e))
                soft = net and ok.get(name, "") >= (NOW - datetime.timedelta(days=2)).strftime("%Y-%m-%d")
                if turn == 1 and net:
                    again.append(name)
                elif not soft:
                    bad.append(name)
                print("::%s::%s 갱신 실패 (기존 값 유지, 마지막 성공 %s): %s" % ("warning" if soft or name in again else "error", name, ok.get(name), e), flush=True)
        if not again:
            break
        time.sleep(60); todo = again
    open(DATA, "w", encoding="utf-8").write(raw)
    json.dump(ok, open(OK, "w", encoding="utf-8"), indent=0, sort_keys=True)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
