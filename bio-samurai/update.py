"""Bio Samurai 자료 갱신. GitHub Actions(.github/workflows/bio-samurai.yml)가 돌린다.

co    회사 매출·영업이익 (어닝사무라이 자료: 미국 공시, 중국·홍콩·한국 공시)
seg   사업부 매출 (미국 증권거래위원회 XBRL)
rpo   수주잔고 (미국 증권거래위원회 XBRL)
nhp   실험용 원숭이 미국 수입, 분기 (미국 인구조사국 통관 파일, HS 010611)
fd    바이오 사모 투자금 (미국 증권거래위원회 Form D)
ct    새로 시작한 제약사 신약 임상, 단계별·나라별 (미국 국립보건원 ClinicalTrials.gov)
fda   FDA 신약 승인, 화학약과 항체·단백질 약 (openFDA)
ai    AI 신약 논문(PubMed)과 단백질 AI 모델 내려받기(PyPI, ClickHouse 공개 창고)
사용: python3 update.py [co seg rpo nhp fd ct fda ai]   (없으면 전부). 한 곳이 실패하면 그 자료만 전 값을 두고 실패로 남긴다
"""
import collections, concurrent.futures, csv, datetime, io, json, os, re, sys, time, urllib.parse, zipfile, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tech-samurai"))
import industry as I                                     # 공시·통관 파일 읽는 법은 테크사무라이 것을 같이 쓴다

KST = datetime.timezone(datetime.timedelta(hours=9))
TODAY = datetime.datetime.now(KST).date()
get, cal, qkey = I.get, I.cal, I.qkey


def load(n, d):
    p = os.path.join(HERE, n)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else d


def save(n, d):
    p = os.path.join(HERE, n)
    json.dump(d, open(p + ".t", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); os.replace(p + ".t", p)


def quarters(a, b):
    out, (y, q) = [], (int(a[2:]), int(a[0]))
    while True:
        out.append("%dQ%02d" % (q, y))
        if out[-1] == b: return out
        q += 1
        if q > 4: q, y = 1, y + 1


# ---------- 회사 실적 ----------
ES = "https://raw.githubusercontent.com/CBturbomax/Earning-Samurai-Calendar/main/data/"
US = {"TWST": "트위스트", "CRL": "찰스리버", "MEDP": "메드페이스", "IQV": "아이큐비아", "ICLR": "아이콘", "ILMN": "일루미나", "TXG": "10x지노믹스",
      "TMO": "써모피셔", "DHR": "다나허", "A": "애질런트", "RVTY": "레비티", "BRKR": "브루커", "RGEN": "레플리젠", "TECH": "바이오테크네",
      "RXRX": "리커전", "SDGR": "슈뢰딩거", "ABCL": "앱셀레라", "TEM": "템퍼스", "CERT": "서타라", "DNA": "깅코", "NTRA": "나테라", "GH": "가던트"}
CN = {"hk:02359": "우시앱텍", "hk:03759": "파마론", "hk:06127": "자오옌"}                    # 분기, 위안
HF = {"hk:02269": "우시바이오", "hk:02228": "엑스탈파이"}          # 반기, 위안
# 사업을 떼어낸 뒤 앞 해 숫자를 고쳐 낸 회사. 고친 연간에서 안 고친 9개월을 빼면 4분기가 엉뚱해지고, 기준이 다른 분기끼리는 YoY 가 안 맞는다
#   다나허: 2023년 9월 물·품질 사업(베랄토), 레비티: 2023년 3월 식품·응용 사업. 22년부터 같은 기준
#   우시앱텍: 24년에 미국 세포치료제·의료기기 시험, 25년에 중국 임상 사업을 팔았다
CUT = {"다나허": ["1Q22"], "레비티": ["1Q22"], "우시앱텍": ["1Q24", "1Q25"]}      # 기준이 바뀐 첫 분기
OLD = {"다나허", "레비티"}                                                   # 바뀌기 전 숫자는 아예 뺀다
BAD = {"우시앱텍": ["4Q23", "4Q24"]}                                        # 두 기준이 섞여 계산된 분기


def co(d, raw):
    out = {}
    st = json.loads(get(ES + "financials.json", timeout=180))["stocks"]
    for t, n in US.items():
        P = {p["label"]: p for p in st[t]["points"] if re.fullmatch(r"\dQ\d\d", p["label"]) and qkey(p["label"]) >= qkey("1Q18")}
        out[n] = {"r": {q: round(p["rev"] / 1e6, 1) for q, p in P.items() if p.get("rev") is not None}, "o": {q: round(p["opi"] / 1e6, 1) for q, p in P.items() if p.get("opi") is not None}}
    em = json.loads(get(ES + "financials_hk_em.json", timeout=180)); em = em.get("stocks", em)
    for t, n in {**CN, **HF}.items():
        lab = (lambda e: cal(e)) if t in CN else (lambda e: ("1H" if e[5:7] == "06" else "2H") + e[2:4])
        P = [p for p in em[t]["points"] if p["end"] >= "2018-03-31"]
        if t == "hk:02269":                              # 이 회사는 누적으로만 와서 반기로 되돌린다
            P = halves(em[t]["cum"])
        out[n] = {"r": {lab(p["end"]): round(p["rev"] / 1e6) for p in P if p.get("rev") is not None}, "o": {lab(p["end"]): round(p["opi"] / 1e6) for p in P if p.get("opi") is not None}}
    kr = json.loads(get(ES + "financials_kr.json", timeout=120)); kr = kr.get("stocks", kr)
    P = [p for p in kr["kr:207940"]["points"] if qkey(p["label"]) >= qkey("1Q18")]
    out["삼성바이오로직스"] = {"r": {p["label"]: round(p["rev"] / 1e8) for p in P if p.get("rev") is not None}, "o": {p["label"]: round(p["opi"] / 1e8) for p in P if p.get("opi") is not None}}
    for n, e in out.items():
        era = lambda q: sum(qkey(q) >= qkey(c) for c in CUT.get(n, [])) if n in CUT else 0
        for k in ("r", "o"): e[k] = {q: v for q, v in e[k].items() if q not in BAD.get(n, []) and not (n in OLD and not era(q))}
        ago = lambda q: "%s%02d" % (q[:2], int(q[2:]) - 1)
        e["y"] = {q: round(100 * (v / e["r"][ago(q)] - 1), 1) for q, v in e["r"].items() if e["r"].get(ago(q), 0) > 0 and era(q) == era(ago(q))}
    if len(out["트위스트"]["r"]) < 30 or len(out["우시앱텍"]["r"]) < 30: raise RuntimeError("분기 수가 모자람")
    d["co"] = out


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
        out[n] = {k: {q: round(v / 1e6, 1) for q, v in sorted(e.items(), key=lambda e: qkey(e[0]))} for k, e in s.items()}
    d["seg"] = out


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
            if e["end"] >= "2018-03": b[cal(e["end"])] = round(e["val"] / 1e6)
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
                if len(R) % 6 == 0: save("raw.json", raw); print("원숭이", m, flush=True)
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
def fd(d, raw):
    R = raw.setdefault("fd", {})
    page = get("https://www.sec.gov/data-research/sec-markets-data/form-d-data-sets").decode("utf-8", "replace")
    L = {"%sQ%s" % (q, y[2:]): "https://www.sec.gov" + u for u, y, q in re.findall(r'href="([^"]*?/(\d{4})q(\d)_d(?:_\d+)?\.zip)"', page)}
    csv.field_size_limit(10 ** 9)
    for k, u in sorted(L.items(), key=lambda e: qkey(e[0])):
        if qkey(k) < qkey("1Q18") or k in R: continue
        z = zipfile.ZipFile(io.BytesIO(get(u, timeout=180)))
        n = next(i for i in z.namelist() if i.upper().endswith("OFFERING.TSV")); s, c, big = 0, 0, 0
        for r in csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8", "replace"), delimiter="\t"):
            if r["INDUSTRYGROUPTYPE"] != "Biotechnology" or r["ISAMENDMENT"].lower() == "true": continue
            try: v = float(r["TOTALAMOUNTSOLD"] or 0)
            except ValueError: continue
            if v > 0: s += v; c += 1; big += v >= 1e8
        R[k] = [round(s / 1e6), c, big]; print("Form D", k, R[k], flush=True)
    x = quarters("1Q18", max(R, key=qkey))
    d["fd"] = {"x": x, "v": [R.get(q, [None] * 3)[0] for q in x], "n": [R.get(q, [None] * 3)[1] for q in x], "b": [R.get(q, [None] * 3)[2] for q in x]}


# ---------- 끝난 분기 ----------
def done(days):
    """분기가 끝나고 days 일이 지난 가장 최근 분기"""
    t = TODAY - datetime.timedelta(days=days); q, y = (t.month - 1) // 3, t.year
    return "%dQ%02d" % ((q, y % 100) if q else (4, y % 100 - 1))


def ends(q):
    """분기의 첫날과 마지막 날"""
    y, m = 2000 + int(q[2:]), int(q[0]) * 3
    return datetime.date(y, m - 2, 1), datetime.date(y + m // 12, m % 12 + 1, 1) - datetime.timedelta(days=1)


grow = lambda v: [round(100 * (x / v[i - 4] - 1), 1) if i > 3 and x is not None and v[i - 4] else None for i, x in enumerate(v)]


# ---------- 새로 시작한 임상 ----------
AREA = {"United States": "미국", "China": "중국", "Australia": "호주", "South Korea": "한국", "Korea, Republic of": "한국", "Japan": "일본",
        **{c: "유럽" for c in ("Germany", "France", "United Kingdom", "Spain", "Italy", "Netherlands", "Belgium", "Poland", "Sweden", "Denmark", "Switzerland", "Austria", "Czechia", "Hungary", "Bulgaria", "Romania",
                              "Greece", "Portugal", "Finland", "Norway", "Ireland", "Slovakia", "Croatia", "Estonia", "Latvia", "Lithuania", "Slovenia")}}


def trials(q):
    """한 분기에 실제로 첫 환자를 받은 제약사 신약 시험. {1상, 2상, 3상, 나라…: 건수}"""
    a, b = ends(q); n, tok = collections.Counter(), ""
    w = ("AREA[StartDate]RANGE[%s,%s] AND AREA[StartDateType]ACTUAL AND AREA[StudyType]INTERVENTIONAL AND AREA[LeadSponsorClass]INDUSTRY "
         "AND (AREA[InterventionType]DRUG OR AREA[InterventionType]BIOLOGICAL) AND (AREA[Phase]EARLY_PHASE1 OR AREA[Phase]PHASE1 OR AREA[Phase]PHASE2 OR AREA[Phase]PHASE3)" % (a, b))
    while True:
        p = {"filter.advanced": w, "fields": "NCTId|Phase|LocationCountry", "pageSize": 1000, "countTotal": "true", **({"pageToken": tok} if tok else {})}
        j = json.loads(get("https://clinicaltrials.gov/api/v2/studies?" + urllib.parse.urlencode(p), timeout=180))
        for s in j["studies"]:
            s = s["protocolSection"]; ph = s["designModule"]["phases"]; n["전체"] += 1
            n["3상" if "PHASE3" in ph else "2상" if "PHASE2" in ph else "1상"] += 1          # 1·2상을 묶은 시험은 뒤 단계로
            for c in {AREA[l["country"]] for l in s.get("contactsLocationsModule", {}).get("locations", []) if l.get("country") in AREA}: n[c] += 1
        tok = j.get("nextPageToken")
        if not tok: return q, dict(n)


def ct(d, raw):
    x = quarters("1Q18", done(45))                       # 첫 환자를 받고 나서 등록하는 곳이 많아 분기가 끝나고 45일은 기다린다
    with concurrent.futures.ThreadPoolExecutor(2) as ex: R = dict(ex.map(trials, x))
    if min(R[q].get("전체", 0) for q in x) < 200: raise RuntimeError("임상 건수가 너무 적음")
    v = {k: [R[q].get(k, 0) for q in x] for k in ("전체", "1상", "2상", "3상", "미국", "중국", "유럽", "일본", "한국", "호주")}
    d["ct"] = {"x": x, "v": v, "y": grow(v["전체"])}


# ---------- FDA 승인 ----------
def drugs(search):
    out, n = [], 1
    while len(out) < n:
        j = json.loads(get("https://api.fda.gov/drug/drugsfda.json?" + urllib.parse.urlencode({"search": search, "limit": 1000, "skip": len(out)}), timeout=120))
        n = j["meta"]["results"]["total"]; out += j["results"]
    return out


def fda(d, raw):
    """화학약은 새 성분(TYPE 1), 항체·단백질 약은 그 성분으로 처음 승인된 것만. 같은 성분을 따라 만든 바이오시밀러와 제형만 바꾼 약은 뺀다"""
    N = {"화학약": collections.Counter(), "항체·단백질 약": collections.Counter()}; q = lambda day: "%dQ%s" % ((int(day[4:6]) + 2) // 3, day[2:4])
    orig = lambda r, ok: min((s["submission_status_date"] for s in r.get("submissions", []) if s.get("submission_type") == "ORIG" and s.get("submission_status") == "AP" and ok(s)), default=None)
    for r in drugs('submissions.submission_class_code:"TYPE 1"'):
        a = r["application_number"].startswith("NDA") and orig(r, lambda s: re.match(r"TYPE 1(?!\d)", s.get("submission_class_code") or ""))
        if a and a >= "2018": N["화학약"][q(a)] += 1
    B = []
    for r in drugs("application_number:BLA*"):
        c = {re.sub(r"-[A-Z]{4}$", "", w.strip()) for p in r.get("products", []) for i in p.get("active_ingredients", []) for w in re.split(r"[;,]", i["name"].upper())}
        a = orig(r, lambda s: True)
        if a: B.append((a, {w for w in c if w and "HYALURONIDASE" not in w}))
    seen = set()
    for a, c in sorted(B, key=lambda e: e[0]):
        if c - seen and a >= "2018": N["항체·단백질 약"][q(a)] += 1
        seen |= c
    x = quarters("1Q18", done(20)); v = {k: [c.get(e, 0) for e in x] for k, c in N.items()}
    v = {"전체": [sum(e) for e in zip(*v.values())], **v}
    if min(v["전체"]) < 4: raise RuntimeError("승인 건수가 너무 적음")
    d["fda"] = {"x": x, "v": v, "y": grow(v["전체"])}


# ---------- AI 연구 ----------
AI_ = "(\"artificial intelligence\"[tiab] OR \"machine learning\"[tiab] OR \"deep learning\"[tiab] OR \"generative AI\"[tiab] OR \"language model\"[tiab] OR \"language models\"[tiab])"
PAPER = {"AI 신약": AI_ + ' AND ("drug discovery"[tiab] OR "drug design"[tiab] OR "antibody design"[tiab] OR "protein design"[tiab])', "알파폴드": "AlphaFold*[tiab]"}
MODEL = {"boltz": "볼츠", "chai-lab": "차이", "esm": "이에스엠", "fair-esm": "이에스엠", "openfold": "오픈폴드"}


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
    sql = ("SELECT project, toString(toStartOfQuarter(date)) q, sum(count) FROM pypi.pypi_downloads_per_day_by_version_by_installer_by_type WHERE project IN (%s) AND date >= '2020-01-01' "
           "AND installer NOT IN ('bandersnatch', 'z3c.pypimirror', 'Artifactory', 'devpi') GROUP BY project, q FORMAT JSONCompact" % ", ".join("'%s'" % p for p in MODEL))
    s = {n: collections.Counter() for n in MODEL.values()}
    for p, k, c in json.loads(get("https://sql-clickhouse.clickhouse.com/?user=demo&query=" + urllib.parse.quote(sql), timeout=240))["data"]: s[MODEL[p]][cal(str(ends("%dQ%s" % ((int(k[5:7]) + 2) // 3, k[2:4]))[1]))] += int(c)
    x = [q for q in quarters("1Q20", done(3))]; v = {n: [c.get(q) for q in x] for n, c in s.items()}; t = [sum(e or 0 for e in z) for z in zip(*v.values())]
    out["dl"] = {"n": "단백질 AI 모델 내려받기", "x": x, "v": {"전체": t, **v}, "y": grow(t)}
    d["ai"] = out


JOBS = [co, seg, rpo, nhp, fd]                          # ct, fda, ai 는 시험을 마치면 넣는다


def main():
    want = sys.argv[1:]; d, raw, bad = load("data.json", {}), load("raw.json", {}), []
    for j in JOBS:
        if want and j.__name__ not in want: continue
        t = time.time()
        try: j(d, raw); print(j.__name__, "%.0f초" % (time.time() - t), flush=True)
        except Exception as e: bad.append("%s: %s" % (j.__name__, e)); print("실패", bad[-1], flush=True)
        save("raw.json", raw)
    if json.loads(json.dumps(d)) != load("data.json", {}): d["at"] = datetime.datetime.now(KST).strftime("%Y-%m-%d %H:%M"); save("data.json", d)
    else: print("새 숫자 없음")
    if bad: sys.exit("받지 못한 곳: " + " / ".join(bad))


if __name__ == "__main__":
    main()
