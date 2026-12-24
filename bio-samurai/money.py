"""제약사와 바이오 벤처의 돈. 모두 미국 증권거래위원회(SEC) 공시

pill   약별 매출: glp 비만·당뇨 주사, oral 먹는 비만·당뇨 약, mod 새 기술 약, vac 백신 (제약사 XBRL, 노보노디스크·사노피·아스트라제네카 발표문)
spend  제약사 돈 쓰는 곳: rd 회사별 연구비, rdall 상장 제약·바이오 전체 연구비, use 돈을 쓴 곳, buy 회사·신약 후보를 사는 데 쓴 돈, cap 공장·설비,
       per 신약 하나에 들어간 연구비, aish 전체 연구비에서 AI 신약회사 몫
stk    바이오 상장: ipon 건수, ipov 주식으로 모은 돈 (공시 목록과 투자설명서)
ma     상장 바이오 인수: man 건수, mav 금액 (공개매수 답변서와 합병 주주총회 안내서)
cash   바이오의 현금: runm 버틸 수 있는 달, runs 1년치가 안 남은 회사 비율, runt 중소 바이오가 쥔 돈, runn 보고서를 낸 회사 수 (전 회사 XBRL)
cro    임상 대행사 새 일감 ÷ 매출 (실적 발표문)
make   바이오의약품 공장이 사는 소모품과 장비 (다나허 보고서)
etf    바이오 펀드: fund 2019년 6월 말에 100을 넣었을 때, flow 새로 들어온 돈에서 나간 돈을 뺀 값 (펀드 보유 내역 보고서)
aistk  aistk AI 신약 회사 주가 (펀드 보유 내역의 금액 ÷ 주식 수)
lay    lay 구조조정을 알린 바이오 회사 수 (공시 목록)
lly    lly 일라이릴리 매출을 움직인 판매량과 약값 (실적 발표문)

끝난 분기는 raw/money.json 에 남겨 두고 다시 받지 않는다"""
import collections, concurrent.futures as cf, csv, datetime, functools, gzip, io, json, re, statistics, time, urllib.error, urllib.request, zipfile, xml.etree.ElementTree as E

from kit import *

DAY = datetime.date.fromisoformat
SEC = "https://www.sec.gov/Archives/"


# ---------- update.py 에도 있는 것 ----------


# ---------- 같이 쓰는 도구 ----------


num = lambda s: float(s.replace(",", "").rstrip("."))


def head(path, n=300000):
    """수십 MB 짜리 서류의 앞부분만 받는다"""
    err = None
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(SEC + path, headers={"User-Agent": I.U.UA}), timeout=90) as f: b = f.read(n)
            time.sleep(.15); return b
        except Exception as e: err = e; time.sleep(3 * (i + 1))
    raise RuntimeError("%s 실패: %s" % (path, err))


def each(f, L):
    with cf.ThreadPoolExecutor(3) as ex: return list(ex.map(f, L))


def subs(cik, form, since="2018-01-01"):
    """접수 서류 [(접수일, 번호, 본문 파일, 크기, 설명)] 오래된 것부터"""
    j = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % cik)); P = [j["filings"]["recent"]]
    P += [json.loads(get("https://data.sec.gov/submissions/" + f["name"])) for f in j["filings"]["files"] if f["filingTo"] >= since]
    return sorted((r["filingDate"][i], r["accessionNumber"][i], r["primaryDocument"][i], r["size"][i], r["primaryDocDescription"][i]) for r in P for i in range(len(r["form"])) if r["form"][i] == form and r["filingDate"][i] >= since)


def doc(cik, acc, name): return I.flat(get(SEC + "edgar/data/%d/%s/%s" % (cik, acc.replace("-", ""), name), timeout=180))


def full(cik, acc):
    """첨부까지 든 전체 서류에서 그림을 뺀 글"""
    b = get(SEC + "edgar/data/%d/%s/%s.txt" % (cik, acc.replace("-", ""), acc), timeout=180).decode("utf-8", "replace")
    return I.flat(re.sub(r"<TYPE>(?:GRAPHIC|PDF|ZIP|EXCEL|XML|JSON)[\s\S]*?</DOCUMENT>", " ", b))


# ---------- 제약사 보고서(XBRL) ----------
CO = {"일라이릴리": 59478, "머크": 310158, "애브비": 1551152, "브리스톨": 14272, "존슨앤드존슨": 200406, "화이자": 78003, "암젠": 318154, "길리어드": 882095, "리제네론": 872589, "버텍스": 875320}
BIG = list(CO)                                          # 연구비를 보는 열 곳
AI = {1601830: "2Q21", 1490978: "1Q20", 1703057: "4Q20", 1672688: "3Q21", 2100782: "1Q26", 1997038: "4Q26"}          # AI 신약회사와 상장한 분기: 리커전, 슈뢰딩거, 앱셀레라, 앱사이, 제너레이트, 아이앰빅
CO["앨나일람"] = 1178670                                 # RNA 간섭약 매출만 본다
DRUG = {"일라이릴리": {"마운자로": "mounjaro", "젭바운드": "zepbound", "트루리시티": "trulicity trulicitymember", "버제니오": "verzenio"},
        "머크": {"키트루다": "keytruda", "키트루다 큐렉스": "keytrudaqlex", "가다실": "gardasilgardasil9 gardasil", "홍역·수두 백신": "proquadmmriivarivax"},
        "애브비": {"엡킨리": "epkinly"},
        "브리스톨": {"옵디보": "opdivo", "옵디보 큐반티그": "opdivoovantig opdivoqvantig", "브레얀지": "breyanzi"},
        "존슨앤드존슨": {"다잘렉스": "darzalex", "카빅티": "carvykti", "텍베일리": "tecvayli", "탈베이": "talvey", "리브리반트": "rybrevantlazcluze"},
        "화이자": {"프리베나": "prevnarprevenarfamily"},
        "암젠": {"블린사이토": "blincyto"},
        "길리어드": {"예스카타·테카투스": "celltherapyproductstotalcelltherapyproductsales celltherapyproductsyescarta otherproductsyescarta", "트로델비": "trodelvy"},
        "버텍스": {"카스게비": "casgevy"}, "앨나일람": {"RNA 간섭약": "product"}}
REV = {"Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"}
RND = ["ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost", "ResearchAndDevelopmentExpense"]          # 앞의 것이 있으면 앞의 것
W, IP = "ResearchAndDevelopmentAssetAcquiredOtherThanThroughBusinessCombination", "ResearchAndDevelopmentInProcess"
BUY = {"일라이릴리": [W, "AcquiredInProcessResearchAndDevelopmentAndDevelopmentMilestones"], "머크": [W, IP], "애브비": [W], "브리스톨": ["AcquiredIPRD"], "존슨앤드존슨": ["InProcessResearchAndDevelopmentCharge"],
       "화이자": [W], "암젠": [W], "길리어드": [W, IP], "리제네론": ["AcquiredInProcessResearchAndDevelopment"], "버텍스": [W, IP]}          # 회사마다 '밖에서 산 신약 후보' 를 적는 항목
ROW = {"투자": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets", "PaymentsToAcquireOtherPropertyPlantAndEquipment"],
       "인수": ["PaymentsToAcquireBusinessesNetOfCashAcquired", "OtherPaymentsToAcquireBusinesses"], "배당": ["PaymentsOfDividends", "PaymentsOfDividendsCommonStock", "PaymentsOfOrdinaryDividends"], "자사주": ["PaymentsForRepurchaseOfCommonStock"],
       "손상": ["ImpairmentOfIntangibleAssetsIndefinitelivedExcludingGoodwill", "ImpairmentOfIntangibleAssetsExcludingGoodwill"]}          # 현금흐름표의 줄과 신약 후보의 장부 손실
BIZ = "PaymentsToAcquireBusiness"
X, DM = "{http://www.xbrl.org/2003/instance}", "{http://xbrl.org/2006/xbrldi}"


def facts(cik, acc, want):
    """보고서에 붙은 XBRL 의 기간 값 [(항목, 시작, 끝, 구분들, 값)]"""
    B = SEC + "edgar/data/%d/%s/" % (cik, acc.replace("-", "")); f = [a["name"] for a in json.loads(get(B + "index.json"))["directory"]["item"]]
    f = [a for a in f if a.endswith("_htm.xml")] or [a for a in f if re.search(r"-\d{8}\.xml$", a)]
    if not f: return []
    t, C, out = E.fromstring(get(B + f[0], timeout=240)), {}, {}
    for k in t.iter(X + "context"):
        p = k.find(X + "period"); a, b = p.findtext(X + "startDate"), p.findtext(X + "endDate")
        if a: C[k.get("id")] = (a.strip(), b.strip(), frozenset(re.sub(r"member$|segment(member)?$", "", (e.text or "").split(":")[-1].strip().lower()) for e in k.iter(DM + "explicitMember")))
    for e in t:
        c, g = C.get(e.get("contextRef")), e.tag.split("}")[-1]
        if c and (g in want or g.startswith((W, BIZ))) and re.fullmatch(r"-?[\d.]+(E\d+)?", (e.text or "").strip()): out.setdefault((g, *c), float(e.text))
    return [(*k, v) for k, v in out.items()]


def span(a, b):
    """기간이 몇 분기인지. 1=석 달 ... 4=1년, 어중간하면 0"""
    n = (DAY(b) - DAY(a)).days; return next((k for k in (1, 2, 3, 4) if abs(n - 91.3 * k) <= 11), 0)


def xb(raw):
    """제약사 열 곳의 분기·연간 보고서를 한 번씩만 읽는다 → {이름: {"몇 분기치|분기": 백만 달러}}. 나중에 낸 보고서가 앞선다"""
    R = raw.setdefault("xb", {"seen": [], "v": {}}); V = R["v"]
    for n, c in CO.items():
        for form, day, rep, acc, name, _ in I.sec_docs(c, ("10-Q", "10-K")):
            if rep < "2018-03" or acc in R["seen"]: continue
            T, S = collections.defaultdict(dict), {}
            for g, a, b, m, v in facts(c, acc, REV | set(RND) | {IP} | set(BUY.get(n, [])) | {t for r in ROW.values() for t in r}):
                s, w = span(a, b), (DAY(rep) - DAY(b)).days
                if not s or b < "2018-02" or not (w <= 10 or 350 <= w <= 380): continue          # 표의 올해 칸과 작년 칸만. 주석에는 날짜를 잘못 단 값이 있고, 연간 보고서의 3년 전 칸은 기준이 다르다
                k = "%d|%s" % (s, cal(b))
                if g in REV:
                    for w, t in DRUG.get(n, {}).items():
                        if m & set(t.split()): T[w, k][m - {"us", "nonus", "international"}, "미국" if "us" in m else "밖" if m & {"nonus", "international"} else ""] = v
                    if not m: S["매출", k] = max(v, S.get(("매출", k), 0))
                elif not m: S[g, k] = v
                elif g in RND and s == 1 and v >= 1e9 and any("collaborativearrangement" in e for e in m): V.setdefault(n + " 계약금", {})[k] = round(v / 1e6, 1)          # 연구비에 넣은 큰 계약금
            for (w, k), o in T.items():                  # 전 세계 합계가 없으면 미국 + 미국 밖
                V.setdefault(w, {})[k] = round(max(max(o.values()), max(o.get((m, "미국"), 0) + o.get((m, "밖"), 0) for m, _ in o)) / 1e6, 1)
            for k in {k for _, k in S}:
                r = next((S[g, k] for g in RND if (g, k) in S), None)
                b = next((sum(v for (g, j), v in S.items() if j == k and g.startswith(t)) for t in BUY.get(n, []) if any(j == k and g.startswith(t) for g, j in S)), None)
                if n == "존슨앤드존슨" and k[0] == "4" and all((g, k) in S for g in RND): b = S[RND[1], k]          # 연간 보고서에서는 산 연구비만 따로 이 항목에 적는다
                many = [v for (g, j), v in S.items() if j == k and g.startswith(BIZ)] if n == "머크" else []          # 머크는 산 회사마다 줄을 따로 적는다 (…BusinessTwo…, …BusinessThree…)
                for w, v in [("매출", S.get(("매출", k))), ("연구비", r), ("산 약", b)] + [(w, max((S[g, k] for g in t if (g, k) in S), default=None)) for w, t in ROW.items()] + ([("인수", sum(many))] if many else []):
                    if v is not None: V.setdefault("%s %s" % (n, w), {})[k] = round(v / 1e6, 1)
            R["seen"].append(acc)
    return V


def quarter(S, gap=None):
    """{"1|3Q26": 석 달 값, "3|3Q26": 아홉 달 값} → {분기: 값}. 석 달 값이 없으면 누적에서 앞 분기들을 뺀다. gap=0 이면 안 적힌 분기를 0 으로 본다"""
    o = {k[2:]: v for k, v in S.items() if k[0] == "1"}
    for k, v in sorted(S.items(), key=lambda e: (qkey(e[0][2:]), e[0][0])):
        n, q = int(k[0]), k[2:]
        if n == 1 or q in o: continue
        p = [o.get(back(q, i), gap) for i in range(1, n)]; w = S.get("%d|%s" % (n - 1, back(q, 1)))
        if None not in p: w = sum(p)
        if w is not None: o[q] = round(v - w, 1)
    return o


# ---------- 미국 밖 회사 약 매출 ----------
def novo(raw):
    """노보노디스크 분기 보고서(6-K)의 약별 매출을 그 분기 평균 환율로 바꾼다 → {약: {분기: 백만 달러}}"""
    R = raw.setdefault("novo", {"q": {}, "fx": {}, "v": {}}); fx, V = R["fx"], R["v"]
    PAT = {"오젬픽": r"Ozempic ?® (?!pill)", "위고비": r"Wegovy ?® (?!pill)(?:injectable )?", "위고비 알약": r"Wegovy ?® pill ", "리벨서스": r"Rybelsus ?® "}
    for day, acc, name, *_ in subs(353278, "6-K"):
        m = re.search(r"caq([1-4])20(\d\d)", name); q = m and "%sQ%s" % m.groups()
        if not m or q in R["q"]: continue
        t, n, got = doc(353278, acc, name), int(q[0]), {}
        for w, p in PAT.items():                         # 약 이름 바로 뒤에 숫자가 오는 줄들. %는 뺀다
            L = [[num(a) for a in re.findall(r"(?<![\d(,.])\d[\d,]*(?![\d,.]| ?%)", re.match(r"[\d,.()%\s—–/NA-]*", t[z.end():z.end() + 70])[0])] for z in re.finditer(p, t)]
            L = [r for r in L if r]; S = V.setdefault(w, {})
            if not L or w == "위고비" and qkey(q) < qkey("1Q22"): continue          # 2021년에는 삭센다와 묶어 적었다
            P = [S.get(back(q, i), 0) for i in range(1, n)]; a = L[0][0]          # 표에 따라 그 분기 값이 먼저 오기도, 올해 누적이 먼저 오기도 한다
            if n > 1: a = next((r[0] for r in L if any(abs(b - r[0] - sum(P)) <= 3 for k in L for b in k)), a - sum(P))
            S[q] = got[w] = a
            if w == "위고비" and q[2:] == "22" and len(L[0]) > 1: S[back(q, 4)] = L[0][1] - sum(S.get(back(q, 4 + i), 0) for i in range(1, n))          # 첫해 값은 이듬해 보고서의 전년 칸에 있다
        z = re.search(r"USD (\d{3}) (\d{3}) \(?\d+ ?%", t)
        if z:
            y = re.search(r"FX \(average rates\) (H1|9M|20\d\d) ", t)          # 이때부터 누적 평균만 적는다
            fx[q] = n * int(z[1]) - sum(fx[back(q, i)] for i in range(1, n)) if y else int(z[1]); fx.setdefault(back(q, 4), int(z[2]))
        R["q"][q] = day; time.sleep(.2)
    return {w: {q: round(100 * v / fx[q], 1) for q, v in S.items() if q in fx} for w, S in V.items()}


def dupi(raw):
    """듀피젠트 전 세계 매출. 파는 곳은 사노피지만 리제네론 실적 발표문 표에 분기마다 나온다"""
    R = raw.setdefault("dupi", {"seen": [], "v": {}})
    for form, day, rep, acc, name, items in I.sec_docs(872589, ("8-K",)):
        if "2.02" not in items or day < "2019-02" or acc in R["seen"]: continue
        m = re.search(r"Dupixent ?(?:\(\w\) )*" + r"\$? ?([\d,]+\.\d) " * 6, full(872589, acc)); q = back(qof(day), 1)
        if m: R["v"][q] = num(m[3]); R["v"].setdefault(back(q, 4), num(m[6]))
        R["seen"].append(acc)
    return R["v"]


def foun(raw):
    """일라이릴리의 먹는 비만약 파운다요 매출. 분기 보고서는 따로 안 적고 실적 발표문 표에만 나온다"""
    R = raw.setdefault("foun", {"seen": [], "v": {}})
    for day, acc in news(59478, "2026-07"):
        if acc in R["seen"]: continue
        m = re.search(r"Foundayo (?:\(\w\) )*\$? ?([\d,]+) ", full(59478, acc))
        if m: R["v"][back(qof(day), 1)] = num(m[1])
        R["seen"].append(acc)
    return R["v"]


def enh(raw):
    """엔허투 전 세계 매출. 아스트라제네카 실적 발표문(6-K)에 다이이치산쿄 몫까지 더한 올해 누적이 한 문장으로 나온다. 2022년까지는 일본을 뺀 값"""
    R = raw.setdefault("enh", {"seen": [], "v": {}}); V = R["v"]
    for day, acc, name, size, _ in subs(901832, "6-K", "2020-04-01"):
        if size < 9e5 or day[5:7] not in ("02", "04", "05", "07", "08", "10", "11") or acc in R["seen"]: continue
        t = doc(901832, acc, name); n = {"02": 4, "04": 1, "05": 1, "07": 2, "08": 2}.get(day[5:7], 3); q = "%dQ%02d" % (n, int(day[2:4]) - (n == 4))
        for m in re.finditer(r"(?:[Gg]lobal (?:in-market )?sales|US sales|Product Sales|Combined sales)[^$]{0,150}?amounted (?:to )?\$ ?([\d,]+) ?m(?:[^$.]{0,40}?\([^$)]{0,12}\$ ?([\d,]+)m\))?", t):
            if "Enhertu" not in t[max(0, m.start() - 420):m.end()]: continue
            V["%d|%s" % (n, q)] = num(m[1])
            if m[2] and qkey(q) >= qkey("1Q24"): V["%d|%s" % (n, back(q, 4))] = num(m[2])
            print("엔허투", day, q, m[1], m[2], flush=True); break
        R["seen"].append(acc)
    return quarter(V)


# ---------- 약별 매출 ----------
def show(d, k, v, start, nd=0, scale=1.0, late=80, low=0.0, jump=0.0, need=None):
    """d[k] 에 {"x": 분기들, "v": {이름: 값들}}. 모든 줄(need 개)에 값이 있는 가장 최근 분기까지 그린다. 늦거나 이상한 값이면 멈춘다"""
    need = need or len(v); last = max((q for s in v.values() for q in s if sum(t.get(q) is not None for t in v.values()) >= need), key=qkey)
    if qkey(last) < qkey(done(late)): raise RuntimeError("%s 자료가 %s 에서 멈춤" % (k, last))
    x, o = quarters(start, last), {}
    for n, s in v.items():
        w = [s.get(q) for q in x]; f = next((i for i, e in enumerate(w) if e), len(w)); w = [None] * f + w[f:]          # 나오기 전의 0 은 비운다
        if None in w[f:]: raise RuntimeError("%s %s 빈 분기: %s" % (k, n, [q for q, e in zip(x[f:], w[f:]) if e is None]))
        if low is not None and any(e < low for e in w[f:]): raise RuntimeError("%s %s 값이 이상함: %s" % (k, n, [(q, e) for q, e in zip(x[f:], w[f:]) if e < low]))
        if jump and len(w) - f > 4 and not 1 / jump < w[-1] / max(w[-2], 1e-9) < jump: raise RuntimeError("%s %s 마지막 값이 튐: %s" % (k, n, w[-3:]))
        o[n] = [None if e is None else round(e / scale, nd) if nd else round(e / scale) for e in w]
    d[k] = {"x": x, "v": o}


def pill(d, raw):
    Q = {w: quarter(s) for w, s in xb(raw).items() if any(w in o for o in DRUG.values())}
    Q.update(novo(raw)); Q["듀피젠트"], Q["엔허투"], Q["파운다요"] = dupi(raw), enh(raw), foun(raw)
    def add(*n): return {q: sum(Q[w].get(q, 0) for w in n) for q in set().union(*(Q[w] for w in n)) if all(q in Q[w] or qkey(q) < qkey(min(Q[w], key=qkey)) for w in n)}          # 팔기 시작한 약 가운데 하나라도 아직 발표 전인 분기는 뺀다
    pick = lambda *n: {w: Q[w] for w in n}
    show(d, "glp", pick("마운자로", "젭바운드", "오젬픽", "위고비"), "1Q18", 2, 1e3, jump=2.5)
    show(d, "oral", pick("리벨서스", "위고비 알약", "파운다요"), "1Q20", jump=4)
    two = add("블린사이토", "텍베일리", "탈베이", "리브리반트", "엡킨리")          # 블린사이토가 분기마다 따로 적히기 시작한 1Q23부터. 임델트라는 4Q25 값이 따로 안 나와 뺐다
    show(d, "mod", {"RNA 간섭": Q["RNA 간섭약"], "ADC": add("엔허투", "트로델비"), "이중항체": {q: v for q, v in two.items() if q in Q["블린사이토"]}, "CAR-T": add("카빅티", "예스카타·테카투스", "브레얀지"), "유전자가위": Q["카스게비"]}, "1Q18", 2, 1e3, jump=4)
    show(d, "vac", pick("가다실", "프리베나", "홍역·수두 백신"), "1Q18", 2, 1e3, jump=4)


# ---------- 공시 목록에서 세는 것: 상장, 증자, 인수 ----------
BIO = {"2834", "2835", "2836", "8731"}                  # 업종 번호: 약, 진단 시약, 바이오 의약품, 생명과학 연구. 2833(원료약)은 대마초·건강식품 회사가 대부분이라 뺀다
ALSO = {"1813814", "1593984", "1606645"}                # 업종이 2833 으로 적힌 신약회사: 데피니움, 메디운드, 포믹스
AM = r"(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)"
PR = r"(?:[Pp]ublic [Oo]ffering [Pp]rice|PUBLIC OFFERING PRICE|[Pp]rice to (?:the )?[Pp]ublic|PRICE TO (?:THE )?PUBLIC|[Oo]ffering [Pp]rice|OFFERING PRICE)"
AIW = re.compile(r"artificial intelligence|machine[- ]learning|deep learning|\bgenerative (?:AI|model|design|bio)", re.I)
FORMS = {"424B1", "424B3", "424B4", "424B5", "8-A12B", "SC TO-T", "SC TO-T/A", "SC 14D9", "DEFM14A", "DEFM14C", "PREM14A", "10-Q", "10-K", "20-F"}


@functools.lru_cache(8)
def index(q):
    """그 분기에 접수된 서류 [(양식, 회사, 회사 번호, 접수일, 파일)]"""
    b = gzip.decompress(get(SEC + "edgar/full-index/20%s/QTR%s/form.gz" % (q[2:], q[0]), timeout=240)).decode("latin1"); time.sleep(.2)
    L = [re.match(r"(\S.*?)\s{2,}(\S.*?)\s{2,}(\d+)\s+(\d{4}-\d\d-\d\d)\s+(\S+)", l) for l in b.split("\n")]
    out = [(m[1], m[2], int(m[3]), m[4], m[5]) for m in L if m and m[1] in FORMS]
    if len(out) < 3000: raise RuntimeError("공시 목록이 이상함 %s %d" % (q, len(out)))
    return out


def bios(raw):
    """제약·바이오 회사 번호 {번호: 1=분기 보고서를 내는 회사, 0=연간만 내는 해외 회사}. 분기마다 나오는 재무자료 묶음의 업종 번호로 고른다"""
    R = raw.setdefault("bio", {"q": [], "c": {}})
    for q in quarters("1Q18", done(3)):
        if q in R["q"]: continue
        try: z = zipfile.ZipFile(I.Remote("https://www.sec.gov/files/dera/data/financial-statement-data-sets/20%sq%s.zip" % (q[2:], q[0])))
        except FileNotFoundError: continue
        for r in csv.DictReader(io.StringIO(z.read("sub.txt").decode("utf-8", "replace")), delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["sic"] in BIO or r["cik"] in ALSO: R["c"][r["cik"]] = max(R["c"].get(r["cik"], 0), int(r["form"][:4] in ("10-Q", "10-K")))
        R["q"].append(q); time.sleep(.3)
    if len(R["c"]) < 1000: raise RuntimeError("바이오 회사가 너무 적음")
    return R["c"]


def cover(b):
    """서류 머리말을 뺀 표지 글"""
    x = I.flat(re.sub(rb"<(style|script)[\s\S]*?</\1>", b" ", b)); m = re.search(r"424B\d 1 \S+ ", x); return x[m.end():] if m else x[900:]


def total(y):
    """표지의 '공모 가격: 주당 얼마, 모두 얼마' 표 → (주당, 모두)"""
    y = y[:20000]
    for m in re.finditer(PR + r"(?: ?\(\d\)| per \w+)?[^$]{0,60}((?:\$ ?" + AM + r"[^$%A-Za-z]{0,25}){2,6})", y):
        v = [num(a) for a in re.findall(r"\$ ?" + AM, m[1])]; t = [a for a in v[1:] if a >= 1e6]
        if v[0] < 3000 and t: return v[0], t[0]
    m = re.search(r"[Pp]er (?:[Ss]hare|ADS|[Uu]nit|[Cc]ommon [Ss]hare)[^$]{0,80}\$ ?" + AM + r"[^T]{0,160}Total[^$]{0,20}\$ ?" + AM, y)
    if m and num(m[2]) >= 1e6 and num(m[1]) < 3000: return num(m[1]), num(m[2])


def ipos(q):
    """새로 상장한 바이오 [(접수일, 번호, 이름, 백만 달러, 설명서 앞 4만 자에서 AI 를 말한 횟수)]. 거래소 등록 신청(8-A12B) 무렵에 최종 투자설명서(424B4, 드물게 424B1·424B3·424B5)를 처음 낸 바이오 회사"""
    L, A, P = index(back(q, 1)) + index(q), collections.defaultdict(list), {}
    for f, n, c, day, p in L:
        if f == "8-A12B": A[c].append(DAY(day))
    for f, n, c, day, p in sorted(L, key=lambda e: e[3]):
        if f in ("424B1", "424B3", "424B4", "424B5") and any(-7 <= (DAY(day) - a).days <= 25 for a in A[c]): P.setdefault(c, (day, c, n, p, f))
    def one(e):
        h = head(e[3], 4000).decode("latin1"); m = re.search(r"CLASSIFICATION:[^\[\n]*\[(\d+)\]", h)
        if not m or m[1] not in BIO: return
        y = cover(head(e[3], 500000)); z = y[:14000]
        if re.search(r"relates? to the (?:registration of the )?(?:resale|registration)|[Rr]egistered [Ss]tockholders|direct listing", z) or re.search(r"notes due", z[:3000], re.I): return          # 돈을 새로 모으지 않는 상장, 채권 상장
        if not re.search(r"(?:this is|our|the|an) (?:an |the |our )?(?:firm.commitment |underwritten |U\.S\. )*initial public offering|no (?:established )?public market (?:for|exist|has)|has (?:not )?been no public market"
                         if e[4] == "424B4" else r"(?:this is|relates to|consists of)[^.]{0,60}\binitial public offering", z, re.I): return
        v = total(y)
        if not v:
            a, b = re.search(r"(?:public offering|offering|at a) price[^$]{0,80}\$ ?" + AM, z, re.I), re.search(r"(\d{1,3}(?:,\d{3})+) (?:shares|ADSs|American [Dd]epositary|ordinary shares|units|common shares|Class A|Units|Shares|SHARES)", z)
            v = a and b and num(b[1]) >= 1e5 and (num(a[1]), num(a[1]) * num(b[1]))
        n = len(AIW.findall(y[:40000])); return e[0], e[1], e[2], round(v[1] / 1e6, 1) if v else None, n and n + len(re.findall(r"\bAI\b", y[:40000]))
    return sorted(filter(None, each(one, [e for e in P.values() if qof(e[0]) == q])))


def adds(q, B, D=()):
    """이미 상장한 바이오의 공모 증자 (건수, 백만 달러). 값이 정해진 최종 설명서만 읽는다(424B5, 상장한 지 1년이 안 된 회사는 424B4). 시장에서 조금씩 파는 것, 채권, 기존 주주가 파는 것, 새 상장(D)은 뺀다"""
    def one(e):
        y = cover(head(e[4], 150000)); z = y[:14000]
        if re.search(r"s ?ubject to completion|preliminary prospectus supplement is not complete", z, re.I) or re.search(r"[Nn]otes [Dd]ue|NOTES DUE", z[:3000]): return
        if e[0] == "424B4" and re.search(r"initial public offering|(?:resale|registration) (?:from time to time )?(?:of|by)|selling (?:stock|share|security) ?holders?", z[:6000], re.I): return
        v = total(y); y = y[:20000]
        if v: return e[2], round(v[1] / 1e6, 2)
        m = re.search(r"result in (?:approximately |aggregate |gross |net |total )*\$ ?" + AM + r"( [mb]illion)?", y)          # 인수단이 정해진 값에 모두 사 가는 방식은 표가 없다
        t = num(m[1]) * {" million": 1, " billion": 1e3}.get(m[2], 1e-6) if m else 0
        if t < 1:
            m = re.search(r"[Ww]e are (?:offering|selling) (?:an aggregate of |up to )?(\d{1,3}(?:,\d{3})+) (?:of our |shares|ordinary|common|American|ADS|Class)[\s\S]{0,400}?(?:at an? (?:combined |public )*(?:offering |purchase )?price of|purchase price (?:of|per share of)) \$ ?" + AM, y)
            t = num(m[1]) * num(m[2]) / 1e6 if m and num(m[2]) < 3000 else 0
        return (e[2], round(t, 2)) if t >= 1 else None
    V = {v for v in each(one, [e for e in index(q) if e[0] in ("424B4", "424B5") and str(e[2]) in B and (e[3], e[2]) not in D]) if v}          # 같은 증자를 두 번 접수한 것은 한 번만
    return len(V), round(sum(v[1] for v in V))


def stk(d, raw):
    R, B = raw.setdefault("stk", {}), bios(raw)
    for q in quarters("1Q18", done(8)):
        if q in R: continue
        L = ipos(q); n, s = adds(q, set(B) | {str(e[1]) for r in R.values() for e in r["ipo"]} | {str(e[1]) for e in L}, {(e[0], e[1]) for e in L})
        R[q] = {"ipo": L, "n": n, "s": s}
    x = quarters("1Q18", done(8)); big = lambda q: [e for e in R[q]["ipo"] if (e[3] or 0) >= 50]; ai = lambda q: [e for e in big(q) if e[4] >= 3]          # 5천만 달러 넘는 상장만. 아주 작은 상장이 건수를 흐린다
    d["ipon"] = {"x": x, "v": {"AI를 앞세운 곳": [len(ai(q)) for q in x], "나머지": [len(big(q)) - len(ai(q)) for q in x]}}
    d["ipov"] = {"x": x, "v": {"새로 상장": [round(sum(e[3] for e in big(q)) / 1e3, 2) for q in x], "상장사 증자": [round(R[q]["s"] / 1e3, 2) for q in x]}}
    year = lambda f, q: sum(len(f(back(q, i))) for i in range(4))
    if sum(d["ipov"]["v"]["상장사 증자"][-4:]) < 3 or year(big, x[-1]) + year(big, x[-5]) < 3: raise RuntimeError("상장·증자 금액이 너무 적음")


def worth(c, day, path):
    """인수 서류의 수수료 계산 칸에 적힌 거래 금액(달러). 2022년부터는 따로 붙는 첨부 파일에 있다. 빈 껍데기 상장사(스팩)와 새 주식을 찍어 남을 사는 쪽의 서류는 0"""
    N, h = r"(\d{1,3}(?:,\d{3})+(?:\.\d+)?)", head(path, 400000); x = I.flat(h)
    if b"[6770]" in h[:8000] or b"PREM14A" in h[:2000] and len(re.findall(r"issuance proposal|(?:share|stock) issuance", x[:30000], re.I)) > 2: return 0
    if day >= "2022-01-25":
        B = SEC + "edgar/data/%d/%s/" % (c, path.split("/")[-1][:-4].replace("-", ""))
        for a in json.loads(get(B + "index.json"))["directory"]["item"]:
            if not re.search(r"(fee|107).*\.html?$", a["name"], re.I): continue
            y = I.flat(get(B + a["name"])); time.sleep(.15)
            for p in (r"Fees? to be paid[^$]{0,60}\$ ?", r"Total transaction valuation[^$]{0,40}\$ ?"):
                m = re.search(p + N, y, re.I)
                if m and num(m[1]) >= 1e6: return num(m[1])
    for p in (r"\$ ?", ""):                               # 칸 뒤에 처음 나오는 백만 넘는 숫자. 달러 표시가 있는 것부터, 주식 수는 건너뛴다
        for z in re.findall(r"(?:Transaction Valuation|aggregate value of (?:the )?transaction)(.{0,400})", x, re.I | re.S):
            m = re.search(p + r"(\d{1,3}(?:,\d{3}){2,}(?:\.\d+)?)(?! (?:[Oo]rdinary |[Cc]ommon |[Oo]utstanding |[Ii]ssued |[Uu]nvested )*(?:[Ss]hares|ADS|outstanding|issued|[Oo]rdinary|restricted|options))", z)
            if m: return num(m[1])


def ma(d, raw):
    """상장 제약·바이오 인수. 현금 공개매수 답변서(SC 14D9)나 합병 주주총회 안내서(DEFM14A)를 낸 회사를 센다. 주식 맞교환은 금액이 안 적혀 빠진다"""
    R, B = raw.setdefault("ma", {"q": [], "v": [], "last": {}}), bios(raw)
    for q in quarters("1Q18", done(8)):
        if q in R["q"]: continue
        H = collections.defaultdict(list)
        for k in (2, 1, 0):
            for f, n, c, day, p in index(back(q, k)): H[c].append((f, day, p))
        for f, n, c, day, p in sorted(index(q), key=lambda e: e[3]):
            if str(c) not in B: continue
            if f in ("10-Q", "10-K", "20-F"): R["last"][str(c)] = q; continue
            if f not in ("SC 14D9", "DEFM14A", "DEFM14C") or any(v[1] == c and (DAY(day) - DAY(v[0])).days < 200 for v in R["v"]): continue
            far = lambda e: (DAY(day) - DAY(e[1])).days
            L = sorted((e for e in H[c] if e[0][:7] == "SC TO-T" and abs(far(e)) <= 40 or e[0] == "PREM14A" and 0 <= far(e) <= 200), key=lambda e: (e[0] != "SC TO-T", e[0] != "PREM14A", e[1])); w = None
            for e in L[:3]:
                w = worth(c, e[1], e[2])
                if w is not None: break
            if w: R["v"].append([day, c, n, round(w / 1e6)])
        R["q"].append(q)
    # 한 해 뒤에도 보고서를 내고 있으면 무산됐거나, 일부만 팔았거나, 사는 쪽이었던 것이다
    V = [v for v in R["v"] if qkey(R["last"].get(str(v[1]), "1Q00")) < qkey(back(qof(v[0]), -4))]
    x = quarters("1Q18", done(8)); at = lambda q, lo: [v[3] for v in V if qof(v[0]) == q and v[3] >= lo]
    d["man"] = {"x": x, "v": {"10억 달러 넘는 인수": [len(at(q, 1000)) for q in x]}}
    d["mav"] = {"x": x, "v": {"인수 금액": [round(sum(at(q, 100)) / 1e3, 1) for q in x]}}
    if sum(d["man"]["v"]["10억 달러 넘는 인수"][-4:]) < 3: raise RuntimeError("인수 건수가 너무 적음")


# ---------- 전 회사 재무 값(XBRL 프레임) ----------
@functools.lru_cache(80)
def frame(tag, per):
    """미국 상장사 전부의 한 항목, 한 기간 값 {회사 번호: 값}"""
    try: j = json.loads(get("https://data.sec.gov/api/xbrl/frames/us-gaap/%s/USD/%s.json" % (tag, per), timeout=120))
    except urllib.error.HTTPError: return {}
    time.sleep(.12); return {str(e["cik"]): e["val"] for e in j["data"]}


def flow(tags, q):
    """석 달 동안의 값 {회사: 값}. 4분기는 연간에서 앞 세 분기를 뺀다"""
    one = lambda per: {c: v for t in reversed(tags) for c, v in frame(t, per).items()}          # 앞의 항목이 앞선다
    y = "CY20" + q[2:]; F = one(y + "Q" + q[0])
    if q[0] == "4":
        P = [one(y + "Q%d" % k) for k in (1, 2, 3)]
        for c, v in one(y).items():
            if c not in F and all(c in p for p in P): F[c] = v - sum(p[c] for p in P)
    return F


late = lambda: max((q for q in (done(50), done(105)) if q[0] != "4" or q == done(105)), key=qkey)          # 작은 회사까지 보고서를 다 낸 가장 최근 분기. 연간 보고서는 늦다


CASH = [["CashAndCashEquivalentsAtCarryingValue"], ["CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"], ["Cash"]]
BOTH = ["CashCashEquivalentsAndShortTermInvestments", "CashCashEquivalentsAndMarketableSecurities"]
NEAR = ["ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent", "DebtSecuritiesAvailableForSaleExcludingAccruedInterestCurrent", "AvailableForSaleSecuritiesCurrent",
        "OtherShortTermInvestments", "DebtSecuritiesHeldToMaturityExcludingAccruedInterestAfterAllowanceForCreditLossCurrent", "HeldToMaturitySecuritiesCurrent", "DebtSecuritiesHeldToMaturityAmortizedCostAfterAllowanceForCreditLossCurrent"]
FAR = ["LongTermInvestments", "MarketableSecuritiesNoncurrent", "AvailableForSaleSecuritiesDebtSecuritiesNoncurrent", "DebtSecuritiesAvailableForSaleExcludingAccruedInterestNoncurrent", "AvailableForSaleSecuritiesNoncurrent", "OtherLongTermInvestments"]


def cash(d, raw):
    """적자 바이오가 지금 가진 돈으로 몇 달을 버티는지. (현금 + 만기 짧은 채권 + 긴 채권) ÷ 그 분기 영업적자. 같은 돈이 여러 항목에 적히므로 묶음마다 가장 큰 값 하나만 쓴다"""
    R, B = raw.setdefault("cash", {}), bios(raw); last = late()
    for q in quarters("1Q18", last):
        if q in R and qkey(q) < qkey(back(last, 1)): continue          # 최근 두 분기는 늦게 낸 회사가 있어 다시 센다
        at = "CY20%sQ%sI" % (q[2:], q[0]); each(lambda t: frame(t, at), [t for g in CASH for t in g] + BOTH + NEAR + FAR)
        big = lambda T, c: max([frame(t, at).get(c, 0) for t in T] + [0]); op, ni = flow(["OperatingIncomeLoss"], q), flow(["NetIncomeLoss"], q); L, n, tot = [], 0, 0
        for c, kind in B.items():
            a = next((frame(t[0], at)[c] for t in CASH if c in frame(t[0], at)), None)
            o = op.get(c, ni.get(c))
            if not kind or a is None or o is None: continue
            n += 1; m = max(a + big(NEAR, c), big(BOTH, c)) + big(FAR, c); tot += m * (m < 3e9)          # 합계는 가진 돈이 30억 달러 아래인 곳만. 큰 회사가 들락거리면 출렁인다
            if -5e8 < o < -1e6 and m < 1e10: L.append(m / -o * 3)          # 분기 적자 100만~5억 달러, 가진 돈 100억 달러 아래. 어쩌다 적자가 난 큰 회사를 뺀다
        R[q] = [round(statistics.median(L), 1), round(100 * sum(e < 12 for e in L) / len(L), 1), round(100 * sum(e >= 24 for e in L) / len(L), 1), len(L), n, round(tot / 1e6)]
        if len(L) < 250: raise RuntimeError("적자 바이오가 너무 적음 %s %d" % (q, len(L)))
    x = quarters("1Q18", last); col = lambda i, k=1, nd=0: [round(R[q][i] / k, nd) if nd else round(R[q][i] / k) for q in x]
    d["runm"] = {"x": x, "v": {"버틸 수 있는 달": col(0, nd=1)}}
    d["runs"] = {"x": x, "v": {"1년치가 안 남은 회사": col(1), "2년치 넘게 남은 회사": col(2)}}
    d["runt"] = {"x": x, "v": {"중소 바이오가 쥔 돈": col(5, 1e3, 1)}}
    d["runn"] = {"x": x, "v": {"제약·바이오 회사": col(4)}}


# ---------- 연구비 ----------
def lump(S): return {q: v for q, v in quarter(S or {}, 0).items() if v}


def tidy(V, n):
    """회사가 스스로 쓴 연구비. 연구비 줄에 섞인 '밖에서 산 신약 후보 값' 과 실패한 신약의 장부 손실을 뺀다"""
    r = {**quarter(V[n + " 연구비"]), **load("raw/firm.json", {}).get("sec", {}).get(n, {}).get("d", {})}; out = lump(V.get(n + " 계약금"))          # 사업을 떼어내 작년 분기를 고쳐 낸 회사는 연간 − 세 분기가 어긋난다. 같은 날 낸 서류끼리 셈한 firm.py 값을 먼저 쓴다
    if n in ("머크", "존슨앤드존슨"): out = dict(collections.Counter(out) + collections.Counter(lump(V.get(n + " 산 약"))))          # 두 회사만 연구비 줄 안에 적는다
    for q, v in out.items():
        if q in r: r[q] -= v
    for q, v in lump(V.get(n + " 손상")).items():        # 손실이 어느 줄에 들어갔는지는 안 적혀 있다. 빼야 앞뒤 분기와 비슷해질 때만 뺀다
        w = [r[k] for i in (-2, -1, 1, 2) for k in [back(q, i)] if k in r]
        if v > 500 and q in r and w and abs(r[q] - v - statistics.median(w)) < abs(r[q] - statistics.median(w)): r[q] -= v
    return r


def deals(V, n):
    """회사와 신약 후보를 사는 데 쓴 돈. 네 회사는 '회사 인수' 와 '신약 후보 값' 을 따로 적고, 나머지는 신약 후보 값이 인수 대금에도 들어 있어 큰 쪽을 쓴다.
    브리스톨과 길리어드는 인수 대금 줄에 신약 후보 값까지 다 적는다. 비용으로 적은 분기와 돈을 낸 분기가 달라 큰 쪽을 쓰면 두 번 세므로 낸 돈만 쓴다"""
    S = V.get(n + " 인수") or {}; a, b = lump(S), collections.Counter(lump(V.get(n + " 산 약"))) + collections.Counter(lump(V.get(n + " 계약금")))
    if n in ("일라이릴리", "존슨앤드존슨", "애브비", "화이자"): return {q: a.get(q, 0) + b.get(q, 0) for q in a.keys() | b.keys()}
    for q in a:                                          # 인수 대금을 연간 보고서에만 적은 해: 앞 분기에 이미 센 신약 후보 값을 4분기에서 뺀다
        if q[0] == "4" and not any("%d|%dQ%s" % (k, k, q[2:]) in S for k in (1, 2, 3)): a[q] = max(0, a[q] - sum(b.get(back(q, i), 0) for i in (1, 2, 3)))
    if n in ("브리스톨", "길리어드"): b = {q: v for q, v in b.items() if q[2:] == "19"}          # 2019년 길리어드는 인수 대금을 연간 보고서에만 적었다
    return {q: max(a.get(q, 0), b.get(q, 0)) for q in a.keys() | b.keys()}


def spend(d, raw):
    V = xb(raw); T = {n: tidy(V, n) for n in BIG}
    show(d, "rd", T, "1Q18", 2, 1e3, jump=1.8)
    show(d, "cap", {n: quarter(V[n + " 투자"]) for n in BIG}, "1Q18", 2, 1e3, jump=6)
    x = d["rd"]["x"]; four = lambda D, q: sum(D.get(back(q, i), 0) for i in range(4))          # 최근 네 분기 합
    P = {n: deals(V, n) for n in BIG}; d["buy"] = {"x": x, "v": {n: [round(max(0, P[n].get(q, 0)) / 1e3, 2) for q in x] for n in sorted(BIG, key=lambda n: -sum(P[n].values()))}}
    U = {"연구개발": T, "회사·신약 후보 인수": P, "공장·설비": {n: quarter(V[n + " 투자"]) for n in BIG}, "배당": {n: lump(V.get(n + " 배당")) for n in BIG}, "자사주": {n: lump(V.get(n + " 자사주")) for n in BIG}}
    U["공장·설비"]["일라이릴리"].update({q: V["일라이릴리 투자"]["3|3Q18"] / 3 for q in ("1Q18", "2Q18", "3Q18")})          # 2018년은 아홉 달 합만 있어 합계에 쓰려고 셋으로 나눈다
    d["use"] = {"x": x[3:], "v": {w: [round(sum(four(S[n], q) for n in BIG) / 1e3, 1) for q in x[3:]] for w, S in U.items()}}
    if any(v < 5 for s in d["use"]["v"].values() for v in s[-4:]) or sum(d["buy"]["v"][n][-i] for n in BIG for i in (1, 2, 3, 4)) < 1: raise RuntimeError("제약사가 돈을 쓴 곳이 이상함 %s" % {w: s[-4:] for w, s in d["use"]["v"].items()})
    # 미국 상장 제약·바이오 전체. 큰 곳은 위의 값, 나머지는 프레임에서
    R, B = raw.setdefault("rest", {}), bios(raw); last = min(late(), x[-1], key=qkey); skip = {str(CO[n]) for n in BIG} | {"1800"}; A = {c: I.both_q(c, RND) for c in AI}          # 애보트는 의료기기·식품 회사. AI 신약 회사는 회사마다 따로 읽는다(갓 상장한 회사는 앞 세 분기가 없어 4분기 = 연간 − 아홉 달)
    for q in quarters("1Q18", last):
        if q in R and qkey(q) < qkey(back(last, 4)): continue          # 한 해 뒤 보고서의 작년 칸까지 채워지면 더 안 바뀐다
        F, N = flow(RND, q), [flow(RND, back(q, i)) for i in (1, -1, 4)]; L = []
        for c, v in F.items():
            if not B.get(c) or c in skip or not 0 < v < 3e9: continue
            w = max(p.get(c, 0) for p in N)              # 회사를 사며 한꺼번에 적은 연구비(인사이트 3Q26 12억 달러)와 천 배로 잘못 적은 값(다이아딕 1Q21)은 앞뒤 분기와 지난해 같은 분기 가운데 큰 값으로 바꾼다
            if w > 0 and v - w > 4e8 and v > 1.9 * w: print("튄 연구비", q, c, round(v / 1e6), "→", round(w / 1e6), flush=True); v = w
            L.append(v)
        ai = lambda by: round(sum(A[c].get(q, 0) for c, f in AI.items() if qkey(f) <= qkey(by)) / 1e6, 1)
        R[q] = [round(sum(L) / 1e6), len(L), ai(q), ai("3Q21")]
        if len(L) < 300: raise RuntimeError("연구비를 적은 회사가 너무 적음 %s" % q)
    y = quarters("1Q18", last); a, b, c = [sum(T[n][q] for n in BIG) for q in y], [R[q][0] for q in y], [R[q][2] for q in y]
    d["rdall"] = {"x": y, "v": {"큰 제약사 10곳": [round(e / 1e3, 1) for e in a], "나머지 상장사": [round(e / 1e3, 1) for e in b]}}
    w = y[y.index("1Q20"):]; d["aish"] = {"x": w, "v": {"AI 신약회사 몫": [round(100 * k / (i + j), 2) for i, j, k in list(zip(a, b, c))[-len(w):]],
                                       "21년까지 상장한 네 곳만": [round(100 * R[q][3] / (i + j), 2) if qkey(q) >= qkey("3Q21") else None for q, i, j in list(zip(y, a, b))[-len(w):]]}}          # 몫이 느는 까닭이 새로 상장한 회사 때문인지, 있던 회사가 더 써서인지 가른다
    # 신약 하나에 들어간 연구비: 최근 네 분기 연구비 ÷ 최근 네 분기 FDA 신약 승인 수 (승인 수는 update.py 가 만든 fda)
    F = d["fda"]; G = dict(zip(F["x"], next(iter(F["v"].values())))); t = {q: i + j for q, i, j in zip(y, a, b)}
    w = [q for q in y[3:] if q in G]; d["per"] = {"x": w, "v": {"신약 1개당 연구비": [round(four(t, q) / four(G, q) / 1e3, 2) for q in w]}}
    if qkey(w[-1]) < qkey(back(last, 1)): raise RuntimeError("FDA 승인 수가 %s 에서 멈춤" % w[-1])


# ---------- 임상 대행사 새 일감 ----------
def news(cik, since="2018-04"):
    """실적 발표 8-K [(접수일, 번호)]"""
    return [(day, acc) for _, day, _, acc, _, items in I.sec_docs(cik, ("8-K",)) if "2.02" in items and day >= since]


def ratio(t):
    """아이큐비아 발표문에서 그 분기의 신규 수주 ÷ 매출. 최근 1년치 비율과 환급 비용을 뺀 비율은 거른다"""
    L = [z for z in re.split(r"\. (?=[A-Z“\"])| • ", t) if "book-to-bill ratio" in z]
    L = [re.split(r"trailing-twelve|last.twelve", z)[0] if re.search(r"book-to-bill.*(?:trailing|last.twelve)", z) else z for z in L]
    L = [z for z in L if not re.search(r"twelve.month|year ended|[Ff]ull.year of|trailing", z) and "book-to-bill" in z]
    for p in (r"(\d\.\d+)x including", r"[Ii]ncluding reimbursed expenses[^\d]{0,60}?(\d\.\d+)", r"book-to-bill ratio[^\d]{0,60}(\d\.\d+)"):
        for z in L:
            m = re.search(p, z)
            if m: return float(m[1])


def cro(d, raw):
    R = raw.setdefault("cro", {"seen": [], "v": {"아이큐비아": {}, "메드페이스": {}, "포트리아": {}}}); V = R["v"]
    for day, acc in news(1478242):
        if acc in R["seen"]: continue
        q, v = back(qof(day), 1), ratio(full(1478242, acc)); R["seen"].append(acc)
        if v: V["아이큐비아"].setdefault(q, v)
    for day, acc in news(1965040):                       # 아이콘은 4Q25에 취소 세는 법을 바꿔 앞뒤를 견줄 수 없어 뺐다
        if acc in R["seen"]: continue
        q, m = back(qof(day), 1), re.search(r"[Bb]ook-to-bill ratio (?:for the quarter )?(?:of|was) (\d\.\d+)x", full(1965040, acc)); R["seen"].append(acc)
        if m: V["포트리아"].setdefault(q, float(m[1]))
    A = V["메드페이스"]
    for day, acc in news(1668397):
        if acc in R["seen"]: continue
        m = re.search(r"[Nn]et new business awards were \$([\d.,]+) million in the \w+ quarter(?:[^$]{0,140}from net new business awards of \$([\d.,]+) million)?", full(1668397, acc)); R["seen"].append(acc)
        if m: q = back(qof(day), 1); A[q] = num(m[1]); m[2] and A.setdefault(back(q, 4), num(m[2]))
    S = I.both_q(1668397, ["Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"])
    o = {"아이큐비아": V["아이큐비아"], "메드페이스": {q: v * 1e6 / S[q] for q, v in A.items() if S.get(q)}, "포트리아": V["포트리아"]}
    last = max((q for q in o["메드페이스"] if sum(q in s for s in o.values()) >= 2), key=qkey); x = quarters("2Q18", last)
    if qkey(last) < qkey(done(75)) or any(not .5 < v < 2.5 for s in o.values() for v in s.values()): raise RuntimeError("임상 대행사 수주 비율이 이상함 %s" % last)
    d["cro"] = {"x": x, "v": {n: [round(s[q], 2) if q in s else None for q in x] for n, s in o.items()}}


# ---------- 바이오의약품 공장이 사는 것 ----------
def make(d, raw):
    """다나허 바이오 부문(옛 싸이티바·폴) 매출. 항체약 공장이 계속 쓰는 소모품과 새로 들이는 장비로 나눠 적는다"""
    R = raw.setdefault("make", {"seen": [], "v": {"소모품": {}, "장비": {}}}); K = "revenuefromcontractwithcustomermeasurement"
    for form, day, rep, acc, *_ in I.sec_docs(313616, ("10-Q", "10-K")):
        if rep < "2022-12" or acc in R["seen"]: continue
        for g, a, b, m, v in facts(313616, acc, REV):
            for w, t in (("소모품", "recurring"), ("장비", "nonrecurring")):
                if span(a, b) and b > "2022" and m == {"biotechnology", "operatingsegments", K + t}: R["v"][w]["%d|%s" % (span(a, b), cal(b))] = round(v / 1e6, 1)
        R["seen"].append(acc)
    show(d, "make", {w: quarter(s) for w, s in R["v"].items()}, "1Q22", jump=4)


# ---------- 바이오 펀드 ----------
# 이름: (펀드 번호, 주식 종류 번호). XBI 는 모든 회사를 같은 비중으로 담아 중소형이 많고, IBB 는 덩치대로 담아 큰 회사가 많다. IHE 미국 제약사, IVV 미국 500대 기업
ETF = {"중소 바이오": ("S000010018", "C000027706"), "큰 바이오": ("S000004350", "C000012080"), "제약사": ("S000009417", "C000025771"), "미국 500대 기업": ("S000004310", "C000012040")}


def nport(path, cls):
    """보유 내역 보고서의 앞부분 → (기준일, 순자산, 달마다 수익률 셋, 달마다 새로 들어온 돈 − 나간 돈 셋). 돈은 백만 달러"""
    h = next(b for b in (head(path, n) for n in (120000, 1000000, 9000000)) if b"<invstOrSecs>" in b).split(b"<invstOrSecs>")[0].decode("utf-8", "replace")
    a = lambda t, k: float((re.search(r'\b%s="([^"]*)"' % k, t) or [0, "x"])[1])
    m = re.search(r'<monthlyTotReturn\b[^>]*"%s"[^>]*>' % cls, h)[0]; F = [re.search(r"<mon%dFlow\b[^>]*>" % i, h)[0] for i in (1, 2, 3)]
    return re.search(r"<repPdDate>([^<]+)", h)[1], float(re.search(r"<netAssets>([^<]+)", h)[1]) / 1e6, [a(m, "rtn%d" % i) for i in (1, 2, 3)], [round((a(t, "sales") + a(t, "reinvestment") - a(t, "redemption")) / 1e6, 1) for t in F]


def etf(d, raw):
    """펀드는 분기가 끝나고 두 달 안에 석 달치 수익률과 들고난 돈을 낸다. 고쳐 낸 보고서가 있으면 나중 것을 쓴다"""
    R = raw.setdefault("etf", {})
    for n, (s, c) in ETF.items():
        a, G = get("https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=%s&type=NPORT-P&dateb=&owner=include&count=100&output=atom" % s).decode("utf-8", "replace"), R.setdefault(n, {})
        for day, path in sorted(re.findall(r"<filing-date>([^<]+)</filing-date>[\s\S]*?<filing-href>[^<]*?/Archives/([^<]+)/[^/<]+</filing-href>", a)):
            if any(path in e for e in G.values()): continue
            e, w, r, f = nport(path + "/primary_doc.xml", c); q = cal(e)
            if q in G and G[q][0] > day: continue
            G[q] = [day, path, round(w, 1), r, f]
    q = quarters("3Q19", min((max(G, key=qkey) for G in R.values()), key=qkey))
    if qkey(q[-1]) < qkey(done(75)) or any(t not in G for G in R.values() for t in q): raise RuntimeError("펀드 보고서가 늦거나 빠짐 %s" % q[-1])
    for n in list(ETF)[:2]:          # 앞 분기 자산에 수익률과 들고난 돈을 더하면 이번 분기 자산이 되어야 한다
        for t in q[1:]:
            v = R[n][back(t)][2]
            for a, b in zip(R[n][t][3], R[n][t][4]): v = v * (1 + a / 100) + b
            if abs(v / R[n][t][2] - 1) > .03: raise RuntimeError("펀드 자산이 안 맞음 %s %s" % (n, t))
    def grew(G):
        v, o = 100., [100]
        for t in q:
            for a in G[t][3]: v *= 1 + a / 100
            o.append(round(v, 1))
        return o
    d["fund"] = {"x": ["2Q19"] + q, "v": {n: grew(R[n]) for n in ETF}}
    d["flow"] = {"x": q, "v": {"새로 들어온 돈": [round(sum(sum(R[n][t][4]) for n in list(ETF)[:2])) for t in q]}}


def reports(series):
    """펀드가 낸 보유 내역 보고서 [(접수일, 서류 자리)] 오래된 것부터"""
    a = get("https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=%s&type=NPORT-P&dateb=&owner=include&count=100&output=atom" % series).decode("utf-8", "replace")
    return sorted(re.findall(r"<filing-date>([^<]+)</filing-date>[\s\S]*?<filing-href>[^<]*?/Archives/([^<]+)/[^/<]+</filing-href>", a))


# 21년 말에 이미 상장해 있던 AI 신약 회사. 미국 회사는 작은 회사까지 다 담는 뱅가드 펀드(VTI)에, 캐나다 회사 앱셀레라는 바이오 펀드(IBB)에 들어 있다
AIPX = {"리커전": r"Recursion Pharma", "슈뢰딩거": r"Schr[oö]dinger", "앱사이": r"^Absci\b", "릴레이": r"^Relay Thera", "앱셀레라": r"AbCellera"}


def aistk(d, raw):
    """분기 말 주가 = 펀드가 가진 주식의 금액 ÷ 주식 수. 21년 말에 다섯 곳을 같은 돈씩 사서 그대로 들고 있었다고 보고 평균을 낸다. 상장 폐지되면 마지막 값에 멈춘다"""
    R, S = raw.setdefault("px", {}), raw.setdefault("pxf", {})          # 분기 → 회사별 주가, 읽은 서류 → 분기
    for s in ("S000002848", ETF["큰 바이오"][0]):
        for day_, path in reports(s):
            if day_ < "2022-01-15" or path in S: continue
            t = get(SEC + path + "/primary_doc.xml", timeout=240).decode("utf-8", "replace"); q = cal(re.search(r"<repPdDate>([^<]+)", t)[1]); R.setdefault(q, {})
            for e in re.findall(r"<invstOrSec>(.*?)</invstOrSec>", t, re.S):
                n = re.search(r"<name>([^<]*)", e)[1]; k = next((k for k, w in AIPX.items() if re.search(w, n, re.I)), None)
                if not k or "<assetCat>EC<" not in e: continue
                b, v = (float(re.search(r"<%s>([^<]*)" % g, e)[1]) for g in ("balance", "valUSD")); p = round(v / b, 3)
                if k in R[q] and abs(R[q][k] / p - 1) > .02: raise RuntimeError("두 펀드의 주가가 다름 %s %s %s %s" % (q, k, R[q][k], p))
                R[q][k] = p
            S[path] = q
    x = quarters("4Q21", max((q for q in R if list(S.values()).count(q) > 1), key=qkey)); V = {}          # 두 펀드가 다 보고한 분기까지만
    if qkey(x[-1]) < qkey(done(75)): raise RuntimeError("펀드 보고서가 늦음 %s" % x[-1])
    for k in AIPX:
        w = [R[q].get(k) for q in x]
        if any(e is None for e in w[:-1]) and any(e is not None and None in w[:i] for i, e in enumerate(w)): raise RuntimeError("주가가 중간에 빔 %s %s" % (k, w))
        for i in range(1, len(w)):
            if w[i] is None: w[i] = w[i - 1]
            if not .2 < w[i] / w[i - 1] < 5: raise RuntimeError("주식을 나누거나 합친 듯함 %s %s %s → %s" % (k, x[i], w[i - 1], w[i]))
        V[k] = [round(100 * e / w[0], 1) for e in w]
    F = dict(zip(d["fund"]["x"], d["fund"]["v"]["중소 바이오"])); G = dict(zip(d["fund"]["x"], d["fund"]["v"]["큰 바이오"]))
    d["aistk"] = {"x": x, "v": {"AI 신약 회사": [round(statistics.mean(v[i] for v in V.values()), 1) for i in range(len(x))], **{n: [round(100 * f[q] / f[x[0]], 1) if q in f else None for q in x] for n, f in (("중소 바이오", F), ("큰 바이오", G))}}, "c": {k: v[-1] for k, v in V.items()}}


def lay(d, raw):
    """미국에 상장했거나 했던 제약·바이오 회사가 낸 수시 공시(8-K) 가운데 2.05(구조조정 비용)를 분기마다 회사 수로 센다. 회사마다 목록을 한 장씩 읽으므로(1200곳, 2~3분) 새 분기가 끝났을 때만 돈다"""
    R, last = raw.setdefault("lay", {}), done(6)
    need = [q for q in quarters("1Q18", last) if q not in R]
    if need:
        a = ends(need[0])[0].isoformat(); B = [int(c) for c, k in bios(raw).items() if k]

        def one(c):
            j = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % c)); P = [j["filings"]["recent"]] + [json.loads(get("https://data.sec.gov/submissions/" + f["name"])) for f in j["filings"]["files"] if f["filingTo"] >= a]
            return {qof(r["filingDate"][i]) for r in P for i in range(len(r["form"])) if r["form"][i] == "8-K" and "2.05" in (r["items"][i] or "") and r["filingDate"][i] >= a}
        L = each(one, B)
        for q in need: R[q] = [sum(q in s for s in L), len(B)]
        print("구조조정", {q: R[q][0] for q in need}, "회사", len(B), flush=True)
    x = quarters("1Q18", last); d["lay"] = {"x": x, "v": {"구조조정을 알린 회사": [R[q][0] for q in x]}}


def move(t):
    """'매출이 39% 늘었고, 판매량 53% 증가, 값 15% 하락 …' 문장 → (전체, 판매량, 값). 세 몫(판매량, 값, 환율)을 더해 전체와 맞는지 본다"""
    t = re.sub(r"\. The (?:revenue )?(?:increase|decrease)(?: in revenue)? was ", ", ", t); t = re.sub(r",? and an? (?:increase|decrease) of \d+% when excluding [^.,]*", "", t)          # 옛 발표문은 까닭을 다음 문장에 적었다
    m = re.search(r"worldwide revenue was \$[\d.]+ billion ?, an? (increase|decrease) of (\d+)%(.{0,700}?)(?:\. (?:\d+ )?[A-Z(]|\.? \|)", t)
    if not m: return None
    all_, P, sign = int(m[2]) * (1 if m[1] == "increase" else -1), {}, 1
    L = re.split(r"(\d+)%", re.sub(r"\bQ\d 20\d\d|\b20\d\d", " ", m[3]))
    for i in range(1, len(L), 2):
        before, after = L[i - 1], re.split(r",|\band an?\b|\band$", L[i + 1])[0]          # 숫자 바로 앞 낱말(increases of)이나 뒤 낱말(decrease due to)에 방향이 있다
        w = re.findall(r"increase|decrease|higher|lower|unfavorable|favorable", after); b = re.findall(r"increases? of|decreases? of|increases?|decreases?", before)
        if b and b[-1].endswith("of"): sign = 1 if b[-1].startswith("in") else -1
        g = (1 if w[0] in ("increase", "higher", "favorable") else -1) if w else sign
        k = "양" if "volume" in after else "값" if "price" in after else "환율" if "exchange" in after else None
        if k is None: return None
        P[k] = g * int(L[i])
    return (all_, P.get("양", 0), P.get("값", 0), P.get("환율", 0)) if "양" in P and abs(sum(P.values()) - all_) <= max(3, .08 * abs(all_)) else None


def lly(d, raw):
    """일라이릴리는 분기마다 매출이 왜 변했는지를 판매량, 실제로 받은 값, 환율로 나눠 적는다"""
    R, c = raw.setdefault("lly", {}), CO["일라이릴리"]; j = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % c)); P = [j["filings"]["recent"]]
    if any(q not in R for q in quarters("1Q18", "4Q21")): P += [json.loads(get("https://data.sec.gov/submissions/" + f["name"])) for f in j["filings"]["files"] if f["filingTo"] >= "2018-04-01"]
    for r in P:
        for i in range(len(r["form"])):
            f, q = r["filingDate"][i], back(qof(r["filingDate"][i]), 1)
            if r["form"][i] != "8-K" or "2.02" not in (r["items"][i] or "") or f < "2018-04-01" or q in R: continue
            v = move(full(c, r["accessionNumber"][i]).replace(" percent", "%"))
            if v: R[q] = list(v)
    x = quarters("1Q18", max(R, key=qkey)); miss = [q for q in x if q not in R]
    if miss or qkey(x[-1]) < qkey(done(50)): raise RuntimeError("일라이릴리 발표문을 못 읽음 %s %s" % (miss, x[-1]))
    d["lly"] = {"x": x, "v": {"판매량": [R[q][1] for q in x], "약값": [R[q][2] for q in x]}}


JOBS = [pill, spend, stk, ma, cash, cro, make, etf, aistk, lay, lly]
