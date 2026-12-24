"""Bio Samurai 추가 자료: 의료 AI, 진단, 병원, 그리고 AI 가 바이오를 정말 바꾸는지 보는 신호

aidev  미국 FDA 가 허가한 AI 의료기기: 쓰임새, 회사 나라, AI 비중, 심사 기간 (openFDA)
aiuse  최근 2주 안에 일에 AI 를 쓴 미국 사업체 비율: 전체, 병·의원, 요양시설, 전문 서비스 (미국 인구조사국 BTOS)
ffr    하트플로가 병원에 해 준 AI 심장 혈관 분석 건수 (10-Q, 10-K)
hosp   수술 로봇 다빈치(인튜이티브)와 AI 뇌파 장비(세리벨)를 쓰는 병원 (8-K 실적 발표문)
blood  혈액 암 검사 건수: 나테라, 가던트, 그레일 (8-K 실적 발표문)
medco  AI 로 진단하는 회사 매출 (어닝사무라이 자료, 래드넷은 미국 증권거래위원회 XBRL)
talk   실적 발표문에서 AI 를 사업으로 말한 헬스케어 회사 비율 (8-K 실적 발표문)
kit    의료 영상 AI, 유전체·세포 AI, AI 연구 비서 내려받기 (PyPI, ClickHouse 공개 창고)
repo   깃허브에 새로 올라온 유전자 분석·의료 영상·신약 발굴 프로그램 수 (GitHub 검색)
mjob   미국 채용 공고 지수: 의사, 의료 사무, 과학 연구직 (인디드 하이어링랩)
cell   공개된 유전자 활동 실험 묶음, 그 가운데 세포 하나하나를 잰 것 (미국 국립보건원 GEO)"""
import collections, concurrent.futures, csv, datetime, io, json, os, re, statistics, sys, time, urllib.parse, xml.etree.ElementTree as E, zipfile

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


# ---------- 일터의 AI 사용 (미국 인구조사국 BTOS, 2주마다) ----------
BT = "https://www.census.gov/hfp/btos/downloads/"
USE = {"전체 업종": ("National", "National Estimates", None, ""), "병·의원": ("Subsector", "Subsector Estimates", "Subsector", "621"), "요양시설": ("Subsector", "Subsector Estimates", "Subsector", "623"),
       "전문 서비스(법률·회계·연구)": ("Subsector", "Subsector Estimates", "Subsector", "541")}


def xlsx(b, only):
    """엑셀 파일에서 only 에 든 시트만 {이름: 줄들}. 표준 라이브러리만 쓴다"""
    N, z = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}", zipfile.ZipFile(io.BytesIO(b)); ss, out = [], {}
    if "xl/sharedStrings.xml" in z.namelist(): ss = ["".join(t.text or "" for t in e.iter(N + "t")) for e in E.fromstring(z.read("xl/sharedStrings.xml")).iter(N + "si")]
    rel = {r.get("Id"): r.get("Target") for r in E.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    for s in E.fromstring(z.read("xl/workbook.xml")).iter(N + "sheet"):
        if s.get("name") not in only: continue
        p, rows = rel[s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")].lstrip("/"), []
        with z.open(p if p.startswith("xl/") else "xl/" + p) as f:
            for _, e in E.iterparse(f):
                if e.tag != N + "row": continue
                r = {}
                for c in e.iter(N + "c"):
                    k = 0
                    for h in re.match(r"[A-Z]+", c.get("r")).group(): k = k * 26 + ord(h) - 64
                    v, t = c.find(N + "v"), c.get("t")
                    r[k - 1] = "".join(a.text or "" for a in c.iter(N + "t")) if t == "inlineStr" else None if v is None else ss[int(v.text)] if t == "s" else v.text
                rows.append(r); e.clear()
        w = max((max(r, default=0) for r in rows), default=0) + 1; out[s.get("name")] = [[r.get(k) for k in range(w)] for r in rows]
    return out


def yes(rows, key, code):
    """'지난 2주 동안 AI 를 썼다' 줄을 {조사 회차: %}. S(표본이 적어 감춤)와 점(안 물음)은 버린다"""
    h, o = rows[0], {}; q, a = h.index("Question"), h.index("Answer")
    for r in rows[1:]:
        t = str(r[q] or "")
        if r[a] == "Yes" and (not key or str(r[h.index(key)]) == code) and t.startswith("In the last two weeks") and ("in any of its business functions" in t or "in producing goods or services" in t):
            o.update({c: float(v[:-1]) for c, v in zip(h, r) if re.fullmatch(r"20\d{4}", str(c)) and re.fullmatch(r"[\d.]+%", str(v))})
    return o


def aiuse(d, raw):
    """2025년 11월부터 질문이 '물건·서비스를 만들 때'에서 '회사 일 어디서든'으로 넓어져 앞뒤를 이으면 안 된다 → cut"""
    R = raw.setdefault("btos", {})
    if "day" not in R:                                   # 옛 질문 자료는 더 안 바뀐다
        B = xlsx(get(BT + "AI%20Core%20Questions.xlsx", timeout=240), {v[1] for v in USE.values()} | {"Collection and Reference Dates"})
        R["old"] = {n: yes(B[s], k, c) for n, (_, s, k, c) in USE.items()}; R["day"] = days(B["Collection and Reference Dates"])
    new = {}
    for f in ("National", "Subsector"):
        B = xlsx(get(BT + f + ".xlsx", timeout=240), {"Response Estimates", "Collection and Reference Dates"}); R["day"].update(days(B["Collection and Reference Dates"]))
        new.update({n: yes(B["Response Estimates"], k, c) for n, (g, _, k, c) in USE.items() if g == f})
    S = {n: collections.defaultdict(list) for n in USE}
    for n in USE:
        for c, v in {**R["old"][n], **new[n]}.items():
            if c in R["day"]: S[n][qof(R["day"][c])].append(v)
    x = quarters("4Q23", done(20)); v = {n: [round(sum(s[q]) / len(s[q]), 1) if len(s[q]) > 1 else None for q in x] for n, s in S.items()}      # 3Q23 은 회차가 하나뿐
    for n in USE: check(n, v[n], 1)
    d["aiuse"] = {"x": x, "v": v, "cut": ["4Q25"]}


def days(rows):
    """{조사 회차: 조사가 끝난 날}. 옛 파일은 글자 날짜, 새 파일은 엑셀 날짜 번호"""
    H = [str(c or "").strip().lower() for c in rows[0]]; c, e, o = H.index("smpdt"), H.index("col end"), {}
    for r in rows[1:]:
        if re.fullmatch(r"20\d{4}", str(r[c])) and r[e]:
            o[r[c]] = str(datetime.date(1899, 12, 30) + datetime.timedelta(int(r[e]))) if r[e].isdigit() else str(datetime.datetime.strptime(r[e].strip(), "%m/%d/%Y").date())
    return o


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


def davinci(T):
    t, o = " ".join(T), {}
    m = re.search(r"grew its (?:da Vinci [Ss]urgical [Ss]ystem )?installed base to ([\d,]+) systems as of (\w+ \d+, 20\d\d)[^.]*? compared with ([\d,]+) as of", t)
    if m: o["대"], o["전"] = num(m[1]), num(m[3])
    m = re.search(r"(?:placed|shipped) ([\d,]+) da Vinci [Ss]urgical [Ss]ystems", t)
    if m: o["새"] = num(m[1])
    m = re.search(r"[Dd]a Vinci procedures (grew|increased|decreased|declined) (?:approximately |nearly |about )?(\d+)%", t)
    if m: o["술"] = int(m[2]) * (-1 if m[1] in ("decreased", "declined") else 1)
    return o


def hosp(d, raw):
    R = raw.setdefault("hosp", {}); s = collections.defaultdict(dict)
    for day, o in news(1035267, R.setdefault("ISRG", {}), davinci):
        q = told(day)
        if "대" in o: s["대"][q] = o["대"]; s["대"].setdefault(back(q, 4), o["전"])
        for k in ("새", "술"):
            if k in o: s[k][q] = o[k]
    x = quarters("1Q18", max(s["새"], key=qkey)); v = {n: [s[k].get(q) for q in x] for k, n in (("새", "새로 놓은 로봇"), ("대", "깔려 있는 로봇"), ("술", "로봇 수술 건수 YoY"))}
    check("다빈치", v["새로 놓은 로봇"], 100, len(x)); check("다빈치 설치", v["깔려 있는 로봇"], 4000, len(x)); check("다빈치 수술", v["로봇 수술 건수 YoY"], -30, len(x))
    e = {}
    for day, o in news(1861107, R.setdefault("CBLL", {}), lambda T: [num(m) for m in re.findall(r"with ([\d,]+) total active accounts", " ".join(T))[:1]]):
        if o: e[told(day)] = o[0]
    y = quarters("3Q24", max(e, key=qkey)); w = [e.get(q) for q in y]; check("세리벨", w, 400, len(y))
    for q in (x[-1], y[-1]):
        if qkey(q) < qkey(done(60)): raise RuntimeError("새 분기 발표문을 못 읽음: %s" % q)
    d["robot"], d["eeg"] = {"x": x, "v": v}, {"x": y, "v": {"세리벨 AI 뇌파 장비를 쓰는 병원": w}}


# ---------- AI 심장 혈관 분석 건수 ----------
def ffr(d, raw):
    """하트플로는 의사가 분석을 하나 받을 때마다 돈을 받는다. 10-Q, 10-K 에 분기별 유료 분석 건수 표가 있다"""
    R, s = raw.setdefault("ffr", {}), {}
    for t in I.sec_docs(1464521, ("10-Q", "10-K")):
        if t[3] in R: continue
        x = I.flat(get("https://www.sec.gov/Archives/edgar/data/1464521/%s/%s" % (t[3].replace("-", ""), t[4]), timeout=180))
        m = re.search(r"((?:Q\d 20\d\d\s+){4,})Revenue cases\s+((?:[\d,]{5,}\s+){4,})", x + " "); R[t[3]] = [t[1], {}]
        if m:
            q, v = re.findall(r"Q(\d) 20(\d\d)", m[1]), m[2].split()
            if len(q) != len(v): raise RuntimeError("하트플로 표가 바뀜")
            R[t[3]][1] = {"%sQ%s" % k: num(e) for k, e in zip(q, v)}
    for day, o in sorted(R.values(), key=lambda e: e[0]): s.update(o)
    x = quarters(min(s, key=qkey), max(s, key=qkey)); v = [s.get(q) for q in x]; check("하트플로", v, 15000, len(x), 12)
    if qkey(x[-1]) < qkey(done(60)): raise RuntimeError("새 분기 보고서를 못 읽음")
    d["ffr"] = {"x": x, "v": {"AI 심장 혈관 분석": v}}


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
    late = [(t, int(c)) for g in G.values() for t, c in g.items() if "all" not in R.setdefault(t, {}) or not any(told(e[0]) == new and e[1][0] > 9 for k, e in R[t].items() if k != "all")]      # 새 분기를 아직 못 받은 회사만 본다
    with concurrent.futures.ThreadPoolExecutor(3) as ex: list(ex.map(lambda e: news(e[1], R[e[0]], talkpick), late))
    for t in R:
        for k, e in R[t].items():
            if k == "all" or e[1][0] < 10: continue       # 재무제표가 없는 예고 발표는 뺀다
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


# ---------- 내려받기 ----------
KIT = {"의료 영상 AI": "monai nnunetv2 nnunet totalsegmentator", "유전체·세포 AI": "scvi-tools cellpose alphagenome enformer-pytorch borzoi-pytorch evo2 scgpt", "AI 연구 비서": "paper-qa tooluniverse biomni biomcp-python edison-client futurehouse-client"}


def kit(d, raw):
    """하루 내려받은 횟수를 묶음마다 더해, 분기 한가운데 날의 값을 쓴다. 자동 검사가 하루 이틀 몰아 받은 것에 안 흔들린다"""
    lst = lambda s: ", ".join("'%s'" % p for p in s.split()); N = list(KIT)
    sql = ("SELECT k, toString(toStartOfQuarter(date)) q, quantileExact(0.5)(c), count() FROM (SELECT multiIf(project IN (%s), 0, project IN (%s), 1, 2) k, date, sum(count) c FROM pypi.pypi_downloads_per_day_by_version_by_installer_by_type "
           "WHERE project IN (%s) AND date >= '2021-01-01' AND installer NOT IN ('bandersnatch', 'z3c.pypimirror', 'Artifactory', 'devpi') GROUP BY k, date) GROUP BY k, q ORDER BY k, q FORMAT JSONCompact" % (lst(KIT[N[0]]), lst(KIT[N[1]]), lst(" ".join(KIT.values()))))
    s = {n: {} for n in KIT}
    for k, q, c, n in json.loads(get("https://sql-clickhouse.clickhouse.com/?user=demo&query=" + urllib.parse.quote(sql), timeout=240))["data"]:
        if int(n) > 80: s[N[int(k)]][qof(q)] = int(c)    # 날짜가 빈 분기는 뺀다
    x = quarters("1Q21", done(3)); v = {n: [e.get(q) for q in x] for n, e in s.items()}
    for n in v: check(n, v[n], 500)
    d["kit"] = {"x": x, "v": v}


# ---------- 깃허브에 새로 올라온 프로그램 ----------
TOPIC = {"유전자 자료 분석": "bioinformatics", "의료 영상": "medical-imaging", "신약 발굴": "drug-discovery"}


def repo(d, raw):
    """주제표를 단 공개 저장소를 만든 날로 센다. 끝난 분기는 한 번만 세어 raw 에 둔다. 토큰 없이는 1분에 10번까지라 천천히 묻는다"""
    R, x = raw.setdefault("repo", {}), quarters("1Q18", done(3))
    for n, t in TOPIC.items():
        P = R.setdefault(n, {})
        for q in x:
            if q in P: continue
            j = json.loads(get("https://api.github.com/search/repositories?per_page=1&q=" + urllib.parse.quote("topic:%s created:%s..%s" % (t, *ends(q))), timeout=60)); time.sleep(7)
            if j.get("incomplete_results"): raise RuntimeError("깃허브가 덜 센 답을 줌")
            P[q] = j["total_count"]
    v = {n: [R[n][q] for q in x] for n in TOPIC}; check("깃허브", v["유전자 자료 분석"], 300); d["repo"] = {"x": x, "v": v}


# ---------- 채용 ----------
MJ = {"의사": "Physicians & Surgeons", "의료 사무(접수·보험 청구)": "Medical Information", "과학 연구직": "Scientific Research & Development"}


def mjob(d, raw):
    G, s = "https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/master/US/", {n: collections.defaultdict(list) for n in (*MJ, "전체 직종")}; w = {v: k for k, v in MJ.items()}
    f = lambda u: csv.DictReader(io.StringIO(get(G + u, timeout=180).decode("utf-8-sig")))
    for r in f("job_postings_by_sector_US.csv"):
        if r["variable"] == "total postings" and r["display_name"] in w: s[w[r["display_name"]]][qof(r["date"])].append(float(r["indeed_job_postings_index"]))
    for r in f("aggregate_job_postings_US.csv"):
        if r["variable"] == "total postings" and r["indeed_job_postings_index_SA"]: s["전체 직종"][qof(r["date"])].append(float(r["indeed_job_postings_index_SA"]))
    x = quarters("1Q20", done(3)); v = {n: [round(sum(e[q]) / len(e[q]), 1) if len(e[q]) > 50 else None for q in x] for n, e in s.items()}
    for n in v: check(n, v[n], 20, len(x))
    d["mjob"] = {"x": x, "v": v}


# ---------- 공개된 유전자 활동 실험 ----------
def cell(d, raw):
    R, x = raw.setdefault("geo", {}), quarters("1Q18", done(5)); T = {"전체": "gse[ETYP]", "세포 하나하나를 잰 실험": 'gse[ETYP] AND "single cell"[All Fields]'}
    for n, w in T.items():
        P = R.setdefault(n, {})
        for q in x:
            if q in P and q not in x[-2:]: continue      # 공개한 날로 세므로 지난 분기는 거의 안 바뀐다
            a, b = (e.strftime("%Y/%m/%d") for e in ends(q))
            P[q] = int(json.loads(get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode({"db": "gds", "retmode": "json", "rettype": "count", "term": '%s AND ("%s"[PDAT] : "%s"[PDAT])' % (w, a, b)}), timeout=90))["esearchresult"]["count"]); time.sleep(.4)
    v = {n: [R[n][q] for q in x] for n in T}; check("GEO", v["전체"], 3000); check("GEO 단일세포", v["세포 하나하나를 잰 실험"], 500); d["cell"] = {"x": x, "v": v}


JOBS = [aidev, aiuse, ffr, hosp, blood, medco, talk, kit, repo, mjob, cell]
