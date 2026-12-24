"""Bio Samurai 자료 갱신. GitHub Actions(.github/workflows/bio-samurai.yml)가 돌린다.

co    회사 매출·영업이익 (어닝사무라이 자료: 미국 공시, 중국·홍콩·한국 공시)
seg   사업부 매출 (미국 증권거래위원회 XBRL)
rpo   수주잔고 (미국 증권거래위원회 XBRL)
nhp   실험용 원숭이 미국 수입, 분기 (미국 인구조사국 통관 파일, HS 010611)
fd    바이오 사모 투자금 (미국 증권거래위원회 Form D)
사용: python3 update.py [co seg rpo nhp fd]   (없으면 전부). 한 곳이 실패하면 그 자료만 전 값을 두고 실패로 남긴다
"""
import collections, concurrent.futures, csv, datetime, io, json, os, re, sys, time, zipfile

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
    """{나라: [마리, 달러]}. 품목 1~10, 나라 11~14, 연월 23~28, 일반수입 수량 149~163, 금액 179~193 자리"""
    try: src = Census("https://www.census.gov/trade/downloads/%s/Merch/im_m/IMDB%s%s.ZIP" % (m[:4], m[2:4], m[5:]))
    except FileNotFoundError: return m, None
    out = {}
    with zipfile.ZipFile(src) as z, z.open(next(i for i in z.namelist() if i.upper().endswith("IMP_DETL.TXT"))) as f:
        for ln in f:
            h = ln[:6].decode()
            if h > "010611": break
            if h != "010611": continue
            if ln[22:28].decode() != m.replace("-", ""): raise RuntimeError("미국 %s 파일에 다른 달" % m)
            q, v = int(ln[148:163]), int(ln[178:193])
            for c in (NC.get(ln[10:14].decode(), "기타"), "전체"):
                e = out.setdefault(c, [0, 0]); e[0] += q; e[1] += v
    return m, out


def nhp(d, raw):
    R = raw.setdefault("nhp", {})
    this = "%d-%02d" % (TODAY.year, TODAY.month)
    want = [m for m in I.span("2018-01", I.add_m(this, -1)) if m not in R]
    if R and any(m > max(R) for m in want): want += [I.add_m(max(R), -k) for k in range(3)]      # 새 달이 나오면 정정된 앞 석 달도 다시
    # "~" 가 붙은 달은 파일이 안 열려서 통계청 조회값으로 채워 둔 것. 파일이 다시 열리면 파일 값으로 바꾼다
    want += [m for m in R if "~" in R[m]]; Census.tries = 10 if any(m not in R for m in want) else 3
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


JOBS = [co, seg, rpo, nhp, fd]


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
