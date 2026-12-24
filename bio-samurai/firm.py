"""바이오사무라이 회사 자료

미국 회사는 SEC 재무 데이터(XBRL companyfacts)에서 바로 읽고, 유럽 제약사는 분기 보고서(6-K) 표에서 읽는다.
사업을 떼어내거나 합친 회사가 많아 '같은 날 낸 서류 안의 올해와 작년'으로 YoY 를 낸다 → 기준이 섞이지 않는다."""
import collections, concurrent.futures, datetime, gzip, html, json, re, statistics, sys, time, xml.etree.ElementTree as E

from kit import *

span = quarters
end_day = lambda q: ends(q)[1]
day = datetime.date.fromisoformat
FORCE = "force" in sys.argv          # 저장해 둔 것을 무시하고 다시 받기
ago = lambda q, n=1: q[:2] + "%02d" % (int(q[2:]) - n)          # n년 전 같은 분기(반기)


DUE = {1: 45, 2: 45, 3: 45, 4: 65}          # 미국 분기·연간 보고서가 다 나오는 데 걸리는 날
DUECN, DUEKR = {1: 45, 2: 75, 3: 45, 4: 130}, {1: 50, 2: 50, 3: 50, 4: 95}


def last(lag):
    """끝난 지 lag 일이 지난 가장 최근 분기. 4분기는 연간 보고서라 더 늦어 분기별 날수를 줄 수도 있다"""
    n = TODAY.year * 4 + (TODAY.month - 1) // 3
    while True:
        q = "%dQ%02d" % (n % 4 + 1, n // 4 % 100)
        if (TODAY - end_day(q)).days >= (lag[int(q[0])] if isinstance(lag, dict) else lag): return q
        n -= 1


def upto(B, names, share=.8, old=215):
    """묶음의 80% 이상이 발표한 가장 최근 분기"""
    q = last(14)
    while sum(q in B[n]["r"] for n in names) < share * len(names):
        miss, q = [n for n in names if q not in B[n]["r"]], span("1Q10", q)[-2]
        if (TODAY - end_day(q)).days > old: raise RuntimeError("분기가 늦음 %s 까지만 있음. 다음 분기가 없는 회사 %s" % (q, miss))
    return q


def gz(url, timeout=180):
    b = get(url, headers={"Accept-Encoding": "gzip"}, timeout=timeout)
    return gzip.decompress(b) if b[:2] == b"\x1f\x8b" else b


# ---------- 미국 회사 (SEC) ----------
# 화면 이름: CIK
SEC = {"일라이릴리": 59478, "존슨앤드존슨": 200406, "머크": 310158, "애브비": 1551152, "화이자": 78003, "브리스톨": 14272, "암젠": 318154, "길리어드": 882095, "리제네론": 872589, "버텍스": 875320, "바이오젠": 875045, "모더나": 1682852,
       "아이큐비아": 1478242, "아이콘": 1060955, "메드페이스": 1668397, "포트리아": 1965040, "찰스리버": 1100682,
       "써모피셔": 97745, "다나허": 313616, "애질런트": 1090872, "워터스": 1000697, "메틀러토레도": 1037646, "일루미나": 1110803, "아반토": 1722482, "레비티": 31791, "바이오래드": 12208, "브루커": 1109354, "웨스트": 105770, "레플리젠": 730272, "바이오테크네": 842023, "아젠타": 933974, "10x지노믹스": 1770787, "트위스트": 1581280,
       "랩코프": 920148, "퀘스트": 1022079, "나테라": 1604821, "가던트": 1576280, "템퍼스": 1717115, "카리스": 2019410, "그레일": 1699031, "케어디엑스": 1217234, "미리어드": 899923, "진디엑스": 1818331, "베라사이트": 1384101, "네오지노믹스": 1077183, "어댑티브": 1478320, "캐슬": 1447362, "GE헬스케어": 1932393, "라드넷": 790526, "하트플로": 1464521,
       "비바": 1393052, "독시미티": 1516513, "서타라": 1827090, "슈뢰딩거": 1490978, "리커전": 1601830, "앱셀레라": 1703057, "앱사이": 1672688, "제너레이트": 2100782, "아이앰빅": 1997038, "깅코": 1830214,
       "비원메디슨": 1651308, "자이랩": 1704292}
REV = ("RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet")
IBT = ("IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest", "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments")
RND = ("ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost", "ResearchAndDevelopmentExpense")
# 영업이익 줄을 따로 적지 않는 회사: 세전이익에서 영업 밖 손익을 뺀다. (더할 때 부호, 이름표)
OUT = {"일라이릴리": [(1, "NonoperatingIncomeExpense")], "머크": [(1, "OtherNonoperatingIncomeExpense")], "화이자": [(1, "OtherNonoperatingIncomeExpense")], "브리스톨": [(1, "OtherNonoperatingIncomeExpense")], "바이오젠": [(1, "OtherOperatingIncomeExpenseNet|NonoperatingIncomeExpense")],
       "존슨앤드존슨": [(1, "OtherNonoperatingIncomeExpense"), (1, "InvestmentIncomeInterest"), (-1, "InterestExpense|InterestExpenseNonoperating|InterestExpenseDebt")],
       "메틀러토레도": [(1, "OtherNonoperatingIncomeExpense"), (-1, "InterestExpense")]}


def rows(F, tags, pick=max):
    """{(시작, 끝, 제출일): 값}. 이름표가 여럿이면 매출은 큰 것(합계)"""
    o = {}
    for t in tags:
        for e in ((F.get("us-gaap", {}).get(t) or {}).get("units") or {}).get("USD", []):
            if e.get("start") and e["end"] > "2016-11-15":
                k = e["start"], e["end"], e["filed"]; o[k] = pick(o[k], e["val"]) if k in o else e["val"]
    return o


def byfile(E, bad=None):
    """{분기: {제출일: 값}}. 4분기는 연간 − 9개월: 같은 결산철(150일 안)에 낸 것끼리만 뺀다.
    bad: 3분기 보고서와 연간 보고서 사이에 사업을 떼어내 기준이 갈린 연간 보고서의 제출일(매출에서 찾아 이익에도 쓴다)"""
    P, O = collections.defaultdict(dict), collections.defaultdict(dict)
    for (a, b, f), v in E.items(): P[a, b][f] = v
    n = lambda a, b: (day(b) - day(a)).days
    for (a, b), v in P.items():
        if 74 <= n(a, b) <= 105: O[cal(b)].update(v)
    find = lambda a, b: next((v for (x, y), v in P.items() if abs(n(x, a)) <= 10 and abs(n(y, b)) <= 10), {})
    back = lambda s: str(day(s) - datetime.timedelta(365))
    long = [(a, b) for a, b in P if n(a, b) > 120]
    if bad is None:
        bad = set()
        for a, b in long:
            if n(a, b) < 340: continue
            for a2, b2 in P:
                if not (abs(n(a, a2)) <= 7 and 74 <= n(b2, b) <= 105): continue
                Y, N = find(back(a), back(b)), find(back(a2), back(b2))          # 1년 전 연간과 9개월이 나중 서류에서 얼마나 바뀌었나
                for f in P[a, b]:
                    g = max((g for g in P[a2, b2] if 0 <= n(g, f) <= 150), default=None)
                    if not (g and f in Y and g in N and Y[min(Y)] and N[min(N)] and N[g] and P[a2, b2][g]): continue
                    w = 3 * (P[a, b][f] / P[a2, b2][g] - 1)          # 4분기 / 앞 세 분기 평균. 기준이 갈리면 여기서도 튄다
                    if abs(Y[f] / Y[min(Y)] / (N[g] / N[min(N)]) - 1) > .03 and not .7 < w < 1.45: bad.add(f)
    for a, b in long:
        for a2, b2 in P:
            if abs(n(a, a2)) <= 7 and 74 <= n(b2, b) <= 105 and n(a2, b2) >= 74:          # 끝 분기 = 긴 기간 − 앞 기간
                for f, v in P[a, b].items():
                    g = max((g for g in P[a2, b2] if 0 <= n(g, f) <= 150), default=None)
                    if g and f not in bad: O[cal(b)].setdefault(f, v - P[a2, b2][g])
            if abs(n(b, b2)) <= 3 and 74 <= n(a, a2) <= 105 and n(a2, b2) >= 74:          # 첫 분기 = 반기 − 2분기 (같은 서류)
                for f, v in P[a, b].items():
                    if f in P[a2, b2] and n(a, b) < 200: O[cal(str(day(a2) - datetime.timedelta(1)))].setdefault(f, v - P[a2, b2][f])
    return O, bad


def one(name, F):
    """회사 하나 → {r 매출, o 영업이익, d 연구개발비, y YoY %, cut {새 기준 첫 분기: 매출이 바뀐 비율 %}} 단위 백만 달러"""
    R, bad = byfile(rows(F, REV)); new = lambda O: {q: O[q][max(O[q])] for q in O}
    r, o, rd = new(R), new(byfile(rows(F, ("OperatingIncomeLoss",)), bad)[0]), new(byfile(rows(F, RND, lambda a, b: a), bad)[0])
    if name in OUT:          # 회사가 영업이익을 직접 적은 분기는 그 값을 앞세운다
        S = [(s, rows(F, t.split("|"))) for s, t in OUT[name]]
        o = {**new(byfile({k: v - sum(s * m[k] for s, m in S) for k, v in rows(F, IBT).items() if all(k in m for _, m in S)}, bad)[0]), **o}
    q0 = [q for q in sorted(r, key=qkey) if qkey(q) >= qkey("1Q17")]; step = {q: r[q] / R[q][min(R[q])] - 1 if R[q][min(R[q])] else 0 for q in q0}; y, cut = {}, {}
    lone = {b for a, b, c in zip(q0, q0[1:], q0[2:]) if abs(step[b]) < .01 and step[a] * step[c] > 0 and min(abs(step[a]), abs(step[c])) > .05}          # 앞뒤는 새 기준인데 혼자 옛 기준인 분기는 비운다
    w = [q for q in q0 if q not in lone]
    for a, b in zip(w, w[1:]):
        if abs(step[b]) > .05 and abs(step[a]) <= .05 and r[b] > 5e6: cut[b] = round(100 * step[b], 1)
    for q in q0:
        p = ago(q); both = [f for f in R[q] if f in R.get(p, {})]
        if both: f = max(both); a, b = R[q][f], R[p][f]
        elif p in r and not any(qkey(p) < qkey(c) <= qkey(q) for c in cut): a, b = r[q], r[p]
        else: continue
        if b >= 2e6: y[q] = round(100 * (a / b - 1), 2)
    m = lambda O: {q: round(O[q] / 1e6, 1) for q in q0 if q in O and q not in lone}
    B = {}          # 수주잔고(계약은 했고 아직 매출이 아닌 돈)
    for e in sorted(((F.get("us-gaap", {}).get("RevenueRemainingPerformanceObligation") or {}).get("units") or {}).get("USD", []), key=lambda e: e["filed"]):
        if not e.get("start") and e["end"] >= "2018-03": B[cal(e["end"])] = round(e["val"] / 1e6, 1)
    return {"r": m(r), "o": m(o), "d": m(rd), "y": y, "cut": cut, "b": B}


def sec(d, raw):
    """미국 상장사 분기. 새 분기가 나올 때가 된 회사만 사흘마다 다시 받고, 한 달에 한 번은 모두 다시 받는다(고쳐 낸 숫자 반영)"""
    S, want = raw.setdefault("sec", {}), last(24); n = 0
    for name, cik in SEC.items():
        s = S.get(name)
        if s and not FORCE and (TODAY - day(s["day"])).days < (30 if want in s["r"] else 3): continue
        F = json.loads(gz("https://data.sec.gov/api/xbrl/companyfacts/CIK%010d.json" % cik))["facts"]; time.sleep(.2); n += 1
        z = one(name, F)
        if not z["r"] or max(z["r"].values()) > 3e5: raise RuntimeError("%s 매출이 이상함 %s" % (name, list(z["r"].items())[-3:]))
        if s and len(z["r"]) < len(s["r"]) - 4: raise RuntimeError("%s 분기가 줄어듦 %d → %d" % (name, len(s["r"]), len(z["r"])))
        S[name] = {**z, "day": str(TODAY)}
    late = [k for k, s in S.items() if last(DUE) not in s["r"]]
    print("SEC 회사", len(S), "새로 받음", n, "늦은 곳", late, flush=True)
    if len(late) > len(S) / 6: raise RuntimeError("분기가 늦은 회사가 많음 %s" % late)

# ---------- 유럽 제약사 (6-K 분기 보고서의 표) ----------
# 화면 이름: (CIK, 통화, 보고서를 먼저 찾을 단서, 매출 줄, 영업이익 줄)
EU = {"노보노디스크": (353278, "DKK", r"caq[1-4]20\d\d", r"net sales", r"operating profit(?: \(EBIT\))?"),
      "노바티스": (1114448, "USD", r"^a\d{6}-6k\.htm|^nvs-\d{8}\.htm", r"net sales(?: to third parties)?(?: from continuing operations)?", r"operating income(?: from continuing operations)?"),
      "사노피": (1121404, "EUR", r"^a6kcoverpagepressrelea", r"net sales", r"operating income"),
      "아스트라제네카": (901832, "USD", r"(QUARTER|YEAR|Q[1-4]|H1|FINAL|HALF).*RESULTS|^azn-\d{4}0630x6k", r"total revenue", r"operating (?:\(loss\)/|profit/\(loss\)|profit)(?: ?profit)?"),
      "GSK": (1131399, "GBP", r"(QUARTER|FINAL) RESULTS", r"turnover", r"(?:total )?operating profit")}
NUM = r"\(? ?[-–−]?[£€$]?(?:\d{1,3}(?:[, ]\d{3})+|\d{1,3})\)?"


def num(x):
    v = float(re.sub(r"\D", "", x)); return -v if re.search(r"[(–−-]", x) else v


def table(b):
    """보고서 → 한 줄 글. 칸은 | 로 나눈다"""
    t = re.sub(r"(?i)</t[dh]>", "|", re.sub(r"(?i)</(tr|p|div|h\d|table)>", "\n", b.decode("utf-8", "replace")))
    t = re.sub(r"[\xa0\u200b\s]+", " ", html.unescape(re.sub(r"<[^>]+>", "", t)))
    return re.sub(r"(\d) \| ?(%|m\b|\))", r"\1\2", re.sub(r" ?(\| ?)+", " | ", t))


def line(w, lab, k=2):
    """줄 이름 뒤의 숫자 k 칸. 각주 번호가 이름에 붙기도 한다"""
    m = re.search(r"(?i)(?:^|\|) ?%s ?(?:[\d*]{1,3}|[(\[][\d*]+[)\]])? ?\| (%s)(?= \|)" % (lab, r" \| ".join([NUM] * k)), w)
    return (m.end(), [num(x) for x in m[1].split(" | ")]) if m else (0, None)


def report(name, q, s):
    """그 분기와 1년 전 분기의 [매출, 1년 전 매출, 영업이익, 1년 전 영업이익]"""
    _, _, _, R, O = EU[name]; n, y = int(q[0]), 2000 + int(q[2:])
    if name == "노보노디스크":          # 2025년까지는 부록 1에 분기 숫자가 나란히 있다
        for m in re.finditer(r"(?i)APPENDIX 1: QUARTERLY NUMBERS IN DKK", s):
            w = s[m.end():m.end() + 4000]; a = [re.search(r"(?i)%s ?\|? ?((?:\(?\d{1,3},\d{3}\)? ?\|? ?){%d})" % (z, 4 + n), w) for z in (R, O)]
            if all(a): a = [[num(x) for x in re.findall(r"\(?\d{1,3},\d{3}\)?", z[1])] for z in a]; return [a[0][0], a[0][4], a[1][0], a[1][4]]
    if name == "사노피":
        i = re.search(r"(?i)consolidated income statements? \| \(?€ ?(?:million|m)", s); s = s[i.start():] if i else s
    H = [m.end() for m in re.finditer(r"(?i)Q%d %d[^|]{0,14}\| Q%d %d[^|]{0,14}(?=\|)" % (n, y, n, y - 1), s)]
    if name == "아스트라제네카":          # 누적과 분기를 한 표에 적기도 해서 '분기' 라고 적힌 표만 본다
        H = [m.end() for m in re.finditer(r"(?i)(?:quarter|three ?\|? ?months) ?\|? ?ended ?\|? ?(?:31|30) ?\|? ?%s" % ("March", "June", "September", "December")[n - 1], s)] + (H if n == 1 else [])
    for h in H:
        k = 4 if n == 4 and re.search(r"20\d\d[^|]{0,5}\| 20\d\d[^|]{0,5}\| Q4 20\d\d[^|]{0,14}\| Q4 20\d\d[^|]{0,14}$", s[h - 90:h]) else 2          # 연간 두 칸이 앞에 있는 표
        w = s[h:h + 4200]; i, r = line(w[:1500], R, k); _, o = line(w[i:], O, k) if r else (0, None)
        if o: return r[-2:] + o[-2:]


def eu(d, raw):
    """유럽 제약사 분기 매출·영업이익 (백만, 자기 통화). 보고서마다 1년 전 숫자가 같은 기준으로 나란히 있어 YoY 가 정확하다"""
    A = raw.setdefault("eu", {})
    for name, (cik, _, hint, _, _) in EU.items():
        R = A.setdefault(name, {}); need = [q for q in span("1Q18", last(14)) if q not in R and (FORCE or (TODAY - end_day(q)).days < 100 or not R)]
        if not need: continue
        j = json.loads(gz("https://data.sec.gov/submissions/CIK%010d.json" % cik)); L = [j["filings"]["recent"]] + [json.loads(gz("https://data.sec.gov/submissions/" + f["name"])) for f in j["filings"]["files"] if f["filingTo"] >= "2018-01-01" and end_day(need[0]) < day("2023-01-01")]
        S = [[r[k][i] for k in ("filingDate", "size", "accessionNumber", "primaryDocument", "primaryDocDescription")] for r in L for i in range(len(r["form"])) if r["form"][i] == "6-K" and r["size"][i] > 7e5]
        for q in need:
            C = sorted((s for s in S if 14 <= (day(s[0]) - end_day(q)).days <= 75), key=lambda s: (not (re.search(hint, s[3]) or re.search(hint, s[4] or "")), s[1])); g = None
            for f, _, acc, doc, _ in C[:3]:
                base = "https://www.sec.gov/Archives/edgar/data/%d/%s/" % (cik, acc.replace("-", "")); docs = [doc]
                if name in ("노바티스", "사노피"):          # 표지만 있는 서류: 붙임 문서를 연다
                    docs = sorted((not re.search(r"(?i)99[_.-]?1\.htm|pressrelease", x["name"]), -int(x["size"] or 0), x["name"]) for x in json.loads(gz(base + "index.json"))["directory"]["item"] if re.search(r"(?i)(99[_.-]?\d|pressrelease\w*)\.htm", x["name"]) and x["name"] != doc)
                    docs = [x[2] for x in docs]
                for u in docs[:2]:
                    t = table(gz(base + u)); g = report(name, q, t); time.sleep(.2); m = re.search(r"Dupixent®? \| ([\d,]+) \|", t)
                    if name == "사노피" and m: raw.setdefault("dupi", {})[q] = num(m[1])          # 듀피젠트 매출(백만 유로)도 같이
                    if g: break
                if g: break
            if g and not (g[0] > 0 and .3 < g[0] / g[1] < 3 and abs(g[2]) < g[0] * 1.2): raise RuntimeError("%s %s 표를 잘못 읽음 %s" % (name, q, g))
            if g: R[q] = g
            print(name, q, g, flush=True)
    late = [n for n in EU if last(50) not in A[n]]
    if late: raise RuntimeError("유럽 제약사 분기가 늦음 %s" % late)

# ---------- 약 하나하나의 매출 ----------
# 회사: {화면 이름: [서류에 적힌 이름표(정규식)]}. 이름표가 바뀐 약은 한 정규식에 묶고, 두 제품을 더할 때는 따로 적는다
DRUG = {"일라이릴리": {"마운자로·젭바운드": ["mounjaro", "zepbound"]}, "머크": {"키트루다": ["keytruda", "keytrudaqlex"]}, "애브비": {"휴미라": ["humira"], "스카이리치": ["skyrizi"], "린버크": ["rinvoq"]},
        "존슨앤드존슨": {"다잘렉스": ["darzalex"], "스텔라라": ["stelara"], "트렘피어": ["tremfya"]}, "브리스톨": {"엘리퀴스": ["eliquis"], "옵디보": ["opdivo"]}, "화이자": {"코로나 백신": ["comirnaty(?:directsalesandalliancerevenues)?|bnt162b2"]},
        "길리어드": {"빅타비": ["(?:hivproducts)?biktarvy"]}, "버텍스": {"트리카프타": ["trikafta(?:kaftrio)?"]}}


def sold(cik, acc, want):
    """서류 하나에서 약별 [이름표 번호, 시작, 끝, 값]. 세계 합 줄이 없고 미국·해외만 있는 표는 둘을 더한다"""
    B = "https://www.sec.gov/Archives/edgar/data/%d/%s/" % (cik, acc.replace("-", ""))
    n = [a["name"] for a in json.loads(gz(B + "index.json"))["directory"]["item"]]; f = [a for a in n if a.endswith("_htm.xml")] or [a for a in n if re.search(r"-\d{8}\.xml$", a)]
    if not f: return []
    X, C, o, g = "{http://www.xbrl.org/2003/instance}", {}, {}, collections.defaultdict(dict); t = E.fromstring(gz(B + f[0]))
    for k in t.iter(X + "context"):
        p = k.find(X + "period"); a, b = p.findtext(X + "startDate"), p.findtext(X + "endDate")
        M = [re.sub("member$", "", (e.text or "").split(":")[-1].strip().lower()) for e in k.iter("{http://xbrl.org/2006/xbrldi}explicitMember")]
        w = next((i for i, r in enumerate(want) for m in M if re.fullmatch(r, m)), None)
        if a and w is not None: C[k.get("id")] = (w, a.strip(), b.strip()), next((m for m in M if m in ("us", "nonus")), "")
    for e in t:
        c = C.get(e.get("contextRef"))
        if c and e.tag.split("}")[1] in I.TAGS and (e.text or "").strip(): v = float(e.text); o[c[0]] = max(o.get(c[0], 0), v); g[c[0]][c[1]] = max(g[c[0]].get(c[1], 0), v)
    return [[*c, max(v, g[c].get("us", 0) + g[c].get("nonus", 0))] for c, v in o.items()]


def novo(raw):
    """노보노디스크 세마글루타이드(오젬픽·리벨서스·위고비) 분기 매출, 백만 크로네. 지역별 표의 첫 칸(2026년은 환급금 충당금을 되돌린 몫을 뺀 '조정' 표)"""
    A = raw.setdefault("novo", {}); cik = 353278
    need = [q for q in span("3Q18", last(14)) if q not in A and ((TODAY - end_day(q)).days < 100 or len(A) < 30)]
    if need:
        j = json.loads(gz("https://data.sec.gov/submissions/CIK%010d.json" % cik)); L = [j["filings"]["recent"]] + [json.loads(gz("https://data.sec.gov/submissions/" + f["name"])) for f in j["filings"]["files"] if f["filingTo"] >= "2018-01-01" and len(need) > 4]
        S = [[r[k][i] for k in ("filingDate", "accessionNumber", "primaryDocument")] for r in L for i in range(len(r["form"])) if r["form"][i] == "6-K" and re.search(EU["노보노디스크"][2], r["primaryDocument"][i])]
        for q in need:
            for f, acc, doc in [s for s in S if 14 <= (day(s[0]) - end_day(q)).days <= 75][:1]:
                t = table(gz("https://www.sec.gov/Archives/edgar/data/%d/%s/%s" % (cik, acc.replace("-", ""), doc))); m = re.search(r"Q%s 20%s (?:adjusted )?sales split per (?:area|region)" % (q[0], q[2:]), t); v = {}
                for k, x in re.findall(r"((?:Ozempic|Rybelsus|Wegovy)®?[^|\d]{0,24})\| ([\d,]+) \|", t[m.end():m.end() + 4300]) if m else []: v.setdefault(k.strip(), num(x))          # 다음 표(누적)에 또 나오면 처음 것만
                k = re.search(r"Total (?:adjusted )?sales \| ([\d,]+)", t[m.end():m.end() + 4300]) if m else None
                if v and k: A[q] = [sum(v.values()), num(k[1])]          # [세마글루타이드, 회사 전체]
                print("노보", q, v, k and k[1], flush=True)
    return A


def drug(d, raw):
    """회사를 움직이는 약의 분기 매출(백만 달러). 분기 보고서의 약별 이름표에서 읽고, 4분기는 연간에서 세 분기를 뺀다"""
    R, V = raw.setdefault("drug", {}), collections.defaultdict(dict)
    for name, want in DRUG.items():
        S = R.setdefault(name, {}); W = [(k, r) for k, L in want.items() for r in L]; docs = [t for t in I.sec_docs(SEC[name], ("10-Q", "10-K")) if t[3] not in S and t[1] >= "2018-04-01"]
        with concurrent.futures.ThreadPoolExecutor(3) as ex:
            for t, o in zip(docs, ex.map(lambda t: sold(SEC[name], t[3], [r for _, r in W]), docs)): S[t[3]] = [t[1], o]
        P, Q, n = {}, collections.defaultdict(dict), lambda a, b: (day(b) - day(a)).days
        for _, o in sorted(S.values(), key=lambda z: z[0]):
            for k, a, b, v in o: P[k, a, b] = v
        for (k, a, b), v in P.items():
            if 74 <= n(a, b) <= 105: Q[k][cal(b)] = v
        for (k, a, b), v in P.items():
            if 340 <= n(a, b) <= 380 and cal(b) not in Q[k]:
                e = [w for (k2, a2, b2), w in P.items() if k2 == k and 74 <= n(a2, b2) <= 105 and a <= a2 and b2 < b]
                if len(e) == 3 or not e: Q[k][cal(b)] = v - sum(e)          # 세 분기가 하나도 없으면 그해 마지막 분기에 처음 팔린 약
        for k, e in Q.items():
            for q, v in e.items(): V[W[k][0]][q] = V[W[k][0]].get(q, 0) + v / 1e6
        if docs: print(name, "새 서류", len(docs), [(*W[k], len(e), max(e, key=qkey)) for k, e in Q.items()], flush=True)
    x = span("1Q18", last(DUE)); fx = rates(raw)
    V["오젬픽·위고비"] = {q: v[0] * fx["DKK"][q] for q, v in novo(raw).items() if q in fx["DKK"]}
    V["듀피젠트"] = {q: v * fx["EUR"][q] for q, v in raw.get("dupi", {}).items() if q in fx["EUR"]}
    late = [k for k, e in V.items() if x[-1] not in e]
    if late: raise RuntimeError("약 매출이 늦음 %s" % late)
    d["drug"] = {"x": x, "v": {k: [round(e[q]) if e.get(q) else None for q in x] for k, e in V.items()}}


def rates(raw):
    """분기 평균 환율: 1단위가 몇 달러인가. 유럽중앙은행 고시(월평균)를 어닝사무라이가 매일 받아 둔 것. 덴마크 크로네는 유로에 7.46 으로 묶여 있다"""
    F = json.loads(get(ES + "financials_hk_em.json", timeout=240))["fx"]; Q = collections.defaultdict(lambda: collections.defaultdict(list)); qm = lambda m: "%dQ%s" % ((int(m[5:7]) + 2) // 3, m[2:4])
    for c in ("EUR", "GBP"):
        for m, v in F[c].items():
            if m in F["USD"] and m >= "2018": Q[c][qm(m)].append(F["USD"][m][0] / v[0])
    for m, v in F["USD"].items():
        if m >= "2018": Q["CNY"][qm(m)].append(v[0])
    o = {c: {q: statistics.mean(v) for q, v in e.items()} for c, e in Q.items()}; o["DKK"] = {q: v / 7.46 for q, v in o["EUR"].items()}; o["USD"] = {q: 1 for q in o["EUR"]}
    return o


# ---------- 중국·국내 회사 (어닝사무라이 공개 파일) ----------
# 상하이·선전에도 상장한 회사는 본토 공시(분기), 홍콩에만 상장한 회사는 반기. 백만 위안. 화면 이름: (코드, 본토 공시인가)
CNQ = {"헝루이제약": ("hk:01276", 1), "CSPC": ("hk:01093", 0), "타이거메드": ("hk:03347", 1), "아심켐": ("hk:06821", 1), "우시앱텍": ("hk:02359", 1), "파마론": ("hk:03759", 1), "자오옌": ("hk:06127", 1)}
CNH = {"이노벤트": "hk:01801", "아케소": "hk:09926", "한소제약": "hk:03692", "시노바이오팜": "hk:01177", "켈룬바이오": "hk:06990", "젠스크립트": "hk:01548", "우시XDC": "hk:02268", "인실리코": "hk:03696", "엑스탈파이": "hk:02228"}
KR = {"셀트리온": "068270", "삼성바이오로직스": "207940", "유한양행": "000100", "한미약품": "128940", "대웅제약": "069620", "SK바이오팜": "326030", "SK바이오사이언스": "302440", "알테오젠": "196170", "에스티팜": "237690", "리가켐바이오": "141080", "에이비엘바이오": "298380",
      "휴젤": "145020", "파마리서치": "214450", "씨젠": "096530", "에스디바이오센서": "137310", "마크로젠": "038290"}


def cumul(C, half):
    """{시작/끝: {营业额 ...}} 1월부터의 누적 → 분기(반기). 영업이익은 투자 손익을 뺀 본업: 매출총이익 − 판매비 − 관리비 − 연구개발비"""
    o, E_ = {"r": {}, "o": {}}, ("06-30", "12-31") if half else ("03-31", "06-30", "09-30", "12-31"); R = lambda c: c.get("营运收入") or c.get("营业额") or 0          # 아케소는 营业额 에 다른 수입이 섞여 회사가 발표한 매출(营运收入)과 다르다
    for y in range(2017, TODAY.year + 1):
        a = {}
        for i, e in enumerate(E_):
            b = C.get("%d-01-01/%d-%s" % (y, y, e))
            if b is None: a = None; continue
            q = "%d%s%02d" % (i + 1, "H" if half else "Q", y % 100); f = lambda c: c.get("毛利", 0) - sum(c.get(k, 0) for k in ("销售及分销费用", "行政开支", "研发费用")) if c else 0
            if a is not None and R(b):
                o["r"][q] = round((R(b) - R(a)) / 1e6, 1)
                if b.get("毛利") is not None: o["o"][q] = round((f(b) - f(a)) / 1e6, 1)
            a = b
    o["y"] = {q: round(100 * (v / o["r"][ago(q)] - 1), 2) for q, v in o["r"].items() if o["r"].get(ago(q), 0) > 2}
    return {**o, "cut": {}, "u": "CNY"}


def asia(d, raw):
    """중국·국내 회사를 raw 에 담는다. 국내 파일은 자동으로 갱신되지 않아 늦으면 그 회사만 뺀다"""
    H, A = json.loads(get(ES + "financials_hk_em.json", timeout=240))["stocks"], json.loads(get(ES + "financials_cn_a.json", timeout=240))["stocks"]
    q, h = {n: cumul((A if a else H)[c]["cum"], False) for n, (c, a) in CNQ.items()}, {n: cumul(H[c]["cum"], True) for n, c in CNH.items()}
    l = last(DUECN); l = l if l[0] in "24" else span("1Q18", l)[-2]
    late = [n for n, e in q.items() if last(DUECN) not in e["r"]] + [n for n, e in h.items() if ("1H" if l[0] == "2" else "2H") + l[2:] not in e["r"]]
    if late: raise RuntimeError("중국 회사 분기가 늦음 %s" % late)
    K, k = json.loads(get(ES + "financials_kr.json", timeout=240))["stocks"], {}
    for n, c in KR.items():
        P = {p["label"]: p for p in K["kr:" + c]["points"] if re.fullmatch(r"\dQ\d\d", p["label"]) and qkey(p["label"]) >= qkey("1Q17")}; r, o = ({q: round(p[t] / 1e8, 1) for q, p in P.items() if p.get(t) is not None} for t in ("rev", "opi"))
        k[n] = {"r": r, "o": o, "y": {q: round(100 * (v / r[ago(q)] - 1), 2) for q, v in r.items() if r.get(ago(q), 0) > 5}, "cut": {}, "u": "KRW"}
    raw["asia"] = {"q": q, "h": h, "k": k}


# ---------- 화면에 쓸 표 ----------
def book(raw):
    """모든 회사를 한 모양으로 {이름: {r 매출, o 영업이익, y YoY, d 연구개발비, cut {기준이 바뀐 첫 분기: %}, u 통화}}. 유럽 회사는 1년 뒤 보고서에 고쳐 적힌 값을 앞세운다"""
    A = {n: {**s, "u": "USD"} for n, s in raw["sec"].items()}
    for n, R in raw["eu"].items():
        e = {"r": {}, "o": {}, "y": {}, "d": {}, "cut": {}, "u": EU[n][1]}; s0 = 0
        for q in span("1Q18", last(14)):
            g, h = R.get(q), R.get(ago(q, -1))
            if not (g or h): continue
            e["r"][q], e["o"][q] = (h[1], h[3]) if h else (g[0], g[2]); step = h[1] / g[0] - 1 if g and h else 0
            if abs(step) > .05 and abs(s0) <= .05 and q != "1Q18" and not any(qkey(c) >= qkey("%s%02d" % (q[:2], int(q[2:]) - 1)) for c in e["cut"]): e["cut"][q] = round(100 * step, 1)
            s0 = step
            if g: e["y"][q] = round(100 * (g[0] / g[1] - 1), 2)
            elif ago(q) in e["r"]: e["y"][q] = round(100 * (h[1] / e["r"][ago(q)] - 1), 2)
        if n == "노보노디스크":          # 2026년 1분기에는 미국 환급금 충당금 268억 크로네를 되돌린 일회성 매출이 있다. 회사가 같이 낸 '조정' 매출로 바꾸고 이익에서도 같은 만큼 뺀다
            off = {q: e["r"][q] - t for q, (_, t) in raw.get("novo", {}).items() if q in e["r"] and abs(e["r"][q] / t - 1) > .02 and q in R}
            for q, z in off.items(): e["r"][q] -= z; e["o"][q] -= z
            for q in e["y"]:
                if q in off or ago(q) in off: e["y"][q] = round(100 * ((R[q][0] - off.get(q, 0)) / (R[q][1] - off.get(ago(q), 0)) - 1), 2)
        A[n] = e
    return {**A, **raw["asia"]["q"], **raw["asia"]["k"]}


def show(B, names, start="1Q18", half=False):
    """회사 묶음 → {x, v 매출, o 영업이익, y YoY, cut, u, old}. 사업을 크게(10% 넘게) 떼어낸 회사는 그 전 매출을 v 에서 비우고 old 에 따로 둔다(YoY 는 같은 기준이라 이어진다)"""
    x = span(start, upto(B, names)) if not half else ["%dH%02d" % (h, y) for y in range(18, TODAY.year % 100 + 1) for h in (1, 2) if "%dH%02d" % (h, y) in {q for n in names for q in B[n]["r"]}]
    out = {"x": x, "v": {}, "o": {}, "y": {}, "cut": {}, "old": {}, "u": {n: B[n]["u"] for n in names}}
    for n in names:
        e = B[n]; big = [q for q, p in e["cut"].items() if abs(p) >= 10]; ok = lambda q: not big or qkey(q) >= max(map(qkey, big))
        if e["cut"]: out["cut"][n] = e["cut"]
        for k, s in (("v", "r"), ("o", "o")): out[k][n] = [e[s].get(q) if half or ok(q) else None for q in x]
        if big and not half and any(e["r"].get(q) and not ok(q) for q in x): out["old"][n] = [None if ok(q) else e["r"].get(q) for q in x]
        out["y"][n] = [e["y"].get(q) for q in x]
        if out["v"][n][-1] is None: print("마지막 값이 아직 없음", n, x[-1], flush=True)
    return out


PHARMA = ["일라이릴리", "존슨앤드존슨", "애브비", "머크", "화이자", "브리스톨", "암젠", "길리어드", "리제네론", "버텍스", "바이오젠", "모더나", "노보노디스크", "노바티스", "아스트라제네카", "사노피", "GSK"]
SHOW = {"ph": PHARMA, "cro": ["아이큐비아", "아이콘", "메드페이스", "포트리아", "타이거메드"], "tool": ["써모피셔", "다나허", "애질런트", "워터스", "메틀러토레도", "일루미나", "아반토", "레비티", "바이오래드", "브루커", "아젠타"],
        "make": ["우시앱텍", "아심켐", "웨스트", "레플리젠"], "soft": ["비바", "독시미티", "서타라", "슈뢰딩거", "템퍼스"], "lab": ["랩코프", "퀘스트", "라드넷", "GE헬스케어"],
        "dx": ["나테라", "가던트", "템퍼스", "카리스", "진디엑스", "베라사이트", "케어디엑스", "미리어드", "네오지노믹스", "어댑티브", "캐슬", "그레일", "하트플로"], "cnq": ["비원메디슨", "헝루이제약", "CSPC", "자이랩", "타이거메드", "아심켐", "우시앱텍"], "kr": list(KR)}


def dollars(t, fx):
    """매출과 영업이익을 그 분기 평균 환율로 백만 달러로 바꾼다. YoY 는 자기 통화로 센 값 그대로 둔다"""
    for k in ("v", "o"):
        for n, v in t[k].items():
            if t["u"][n] != "USD": t[k][n] = [None if e is None else round(e * fx[t["u"][n]][q], 1) for q, e in zip(t["x"], v)]
    return t


def firms(d, raw):
    """회사별 분기 매출·영업이익·YoY"""
    B, fx = book(raw), rates(raw)
    for k, L in SHOW.items():
        try: d["f_" + k] = show(B, L) if k == "kr" else dollars(show(B, L), fx)
        except RuntimeError as e:
            if k != "kr": raise
            print("국내 회사 파일이 늦어 그대로 둠", e, flush=True)          # 사람이 돌려야 갱신되는 파일
    two = lambda e, h: [e[q] for q in (("1Q", "2Q") if h[0] == "1" else ("3Q", "4Q")) for q in [q + h[2:]] if q in e]
    fh = {c: {h: statistics.mean(two(e, h)) for y in range(18, TODAY.year % 100 + 1) for h in ("1H%02d" % y, "2H%02d" % y) if two(e, h)} for c, e in fx.items()}          # 반기 평균 환율
    d["f_cnh"] = dollars(show(raw["asia"]["h"], list(CNH), half=True), fh)
    for k in ("f_" + k for k in SHOW if k != "kr"):
        miss = [n for n, e in d[k]["y"].items() if e[-1] is None]
        if len(miss) > max(1, len(d[k]["y"]) / 4): raise RuntimeError("%s 최근 YoY 가 빈 회사가 많음 %s" % (k, miss))


def link(e, x):
    """지금 사업 기준으로 이어 붙인 매출: 최근 값에서 같은 기준 YoY 로 거꾸로 나눠 간다. 합계·지수에만 쓴다"""
    L = {}
    for q in reversed(x):
        n = ago(q, -1); y = e["y"].get(n)
        if n in L and y is None and q in e["r"] and n in e["r"]:          # YoY 가 빈 분기: 기준이 바뀐 폭으로 어림한다
            c = [p for k, p in e["cut"].items() if qkey(q) < qkey(k) <= qkey(n)]; y = 100 * (e["r"][n] / (e["r"][q] * (1 + sum(c) / 100)) - 1)
        if n in L and y is not None and y > -99: L[q] = L[n] / (1 + y / 100)
        elif e["r"].get(q) is not None: L[q] = e["r"][q]
    return L


def fixed(raw):
    """통화를 합칠 때 쓰는 고정 환율(최근 네 분기 평균). 환율이 오르내려서 생기는 증감이 섞이지 않게 모든 해에 같은 값을 쓴다"""
    fx = rates(raw); q = span("1Q18", last(5))[-4:]; o = {c: statistics.mean(e[k] for k in q if k in e) for c, e in fx.items()}
    F = json.loads(get(ES + "fx_q.json"))["rates"]["KRW"]; o["KRW"] = 100 / statistics.mean([v for _, v in sorted(F.items()) if v][-4:])          # 1달러가 몇 원인가. 국내 회사는 억 원 단위라 100을 곱해 다른 회사(백만)와 맞춘다
    if not (.9 < o["EUR"] < 1.4 and 1100 < 100 / o["KRW"] < 1800 and .12 < o["CNY"] < .18): raise RuntimeError("환율이 이상함 %s" % o)
    return o


ttm = lambda e, q: (lambda w: sum(w) if None not in w else None)([e.get(k) for k in span("1Q17", q)[-4:]])          # 최근 네 분기 합


def pharma(d, raw):
    """대형 제약사 17곳을 한 산업으로: 매출 합, 연구개발비, AI 신약 회사와의 크기 차이"""
    B, F = book(raw), fixed(raw); x = span("1Q18", upto(B, PHARMA, 1, 160)); r1 = lambda v, n=1: None if v is None else round(v, n)
    G = {"일라이릴리·노보노디스크": ["일라이릴리", "노보노디스크"], "화이자·모더나": ["화이자", "모더나"]}; G["나머지 13곳"] = [n for n in PHARMA if not any(n in L for L in G.values())]
    K = {n: link(B[n], x) for n in PHARMA}; miss = [(n, q) for n in PHARMA for q in x if q not in K[n]]
    if miss: raise RuntimeError("제약사 매출이 빔 %s" % miss[:9])
    d["phsum"] = {"x": x, "v": {g: [r1(sum(K[n][q] * F[B[n]["u"]] for n in L) / 1e3) for q in x] for g, L in G.items()}, "n": len(PHARMA)}
    us = [n for n in PHARMA if B[n]["u"] == "USD" and B[n]["d"]]; ai = ["리커전", "슈뢰딩거", "앱셀레라", "앱사이"]; R = lambda n, q: (lambda a, b: 100 * a / b if a and b else None)(ttm(B[n]["d"], q), ttm(B[n]["r"], q))
    x4 = [q for q in x if qkey(q) >= qkey("4Q18")]; mid = {q: [v for v in (R(n, q) for n in us if n != "모더나") if v] for q in x4}
    d["rnd"] = {"x": x, "v": {"연구개발비 합": [r1(sum(B[n]["d"][q] for n in us) / 1e3) if all(q in B[n]["d"] for n in us) else None for q in x]}, "n": len(us),
                "s": {"매출 대비 (가운데 회사)": [r1(statistics.median(mid[q])) if len(mid.get(q, [])) > 8 else None for q in x]}}
    xa = [q for q in x if qkey(q) >= qkey("4Q20")]; T = lambda k, L, q: (lambda v: sum(v) if None not in v else None)([ttm(B[n][k], q) for n in L])
    d["aibio"] = {"x": xa, "v": {"매출": [r1(T("r", ai, q), 0) for q in xa], "연구개발비": [r1(T("d", ai, q), 0) for q in xa], "영업손실": [r1(-T("o", ai, q), 0) for q in xa]},
                  "s": {"제약사 연구개발비 대비": [r1(100 * T("d", ai, q) / T("d", us, q), 2) for q in xa]}, "who": ai}
    n6 = ai + ["제너레이트", "아이앰빅"]; xr = [q for q in x if qkey(q) >= qkey("1Q20")]          # 뒤의 둘은 2026년 상장. 첫 보고서에 1년 전 분기도 같이 있어 YoY 가 된다
    d["aird"] = {"x": xr, "v": {n: [B[n]["d"].get(q) for q in xr] for n in n6}, "y": {g: [(lambda a, b: r1(100 * (sum(a) / sum(b) - 1)) if None not in a + b else None)([B[n]["d"].get(q) for n in L], [B[n]["d"].get(ago(q)) for n in L]) for q in xr] for g, L in (("먼저 상장한 네 곳", ai), ("새로 상장한 두 곳", n6[4:]), ("여섯 곳", n6))}}
    if d["rnd"]["v"]["연구개발비 합"][-1] is None or None in d["aibio"]["v"]["매출"][-4:]: raise RuntimeError("연구개발비 최근 분기가 빔")


LEAN = {"머크": ["키트루다"], "일라이릴리": ["마운자로·젭바운드"], "노보노디스크": ["오젬픽·위고비"], "애브비 (휴미라)": ["휴미라"], "애브비 (스카이리치·린버크)": ["스카이리치", "린버크"], "길리어드": ["빅타비"], "버텍스": ["트리카프타"], "브리스톨": ["엘리퀴스"], "사노피": ["듀피젠트"]}


def lean(d, raw):
    """회사 매출에서 대표 약이 차지하는 몫(%). 달러 회사는 약 매출 ÷ 회사 매출, 노보·사노피는 자기 통화로 나눈다"""
    B, D = book(raw), d["drug"]; x = D["x"]; V = {k: dict(zip(x, v)) for k, v in D["v"].items()}; o = {}
    V["오젬픽·위고비"], V["듀피젠트"] = {q: v[0] for q, v in raw["novo"].items()}, raw["dupi"]
    for n, L in LEAN.items():
        r = B[n.split(" ")[0]]["r"]; o[n] = [round(100 * sum(V[k].get(q) or 0 for k in L) / r[q], 1) if r.get(q) and any(V[k].get(q) for k in L) else None for q in x]
    if any(v[-1] is None or not 0 < v[-1] < 95 for v in o.values()) or (TODAY - end_day(x[-1])).days > 170: raise RuntimeError("약 의존도가 이상하거나 늦음 %s %s" % (x[-1], {k: v[-1] for k, v in o.items()}))
    d["lean"] = {"x": x, "v": o, "drug": LEAN}


def airev(d, raw):
    """AI 신약 회사 매출(반기, 백만 달러): 미국 상장 네 곳과 중국 두 곳"""
    B, h, fx = book(raw), raw["asia"]["h"], rates(raw); us, cn = ["리커전", "슈뢰딩거", "앱셀레라", "앱사이"], ["엑스탈파이", "인실리코"]
    k = lambda q: (int(q[2:]), int(q[0])); end = min(max(map(k, h[n]["r"])) for n in cn); x = [q for q in ("%dH%02d" % (i, y) for y in range(20, TODAY.year % 100 + 1) for i in (1, 2)) if k(q) <= end]
    two = lambda q: ["1Q" + q[2:], "2Q" + q[2:]] if q[0] == "1" else ["3Q" + q[2:], "4Q" + q[2:]]
    v = {n: [round(sum(B[n]["r"][k] for k in two(q)), 1) if all(k in B[n]["r"] for k in two(q)) else None for q in x] for n in us}
    v.update({n: [round(h[n]["r"][q] * statistics.mean(fx["CNY"][k] for k in two(q)), 1) if q in h[n]["r"] else None for q in x] for n in cn})
    if any(v[n][-1] is None for n in v) or (TODAY - end_day(two(x[-1])[1])).days > 290: raise RuntimeError("AI 신약 매출 최근 반기가 비었거나 늦음 %s" % x[-1])          # 홍콩 회사: 상반기는 8월 말, 하반기는 3월 말까지 나온다
    d["airev"] = {"x": x, "v": v, "us": us, "cn": cn}


CHAIN = {"제약사": PHARMA, "임상 대행": ["아이큐비아", "아이콘", "메드페이스", "포트리아", "타이거메드"], "비임상": ["찰스리버", "파마론", "자오옌"],
         "장비·소모품": ["써모피셔", "다나허", "애질런트", "워터스", "메틀러토레도", "일루미나", "아반토", "레비티", "바이오래드", "브루커", "웨스트", "레플리젠", "바이오테크네", "아젠타", "10x지노믹스", "트위스트"],
         "생산 대행": ["우시앱텍", "삼성바이오로직스", "아심켐"], "검사 대행": ["랩코프", "퀘스트"], "유전자 진단": ["나테라", "가던트", "템퍼스", "카리스", "진디엑스", "베라사이트", "케어디엑스", "미리어드", "네오지노믹스", "어댑티브", "캐슬", "그레일"],
         "AI 신약": ["리커전", "슈뢰딩거", "앱셀레라"], "소프트웨어": ["비바", "독시미티", "서타라"]}


def chain(d, raw):
    """산업 지도: 단계마다 같은 회사끼리 최근 1년 매출을 1년 전과 견준다. 환율은 고정, 사업을 떼어낸 회사는 같은 기준 YoY 로 1년 전 값을 되짚는다"""
    B, F = book(raw), fixed(raw); x = span("4Q18", upto(B, sum(CHAIN.values(), []))); W, M, S, N, X, P = {}, {}, {}, {}, {}, {}
    for g, L in CHAIN.items():
        L = [n for n in L if B[n]["u"] != "KRW" or any(B[n]["r"].get(q) is not None for q in x[-2:])]          # 국내 파일은 사람이 돌려야 갱신된다. 두 분기 넘게 늦으면 처음부터 빼고 세어 회사 구성이 도중에 바뀌지 않게 한다
        W[g], M[g], P[g] = [], [], []
        for q in x:
            Q = span("1Q17", q)[-4:]; C = [[F[B[n]["u"]] * sum(B[n][k][p] for p in Q) for k in "ro"] for n in L if all(B[n][k].get(p) is not None for p in Q for k in "ro")]          # 최근 1년 매출과 영업이익
            P[g].append(round(100 * sum(o for _, o in C) / sum(r for r, _ in C), 1) if len(C) >= max(2, .6 * len(L)) else None); C = []
            for n in L:          # (최근 1년 매출, 1년 전)
                e, Q = B[n], span("1Q17", q)[-4:]
                if all(e["r"].get(k) is not None and e["y"].get(k) is not None and e["y"][k] > -99 for k in Q): C.append((F[e["u"]] * sum(e["r"][k] for k in Q), F[e["u"]] * sum(e["r"][k] / (1 + e["y"][k] / 100) for k in Q)))
            ok = len(C) >= max(2, .6 * len(L)) or (g in ("유전자 진단", "소프트웨어") and len(C) >= 1 and qkey(q) < qkey("4Q24"))
            W[g].append(round(100 * (sum(a for a, _ in C) / sum(b for _, b in C) - 1), 1) if ok else None); M[g].append(round(100 * (statistics.median(a / b for a, b in C) - 1), 1) if ok else None)
        S[g], N[g] = round(sum(F[B[n]["u"]] * (ttm(B[n]["r"], x[-1]) or ttm(B[n]["r"], x[-2]) or 0) for n in L) / 1e3, 1), len(L)
        # 2018년 = 100: 2018년부터 있던 회사만, 지금 사업 기준으로 이어 붙인 매출
        K = [(F[B[n]["u"]], link(B[n], span("1Q18", x[-1]))) for n in L]; K = [(f, k) for f, k in K if all(q in k for q in span("1Q18", x[-1]))]
        T = [sum(f * sum(k[p] for p in span("1Q18", q)[-4:]) for f, k in K) for q in x]; X[g] = [round(100 * t / T[0]) for t in T] if K else None
        X[g + "#"] = len(K)
        if W[g][-3:] == [None] * 3: raise RuntimeError("%s 최근 값이 빔" % g)          # 중국 회사가 많은 단계는 4분기가 봄에야 나온다
    d["margin"] = {"x": x, "v": {g: v for g, v in P.items() if g != "AI 신약"}, "ai": P["AI 신약"], "n": N}          # AI 신약은 적자가 매출의 몇 배라 같은 축에 못 올린다
    d["chain"] = {"x": x, "v": W, "m": M, "s": S, "n": N, "i": {g: v for g, v in X.items() if v and "#" not in g}, "in": {g: X[g + "#"] for g in CHAIN}}


def back(d, raw):
    """수주잔고(백만 달러). 회계 기준(남은 이행의무)이라 회사가 말하는 수주잔고보다 작을 수 있다. 찰스리버는 1년 넘는 계약만 적고 기준이 바뀌어 뺐다"""
    x = span("1Q18", last(DUE)); d["back"] = {"x": x, "v": {n: [raw["sec"][n]["b"].get(q) for q in x] for n in ("아이큐비아", "아이콘", "포트리아", "메드페이스", "써모피셔", "GE헬스케어")}}
    bad = [n for n, v in d["back"]["v"].items() if v[-1] is None]
    if len(bad) > 1: raise RuntimeError("수주잔고 최근 분기가 빔 %s" % bad)
    O = json.loads(get(ES + "segments_kr.json", timeout=240)); O = dict(O.get("stocks", O)["kr:207940"]["ord"]["pts"]); q = max(O, key=qkey)          # 삼성바이오로직스: 사람이 돌려야 갱신되는 파일이라 늦으면 그대로 둔다
    if (TODAY - end_day(q)).days < 230: d["sbl"] = {"x": span("4Q19", q), "v": {"수주잔고": [round(O[k] / 1e12, 2) if k in O else None for k in span("4Q19", q)]}}


JOBS = [sec, eu, asia, drug, firms, pharma, lean, airev, chain, back]
