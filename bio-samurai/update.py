"""Bio Samurai 자료 갱신. GitHub Actions(.github/workflows/bio-samurai.yml)가 돌린다.

co    회사 매출·영업이익 (어닝사무라이 자료: 미국 공시, 중국·홍콩·한국 공시)
comap 회사 지도: 단계 x 지역으로 나눈 회사 100여 곳의 최근 매출 YoY, 단계마다 한가운데 값과 1년에 버는 돈, 영업이익률 (어닝사무라이 자료)
seg   사업부 매출 (미국 증권거래위원회 XBRL)
rpo   수주잔고 (미국 증권거래위원회 XBRL)
nhp   실험용 원숭이 미국 수입, 분기 (미국 인구조사국 통관 파일, HS 010611)
fd    바이오 사모 투자금 (미국 증권거래위원회 Form D)
ct    새로 등록된 제약사 신약 임상, 단계별·나라별 (미국 국립보건원 ClinicalTrials.gov)
pipe  AI 로 찾은 약의 임상 일정과 승인 (ClinicalTrials.gov, openFDA)
fda   FDA 신약 승인, 합성의약품과 바이오의약품 (openFDA)
ai    AI 신약 논문(PubMed)과 단백질 AI 모델 다운로드(PyPI, ClickHouse 공개 창고)
나머지 자료는 묶음별 파일에 있다. 공용 부품은 kit.py
firm.py   제약사·진단·국내·중국 회사 실적, 약별 매출, 연구개발비, 수주잔고
trial.py  약 종류·병별 새 임상, 임상 기간과 중단
trade.py  미국 의약품 수입과 관세, 제약 공장, AI 를 쓰는 회사 비중, 채용 공고
medai.py  AI 의료기기 허가, AI 진단 회사, 혈액 암 검사
사용: python3 update.py [co comap ... firm trial ...]   (없으면 전부. 자료 이름이나 묶음 이름). 한 곳이 실패하거나 숫자가 크게 줄어들면 그 자료만 전 값을 두고 실패로 남긴다
받아 둔 옛 분기는 raw/묶음이름.json
"""
import collections, concurrent.futures, csv, datetime, io, json, os, re, statistics, sys, time, urllib.error, urllib.parse, zipfile, zlib

from kit import *
import firm, medai, trade, trial


# ---------- 회사 실적 ----------
US = {"TWST": "트위스트", "CRL": "찰스리버", "MEDP": "메드페이스", "IQV": "아이큐비아", "ICLR": "아이콘", "ILMN": "일루미나", "TXG": "10x지노믹스",
      "TMO": "써모피셔", "DHR": "다나허", "A": "애질런트", "RVTY": "레비티", "BRKR": "브루커", "RGEN": "레플리젠", "TECH": "바이오테크네",
      "RXRX": "리커전", "SDGR": "슈뢰딩거", "ABCL": "앱셀레라", "TEM": "템퍼스", "CERT": "서타라", "DNA": "깅코", "NTRA": "나테라", "GH": "가던트"}
CN = {"hk:03759": "파마론", "hk:06127": "자오옌"}                    # 분기, 위안
HF = {"hk:02269": "우시바이오", "hk:02228": "엑스탈파이"}          # 반기, 위안
# 사업을 떼어낸 뒤 앞 해 숫자를 고쳐 낸 회사. 고친 연간에서 안 고친 9개월을 빼면 4분기가 엉뚱해지고, 기준이 다른 분기끼리는 YoY 가 안 맞는다
#   다나허: 2023년 9월 물·품질 사업(베랄토), 레비티: 2023년 3월 식품·응용 사업. 22년부터 같은 기준
CUT = {"다나허": ["1Q22"], "레비티": ["1Q22"]}      # 기준이 바뀐 첫 분기
OLD = {"다나허", "레비티"}                           # 바뀌기 전 숫자는 아예 뺀다
# 앞 해 숫자를 고쳐 낸 회사는 어닝사무라이 4분기가 '고친 연간 - 고치기 전 9개월'로 계산돼 틀린다. 같은 기준끼리 뺀 값. 매출, 영업이익(천 USD)
FIX = {"ICLR": {"4Q23": (2040603, 243533), "4Q24": (2061867, 330399), "4Q25": (2112517, 207847)}, "RGEN": {"4Q23": (166621, 9873)}, "A": {"3Q18": (1294000, 244000)}}
# 사업을 판 뒤 앞 해 분기를 고쳐 낸 회사(서타라 26년 5월 규제 문서, 깅코 26년 4월 생물보안). 화면에는 그때 발표한 숫자를 두고, 고친 숫자는 이듬해 YoY 를 셀 때만 쓴다
ORIG = {"CERT": {"2Q25": (104570, 9552), "3Q25": (104616, 3005), "4Q25": (103648, 836)}, "DNA": {"1Q25": (48318, -88968), "2Q25": (49604, -65541), "3Q25": (38837, -90017), "4Q25": (33396, -70752)}}


def co(d, raw):
    out = {}
    st = json.loads(get(ES + "financials.json", timeout=180))["stocks"]
    for t, n in US.items():
        P = {p["label"]: p for p in st[t]["points"] if re.fullmatch(r"\dQ\d\d", p["label"]) and qkey(p["label"]) >= qkey("1Q18")}
        for q, (r, o) in FIX.get(t, {}).items(): P[q].update(rev=r * 1e3, opi=o * 1e3)
        base = {}
        for q, (r, o) in ORIG.get(t, {}).items():
            # 4분기는 원자료가 고친 연간으로 다시 계산되면 기준이 섞인다. 그때는 이듬해 YoY 를 비운다
            base[q] = P[q]["rev"] / 1e6 if q[0] != "4" or abs(P[q]["rev"] / r / 1e3 - 1) < .005 else 0; P[q].update(rev=r * 1e3, opi=o * 1e3)
        out[n] = {"r": {q: p["rev"] / 1e6 for q, p in P.items() if p.get("rev") is not None}, "o": {q: p["opi"] / 1e6 for q, p in P.items() if p.get("opi") is not None}, "b": base}
    em = json.loads(get(ES + "financials_hk_em.json", timeout=180)); em = em.get("stocks", em)
    for t, n in {**CN, **HF}.items():
        lab = (lambda e: cal(e)) if t in CN else (lambda e: ("1H" if e[5:7] == "06" else "2H") + e[2:4])
        P = [p for p in em[t]["points"] if p["end"] >= "2018-03-31"]
        if t == "hk:02269":                              # 이 회사는 누적으로만 와서 반기로 되돌린다
            P = halves(em[t]["cum"])
        out[n] = {"r": {lab(p["end"]): p["rev"] / 1e6 for p in P if p.get("rev") is not None}, "o": {lab(p["end"]): p["opi"] / 1e6 for p in P if p.get("opi") is not None}}
    kr = json.loads(get(ES + "financials_kr.json", timeout=120)); kr = kr.get("stocks", kr)
    P = [p for p in kr["kr:207940"]["points"] if qkey(p["label"]) >= qkey("1Q18")]
    out["삼성바이오로직스"] = {"r": {p["label"]: p["rev"] / 1e8 for p in P if p.get("rev") is not None}, "o": {p["label"]: p["opi"] / 1e8 for p in P if p.get("opi") is not None}}
    for n, e in out.items():
        era = lambda q: sum(qkey(q) >= qkey(c) for c in CUT.get(n, [])) if n in CUT else 0
        for k in ("r", "o"): e[k] = {q: v for q, v in e[k].items() if not (n in OLD and not era(q))}
        ago = lambda q: "%s%02d" % (q[:2], int(q[2:]) - 1)
        b = {**e["r"], **e.pop("b", {})}
        e["y"] = {q: round(100 * (v / b[ago(q)] - 1), 3) for q, v in e["r"].items() if b.get(ago(q), 0) > 0 and era(q) == era(ago(q))}       # 화면에서 정수로 반올림하니 여기서는 소수 셋째 자리까지 둔다
        for k in ("r", "o"): e[k] = {q: round(v, 1 if n in US.values() else None) for q, v in e[k].items()}
    if len(out["트위스트"]["r"]) < 30 or len(out["파마론"]["r"]) < 30: raise RuntimeError("분기 수가 모자람")
    d["co"] = out


# 회사 지도(comap): [단계, 미국·유럽, 한국, 중국·일본]. 회사는 '어닝사무라이 코드=화면 이름'. 더하려면 여기에 넣으면 된다
MAP = [("AI 신약", "us:RXRX=리커전|us:SDGR=슈뢰딩거|us:ABCL=앱셀레라|us:CERT=서타라", "", "hk:02228=엑스탈파이|hk:03696=인실리코|jp:4587=펩티드림"),
       ("실험 도구", "us:TMO=써모피셔|us:DHR=다나허|us:A=애질런트|us:MTD=메틀러토레도|us:WAT=워터스|us:ILMN=일루미나|us:AVTR=아반토|us:RVTY=레비티|us:BRKR=브루커|us:TECH=바이오테크네|us:RGEN=레플리젠|us:TWST=트위스트|"
        "us:TXG=10x지노믹스|us:DNA=깅코|eu:SRT3=사토리우스|eu:MRK=머크 KGaA|us:QGEN=퀴아젠", "kr:038290=마크로젠|kr:092040=아미코젠", "hk:01548=젠스크립트"),
       ("비임상 대행", "us:CRL=찰스리버", "", "hk:03759=파마론|hk:06127=자오옌|jp:2395=신닛폰과학"),
       ("임상 대행", "us:IQV=아이큐비아|us:ICLR=아이콘|us:MEDP=메드페이스|us:FTRE=포트리아", "", "hk:03347=타이거메드"),
       ("생산", "eu:LONN=론자|eu:BANB=바켐|us:WST=웨스트|us:STVN=스테바나토", "kr:207940=삼성바이오로직스|kr:237690=에스티팜", "hk:02359=우시앱텍|hk:02269=우시바이오|hk:02268=우시XDC|hk:06821=아심켐"),
       ("제약사", "us:LLY=일라이릴리|us:JNJ=존슨앤드존슨|eu:ROP=로슈|us:ABBV=애브비|us:MRK=머크|us:PFE=화이자|us:AZN=아스트라제네카|us:NVS=노바티스|us:SNY=사노피|us:BMY=브리스톨|us:NVO=노보노디스크|us:GSK=GSK|us:AMGN=암젠|us:GILD=길리어드|"
        "us:REGN=리제네론|us:VRTX=버텍스|us:BIIB=바이오젠|us:MRNA=모더나|us:ALNY=알닐람|us:TEVA=테바",
        "kr:068270=셀트리온|kr:000100=유한양행|kr:128940=한미약품|kr:069620=대웅제약|kr:326030=SK바이오팜|kr:302440=SK바이오사이언스|kr:196170=알테오젠|kr:141080=리가켐바이오|kr:298380=에이비엘바이오",
        "hk:01276=헝루이제약|us:ONC=비원메디슨|hk:01093=CSPC|hk:01801=이노벤트|hk:03692=한소제약|hk:01177=시노바이오팜|hk:09926=아케소|jp:4502=다케다|jp:4568=다이이치산쿄|jp:4519=주가이|jp:4503=아스텔라스|jp:4578=오쓰카|jp:4523=에자이"),
       ("유통", "us:MCK=맥케슨|us:COR=센코라|us:CAH=카디널헬스|us:CVS=CVS", "", ""),
       ("진단·환자 자료", "us:TEM=템퍼스|us:NTRA=나테라|us:GH=가던트|us:GRAL=그레일|us:CDNA=케어디엑스|us:MYGN=미리어드|us:VCYT=베라사이트|us:ADPT=어댑티브", "kr:137310=에스디바이오센서|kr:099190=아이센스", "")]


def comap(d, raw):
    """단계와 지역으로 나눈 회사 지도. 회사마다 가장 최근 분기(반기에 한 번 내는 회사는 반기) 매출 YoY"""
    S = lambda n: (lambda j: j.get("stocks", j))(json.loads(get(ES + n, timeout=240)))
    F = {"us": S("financials.json"), "intl": S("financials_intl.json"), "kr": S("financials_kr.json"), "eu": S("financials_eu.json"), "hk": S("financials_hk_em.json")}
    FX = json.loads(get(ES + "fx_q.json", timeout=240))["rates"]          # 달러당 그 나라 돈, 분기 평균
    own = load("raw/firm.json", {}); H, B = own.get("asia", {}).get("h", {}), firm.book(own) if own.get("sec") else {}

    def mine(n):
        """firm.py 가 공시에서 직접 센 값이 있으면 그것을 쓴다. 사업을 떼어낸 분기가 바로잡혀 있고, 중국 회사 이익은 투자로 번 돈을 뺀 본업 이익이다"""
        e = H.get(n) or B.get(n)
        if not e: return None
        k = 1e8 if e["u"] == "KRW" else 1e6; day = (lambda q: "20" + q[2:] + ("-06-30" if q[0] == "1" else "-12-31")) if n in H else lambda q: ends(q)[1].isoformat()
        return [{"end": day(q), "rev": v * k, "opi": None if e["o"].get(q) is None else e["o"][q] * k, "y": e["y"].get(q)} for q, v in sorted(e["r"].items(), key=lambda a: day(a[0])) if v is not None], e["u"]

    def points(code):
        """여러 자료 가운데 가장 최근까지, 가장 길게 있는 것 → (분기들, 통화). 홍콩 공시는 위안"""
        m, t = code.split(":"); L = [F["us"].get(t)] if m == "us" else [F.get(m, {}).get(code)]; out = []
        for e in filter(None, L + [F["intl"].get(code)]):
            c = e.get("cur") or "CNY"
            if e.get("freq") != "A": out.append((sorted((p for p in e.get("points", []) if p.get("rev") is not None and p.get("end")), key=lambda p: p["end"]), c))
            out.append(([p for p in halves(e.get("cum") or {}) if p.get("rev") is not None], c))
        return max((o for o in out if o[0]), key=lambda o: (o[0][-1]["end"], len(o[0])), default=([], ""))
    usd = lambda v, end, c: v / (1 if c == "USD" else FX[c].get(end[:4] + "-%02d" % ((int(end[5:7]) + 2) // 3 * 3)) or list(FX[c].values())[-1])
    D, out, gone, day, G, W, K = d.get("co", {}), [], [], datetime.date.fromisoformat, {}, {}, {}
    for g, *R in MAP:
        row = []
        for s in R:
            cell = []
            for code, n in (w.split("=") for w in s.split("|") if w):
                P, c = mine(n) or points(code); z = P[-1] if P else None
                if not z or (TODAY - day(z["end"])).days > 280: gone.append(n); continue
                near = lambda k: next((p for p in P if abs((day(z["end"]) - day(p["end"])).days - k) <= 12), None)
                E = [day(p["end"]) for p in P[-5:]]; old, half = near(365), all((b - a).days > 150 for a, b in zip(E, E[1:]))          # 반기에 한 번 내는 회사
                q = cal(z["end"]); q = ("1H" if q[0] in "12" else "2H") + q[2:] if half else q
                y = z.get("y") if "y" in z else D.get(n, {}).get("y", {}).get(q) if not half else None          # 사업을 떼어낸 회사는 기준을 맞춘 값으로
                if y is None: y = 100 * (z["rev"] / old["rev"] - 1) if old and old["rev"] > 0 else None
                if y is not None: cell.append([n, q, round(y, 1)])
                w = W.setdefault(g, [0, 0, 0, 0]); T = P[-2 if half else -4:]; r = sum(usd(p["rev"], p["end"], c) for p in T); w[0] += 1; w[1] += r / 1e9          # 최근 1년 매출, 영업이익 (십억 달러)
                if all(p.get("opi") is not None for p in T): w[2] += r / 1e9; w[3] += sum(usd(p["opi"], p["end"], c) for p in T) / 1e9
                n4 = 2 if half else 4; J = [(cal(P[i]["end"]), P[i - n4 + 1:i + 1]) for i in range(n4 - 1, len(P))]          # 분기마다 '그때까지 1년' 매출과 영업이익
                K.setdefault(g, []).append({k: (sum(usd(p["rev"], p["end"], c) for p in L), sum(usd(p["opi"], p["end"], c) for p in L)) for k, L in J if all(p.get("opi") is not None for p in L)})
                if not half:                             # 분기마다 내는 회사는 단계별 YoY 에도 넣는다
                    A = {cal(p["end"]): p["rev"] for p in P}; Y = {cal(p["end"]): p["y"] for p in P if p.get("y") is not None} or D.get(n, {}).get("y") or {k: 100 * (v / A[a] - 1) for k, v in A.items() for a in [k[:2] + "%02d" % (int(k[2:]) - 1)] if A.get(a, 0) > 0}
                    for k, v in Y.items(): G.setdefault(g, {}).setdefault(k, []).append(v)
            row.append(cell)
        out.append([g, *row])
    if gone: print("회사 지도에서 빠진 곳", gone, flush=True)
    if sum(len(c) for r in out for c in r[1:]) < 80: raise RuntimeError("회사 지도에 회사가 너무 적음: %s" % gone)
    d["map"] = out
    d["pool"] = [[g, n, round(r, 2), round(100 * o / m, 1) if m > r / 3 else None] for g, (n, r, m, o) in W.items()]          # [단계, 회사 수, 최근 1년 매출, 영업이익률]. 이익률은 영업이익을 밝힌 회사끼리
    # 단계별 매출 YoY: 회사들의 YoY 를 줄 세운 한가운데 값. 큰 합병 한 번에 흔들리지 않는다. 회사 셋 이상, 가장 많을 때의 60% 이상이 발표한 분기만
    x = quarters("1Q19", max((q for q in G["제약사"] if len(G["제약사"][q]) > 9), key=qkey)); top = {g: max(map(len, e.values())) for g, e in G.items()}
    d["stage"] = {"x": x, "v": {g: [round(statistics.median(e[q]), 1) if len(e.get(q, [])) >= max(3, .6 * top[g]) else None for q in x] for g, e in G.items() if g not in ("유통", "AI 신약")}, "n": top}
    # 단계별 영업이익률: 회사들의 최근 1년 영업이익 합 ÷ 매출 합. 반기에 한 번 내는 회사는 다음 발표까지 앞의 값을 쓴다
    def marg(L, q):
        z = [v for v in (next((e[k] for k in (q, back(q), back(q, 2)) if k in e), None) for e in L) if v]
        return round(100 * sum(o for _, o in z) / sum(r for r, _ in z), 1) if len(z) >= max(3, min(12, .6 * len(L))) else None
    d["marg"] = {"x": x, "v": {g: [marg(L, q) for q in x] for g, L in K.items() if g not in ("AI 신약", "진단·환자 자료")}}          # 두 단계는 새로 상장한 회사가 낄 때마다 크게 튄다


def halves(C):
    """{시작/끝: {营业额, 经营溢利}} 1월부터의 누적 → 반기"""
    H = {k[11:]: v for k, v in C.items() if k[5:10] == "01-01" and k[:4] == k[11:15] and k[16:] in ("06-30", "12-31")}
    P, w = [], {"rev": "营业额", "opi": "经营溢利"}
    for e, v in sorted(H.items()):
        if e < "2018": continue
        h = H.get(e[:4] + "-06-30") if e[5:7] == "12" else {}
        if h is None: continue
        f = lambda k: None if v.get(k) is None or (h and h.get(k) is None) else v[k] - h.get(k, 0)
        P.append({"end": e, **{a: f(k) for a, k in w.items()}})
    return P


# ---------- 사업부 매출 ----------
SEG = {"트위스트": (1581280, {"유전자": "syntheticgenes", "올리고": "oligopools", "라이브러리": "dnalibraries|dnaandbiopharmalibraries|biopharmalibraries", "항체": "antibodydiscovery|biopharma|antibodydiscoveryservices",
                             "NGS": "ngstools|ngsapplications|nextgenerationsequencingapplications", "DNA 합성·단백질": "dnasynthesisandproteinsolutions|dnasynthesisproteinsolutions"}),
       "찰스리버": (1100682, {"안전성 시험": "discoveryandsafetyassessment", "실험동물": "researchmodelsandservices", "생산 지원": "manufacturingsupport|manufacturing"}),
       "템퍼스": (1717115, {"진단": "genomic|genomics|diagnostics", "데이터": "dataandservices|dataandapplications"})}


def seg(d, raw):
    R, out = raw.setdefault("seg", {}), {}
    for n, (cik, want) in SEG.items():
        s = I.xseg(cik, want, R.setdefault(n, {}))
        if n == "트위스트": s = I.xseg(cik, want, {k: [day, twist(day, o)] for k, (day, o) in R[n].items()})
        a = max(R[n], key=lambda k: R[n][k][0]); last = {max(v, key=qkey) for v in s.values() if v}
        if not R[n][a][1] or len(last) > 1: del R[n][a]; raise RuntimeError(n + " 최근 보고서에서 사업부 줄을 못 찾음")       # 부문 이름을 바꾸면 SEG 를 고친다
        gaps(s, R[n]); out[n] = {k: {q: round(v / 1e6, 1) for q, v in sorted(e.items(), key=lambda e: qkey(e[0]))} for k, e in s.items()}
    d["seg"] = out


def gaps(s, R):
    """석 달 숫자를 안 낸 분기를 누적끼리 빼서 채운다. 1Q = 상반기 - 2Q, 4Q = 연간 - 9개월(템퍼스는 24년 6월에 상장해 23년 1Q·4Q 가 따로 없다)"""
    V = collections.defaultdict(dict)
    for day, o in sorted(R.values()):
        for k, a, b, v in o: V[k][a, b] = v
    n = lambda a, b: (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days
    for k, e in V.items():
        for (a, b), v in e.items():
            for (c, d), w in e.items():
                q = cal(b) if a == c and 80 < n(d, b) < 100 else cal(str(datetime.date.fromisoformat(c) - datetime.timedelta(days=1))) if b == d and 80 < n(a, c) < 100 else None
                if q and k in s and qkey(q) >= qkey("1Q18") and q not in s[k]: s[k][q] = v - w


def twist(day, o):
    """2025년 10월부터 유전자·올리고·라이브러리·항체를 한 사업부로 묶어 낸다(이름표는 옛 항체 것을 그대로 씀). 그 전도 넷을 더해 같은 기준으로"""
    out, s = [e for e in o if e[0] in ("NGS", "DNA 합성·단백질")], collections.defaultdict(dict)
    for k, a, b, v in o:
        if k not in ("NGS", "DNA 합성·단백질"): s[a, b][k] = v
    new = day >= "2025-12"
    return out + [["DNA 합성·단백질", a, b, sum(v.values())] for (a, b), v in s.items() if new or len(v) == 4 or b < "2020-10-01"]


# ---------- 수주잔고 ----------
def rpo(d, raw):
    out = {}
    for n, cik in {"아이큐비아": 1478242, "메드페이스": 1668397}.items():
        b = {}
        for e in sorted(I.concept(cik, "RevenueRemainingPerformanceObligation"), key=lambda e: e["filed"]):
            if e["end"] >= "2018-03": b.setdefault(cal(e["end"]), round(e["val"] / 1e6))          # 처음 낸 값. 메드페이스 20년 연간보고서는 앞 해 값에 날짜를 한 해씩 밀려 적었다
        out[n] = b
    d["rpo"] = out


# ---------- 실험용 원숭이 미국 수입 ----------
NC = {"5550": "캄보디아", "7850": "모리셔스", "5520": "베트남", "5700": "중국", "5600": "인도네시아", "5650": "필리핀"}


class Census(I.Remote):
    """통계청 옛 파일은 서버 몇 대에만 있어서 같은 주소가 되다 안 되다 한다(404). 2초 쉬고 다시, 다 없으면 없는 달"""
    tries = 10

    def ask(self, rng):
        for k in range(self.tries):
            try: return super().ask(rng)
            except FileNotFoundError: time.sleep(2)
        raise FileNotFoundError(self.url)


def nhp_month(m):
    """(달, 값). 파일이 없거나 여러 번 깨져서 오면 없는 달로 둔다"""
    for k in range(3):
        try: return m, nhp_read(m)
        except FileNotFoundError: return m, None
        except (zipfile.BadZipFile, zlib.error, EOFError, OSError) as e: err = e; time.sleep(3)          # 서버마다 다른 조각을 보내면 깨진 파일이 된다
    print("원숭이 깨진 파일", m, err, flush=True)
    return m, None


def nhp_read(m):
    """{나라: [마리, 달러]}. 품목 1~10, 나라 11~14, 연월 23~28, 일반수입 수량 149~163, 금액 179~193 자리"""
    src, out = Census("https://www.census.gov/trade/downloads/%s/Merch/im_m/IMDB%s%s.ZIP" % (m[:4], m[2:4], m[5:])), {}
    with zipfile.ZipFile(src) as z, z.open(next(i for i in z.namelist() if i.upper().endswith("IMP_DETL.TXT"))) as f:
        for ln in f:
            h = ln[:6].decode()
            if h > "010611": break
            if h != "010611": continue
            if ln[22:28].decode() != m.replace("-", ""): raise RuntimeError("미국 %s 파일에 다른 달" % m)
            q, v = int(ln[148:163]), int(ln[178:193])
            for c in (NC.get(ln[10:14].decode(), "기타"), "전체"):
                e = out.setdefault(c, [0, 0]); e[0] += q; e[1] += v
    return out


def nhp(d, raw):
    R = raw.setdefault("nhp", {})
    this = "%d-%02d" % (TODAY.year, TODAY.month)
    want = [m for m in I.span("2018-01", I.add_m(this, -1)) if m not in R]
    if R and any(m > max(R) for m in want): want += [I.add_m(max(R), -k) for k in range(3)]      # 새 달이 나오면 정정된 앞 석 달도 다시
    # "~" 가 붙은 달은 파일이 안 열려서 통계청 조회값으로 채워 둔 것. 파일이 다시 열리면 파일 값으로 바꾼다
    if TODAY.weekday() == 0 or "nhp" in sys.argv: want += [m for m in R if "~" in R[m]]          # 오래 걸려서 월요일에만
    Census.tries = 10 if any(m not in R for m in want) else 3
    with concurrent.futures.ThreadPoolExecutor(3) as ex:
        for m, r in ex.map(nhp_month, sorted(set(want))):
            if r is not None:
                R[m] = r
                if len(R) % 6 == 0: save("raw/base.json", raw); print("원숭이", m, flush=True)
    x = I.span("2018-01", max(R)); gone = [m for m in x if m not in R]
    if gone: print("원숭이 빠진 달(다음에 다시)", gone, flush=True)
    if I.add_m(max(R), 3) < this: raise RuntimeError("원숭이 수입이 %s에서 멈춤" % max(R))
    only = lambda m: set(R[m]) - {"~"} == {"전체"}          # 나라별은 없고 합계만 있는 달
    at = lambda m, c, i: None if m not in R or c != "전체" and only(m) else R[m].get(c, [0, 0])[i]
    Q = quarters("1Q18", "%dQ%s" % ((int(max(R)[5:]) + 2) // 3, max(R)[2:4])); ms = lambda q: ["20%s-%02d" % (q[2:], int(q[0]) * 3 - k) for k in (2, 1, 0)]

    def tot(q, c, i, back=0):
        """분기 합계. 진행 중인 분기는 나온 달까지만. back 이 1이면 1년 전 같은 달들"""
        v = [at(I.add_m(m, -12 * back), c, i) for m in ms(q) if m <= max(R)]
        return None if None in v else sum(v)
    C = ["전체", *NC.values(), "기타"]; n = {c: [tot(q, c, 0) for q in Q] for c in C}
    price = lambda c: [round(tot(q, c, 1) / tot(q, c, 0) / 1e3, 1) if (tot(q, c, 0) or 0) >= 100 else None for q in Q]      # 100마리도 안 되면 평균값이 의미 없다
    d["nhp"] = {"x": Q, "part": len(Q) - 1 if ms(Q[-1])[-1] > max(R) else -1, "m": max(R), "n": n, "p": {c: price(c) for c in ("전체", "캄보디아", "모리셔스", "베트남")},
                "y": [round(100 * (tot(q, "전체", 0) / tot(q, "전체", 0, 1) - 1), 1) if i > 3 and tot(q, "전체", 0) is not None and tot(q, "전체", 0, 1) else None for i, q in enumerate(Q)]}


# ---------- 바이오 사모 투자금 ----------
# 신고서의 '판 금액'에 현금이 아닌 것(합병 대가로 준 주식, 대출을 바꾼 주식)이 든 큰 신고서. 접수번호: 그중 현금
CASH = {"0001739614-18-000001": 0, "0001070081-18-000069": 0, "0001770121-20-000003": 660e6, "0001851657-21-000002": 0, "0001578563-24-000186": 115.6e6, "0002028496-25-000001": 50e6,
        "0001829802-26-000001": 200e6, "0002105633-26-000001": 0, "0000950172-26-000183": 0}


def fd(d, raw):
    R = raw.setdefault("fd", {})
    page = get("https://www.sec.gov/data-research/sec-markets-data/form-d-data-sets").decode("utf-8", "replace")
    L = {"%sQ%s" % (q, y[2:]): "https://www.sec.gov" + u for u, y, q in re.findall(r'href="([^"]*?/(\d{4})q(\d)_d(?:_\d+)?\.zip)"', page)}
    if not L or qkey(max(L, key=qkey)) < qkey(done(60)): raise RuntimeError("Form D 파일을 못 찾음")
    csv.field_size_limit(10 ** 9)
    for k, u in sorted(L.items(), key=lambda e: qkey(e[0])):
        if qkey(k) < qkey("1Q18") or k in R: continue
        z = zipfile.ZipFile(io.BytesIO(get(u, timeout=180)))
        n = next(i for i in z.namelist() if i.upper().endswith("OFFERING.TSV")); s, c, big = 0, 0, 0
        for r in csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8", "replace"), delimiter="\t"):
            if r["INDUSTRYGROUPTYPE"] != "Biotechnology" or r["ISAMENDMENT"].lower() == "true": continue
            try: v = CASH.get(r["ACCESSIONNUMBER"], float(r["TOTALAMOUNTSOLD"] or 0))
            except ValueError: continue
            if v > 0: s += v; c += 1; big += v >= 1e8
        R[k] = [round(s / 1e6), c, big]; print("Form D", k, R[k], flush=True)
    x = quarters("1Q18", max(R, key=qkey))
    d["fd"] = {"x": x, "v": [R.get(q, [None] * 3)[0] for q in x], "n": [R.get(q, [None] * 3)[1] for q in x], "b": [R.get(q, [None] * 3)[2] for q in x]}


# ---------- 새로 등록된 임상 ----------


AREA = {"United States": "미국", "China": "중국", "Australia": "호주", "South Korea": "한국", "Korea, Republic of": "한국", "Japan": "일본",
        **{c: "유럽" for c in ("Germany", "France", "United Kingdom", "Spain", "Italy", "Netherlands", "Belgium", "Poland", "Sweden", "Denmark", "Switzerland", "Austria", "Czechia", "Hungary", "Bulgaria", "Romania",
                              "Greece", "Portugal", "Finland", "Norway", "Ireland", "Slovakia", "Croatia", "Estonia", "Latvia", "Lithuania", "Slovenia")}}


def trials(q):
    """한 분기에 새로 등록된 제약사 신약 시험. {1상, 2상, 3상, 나라…: 건수}"""
    a, b = ends(q); n, tok = collections.Counter(), ""
    w = ("AREA[StudyFirstSubmitDate]RANGE[%s,%s] AND AREA[StudyType]INTERVENTIONAL AND AREA[LeadSponsorClass]INDUSTRY "
         "AND (AREA[InterventionType]DRUG OR AREA[InterventionType]BIOLOGICAL) AND (AREA[Phase]EARLY_PHASE1 OR AREA[Phase]PHASE1 OR AREA[Phase]PHASE2 OR AREA[Phase]PHASE3)" % (a, b))
    while True:
        p = {"filter.advanced": w, "fields": "NCTId|Phase|LocationCountry", "pageSize": 1000, **({"pageToken": tok} if tok else {})}
        j = json.loads(get(CT + urllib.parse.urlencode(p), timeout=180))
        for s in j["studies"]:
            s = s["protocolSection"]; n["전체"] += 1; n["%d상" % phase(s)] += 1
            for c in {AREA[l["country"]] for l in s.get("contactsLocationsModule", {}).get("locations", []) if l.get("country") in AREA}: n[c] += 1
        tok = j.get("nextPageToken")
        if not tok: return q, dict(n)


def ct(d, raw):
    """시작한 날이 아니라 등록한 날로 센다. 시작한 날은 회사가 늦게 고쳐 적어서 최근 분기가 늘 적게 나온다.
    공개까지 며칠 걸리니 분기가 끝나고 45일 뒤부터, 병원은 등록한 뒤에 더해지는 일이 많아 나라별은 240일 뒤부터 보인다"""
    x = quarters("1Q18", done(45)); k = qkey(done(240))
    with concurrent.futures.ThreadPoolExecutor(2) as ex: R = dict(ex.map(trials, x))
    if min(R[q].get("전체", 0) for q in x) < 400: raise RuntimeError("임상 건수가 너무 적음")
    v = {n: [R[q].get(n, 0) for q in x] for n in ("전체", "1상", "2상", "3상")}
    v.update({n: [R[q].get(n, 0) for q in x if qkey(q) <= k] for n in ("미국", "중국", "유럽", "일본", "한국", "호주")})
    d["ct"] = {"x": x, "v": v, "y": grow(v["전체"])}


# ---------- FDA 승인 ----------
def drugs(search):
    out, n = [], 1
    while len(out) < n:
        j = json.loads(get("https://api.fda.gov/drug/drugsfda.json?" + urllib.parse.urlencode({"search": search, "limit": 1000, "skip": len(out)}), timeout=120))
        n = j["meta"]["results"]["total"]; out += j["results"]
    return out


def fda(d, raw):
    """FDA 가 신물질(TYPE 1, 새 성분을 섞은 복합제는 TYPE 1/4)로 분류한 첫 승인만 센다. 알약과 주사처럼 같은 성분을 나눠 낸 것은 한 번. 연도별 합계가 FDA 가 발표하는 신약 승인 수와 맞는다"""
    R = {r["application_number"]: r for t in ("TYPE 1", "TYPE 1/4") for r in drugs('submissions.submission_class_code:"%s"' % t)}; L, seen = [], set()
    for no, r in R.items():
        a = min((e["submission_status_date"] for e in r.get("submissions", []) if e.get("submission_type") == "ORIG" and e.get("submission_status") == "AP" and re.match(r"TYPE 1(?!\d)", e.get("submission_class_code") or "")), default=None)
        if a and a >= "2018": L.append((a, no, frozenset(re.sub(r"-[A-Z]{4}$", "", w.strip()) for p in r.get("products", []) for i in p.get("active_ingredients", []) for w in re.split(r"[;,]", i["name"].upper()) if w.strip())))
    N = {"합성의약품": collections.Counter(), "바이오의약품": collections.Counter()}
    for a, no, c in sorted(L, key=lambda e: e[:2]):
        if c and c in seen: continue
        seen.add(c); N["바이오의약품" if no.startswith("BLA") else "합성의약품"]["%dQ%s" % ((int(a[4:6]) + 2) // 3, a[2:4])] += 1
    x = quarters("1Q18", done(20)); v = {k: [c.get(e, 0) for e in x] for k, c in N.items()}
    v = {"전체": [sum(e) for e in zip(*v.values())], **v}
    if min(v["전체"]) < 3 or sum(v["전체"][:4]) < 55: raise RuntimeError("승인 건수가 너무 적음")
    d["fda"] = {"x": x, "v": v, "y": grow(v["전체"])}


# ---------- AI 신약 임상 ----------
# AI 로 약을 찾는다고 앞세우는 회사(등록부에 적힌 이름: 화면 이름). 아직 임상이 없는 곳도 넣어 두면 시작하는 날 나타난다
AICO = {"Recursion Pharmaceuticals": "리커전", "Exscientia": "리커전", "Insilico Medicine": "인실리코", "Relay Therapeutics": "릴레이", "Schrödinger": "슈뢰딩거", "Absci": "앱사이", "Generate Biomedicines": "제너레이트",
        "BenevolentAI": "베네볼런트", "Iambic Therapeutics": "아이앰빅", "Verge Genomics": "버지 지노믹스", "BigHat Biosciences": "빅햇", "Valo Health": "발로 헬스", "Lantern Pharma": "랜턴", "BPGbio": "비피지 바이오", "Evaxion": "이백시온",
        "Healx Limited": "힐엑스", "Enveda": "엔베다", "Biolojic Design": "바이오로직", "Aulos Bioscience": "올로스", "MindRank": "마인드랭크", "METiS Pharmaceuticals": "메티스", "Helixon Biotechnology": "헬릭손",
        "Superluminal Medicines": "슈퍼루미널", "Oncocross": "온코크로스", "Accutar Biotechnology": "어큐타", "CHARM Therapeutics": "참 테라퓨틱스", "BioXcel Therapeutics": "바이오엑셀", "AbCellera": "앱셀레라", "Gain Therapeutics": "게인",
        "Isomorphic Labs": "아이소모픽", "Xaira Therapeutics": "자이라", "Nabla Bio": "나블라", "Chai Discovery": "차이", "Terray Therapeutics": "테레이", "insitro": "인시트로", "Deep Genomics": "딥지노믹스", "Cellarity": "셀래리티",
        "Genesis Molecular": "제네시스", "Latent Labs": "레이턴트", "XtalPi": "엑스탈파이", "Standigm": "스탠다임", "Syntekabio": "신테카바이오", "Aqemia": "아케미아",
        "Juvena Therapeutics": "주베나", "StoneWise": "스톤와이즈", "Athos Therapeutics": "아토스", "Rubedo Life Sciences": "루베도", "ProteinQure": "프로틴큐어", "Totus Medicines": "토터스", "Ensem Therapeutics": "엔셈", "NImmune": "님뮨"}
# 다른 회사가 이어받은 약. 약 이름: (지금 회사, 찾은 회사)
MOVED = {"zasocitinib": ("다케다", "님버스·슈뢰딩거"), "TAK-279": ("다케다", "님버스·슈뢰딩거"), "NDI-034858": ("다케다", "님버스·슈뢰딩거"), "lirafugratinib": ("HLB 엘레바", "릴레이"), "RLY-4008": ("HLB 엘레바", "릴레이"),
         "MEN2312": ("메나리니", "인실리코"), "XL309": ("엑셀릭시스", "인실리코"), "PHI-101": ("파로스 아이바이오", ""),
         "MEN2501": ("메나리니", "인실리코"), "ISM4808": ("타이젠", "인실리코"), "RLY-1971": ("로슈", "릴레이"), "SIGX1094R": ("시그넷", "엑스탈파이"), "NX-13": ("애브비", "란도스"),
         "GB-5267": ("제너레이트", ""), "MTS105": ("메티스", ""), "MTS109": ("메티스", ""), "EVAX-01": ("이백시온", "")}          # 뒤의 넷은 병원이 대신 하는 시험
# 등록부 회사 이름으로는 알 수 없는 것. 약: (지금 회사, 찾은 회사)
OWN = {"AU-007": ("올로스", "바이오로직")}
# AI 회사가 시험했지만 이미 알려져 있던 물질이나 들여온 약. AI 로 찾은 약이 아니라서 세지 않는다
KNOWN = {"REC-994", "REC-2282", "REC-4881", "LP-300", "LP-184", "LP-284", "BXCL701", "이갈미", "BEN-2001", "BPM31510", "OPL-0401", "OC514", "HLX-1502"}
# 등록부가 늦는 시험. 회사가 첫 환자에게 썼다고 밝힌 달
BEGAN = {"NCT07274137": "2026-02", "NCT07415304": "2026-03"}
# 이름이 여럿인 약은 하나로. 승인 여부는 뒤의 영문 이름으로 FDA 승인 목록에서 찾는다
NAME = {"ZASOCITINIB": "자소시티닙", "TAK279": "자소시티닙", "NDI034858": "자소시티닙", "LIRAFUGRATINIB": "리라푸그라티닙", "RLY4008": "리라푸그라티닙", "ZOVEGALISIB": "조베갈리십", "RLY2608": "조베갈리십", "INS018": "렌토서팁", "RENTOSERTIB": "렌토서팁",
        "GTAEXS617": "REC-617", "EXS73565": "REC-3565", "EXS74539": "REC-4539", "DEXMEDETOMIDINE": "이갈미", "BXCL501": "이갈미", "TALABOSTAT": "BXCL701", "API 31510": "BPM31510", "BP31510": "BPM31510", "EVAX01": "EVX-01", "BT11": "오밀란코르"}
OKED = {"자소시티닙": "ZASOCITINIB", "리라푸그라티닙": "LIRAFUGRATINIB", "조베갈리십": "ZOVEGALISIB", "렌토서팁": "RENTOSERTIB", "이갈미": "IGALMI"}
CODE = re.compile(r"\b(?!(?:IL|CD|COVID|HER|PD|CYP|SARS|DAY|WEEK|PART|DOSE|COHORT|HCRN)[- ]?\d)([A-Z]{2,6})[- ]?(\d{2,6})")
# 병 이름. 위에서부터 먼저 맞는 것
CANCER = [("lung", "폐암"), ("breast", "유방암"), ("urothelial|bladder", "방광암"), ("gastric", "위암"), ("pancrea", "췌장암"), ("melanoma", "흑색종"), ("glioblastoma|glioma", "뇌종양"), ("prostate", "전립선암"), ("ovarian", "난소암"),
          ("lymphoma|b-cell|chronic lymphocytic", "림프종"), ("leukemia|hematological", "혈액암"), ("cholangio|fgfr2", "담관암"), ("mesothelioma", "중피종")]
ILL = [("pulmonary fibrosis", "폐섬유증"), ("colitis|crohn|inflammatory bowel", "장 염증"), ("psoria", "건선"), ("obes|overweight", "비만"), ("asthma", "천식"), ("copd|pulmonary disease", "폐질환"), ("atopic|dermatitis", "아토피"), ("alopecia", "탈모"),
       ("cavernous", "뇌혈관 기형"), ("neurofibromatosis", "신경섬유종"), ("polyposis", "대장 용종증"), ("fragile x", "취약X증후군"), ("amyotrophic", "루게릭병"), ("parkinson", "파킨슨병"), ("retinopathy", "당뇨 망막증"), ("lupus", "루푸스"),
       ("overgrowth", "과성장증후군"), ("cov-?2|covid", "코로나"), ("clostridi", "장 감염"), ("keratosis", "광선각화증"), ("agitation|schizo|bipolar", "조현병 초조"), ("vasomotor|menopause", "갱년기"), ("cachexia", "암 악액질"), ("diabetes", "당뇨병"), ("myocardial|heart", "심장병"),
       ("solid|tumou?r|cancer|carcinoma|neoplasm|malignan|oncology", "고형암")]


ILLX = {"BEN8744": "장 염증", "ABCL575": "아토피", "리라푸그라티닙": "담관암", "MTS105": "간암", "ISM4808": "빈혈", "EVX-01": "흑색종", "BHB810": "위암",
        "ISM8207": "고형암·림프종", "REC-1245": "고형암·림프종", "JUV-161": "근긴장성 이영양증"}          # 건강한 사람만 시험했거나 등록부 글로는 병을 못 가리는 약


def illness(t):
    t = t.lower(); c = [k for w, k in CANCER if re.search(w, t)]
    if c and not re.search("solid|unresectable", t): return c[0] if len(c) == 1 else "림프종" if set(c) <= {"림프종", "혈액암"} else "고형암"
    return "고형암" if c else next((k for w, k in ILL if re.search(w, t)), "")


def yr(day):
    """2026-09 → 2026.67"""
    p = [int(e) for e in day.split("-")] + [1, 1]; return round(p[0] + (p[1] - 1) / 12 + (p[2] - 1) / 365, 4)


def okday(n):
    """FDA 첫 승인일. 성분 이름이나 상품 이름으로 찾는다"""
    try: r = drugs('products.active_ingredients.name:"%s" OR products.brand_name:"%s"' % (n, n))
    except urllib.error.HTTPError as e:
        if e.code == 404: return None                    # 아직 승인된 약이 없다는 뜻
        raise
    return min((e["submission_status_date"] for a in r for e in a.get("submissions", []) if e.get("submission_type") == "ORIG" and e.get("submission_status") == "AP"), default=None)


def pipe(d, raw):
    """AI 로 찾은 약의 사람 시험. 약마다 단계별로 언제 시작해 언제 끝나는지, 시험에 들어간 약이 몇 개인지"""
    w = "AREA[StudyType]INTERVENTIONAL AND (%s)" % " OR ".join(['AREA[LeadSponsorName]"%s"' % n for n in AICO] + ['AREA[InterventionName]"%s"' % n for n in MOVED])
    j = json.loads(get(CT + urllib.parse.urlencode({"filter.advanced": w, "pageSize": 1000, "fields": "NCTId|BriefTitle|OfficialTitle|Phase|StartDate|LeadSponsorName|InterventionName|InterventionOtherName|Condition|OverallStatus|PrimaryCompletionDate"}), timeout=120))
    now, G = yr(str(TODAY)), {}
    for s in j["studies"]:
        s = s["protocolSection"]; t = s["statusModule"]; st = t["overallStatus"]; a = t.get("startDateStruct", {}).get("date"); b = t.get("primaryCompletionDateStruct", {}).get("date") or a
        nct = s["identificationModule"]["nctId"]
        if st == "NOT_YET_RECRUITING" and nct in BEGAN: st, a = "RECRUITING", BEGAN[nct]
        if st == "UNKNOWN" and nct == "NCT04678102": st = "RECRUITING"          # 회사가 아직 하고 있다고 밝힌 시험(PHI-101)
        if st == "WITHDRAWN" or not a or not s.get("designModule", {}).get("phases"): continue
        if len(b) == 7: b += "-28"                       # 달까지만 적은 끝 날짜는 그달 말로
        ids = s["identificationModule"]; iv = [n for i in s.get("armsInterventionsModule", {}).get("interventions", []) if not re.search("placebo", i["name"], re.I) for n in [i["name"], *i.get("otherNames", [])]]
        txt = re.sub(r"\s*-\s*", "-", " | ".join(iv + [ids.get("briefTitle", ""), ids.get("officialTitle", "")])).replace("_", " "); m = CODE.search(txt)
        key = next((v for k, v in NAME.items() if re.search(r"\b%s\b" % re.sub(r"([A-Z])(\d)", r"\1[- ]?\2", k), txt, re.I)), None) or (m and m.group(1) + ("-" if m.group(1) + "-" in txt else "") + m.group(2))
        sp = s["sponsorCollaboratorsModule"]["leadSponsor"]["name"].lower()
        c = next(((v, "") for k, v in AICO.items() if k.lower() in sp), None) or next((v for k, v in MOVED.items() if re.search(k.replace("-", "[- ]*"), txt, re.I)), None)
        if not key or not c: continue
        G.setdefault(key, {"n": key, "c": c[0], "f": c[1], "t": []})["t"].append((phase(s), yr(a), max(yr(a), yr(b)), st, illness(" ".join(s.get("conditionsModule", {}).get("conditions", []) + [ids.get("briefTitle", "")]))))
    live = {"RECRUITING", "ACTIVE_NOT_RECRUITING", "ENROLLING_BY_INVITATION", "NOT_YET_RECRUITING"}; out = []
    for g in G.values():
        g["c"], g["f"] = OWN.get(g["n"], (g["c"], g["f"]))
        T = sorted(g.pop("t"), key=lambda e: e[1]); wait = lambda e: e[3] == "NOT_YET_RECRUITING" or e[1] > now
        if max(e[2] for e in T) < 2018 or g["n"] in KNOWN: continue
        L = [e for e in T if e[3] in live]; top = max((e[0] for e in L), default=max(e[0] for e in T)); P = []
        for ph in (1, 2, 3):                             # 겹치는 시험은 한 막대로 잇고, 아직 시작하지 않은 시험은 따로 둔다
            for w_ in (0, 1):
                for e in (e for e in T if e[0] == ph and wait(e) == bool(w_)):
                    if P and P[-1][0] == ph and P[-1][3] == w_ and e[1] <= P[-1][2] + .25: P[-1][2] = max(P[-1][2], e[2])
                    else: P.append([ph, e[1], e[2], w_])
        ill = list(dict.fromkeys(e[4] for e in sorted(T, key=lambda e: (e[3] not in live, -e[0], e[1])) if e[4])); end = min((e[2] for e in L if e[0] == top and e[2] > now), default=None)
        g.update(i=ILLX.get(g["n"]) or "·".join(ill[:2]) or "건강한 사람", h=top, on=bool(L), stop=not L and max(T, key=lambda e: e[2])[3] == "TERMINATED", p=P, e=end,
                 s=[min((e[1] for e in T if e[0] >= ph and not wait(e)), default=None) for ph in (1, 2, 3)])
        if g["n"] in OKED: g["ok"] = okday(OKED[g["n"]])
        out.append({k: v for k, v in g.items() if v not in (None, "")})
    if len(out) < 50: raise RuntimeError("AI 신약이 너무 적음")
    x = quarters("1Q18", done(1)); d["pipe"] = {"co": len({(e.get("f") or e["c"]).split("·")[-1] for e in out if e["s"][0]}), "d": sorted(out, key=lambda e: (-e["h"], e["p"][0][1])), "x": x,
        "v": {n: [sum(1 for e in out if e["s"][k] and e["s"][k] < yr(str(ends(q)[1])) + .001) for q in x] for k, n in enumerate(("임상 시작", "2상 시작", "3상 시작"))}}


# ---------- AI 연구 ----------
AI_ = "(\"artificial intelligence\"[tiab] OR \"machine learning\"[tiab] OR \"deep learning\"[tiab] OR \"generative AI\"[tiab] OR \"language model\"[tiab] OR \"language models\"[tiab])"
PAPER = {"AI 신약": AI_ + ' AND ("drug discovery"[tiab] OR "drug design"[tiab] OR "antibody design"[tiab] OR "protein design"[tiab])', "알파폴드": "AlphaFold*[tiab]"}
MODEL = {"boltz": "볼츠", "boltzgen": "볼츠", "chai-lab": "차이", "esm": "이에스엠", "fair-esm": "이에스엠", "openfold3": "오픈폴드", "protenix": "프로테닉스", "colabfold": "콜랩폴드"}


def ai(d, raw):
    x, R = quarters("1Q18", done(10)), raw.setdefault("pubmed", {}); out = {}
    for n, w in PAPER.items():
        P = R.setdefault(n, {})
        for q in x:
            if q in P and q not in x[-2:]: continue          # 지난 분기는 더 안 바뀐다
            a, b = ends(q)
            P[q] = int(json.loads(get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode(
                {"db": "pubmed", "retmode": "json", "rettype": "count", "term": w, "datetype": "crdt", "mindate": a.strftime("%Y/%m/%d"), "maxdate": b.strftime("%Y/%m/%d")})))["esearchresult"]["count"]); time.sleep(.4)
    v = {n: [R[n].get(q, 0) for q in x] for n in PAPER}
    if min(v["AI 신약"][-4:]) < 200: raise RuntimeError("논문 수가 너무 적음")
    out["pm"] = {"n": "AI 신약 논문", "x": x, "v": v, "y": grow(v["AI 신약"])}
    sql = ("SELECT project, toString(toStartOfQuarter(date)) q, sum(count), toString(max(date)) FROM pypi.pypi_downloads_per_day_by_version_by_installer_by_type WHERE project IN (%s) AND date >= '2020-01-01' "
           "AND installer NOT IN ('bandersnatch', 'z3c.pypimirror', 'Artifactory', 'devpi') GROUP BY project, q FORMAT JSONCompact" % ", ".join("'%s'" % p for p in MODEL))
    s, last = {n: collections.Counter() for n in MODEL.values()}, ""
    for p, k, c, z in json.loads(get("https://sql-clickhouse.clickhouse.com/?user=demo&query=" + urllib.parse.quote(sql), timeout=240))["data"]: last = max(last, z); s[MODEL[p]][cal(str(ends("%dQ%s" % ((int(k[5:7]) + 2) // 3, k[2:4]))[1]))] += int(c)
    x = [q for q in quarters("1Q20", done(3))]; v = {n: [c.get(q) for q in x] for n, c in s.items()}; t = [sum(e or 0 for e in z) for z in zip(*v.values())]
    if last < str(ends(x[-1])[1]): raise RuntimeError("다운로드 기록이 %s에서 멈춤" % last)
    out["dl"] = {"n": "단백질 AI 모델 다운로드", "x": x, "v": {"전체": t, **v}, "y": grow(t)}
    d["ai"] = out


JOBS = [co, comap, seg, rpo, nhp, fd, ct, fda, pipe, ai]
PART = {"base": JOBS, **{m.__name__: m.JOBS for m in (firm, trial, trade, medai)}}          # 묶음마다 받아 둔 옛 분기를 raw/이름.json 에 따로 둔다
size = lambda o: sum(map(size, o.values() if isinstance(o, dict) else o)) if isinstance(o, (dict, list)) else o not in (None, 0, "")


def shrunk(old, new):
    """전보다 숫자가 열에 하나 넘게 줄어든 자료. 자료를 준 곳이 빈 답을 보낸 것이다"""
    each = lambda o: o.items() if isinstance(o, dict) else enumerate(o) if isinstance(o, list) else ()
    return ["%s %s" % (k, m) for k, v in old.items() if k in new and new[k] != v for m, e in each(v) if (m in new[k] if isinstance(v, dict) else m < len(new[k])) and size(new[k][m]) < .9 * size(e)]


def main():
    want, force = set(sys.argv[1:]) - {"force"}, "force" in sys.argv; d, bad = load("data.json", {}), []
    for part, jobs in PART.items():
        raw = load("raw/%s.json" % part, {})
        for j in jobs:
            if want and not want & {part, j.__name__}: continue
            t, k, old = time.time(), j.__name__, json.loads(json.dumps(d))
            try:
                j(d, raw); d = json.loads(json.dumps(d)); less = shrunk(old, d)
                if less and not force: raise RuntimeError("전보다 숫자가 줄어듦 %s" % less)          # 일부러 줄인 것이면 force 를 붙여 돌린다
                print(k, "%.0f초" % (time.time() - t), flush=True)
            except Exception as e:
                d = old; bad.append("%s: %s" % (k, e)); print("실패", bad[-1], flush=True)
            save("raw/%s.json" % part, raw)
    if d != load("data.json", {}): d["at"] = datetime.datetime.now(KST).strftime("%Y-%m-%d %H:%M"); save("data.json", d)
    else: print("새 숫자 없음")
    if bad: sys.exit("받지 못한 곳: " + " / ".join(bad))


if __name__ == "__main__":
    main()
