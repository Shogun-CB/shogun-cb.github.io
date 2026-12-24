"""의료 AI 와 진단: AI 의료기기 허가, 병원이 AI 에 맡긴 분석, 피로 하는 암 검사, 실적 발표문 속 AI

aidev  미국 FDA 가 허가한 AI 의료기기: 쓰임새, 회사 나라, AI 비중, 심사 기간 (openFDA)
cases  병원이 AI 에 맡긴 분석 건수: 하트플로 심장 혈관, 소피아 제네틱스 유전자 (10-Q, 6-K, 20-F)
blood  피로 하는 암 검사 건수: 나테라, 가던트, 그레일 (8-K 실적 발표문)
medco  AI 로 진단하는 회사 매출 (어닝사무라이 자료, 래드넷은 미국 증권거래위원회 XBRL)
talk   실적 발표문에서 AI 를 사업으로 말한 헬스케어 회사 비율 (8-K 실적 발표문)"""
import collections, concurrent.futures, datetime, json, re, statistics, time

from kit import *

def check(n, v, lo, tail=4, need=None):
    """맨 끝 tail 개 분기가 비었거나 lo 보다 작으면 실패로 남긴다"""
    if len(v) < (need or tail) or any(e is None or e < lo for e in v[-tail:]): raise RuntimeError("%s 값이 비었거나 너무 작음: %s" % (n, v[-tail:]))


num = lambda s: int(s.replace(",", ""))


# ---------- AI 의료기기 (openFDA) ----------
# FDA 가 내는 AI 의료기기 목록은 이 기계에서 받을 수 없어, 제품 분류표에서 AI 전용 분류를 골라 센다
#   설명에 인공지능·머신러닝이 있거나, AI 판독·선별·예측 소프트웨어만 담는 규정 번호이거나, 이름이 '컴퓨터 도움 발견·진단'인 분류. 새 분류가 생기면 저절로 들어온다
#   CT·MRI·초음파 기계나 옛 영상 소프트웨어(LLZ)에 들어 있는 AI 는 안 잡힌다. FDA 목록의 절반쯤이다
AIT = re.compile(r"artificial intelligence|machine learning", re.I)
AIN = re.compile(r"computer[- ](aided|assisted) (detection|diagnos)", re.I)
AIR = set("892.2060 892.2070 892.2080 892.2085 892.2090 876.1520 876.1540 864.3750 864.3755 886.1100 878.1830 878.1840 880.6316 874.4775 872.1770 892.1171 892.2052 892.8200 892.8500 870.2215".split())
IMG = "892.2050"                                         # 의료 영상 처리 소프트웨어 규정
EU = set("AT BE BG CH CY CZ DE DK EE ES FI FR GB GR HR HU IE IS IT LT LU LV MT NL NO PL PT RO SE SI SK".split())
KIND = ["영상 분석·측정", "급한 환자 알림", "암·골절 찾기", "방사선 치료 계획", "영상 밖(심장 신호·내시경·눈 등)"]
LAND = ["미국", "유럽", "이스라엘", "한국", "중국", "그 밖"]


def ofda(ep, s):
    out = []
    while True:
        j = json.loads(get("https://api.fda.gov/device/%s.json?limit=1000&skip=%d&search=%s" % (ep, len(out), s), timeout=180)); out += j["results"]
        if len(out) >= j["meta"]["results"]["total"] or not j["results"]: return out


def aidev(d, raw):
    C = {c["product_code"]: c for c in ofda("classification", "_exists_:product_code")}
    A = {k for k, c in C.items() if AIT.search(c["device_name"] + " " + (c.get("definition") or "")) or c.get("regulation_number") in AIR or AIN.search(c["device_name"])}
    old = {k for k, c in C.items() if c.get("regulation_number") == IMG and k not in A and k != "PGY"}          # AI 표시가 없는 영상 소프트웨어 (PGY 는 화면 장치)
    if len(A) < 40 or "QIH" not in A or "LLZ" not in old: raise RuntimeError("제품 분류표가 이상함")
    pick = lambda S: ofda("510k", "product_code:(%s)+AND+decision_date:[2018-01-01+TO+2099-12-31]" % "+".join('"%s"' % c for c in sorted(S)))

    def kind(c):
        r, n = C[c].get("regulation_number") or "", C[c]["device_name"].lower()
        if C[c].get("medical_specialty_description") != "Radiology": return KIND[4]
        return KIND[1] if r == "892.2080" else KIND[3] if c == "QKB" else KIND[2] if r in ("892.2060", "892.2070", "892.2090") or "detection" in n else KIND[0]
    R, x = pick(A), quarters("1Q18", done(20))
    K, L, T, S = [collections.defaultdict(collections.Counter) for _ in range(4)]; day = collections.defaultdict(list)
    for r in R:
        q, c, o = qof(r["decision_date"]), r["product_code"], r.get("country_code") or ""
        T["ai"][q] += 1; K[kind(c)][q] += 1; S["ai"][q] += C[c].get("regulation_number") == IMG
        L[{"US": "미국", "IL": "이스라엘", "KR": "한국", "CN": "중국"}.get(o, "유럽" if o in EU else "그 밖")][q] += 1
        if r["k_number"][0] == "K" and r.get("date_received"): day[q].append((datetime.date.fromisoformat(r["decision_date"]) - datetime.date.fromisoformat(r["date_received"])).days)
    for r in pick(old): S["old"][qof(r["decision_date"])] += 1
    N = raw.setdefault("k510", {})                       # 분기마다 {전체 허가 수, AI 아닌 기기의 심사 기간 한가운데 값}. 두 분기가 지나면 다시 안 받는다
    for q in x:
        if q in N and q not in x[-2:]: continue
        a, b = ends(q); P = ofda("510k", "decision_date:[%s+TO+%s]" % (a, b)); time.sleep(.3)
        w = [(datetime.date.fromisoformat(r["decision_date"]) - datetime.date.fromisoformat(r["date_received"])).days for r in P if r["product_code"] not in A and r["k_number"][0] == "K" and r.get("date_received")]
        N[q] = [len(P), statistics.median(w)]
    t = [T["ai"][q] for q in x]; check("AI 의료기기", t, 20); check("전체 의료기기", [N[q][0] for q in x], 500, len(x))
    d["aidev"] = {"x": x, "v": {"전체": t, **{k: [K[k][q] for q in x] for k in KIND}}}
    d["aictry"] = {"x": x, "v": {k: [L[k][q] for q in x] for k in LAND}}
    d["aishr"] = {"x": x, "v": {"새 영상 소프트웨어 가운데 AI": [round(100 * S["ai"][q] / (S["ai"][q] + S["old"][q]), 1) for q in x], "새 의료기기 전체 가운데 AI": [round(100 * T["ai"][q] / N[q][0], 1) for q in x]}}
    x = x[x.index("1Q20"):]                              # 그 전에는 AI 기기가 분기 10건이 안 돼 한가운데 값이 튄다
    d["aiday"] = {"x": x, "v": {"AI 의료기기": [statistics.median(day[q]) for q in x], "다른 의료기기": [N[q][1] for q in x]}}


# ---------- 실적 발표문 ----------
def news(cik, R, pick, since="2018-04-01"):
    """실적 발표 8-K(항목 2.02)마다 붙임 글을 pick 에 넘겨 결과만 raw 에 둔다 → [(접수일, 결과)]"""
    j = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % cik)); P = [j["filings"]["recent"]]
    if "all" not in R: P += [json.loads(get("https://data.sec.gov/submissions/" + f["name"])) for f in j["filings"]["files"] if f["filingTo"] >= since]
    for r in P:
        for i, f in enumerate(r["form"]):
            a, day = r["accessionNumber"][i], r["filingDate"][i]
            if f != "8-K" or "2.02" not in r["items"][i] or day < since or a in R: continue
            b = get("https://www.sec.gov/Archives/edgar/data/%d/%s/%s.txt" % (cik, a.replace("-", ""), a), timeout=180).decode("utf-8", "replace")
            R[a] = [day, pick([I.flat(e) for e in re.findall(r"<DOCUMENT>\s*<TYPE>EX-99.*?</DOCUMENT>", b, re.S)])]; time.sleep(.12)
    R["all"] = 1
    return sorted((e for k, e in R.items() if k != "all"), key=lambda e: e[0])


def told(day): return back(qof(day))                     # 실적은 다음 분기에 발표한다: 발표한 날이 든 분기의 앞 분기


NTH = {"first": 1, "second": 2, "third": 3, "fourth": 4}


def natera(T):
    o = {}
    for m in re.finditer(r"([\d,]+) oncology tests(?:, including [^.;]{0,90}?,)?(?: were processed)? in the (first|second|third|fourth) quarter of 20(\d\d)(?:, compared to approximately ([\d,]+))?", " ".join(T)):
        q = "%dQ%s" % (NTH[m[2]], m[3]); o.setdefault(q, num(m[1]))
        if m[4]: o.setdefault(back(q, 4), num(m[4]))
    return {"암": o}


def guardant(T):
    t, o = " ".join(T), {}
    for n, p in (("암", r"([\d,]{4,}) (?:tests to clinical customers|(?:oncology )?clinical tests|oncology tests)"), ("실드", r"([\d,]{4,}) Shield\S{0,2} (?:screening )?tests")):
        m = re.search(p, t)
        if m: o[n] = num(m[1])
    return o


def grail(T):
    t, G = " ".join(T).replace("®", "").replace("™", ""), r"Galleri\s*"
    y = re.search(r"[Ss]old [Mm]ore [Tt]han ([\d,]+) %s[Tt]ests in 20\d\d" % G, t)
    m = re.search(r"more than ([\d,]+) %stests (?:completed|sold) in the \w+ quarter" % G, t) or re.search(r"(?:Q\d %sTests? (?:Sold|Volume)|%stest volume for the (?:\w+ )?quarter) (?:[Gg]rew|[Ii]ncreased)[^.]*?[Mm]ore [Tt]han ([\d,]+)" % (G, G), t)
    return {"해": num(y[1])} if y else {"갤러리": num(m[1])} if m else {}


def blood(d, raw):
    R = raw.setdefault("blood", {}); s = collections.defaultdict(dict)
    for day, o in news(1604821, R.setdefault("NTRA", {}), natera):
        for q, v in o.get("암", {}).items(): s["나테라 (암 재발 감시)"][q] = v
    for day, o in news(1576280, R.setdefault("GH", {}), guardant):
        for k, n in (("암", "가던트 (암 유전자)"), ("실드", "가던트 실드 (대장암 선별)")):
            if k in o: s[n][told(day)] = o[k]
    g = s["그레일 갤러리 (여러 암 선별)"]
    for day, o in news(1699031, R.setdefault("GRAL", {}), grail):
        q = told(day)
        if "갤러리" in o: g[q] = o["갤러리"]
        elif "해" in o and q[0] == "4" and all(back(q, k) in g for k in (1, 2, 3)): g[q] = o["해"] - sum(g[back(q, k)] for k in (1, 2, 3))       # 4분기는 연간에서 앞 세 분기를 뺀다
    x = quarters("1Q22", min((max(v, key=qkey) for v in s.values()), key=qkey)); v = {n: [s[n].get(q) for q in x] for n in ("나테라 (암 재발 감시)", "가던트 (암 유전자)", "가던트 실드 (대장암 선별)", "그레일 갤러리 (여러 암 선별)")}
    for n in v: check(n, v[n], 20000)
    if qkey(x[-1]) < qkey(done(60)): raise RuntimeError("새 분기 발표문을 못 읽음: %s" % x[-1])
    d["blood"] = {"x": x, "v": v}


# ---------- 병원이 AI 에 맡긴 분석 건수 ----------
def cases(d, raw):
    """하트플로(심장 CT 를 받아 막힌 혈관을 계산)와 소피아 제네틱스(유전자 검사 자료를 읽음). 둘 다 한 건마다 돈을 받아 보고서에 분기 건수를 적는다"""
    arc = "https://www.sec.gov/Archives/edgar/data/%d/%s/%s"; H, h = raw.setdefault("ffr", {}), {}
    for t in I.sec_docs(1464521, ("10-Q", "10-K")):
        if t[3] in H: continue
        x = I.flat(get(arc % (1464521, t[3].replace("-", ""), t[4]), timeout=180)); m = re.search(r"((?:Q\d 20\d\d\s+){4,})Revenue cases\s+((?:[\d,]{5,}\s+){4,})", x + " ")
        q, v = (re.findall(r"Q(\d) 20(\d\d)", m[1]), m[2].split()) if m else ([], [])
        if len(q) != len(v): raise RuntimeError("하트플로 표가 바뀜")
        H[t[3]] = [t[1], {"%sQ%s" % k: num(e) for k, e in zip(q, v)}]
    for day, o in sorted(H.values(), key=lambda e: e[0]): h.update(o)
    G, Q, C, Y = raw.setdefault("soph", {}), {}, {}, {}      # 분기, 아홉 달 누적, 연간. 4분기는 연간에서 아홉 달을 뺀다
    for t in I.sec_docs(1840706, ("6-K", "20-F")):
        if t[3] in G or t[1] < "2021-08" or t[0] == "6-K" and t[1][5:7] not in ("04", "05", "07", "08", "09", "10", "11"): continue          # 실적을 내는 달의 6-K 만 본다
        if t[0] == "20-F": x = I.flat(get(arc % (1840706, t[3].replace("-", ""), t[4]), timeout=240))
        else: x = " ".join(I.flat(e) for e in re.findall(r"<DOCUMENT>\s*<TYPE>EX-99.*?</DOCUMENT>", get(arc % (1840706, t[3].replace("-", ""), t[3] + ".txt"), timeout=240).decode("utf-8", "replace"), re.S))
        G[t[3]] = [t[1], [[m[1][0].lower(), m[2], m[3].split(), [num(e) for e in m[4].split()]] for m in re.finditer(
            r"(Three months|Year) ended (March|June|September|December) \d+,?(?: (?:Six|Nine) months ended \w+ \d+,?)? ((?:20\d\d ){2,4})(?:SOPHiA )?(?:DDM\S? )?Platform analysis volume\*? ((?:[\d,]{6,} ){2,4})", x + " ", re.I)]]; time.sleep(.12)
    for day, L in sorted(G.values(), key=lambda e: e[0]):
        for k, m, y, v in L:
            for i, (a, e) in enumerate(zip(y, v)):
                if k == "y": Y[a[2:]] = e
                elif i < 2: Q["%dQ%s" % (("March", "June", "September").index(m.capitalize()) + 1, a[2:])] = e
                elif m.capitalize() == "September": C[a[2:]] = e
    Q.update({"4Q" + a: v - C[a] for a, v in Y.items() if a in C})
    x = quarters("1Q21", max(h, key=qkey)); v = {"하트플로 (심장 혈관)": [h.get(q) for q in x], "소피아 제네틱스 (유전자)": [Q.get(q) for q in x]}
    check("하트플로", v["하트플로 (심장 혈관)"], 15000, 12); check("소피아", v["소피아 제네틱스 (유전자)"], 50000, len(x))
    if qkey(x[-1]) < qkey(done(60)): raise RuntimeError("새 분기 보고서를 못 읽음")
    d["cases"] = {"x": x, "v": v}


# ---------- AI 로 진단하는 회사 매출 ----------
AICO = {"IRTC": "아이리듬 (AI 심전도)", "HTFL": "하트플로 (AI 심장 혈관)", "CBLL": "세리벨 (AI 뇌파)"}


def medco(d, raw):
    st, s = json.loads(get(ES + "financials.json", timeout=240))["stocks"], {}
    for t, n in AICO.items(): s[n] = {p["label"]: round(p["rev"] / 1e6, 1) for p in st[t]["points"] if re.fullmatch(r"\dQ\d\d", p["label"]) and qkey(p["label"]) >= qkey("1Q18") and p.get("rev") is not None}
    s["래드넷 AI 부문 (영상 판독)"] = {q: round(v / 1e6, 1) for q, v in I.xseg(790526, {"AI": "digitalhealth"}, raw.setdefault("rdnt", {})).get("AI", {}).items() if qkey(q) >= qkey("1Q24")}      # 23년 분기는 회사 안에서 판 것까지 든 옛 기준뿐이다
    x = quarters("1Q18", done(55)); v = {n: [e.get(q) for q in x] for n, e in s.items()}
    for n in v: check(n, v[n], 5)
    d["medco"] = {"x": x, "v": v}


# ---------- 실적 발표문 속 AI ----------
# 2026년에 상장돼 있는 미국 대형·중형 헬스케어 회사. 회사 코드=미국 증권거래위원회 번호
TALK = {"제약·바이오": "LLY=59478 PFE=78003 MRK=310158 JNJ=200406 ABBV=1551152 BMY=14272 AMGN=318154 GILD=882095 REGN=872589 VRTX=875320 BIIB=875045 MRNA=1682852 ZTS=1555280 VTRS=1792044 INCY=879169 NBIX=914475 ALNY=1178670 UTHR=1082554 "
                     "JAZZ=1232524 EXEL=939767 IONS=874015 BMRN=1048477 HALO=1159036 ELAN=1739104 OGN=1821825",
        "의료기기·진단·장비": "MDT=1613103 ABT=1800 TMO=97745 DHR=313616 SYK=310764 BSX=885725 ISRG=1035267 EW=1099800 BDX=10795 BAX=10456 GEHC=1932393 ILMN=1110803 DXCM=1093557 IDXX=874716 A=1090872 WAT=1000697 RMD=943819 PODD=1145197 "
                      "ALGN=1097149 ZBH=1136869 RVTY=31791 MTD=1037646 STE=1757898 TFX=96943 XRAY=818479",
        "병원·보험·서비스": "UNH=731766 HCA=860730 CVS=64803 CI=1739940 ELV=1156039 HUM=49071 CNC=1071739 LH=920148 DGX=1022079 MCK=927653 COR=1140859 CAH=721371 IQV=1478242 CRL=1100682 DVA=927066 THC=70318 UHS=352915 EHC=785161 VEEV=1393052 "
                      "MOH=1179929 MEDP=1668397 ACHC=1520697 CHE=19584 ENSG=1125376"}
AIW = re.compile(r"\bartificial intelligence\b|\bmachine[- ]learning\b|\bdeep[- ]learning\b|\blarge language models?\b|\bsuper ?intelligence\b|\bA\.I\.|\bGenAI\b|\bAI\b", re.I)
# 법으로 붙이는 위험 문구(쉼표·세미콜론으로 이어진 목록)에 나온 AI 는 사업 이야기가 아니다
BOIL = re.compile(r"risk|uncertaint|exacerbat|forward[- ]looking|cyber|adversarial|could cause|differ materially|malfeasance|breach|inability|infring|ability to|\bfail|\(\d{1,2}\)|\([ivx]{1,4}\)|privacy|introduced by competitors", re.I)
NOTAI = re.compile(r"avian influenza|aromatase|insemination", re.I)
FIN = 4                                                  # 재무 낱말이 이보다 많아야 실적 발표문으로 본다 (예고 발표는 0~3, 실적 발표문은 6 이상)


def talkpick(T):
    """붙임 가운데 재무제표가 든 실적 발표문 하나를 골라 [재무 낱말 수, 사업으로 말한 횟수, 위험 문구에 나온 횟수]"""
    fin = lambda t: len(re.findall(r"net (?:income|loss|earnings|revenue)|per (?:diluted )?share|cash equivalents", t, re.I))
    t = max(T, key=fin, default=""); n = [0, 0]
    for m in AIW.finditer(t):
        c = t[max(0, m.start() - 260):m.end() + 160]
        if m[0].lower() == "ai" and m[0] != "AI" or NOTAI.search(c): continue
        n[bool(BOIL.search(c)) or c.count(";") >= 2] += 1
    return [fin(t), *n]


def talk(d, raw):
    R, G = raw.setdefault("talk", {}), {g: dict(e.split("=") for e in s.split()) for g, s in TALK.items()}; new = done(12); B = {}
    late = [(t, int(c)) for g in G.values() for t, c in g.items() if "all" not in R.setdefault(t, {}) or not any(told(e[0]) == new and e[1][0] > FIN for k, e in R[t].items() if k != "all")]      # 새 분기를 아직 못 받은 회사만 본다
    with concurrent.futures.ThreadPoolExecutor(3) as ex: list(ex.map(lambda e: news(e[1], R[e[0]], talkpick), late))
    for t in R:
        for k, e in R[t].items():
            if k == "all" or e[1][0] <= FIN: continue     # 재무제표가 없는 예고 발표는 뺀다
            q = told(e[0])
            if (t, q) not in B or e[1][0] > B[t, q][0]: B[t, q] = e[1]
    x = quarters("1Q18", new); have = lambda q: sum((t, q) in B for g in G.values() for t in g)
    while have(x[-1]) < .93 * have(x[-2]): x.pop()        # 발표가 덜 끝난 분기는 뺀다
    if qkey(x[-1]) < qkey(done(85)): raise RuntimeError("새 분기 발표문이 모자람")
    P = {g: {q: [B[t, q] for t in G[g] if (t, q) in B] for q in x} for g in G}
    if any(len(e) < 18 for g in P.values() for e in g.values()): raise RuntimeError("발표문을 못 읽은 회사가 많음")
    pc = lambda L, f: round(100 * sum(map(f, L)) / len(L), 1); a = P["제약·바이오"]
    d["talk"] = {"x": x, "v": {g: [pc(P[g][q], lambda e: e[1] > 0) for q in x] for g in G}, "n": {g: [len(P[g][q]) for q in x] for g in G}}
    d["talk2"] = {"x": x, "v": {"사업으로 말한 제약사": [sum(e[1] > 0 for e in a[q]) for q in x], "위험 문구에만 넣은 제약사": [sum(e[1] == 0 < e[2] for e in a[q]) for q in x], "말하지 않은 제약사": [sum(e[1] + e[2] == 0 for e in a[q]) for q in x]}}


JOBS = [aidev, cases, blood, medco, talk]
