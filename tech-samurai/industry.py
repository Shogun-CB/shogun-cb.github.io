"""업계 지표 자료(industry.json) 갱신. GitHub Actions(.github/workflows/tech-industry.yml)가 매일 돌린다.

flash   관세청 10일 단위 잠정치: 1~10일·1~20일·월 전체 반도체·컴퓨터 주변기기 수출, 반도체 장비 수입
kcs     관세청 확정치: 디램·묶음 메모리(HBM)·낸드 수출액과 kg당 값, 기판·부품, 반도체 장비 수입(나라별)·수출, 변압기·케이블 수출
nl      유로스타트: 네덜란드(ASML) 반도체 장비 수출, 받는 나라별
us      미국 통계청 수입 통계 원자료: 서버(HS 847150·847180)와 대형 변압기(850423), 보낸 나라별
tw      대만 거래소 월매출: 티에스엠시와 AI 공급망 묶음별 합계
cloud   어닝사무라이가 모은 아마존·구글 클라우드 매출, 마이크로소프트 보도자료의 애저 성장률
rpo     미국 증권거래위원회: 클라우드·메모리·전력장비 회사 수주잔고. 아마존은 분기보고서 문장에서 읽는다
cash    미국 증권거래위원회: 빅테크 5사 영업현금·설비투자·감가상각비, 칩 회사 재고일수
peers   어닝사무라이가 모은 광통신·저장장치·전력장비 회사 분기 매출
fred    세인트루이스 연준: 변압기·배전반 생산자물가, 전기장비 신규 수주·수주잔고
copper  세계은행 월평균 구리 값
plant   미국 에너지정보청 860M: 새로 지을 발전소 계획 용량, 연료별

지난 달까지 다 받아 둔 느린 자료(us·tw·plant)의 원본 합계는 industry_raw.json 에 쌓는다.
사용: python3 industry.py [이름 ...]   (없으면 전부). 실패한 자료는 기존 값을 둔다. 새 숫자가 제때 안 나오면 실패로 남긴다
"""
import collections, concurrent.futures, csv, datetime, io, json, os, re, statistics, sys, time, urllib.error, urllib.parse, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import update as U
from update import get

DATA, RAW = os.path.join(HERE, "industry.json"), os.path.join(HERE, "industry_raw.json")
KST = datetime.timezone(datetime.timedelta(hours=9))
NOW = datetime.datetime.now(KST)
THIS = NOW.strftime("%Y-%m")
add_m = U.add_m
ES = "https://raw.githubusercontent.com/CBturbomax/Earning-Samurai-Calendar/main/data/"


def span(a, b):
    out = []
    while a <= b:
        out.append(a); a = add_m(a, 1)
    return out


def num(s):
    s = str(s or "0").replace(",", "").strip()
    return float(s) if s not in ("", "-") else 0.0


def cal(end):
    m = datetime.date.fromisoformat(end) - datetime.timedelta(days=45)
    return "%dQ%02d" % ((m.month + 2) // 3, m.year % 100)


def qkey(q):
    return int(q[2:]) * 4 + int(q[0])


def table(src, scale=1e6, start="1Q18", nd=0):
    """{이름: {분기: 값}} → {"x": [...], "v": {...}} 처음 분기부터 빠짐없이"""
    last = max((q for s in src.values() for q in s), key=qkey)
    x = [start]
    while x[-1] != last:
        n = qkey(x[-1]) + 1
        x.append("%dQ%02d" % ((n - 1) % 4 + 1, (n - 1) // 4))
    r = lambda v: None if v is None else round(v / scale, nd) if nd else round(v / scale)
    return {"x": x, "v": {n: [r(s.get(q)) for q in x] for n, s in src.items()}}


def keep(old, new, name):
    """전보다 값이 줄었으면 자료 모양이 바뀐 것으로 보고 멈춘다"""
    for n, v in (old or {}).get("v", {}).items():
        a, b = sum(z is not None for z in v), sum(z is not None for z in new["v"].get(n, []))
        if b < a:
            raise RuntimeError("%s %s: 전보다 값이 줄어듦 %d → %d" % (name, n, a, b))
    return new


# ---------- 관세청 ----------
def trade(path, params):
    j = json.loads(get("https://tradedata.go.kr/cts/hmpg/" + path, urllib.parse.urlencode(params).encode(), {
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8", "X-Requested-With": "XMLHttpRequest",
        "Referer": "https://tradedata.go.kr/cts/index.do"}, timeout=45, tries=4))
    return j["items"]


def flash(d, raw):
    out = {}
    for io_, cols in (("E", {"반도체": "01", "컴퓨터 주변기기": "08"}), ("I", {"반도체 장비 수입": "05"})):
        got = collections.defaultdict(dict)
        for y in range(2019, NOW.year + 1):
            for r in trade("retrieveTentativeValues.do", {"statsKind": "ETS_MNK_1050000A", "imexTpcd": io_, "priodKind": "MON", "priodFr": "%d01" % y,
                           "priodTo": min("%d12" % y, NOW.strftime("%Y%m")), "priodDate": "", "selectPaging": "1", "showPagingLine": "500", "sortColumn": "", "sortOrder": ""}):
                m = re.sub(r"\D", "", str(r.get("priodMon") or ""))[:6]
                e = re.findall(r"\d+", str(r.get("priodDt") or ""))
                if len(m) == 6 and e:
                    w = {10: "10", 20: "20"}.get(int(e[-1]), "all")
                    for n, c in cols.items():
                        v = num(r.get("itemUsdAmt" + c))
                        if v > 0: got[n][(m[:4] + "-" + m[4:], w)] = round(v / 1e3)
        for n, g in got.items():
            last = max(m for m, _ in g)
            x = span("2019-01", last)
            out[n] = {"x": x, **{w: [g.get((m, w)) for m in x] for w in ("10", "20", "all")}}
    a = out["반도체"]
    if None in a["20"][:-1] or None in a["all"][:-1] or not 5000 < a["20"][-2] < 200000:
        raise RuntimeError("10일 잠정치가 비었거나 이상함: %s" % {k: v[-3:] for k, v in a.items()})
    d["flash"] = out


KCS = {"디램": "8542321010", "묶음 메모리": "8542323000", "낸드": "8542321030", "기판": "853400", "적층세라믹콘덴서": "853224", "동박적층판": "741021",
       "반도체 장비": "848620", "후공정·이송 장비": "848640", "대형 변압기": "850423", "중형 변압기": "850422", "전력 케이블": "854460"}
CTY = {"묶음 메모리": ("exp", ["대만", "홍콩", "중국", "말레이시아", "베트남"]), "반도체 장비": ("imp", ["네덜란드", "일본", "미국", "싱가포르", "말레이시아"]),
       "대형 변압기": ("exp", ["미국"])}


def hs(code, kind, fr, to):
    c = "HS%d_SGN" % len(code)
    return [r for r in trade("retrieveTrade.do", {"priodKind": "MON", "priodFr": fr.replace("-", ""), "priodTo": to.replace("-", ""), "statsBase": "acptDd",
            "showPagingLine": "5000", "sortColumn": "", "sortOrder": "", "tradeKind": "ETS_MNK_1020000" + kind, "ttwgTpcd": "1000",
            "hsSgnGrpCol": c, "hsSgnWhrCol": c, "hsSgn": code}) if re.fullmatch(r"\s*\d{4}\.\d{2}\s*", str(r.get("priodTitle") or ""))]


def kcs(d, raw):
    R = raw.setdefault("kcs", {})
    end = add_m(THIS, -1)
    for n, code in KCS.items():
        for kind in "AE" if n in CTY else "A":
            S = R.setdefault(n + kind, {})
            have = max(S, default="")
            fr = "2018-01" if not have else add_m(have, -5)       # 정정치까지 최근 반년은 다시
            if have == end and NOW.weekday() and "force" not in sys.argv:
                continue
            new = collections.defaultdict(dict)
            while fr <= end:
                to = min(end, fr[:4] + "-12")
                for r in hs(code, kind, fr, to):
                    m = r["priodTitle"].strip().replace(".", "-")
                    if kind == "A":
                        new[m] = {"e": num(r["expUsdAmt"]), "w": num(r["expTtwg"]), "i": num(r["impUsdAmt"])}
                    else:
                        new[m][r["cntyNm"].strip()] = [num(r["expUsdAmt"]), num(r["impUsdAmt"])]
                fr = add_m(to, 1)
                time.sleep(.3)
            for m, v in new.items():
                if m not in S and S and not v:
                    continue
                S[m] = v if kind == "A" else {c: v.get(c, [0, 0]) for c in CTY[n][1]}
            miss = [m for m in span("2018-01", max(S)) if m not in S]
            if miss:
                raise RuntimeError("관세청 %s 빠진 달 %s" % (n, miss[:5]))
    last = min(max(S) for S in R.values())
    x = span("2018-01", last)
    A = lambda n, f, k=1e3: [round(R[n + "A"][m][f] / k, 1) for m in x]                    # 천 달러 → mil USD
    o = {"x": x, "exp": {n: A(n, "e") for n in KCS if n != "반도체 장비" }, "imp": {"반도체 장비": A("반도체 장비", "i")},
         "eq": {"전공정 장비": A("반도체 장비", "e"), "후공정·이송 장비": A("후공정·이송 장비", "e")},
         "unit": {n: [round(R[n + "A"][m]["e"] / R[n + "A"][m]["w"] / 1e3, 1) if R[n + "A"][m]["w"] else None for m in x] for n in ("디램", "묶음 메모리", "낸드")}}   # 천 USD/kg
    for n, (f, cs) in CTY.items():
        o[n + " 나라별"] = {c: [round(R[n + "E"][m][c][f == "imp"] / 1e3, 1) for m in x] for c in cs}
        tot = o["imp" if f == "imp" else "exp"][n]
        if any(sum(v[i] for v in o[n + " 나라별"].values()) > tot[i] * 1.01 + 1 for i in range(len(x))):
            raise RuntimeError("관세청 %s: 나라 합이 전체보다 큼" % n)
    d["kcs"] = o


# ---------- 유로스타트 ----------
def nl(d, raw):
    P = {"KR": "한국", "TW": "대만", "CN": "중국", "US": "미국", "JP": "일본"}
    g = collections.defaultdict(dict)
    for y in range(2017, NOW.year + 1, 3):
        t = get("https://ec.europa.eu/eurostat/api/comext/dissemination/sdmx/2.1/data/DS-045409/M.NL.%s.848620.2.VALUE_IN_EUROS?format=SDMX-CSV&startPeriod=%d-01&endPeriod=%d-12"
                % ("+".join(P), y, min(y + 2, NOW.year)), timeout=180).decode("utf-8-sig")
        for r in csv.DictReader(io.StringIO(t)):
            if r["OBS_VALUE"]:
                g[P[r["partner"]]][r["TIME_PERIOD"]] = float(r["OBS_VALUE"]) / 1e6
    last = max(m for s in g.values() for m in s)
    x = span("2017-01", last)
    v = {n: [g[n].get(m, 0) for m in x] for n in P.values()}
    if sum(s[-1] for s in v.values()) < 100:
        raise RuntimeError("네덜란드 %s 값이 너무 작음" % last)
    d["nl"] = keep(d.get("nl"), {"x": x[2:], "v": {n: [round(sum(s[i - 2:i + 1]) / 3) for i in range(2, len(x))] for n, s in v.items()}}, "nl")   # 석 달 평균, mil EUR


# ---------- 미국 통계청 수입 원자료 ----------
SRV, TRF = ("847150", "847180"), "850423"


class Remote(io.RawIOBase):
    """200MB 짜리 ZIP 을 통째로 받지 않고 필요한 자리만 읽는다 (뷰티사무라이와 같은 방식)"""
    STEP = 4 << 20

    def __init__(self, url):
        self.url, self.pos, self.buf, self.at = url, 0, b"", 0
        self.size = int(self.ask("bytes=0-0")[1].split("/")[1])

    def ask(self, rng):
        err = None
        for i in range(5):
            try:
                r = urllib.request.urlopen(urllib.request.Request(self.url, headers={"User-Agent": U.UA, "Range": rng}), timeout=120)
                if "html" in (r.headers.get("Content-Type") or ""):
                    raise FileNotFoundError(self.url)
                if r.status != 206:
                    raise OSError("부분 받기가 안 됨 %s" % r.status)
                return r.read(), r.headers["Content-Range"]
            except urllib.error.HTTPError as e:
                if e.code in (403, 404):
                    raise FileNotFoundError(self.url)
                err = e
            except FileNotFoundError:
                raise
            except Exception as e:
                err = e
            time.sleep(8 * (i + 1))
        raise RuntimeError("%s 실패: %s" % (self.url, err))

    readable = seekable = lambda self: True

    def seek(self, n, how=0):
        self.pos = n if how == 0 else self.pos + n if how == 1 else self.size + n
        return self.pos

    def tell(self):
        return self.pos

    def readinto(self, b):
        if self.pos >= self.size:
            return 0
        if not self.at <= self.pos < self.at + len(self.buf):
            self.buf, self.at = self.ask("bytes=%d-%d" % (self.pos, min(self.size, self.pos + self.STEP) - 1))[0], self.pos
        x = self.buf[self.pos - self.at:][:len(b)]
        b[:len(x)] = x
        self.pos += len(x)
        return len(x)


UC = {"5830": "대만", "2010": "멕시코", "5490": "태국", "5520": "베트남", "5700": "중국", "5570": "말레이시아", "5800": "한국"}


def us_month(m):
    """{"srv": {나라: 달러}, "trf": {...}} 품목 1~10, 나라 11~14, 연월 23~28, 일반수입액 179~193 자리. 품목 순서로 줄이 서 있다"""
    try:
        src = Remote("https://www.census.gov/trade/downloads/%s/Merch/im_m/IMDB%s%s.ZIP" % (m[:4], m[2:4], m[5:]))
    except FileNotFoundError:
        return m, None
    out = {"srv": collections.Counter(), "trf": collections.Counter()}
    with zipfile.ZipFile(src) as z:
        n = next(i for i in z.namelist() if i.upper().endswith("IMP_DETL.TXT"))
        with z.open(n) as f:
            for ln in f:
                h = ln[:6].decode()
                if h > TRF:
                    break
                k = "srv" if h in SRV else "trf" if h == TRF else None
                if k:
                    if ln[22:28].decode() != m.replace("-", ""):
                        raise RuntimeError("미국 %s 파일에 다른 달" % m)
                    c, v = UC.get(ln[10:14].decode(), "기타"), int(ln[178:193])
                    out[k][c] += v; out[k]["전체"] += v
    if not out["srv"]["전체"] or not out["trf"]["전체"]:
        raise RuntimeError("미국 %s: 품목이 없음" % m)
    print("미국", m, {k: round(v["전체"] / 1e6) for k, v in out.items()}, flush=True)
    return m, {k: dict(v) for k, v in out.items()}


def us(d, raw):
    R = raw.setdefault("us", {})
    want = [m for m in span("2020-01", add_m(THIS, -1)) if m not in R]
    new = [m for m in want if R and m > max(R)]
    if new:                                                 # 새 달이 나왔으면 정정된 앞 두 달도 다시
        nxt = us_month(new[0])[1]
        want = [m for m in want if m not in new]
        if nxt:
            want += new[1:] + [add_m(new[0], -k) for k in (1, 2)]
            R[new[0]] = nxt
    want.sort(reverse=True)                                 # 최근 달부터. 25분이 넘으면 멈추고 옛 달은 다음 실행이 이어서 받는다
    t0 = time.time()
    with concurrent.futures.ProcessPoolExecutor(4) as ex:
        for i in range(0, len(want), 4):
            if time.time() - t0 > 1500: break
            for m, r in ex.map(us_month, want[i:i + 4]):
                if r: R[m] = r
    a = end = max(R)
    while add_m(a, -1) in R: a = add_m(a, -1)
    x = span(a, end)
    if len(x) < 36:
        raise RuntimeError("미국 수입 이어진 달이 %d개뿐" % len(x))
    g = lambda k, c: [round(R[m][k].get(c, 0) / 1e6) for m in x]
    d["us"] = {"x": x, "srv": {c: g("srv", c) for c in ("전체", "멕시코", "대만", "태국", "베트남", "말레이시아", "중국")},
               "trf": {c: g("trf", c) for c in ("전체", "한국", "멕시코")}}


# ---------- 대만 월매출 ----------
TW = {"파운드리 티에스엠시": ["2330"], "AI 서버 조립": ["2317", "2382", "3231", "2356", "2376"], "광통신": ["4979", "3234", "6442", "3081", "3163", "3450"],
      "동박적층판": ["2383", "6213", "6274"], "서버 기판": ["2368", "3044", "5469"], "ABF 기판": ["3037", "3189", "8046"], "냉각": ["3017", "3324", "2421", "8996", "3653"],
      "전원": ["2308", "2301", "3015", "6282"], "메모리": ["2408", "2344", "2337"], "맞춤형 칩 설계": ["3661", "3443", "3035"], "검사 소켓": ["6515"], "프로브카드": ["6223", "6510"],
      "서버 관리 칩": ["5274"], "네트워크 스위치": ["2345"]}


def tw_month(m):
    codes, got = {c for v in TW.values() for c in v}, {}
    y, mo = int(m[:4]) - 1911, int(m[5:])
    for b in ("sii", "otc"):
        for k in (0, 1):
            try:
                t = get("https://mopsov.twse.com.tw/nas/t21/%s/t21sc03_%d_%d_%d.html" % (b, y, mo, k), timeout=60)
            except urllib.error.HTTPError as e:
                if e.code == 404: continue
                raise
            t = t.decode("cp950", "replace")
            for row in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S | re.I):
                c = [re.sub(r"<[^>]+>|&nbsp;|\s", "", z) for z in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S | re.I)]
                if len(c) >= 10 and c[0] in codes:
                    got[c[0]] = [int(num(c[2])), int(num(c[4]))]       # 이번 달, 작년 같은 달 (천 대만달러)
            time.sleep(.7)
    return got


def tw(d, raw):
    R = raw.setdefault("tw", {})
    codes = {c for v in TW.values() for c in v}
    end = add_m(THIS, -1)
    for m in span("2018-01", end):
        if m in R and m < add_m(end, -1):
            continue
        g = tw_month(m)
        if g: R[m] = g
        if m >= add_m(end, -2) or m[5:] == "12": print("대만", m, len(g), "/", len(codes), flush=True)
    done = [m for m in sorted(R) if m <= end]
    while done and set(R[done[-1]]) < codes and done[-1] == end:      # 아직 안 낸 회사가 있으면 그 달은 아직 싣지 않는다
        print("대만", done[-1], "아직 안 낸 회사", sorted(codes - set(R[done[-1]]))); done.pop()
    x = span("2018-01", done[-1])
    gone = [m for m in x if m not in R]
    if gone:
        raise RuntimeError("대만 빠진 달 %s" % gone[:5])
    v, yy = {}, {}
    for n, cs in TW.items():
        if len(cs) == 1:                                    # 한 회사짜리는 상장한 달부터
            c = cs[0]; a = next(i for i, m in enumerate(x) if c in R[m])
            if any(c not in R[m] for m in x[a:]):
                raise RuntimeError("대만 %s: 중간에 빠진 달" % n)
            v[n] = [None] * a + [round(R[m][c][0] / 1e6, 2) for m in x[a:]]
            yy[n] = [None] * a + [round((R[m][c][0] / R[m][c][1] - 1) * 100, 1) if R[m][c][1] else None for m in x[a:]]
            continue
        full = [c for c in cs if all(c in R[m] for m in x)]
        if len(full) < max(1, len(cs) * .6):
            raise RuntimeError("대만 %s: 전 기간 있는 회사가 적음 %s" % (n, full))
        if len(full) < len(cs): print("대만", n, "처음부터 없는 회사 뺌", set(cs) - set(full))
        v[n] = [round(sum(R[m][c][0] for c in full) / 1e6, 2) for m in x]                       # 10억 대만달러
        yy[n] = [round((sum(R[m][c][0] for c in full) / max(1, sum(R[m][c][1] for c in full)) - 1) * 100, 1) for m in x]
    d["tw"] = {"x": x, "v": v, "y": yy}


# ---------- 어닝사무라이 ----------
def es(name):
    j = json.loads(get(ES + name, timeout=240))
    return j.get("stocks", j)


def shift_prev(q):
    n = qkey(q) - 5
    return "%dQ%02d" % (n % 4 + 1, n // 4)


def sec_docs(cik, want):
    """접수된 서류 목록 [(양식, 접수일, 기준일, 번호, 본문 파일, 항목)] 옛 것까지"""
    j = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % cik))
    parts = [j["filings"]["recent"]] + [json.loads(get("https://data.sec.gov/submissions/" + f["name"])) for f in j["filings"]["files"] if f["filingTo"] >= "2018-01-01"]
    return sorted({(r["form"][i], r["filingDate"][i], r["reportDate"][i], r["accessionNumber"][i], r["primaryDocument"][i], r["items"][i])
                   for r in parts for i in range(len(r["form"])) if r["form"][i] in want}, key=lambda t: t[1])


def flat(b):
    import html
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", b.decode("utf-8", "replace") if isinstance(b, bytes) else b)))


def cloud(d, raw):
    src = {"아마존": {}, "구글": {}}
    for f in ("segments_sec.json", "segments_edgar.json", "segments.json", "segments_pr.json", "segments_aipr.json"):
        j = es(f)
        for n, t, names in (("아마존", "AMZN", ("Amazon Web Services", "AWS")), ("구글", "GOOGL", ("Google Cloud",))):
            s = j.get(t) or {}
            for k in names:
                if k in (s.get("names") or []):
                    i = s["names"].index(k) + 1
                    for p in s.get("pts") or []:
                        if p[i]: src[n].setdefault(cal(p[0]), p[i])
    t = table(src)
    A = raw.setdefault("azure", {})
    from live import filing
    for form, day, rep, acc, doc, items in sec_docs(789019, ("8-K",)):
        if "2.02" not in items or day < "2018-01-01":
            continue
        q = cal((datetime.date.fromisoformat(day).replace(day=1) - datetime.timedelta(days=1)).isoformat())
        if q in A:
            continue
        x = flat(filing(789019, acc))
        g = re.search(r"Azure(?: and other cloud services)?(?:,? | revenue )[^.%]{0,60}?(?:growth of|grew|increased|up) (\d+)%", x)
        if g: A[q] = int(g[1])
        print("애저", q, day, g and g[0][:90], flush=True)
        time.sleep(.2)
    yoy = {n: {q: None if not v or not s[i - 4] else (v / s[i - 4] - 1) * 100 for i, (q, v) in enumerate(zip(t["x"], s)) if i >= 4} for n, s in t["v"].items()}
    t["y"] = {"아마존": [yoy["아마존"].get(q) for q in t["x"]], "구글": [yoy["구글"].get(q) for q in t["x"]], "마이크로소프트 애저": [A.get(q) for q in t["x"]]}
    t["y"] = {n: [None if z is None else round(z, 1) for z in v] for n, v in t["y"].items()}
    d["cloud"] = keep(d.get("cloud"), t, "cloud")


# ---------- 미국 증권거래위원회 ----------
def concept(cik, tag):
    try:
        return json.loads(get("https://data.sec.gov/api/xbrl/companyconcept/CIK%010d/us-gaap/%s.json" % (cik, tag)))["units"].get("USD", [])
    except urllib.error.HTTPError:
        return []
    finally:
        time.sleep(.15)


def inst(cik, tag):
    """그 날짜 기준 잔액 → {분기: 값}. 나중에 낸 서류가 앞선다"""
    o = {}
    for f in sorted(concept(cik, tag), key=lambda f: f["filed"]):
        if f["end"] >= "2018-02-01":
            o[cal(f["end"])] = f["val"]
    return o


def rpo(d, raw):
    T = "RevenueRemainingPerformanceObligation"
    big = {n: inst(c, T) for n, c in (("마이크로소프트", 789019), ("오라클", 1341439), ("구글", 1652044), ("코어위브", 1769628))}
    A = raw.setdefault("aws", {})
    for form, day, rep, acc, doc, _ in sec_docs(1018724, ("10-Q", "10-K")):
        if rep < "2018-03-01" or cal(rep) in A:
            continue
        x = flat(get("https://www.sec.gov/Archives/edgar/data/1018724/%s/%s" % (acc.replace("-", ""), doc)))
        g = re.search(r"commitments not yet recognized[^$]{0,60}\$ ?([\d.,]+) (billion|trillion)", x)
        if g: A[cal(rep)] = round(float(g[1].replace(",", "")) * (1e9 if g[2] == "billion" else 1e12))
        else: print("::warning::아마존 수주잔고 문장을 못 찾음", rep, [x[max(0, m.start() - 200):m.start() + 300] for m in re.finditer("not yet recogni|performance obligations", x)][:3])
        print("아마존 수주잔고", rep, g and g[0][-60:], flush=True)
        time.sleep(.2)
    big["아마존"] = A
    o = {n: big[n] for n in ("아마존", "마이크로소프트", "오라클", "구글", "코어위브")}
    d["rpo"] = keep(d.get("rpo"), table(o, 1e9, nd=1), "rpo")
    m = {n: inst(c, T) for n, c in (("브로드컴", 1730168), ("마이크론", 723125), ("샌디스크", 2023554))}
    m["마이크론"] = {q: v for q, v in m["마이크론"].items() if qkey(q) >= qkey("1Q25")}        # 2020년 값은 다른 계약
    d["rpom"] = keep(d.get("rpom"), table(m, 1e9, "1Q23", 1), "rpom")
    p = {n: inst(c, T) for n, c in (("GE버노바", 1996810), ("콴타서비스", 1050915), ("플루언스", 1868941), ("파월", 80420))}
    d["rpop"] = keep(d.get("rpop"), table(p, 1e9, nd=1), "rpop")


# 현금흐름표의 감가상각비 줄. 마이크로소프트는 분기 값이 4Q24부터만 있다
DEP = {"아마존": ["DepreciationDepletionAndAmortization"], "마이크로소프트": ["Depreciation"],
       "구글": ["Depreciation", "DepreciationAndImpairmentOnDispositionOfPropertyAndEquipment", "DepreciationDepletionAndAmortization"],
       "메타": ["DepreciationDepletionAndAmortization"], "오라클": ["Depreciation"]}
COGS = ["CostOfGoodsAndServicesSold", "CostOfRevenue", "CostOfGoodsSold"]
INV = {"마이크론": 723125, "샌디스크": 2023554, "엔비디아": 1045810, "AMD": 2488, "인텔": 50863, "브로드컴": 1730168, "퀄컴": 804328}


def cash(d, raw):
    cfo = {n: U.quarters(c, ["NetCashProvidedByUsedInOperatingActivities"]) for n, (c, _) in U.CAPEX.items()}
    cap = {n: U.quarters(c, t) for n, (c, t) in U.CAPEX.items()}
    dep = {n: U.quarters(U.CAPEX[n][0], t) for n, t in DEP.items()}
    cut = lambda s: {q: v for q, v in s.items() if qkey(q) >= qkey("1Q18")}
    # 한 분기는 들쭉날쭉해서 최근 네 분기 합으로 비교한다
    ttm = lambda s, q: None if any(k not in s for k in back(q)) else sum(s[k] for k in back(q))
    def back(q):
        n = qkey(q) - 1
        return ["%dQ%02d" % ((n - i) % 4 + 1, (n - i) // 4) for i in range(4)]
    ratio = {n: {q: ttm(cap[n], q) / ttm(cfo[n], q) * 100 for q in cap[n] if qkey(q) >= qkey("1Q18") and ttm(cap[n], q) and ttm(cfo[n], q)} for n in cap}
    both = [q for q in cap["아마존"] if all(ttm(s[n], q) for s in (cap, cfo) for n in cap) and qkey(q) >= qkey("1Q18")]
    ratio["5사 합계"] = {q: sum(ttm(cap[n], q) for n in cap) / sum(ttm(cfo[n], q) for n in cap) * 100 for q in both}
    d["capcfo"] = keep(d.get("capcfo"), table(ratio, 1, nd=1), "capcfo")
    d["dep"] = keep(d.get("dep"), table({n: cut(s) for n, s in dep.items()}), "dep")
    days = {}
    for n, c in INV.items():
        i, g = inst(c, "InventoryNet"), U.quarters(c, COGS)
        days[n] = {q: v / g[q] * 91 for q, v in i.items() if g.get(q) and qkey(q) >= qkey("1Q18")}
    d["invd"] = keep(d.get("invd"), table(days, 1), "invd")


PEER = {"opt": {"코히런트": "COHR", "루멘텀": "LITE", "시에나": "CIEN", "패브리넷": "FN", "크레도": "CRDO", "아리스타": "ANET"},
        "sto": {"샌디스크": "SNDK", "웨스턴디지털": "WDC", "시게이트": "STX"},
        "pow": {"버티브": "VRT", "이튼": "ETN", "GE버노바": "GEV", "콴타서비스": "PWR"}}


def peers(d, raw):
    j = es("financials.json")
    for k, co in PEER.items():
        s = {}
        for n, t in co.items():
            s[n] = {}
            for p in j[t]["points"]:
                if p.get("rev") and p.get("mid"):
                    y, m = int(p["mid"][:4]), int(p["mid"][5:7])
                    # 웨스턴디지털은 낸드(샌디스크)를 떼어 낸 뒤 고쳐 낸 숫자가 있는 3Q23부터만 쓴다
                    if y >= 2018 and not (n == "웨스턴디지털" and p["mid"] < "2023-07"): s[n]["%dQ%02d" % ((m + 2) // 3, y % 100)] = p["rev"]
        d[k] = keep(d.get(k), table(s), k)


# ---------- 연준·세계은행·에너지정보청 ----------
def fred(d, raw):
    def f(i):
        r = [ln.split(",") for ln in get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=%s&cosd=2017-01-01" % i).decode().splitlines()[1:]]
        return {a[:7]: float(b) for a, b in r if b not in ("", ".")}
    for key, ids, k in (("ppi", {"변압기": "PCU335311335311", "배전반·개폐기": "PCU335313335313"}, 1), ("elec", {"수주잔고": "A35SUO", "신규 수주": "A35SNO"}, 1)):
        s = {n: f(i) for n, i in ids.items()}
        x = span("2017-01", min(max(v) for v in s.values()))
        d[key] = keep(d.get(key), {"x": x, "v": {n: [None if v.get(m) is None else round(v[m] / k, 1) for m in x] for n, v in s.items()}}, key)


def copper(d, raw):
    import openpyxl
    t = get("https://www.worldbank.org/en/research/commodity-markets").decode("utf-8", "replace")
    u = re.search(r'https://thedocs\.worldbank\.org/[^"]+CMO-Historical-Data-Monthly\.xlsx', t)[0]
    r = [list(a) for a in openpyxl.load_workbook(io.BytesIO(get(u, timeout=180)), data_only=True, read_only=True)["Monthly Prices"].iter_rows(values_only=True)]
    h = next(a for a in r if any(str(c).strip() == "Copper" for c in a))
    i = [str(c).strip() for c in h].index("Copper")
    v = {a[0][:4] + "-" + a[0][5:]: float(a[i]) for a in r if re.fullmatch(r"\d{4}M\d\d", str(a[0] or "")) and isinstance(a[i], (int, float))}
    x = span("2017-01", max(v))
    d["copper"] = keep(d.get("copper"), {"x": x, "v": {"구리": [round(v[m]) for m in x]}}, "copper")


MN = "january february march april may june july august september october november december".split()
FUEL = (("가스", r"Natural Gas"), ("태양광", r"Solar"), ("배터리", r"Batter"), ("풍력", r"Wind"), ("원자력", r"Nuclear"))


def plant_month(m):
    import openpyxl
    f = "%s_generator%s.xlsx" % (MN[int(m[5:]) - 1], m[:4])
    for p in ("xls/", "archive/xls/"):
        try:
            b = get("https://www.eia.gov/electricity/data/eia860m/" + p + f, timeout=240, tries=3)
        except (urllib.error.HTTPError, RuntimeError):
            continue
        if b[:2] == b"PK":
            break
    else:
        return m, None
    ws = openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=True)["Planned"]
    it, col, out, n = ws.iter_rows(values_only=True), None, collections.Counter(), 0
    title = str(next(it)[0])
    if MN[int(m[5:]) - 1] not in title.lower() or m[:4] not in title:
        raise RuntimeError("발전소 %s: 파일 제목이 다름 %s" % (m, title))
    for r in it:
        if col is None:
            h = [re.sub(r"\s+", " ", str(c or "")).strip() for c in r]
            if "Technology" in h: col = h.index("Technology"), h.index("Nameplate Capacity (MW)")
            continue
        t, mw = r[col[0]], r[col[1]]
        if t and isinstance(mw, (int, float)):
            n += 1; out["전체"] += mw
            for k, pat in FUEL:
                if re.search(pat, t): out[k] += mw; break
    if n < 300:
        raise RuntimeError("발전소 %s: 줄이 %d개뿐" % (m, n))
    print("발전소", m, n, {k: round(v / 1e3) for k, v in out.items()}, flush=True)
    return m, dict(out)


def plant(d, raw):
    R = raw.setdefault("plant", {})
    want = [m for m in span("2019-01", add_m(THIS, -1)) if m not in R]
    with concurrent.futures.ProcessPoolExecutor(3) as ex:
        for m, r in ex.map(plant_month, want):
            if r: R[m] = r
    x = span("2019-01", max(R))
    if any(m not in R for m in x):
        raise RuntimeError("발전소 빠진 달 %s" % [m for m in x if m not in R])
    d["plant"] = {"x": x, "v": {k: [round(R[m].get(k, 0) / 1e3, 1) for m in x] for k, _ in FUEL}}


# 제때 나오면 이만큼 전 달·분기까지는 있어야 한다 (달 수). 넘기면 실패로 남겨 메일이 가게 한다
LAG = {"flash": 1, "kcs": 2, "nl": 3, "us": 3, "tw": 2, "ppi": 2, "elec": 3, "copper": 2, "plant": 3,
       "cloud": 6, "rpo": 6, "rpom": 6, "rpop": 6, "capcfo": 6, "dep": 6, "invd": 6, "opt": 6, "sto": 6, "pow": 6}


def stale(d):
    out = []
    for k, n in LAG.items():
        if k not in d: out.append(k + " 없음"); continue
        x = (d[k]["반도체"] if k == "flash" else d[k])["x"][-1]
        if "Q" in x: x = "20%s-%02d" % (x[2:], int(x[0]) * 3)
        if x < add_m(THIS, -n): out.append("%s %s 까지뿐" % (k, x))
    return out


JOBS = ["flash", "kcs", "nl", "us", "tw", "cloud", "rpo", "cash", "peers", "fred", "copper", "plant"]


def main():
    want = [a for a in sys.argv[1:] if a in JOBS] or JOBS
    load = lambda p: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    d, raw, bad = load(DATA), load(RAW), []
    for name in want:
        t = time.time()
        old = json.dumps(d)
        try:
            globals()[name](d, raw)
            print(name, "확인 완료 %.0f초" % (time.time() - t), flush=True)
        except Exception as e:
            d = json.loads(old); bad.append(name)
            print("::error::%s 갱신 실패 (기존 값 유지): %r" % (name, e), flush=True)
    d["at"] = NOW.strftime("%Y-%m-%d %H:%M")
    for p, j in ((DATA, d), (RAW, raw)):
        open(p, "w", encoding="utf-8").write(json.dumps(j, ensure_ascii=False, separators=(",", ":"), sort_keys=p == RAW))
    old = stale(d) if len(want) == len(JOBS) else []
    if old: print("::error::새 숫자가 제때 안 나옴:", old)
    if bad or old: sys.exit(1)


if __name__ == "__main__":
    main()
