"""Guru Samurai 고수 찾기. GitHub Actions(.github/workflows/guru-scout.yml)가 돌린다.

미국 증권거래위원회(SEC)가 분기마다 한 묶음으로 내는 13F 전체(분기에 약 8,900곳)를 1Q18부터 읽어
  split.json   종목마다 주식 분할 배수 (모든 제출자의 주식 수로 판정)
  corp.json    코드가 바뀐 회사(same), 인수·상장폐지로 사라진 회사(gone), 주식을 주고받은 합병(into), 쪼개며 나눠 준 주식(spun), 새로 상장한 회사(new). 사고판 것과 구분한다
  perf.json    화면에 나오는 펀드가 공시한 종목을 그대로 들고 갔을 때 분기 수익률, S&P500
  scout.json   아직 화면에 없는 곳 가운데 성적이 좋은 곳, 새로 나타난 곳, 13F 없이 5% 공시만 내는 개인 가운데 시장보다 잘한 사람
을 만든다. 새 묶음이 나왔거나 펀드를 더한 날만 일한다. 필요한 것: pip install polars
사용: python3 scout.py          할 일이 있을 때만 셈
      python3 scout.py check    할 일이 있는지만 본다(need=1 또는 0)
      python3 scout.py force    무조건 셈. 자료 폴더를 정하려면 SCOUT_DIR
"""
import collections, concurrent.futures, datetime, gzip, html, io, json, math, os, re, sys, tempfile, threading, zipfile
try: import polars as pl
except ImportError: pl = None                            # check 만 할 때는 없어도 된다
from update import ALSO, APART, BAD, FIX, FUNDS, HALT, HERE, INTO as DEAL, KST, LOST, MOVE, OPT, OWN, SPUN, coder, corp, fails, get, korean, listed, load, mend, nice, notice, now, qn, save, symbols, tick, tickers

DIR = os.environ.get("SCOUT_DIR") or tempfile.mkdtemp()
PAGE = "https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets"
MON = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
SPY = "78462F103"
ETF = (r"(?i)\b(ETF|ETN|ISHARES|SPDR|VANGUARD (IND|SCOTT|WORLD|TAX|BD|STAR|WHITEHALL|SPECIAL|INTL|MUN|ADMIRAL|WELL)|INVESCO (QQQ|EXCH|EXCHANGE|DB|ACT)|PROSHARES|DIREXION|WISDOMTREE|SCHWAB STRATEGIC|SELECT SECTOR|GLOBAL X"
       r"|FIRST TR|VANECK|J ?P ?MORGAN EXCH|DIMENSIONAL|FLEXSHARES|PACER|INNOVATOR|AMPLIFY|GRANITESHARES|GRAYSCALE|SPROTT|FIDELITY (COMW|COVI|MERR)|CAPITAL GROUP|JANUS DETROIT|EXCHANGE.TRADED)\b")

# 새로 상장한 것처럼 보이지만 앞 분기에 벌써 거래되던 회사(비트마인: 25년 6월 5일 상장)
TRADED = {"2025-09-30": {"BMNR"}}
# 회사가 문을 닫으며 나눠 준 현금(한 주에 몇 달러). 마지막 값에 더해야 수익이 맞다(시그마디자인 18년 8월, 리안바이오 24년 3월)
CASH = {"2018-09-30": {"SIGM": 6.}, "2024-03-31": {"LIANY": 4.8}}
# 한 주에 받은 현금(달러)을 회사 공시로 확인한 합병. 마지막에 거래된 값으로 어림하지 않고, 이 현금에 바꿔 받은 주식(update.py 의 INTO 나 merged)의 분기말 값을 더한다
PAID = {"2018-06-30": {"TWX": 53.75, "MULE": 36}, "2018-09-30": {"HRG": 0}, "2019-03-31": {"SHPG": 90.99, "90130A101": 37.98},          # 21세기폭스는 현금과 주식 가운데 고르는 합병. 현금을 고르면 37.33달러에 디즈니 0.00584주(111.03달러)로, 바우포스트가 받은 디즈니 주식 수와 똑같다
        "2019-09-30": {"RHT": 190}, "2019-12-31": {"ONCE": 114.5, "CELG": 53.01, "GHDX": 27.5}, "2020-03-31": {"INXN": 0, "ACHN": 6.76, "FOMX": .57}, "2020-06-30": {"RTN": 0, "TSG": 29.61}, "2020-09-30": {"127686103": 12.41}, "2020-12-31": {"NBL": 0, "CCR": 0, "MVC": .39492},          # 셀진, 아킬리언, 포믹스, 조제닉스: 현금에 조건부 권리 값을 더함. 스타스: 플러터 0.2253주(131.41달러). 옛 시저스: 고르지 않았거나 현금을 고른 주주가 받은 값
        "2021-06-30": {"IPHI": 66}, "2021-12-31": {"89620X506": 18.5, "VER": 1.316}, "2022-03-31": {"SC": 41.5, "SEAH": 0, "ZGNX": 26.68},          # 베리트: 리얼티인컴을 거쳐 받은 오리온오피스 0.0705주(18.67달러)
        "2022-06-30": {"CERN": 95, "DIDIY": 2.95},          # 디디글로벌: 장외로 옮겨 계속 거래된 회사의 분기말 종가
        "2022-09-30": {"192479103": 220, "42365Q103": 7}, "2022-12-31": {"TWTR": 54.2, "G11196105": 148.5},
        "2023-09-30": {"PDCE": 0, "BKI": 75.87}, "2023-12-31": {"DEN": 0, "ATVI": 95, "VMW": 211.9}, "2025-03-31": {"EDR": 27.5},          # 브이엠웨어: 절반은 현금 142.5달러, 절반은 브로드컴 0.252주(1,116.25달러)
        "2025-09-30": {"ANSS": 199.91, "AKYA": .38}, "2025-12-31": {"MRUS": 97}, "2026-03-31": {"CYBR": 45, "ATXS": 8.55, "G2130T108": 0}, "2026-06-30": {"CUK": 0, "UDMY": 0}, "2026-09-30": {"G4405D107": 0}}          # 0 은 주식으로만 바꿔 준 합병
SHELL = re.compile(r"\bACQ|ACQUI|ACQU?I?ST")          # 스팩은 이름에 ACQUISITION 이 들어 있다. 13F 에는 줄여 적은 것도 많다
# 그 펀드만 다른 조건으로 바꿔 받은 합병 {(펀드, 분기, 사라진 회사): 한 분기에 몇 배}. 소프트뱅크는 스프린트 한 주에 T모바일 0.0884주만 받았다(다른 주주는 0.1026주). 0.0884주 × 104.15달러 ÷ 8.62달러
ALONE = {("softbank", "2020-06-30", "85207U105"): 1.068}


def bundles():
    """{분기말: 묶음 주소}. 24년부터는 '1~2월에 낸 것'처럼 달로 끊어 이름을 붙인다"""
    out = {}
    for u in re.findall(r'href="([^"]*form-13f-data-sets/[^"]*\.zip)"', get(PAGE).decode("utf-8", "ignore")):
        b = u.rsplit("/", 1)[1].lower()
        m = re.match(r"(\d{4})q(\d)_", b)
        if m: y, q = int(m[1]), int(m[2]) - 1; y, q = (y - 1, 4) if q == 0 else (y, q)
        else:
            m = re.match(r"01([a-z]{3})(\d{4})-", b)
            if not m: continue
            y, k = int(m[2]), MON[m[1]]; q = {12: 4, 1: 4, 3: 1, 6: 2, 9: 3}.get(k)
            if not q: raise RuntimeError("모르는 묶음 이름 " + b)
            if k == 1: y -= 1
        if y >= 2018: out["%d-%s" % (y, END[q])] = "https://www.sec.gov" + u
    return dict(sorted(out.items()))


def table(end, url):
    """한 묶음을 읽어 신고서마다 종목별 (금액 달러, 주식 수)로. 그 분기 것과, 뒤늦게 낸 지난 분기 것(p 가 end 보다 이르다)을 같이 담는다. 옵션과 전환사채는 뺀다"""
    p = os.path.join(DIR, end + ".zip"); f = [os.path.join(DIR, end + x) for x in (".x.parquet", ".s.parquet")]
    if all(map(os.path.exists, f)): return end
    if not os.path.exists(p): open(p + ".t", "wb").write(get(url, 180)); os.replace(p + ".t", p)
    z = zipfile.ZipFile(p)
    def rd(n, cols):
        f = next(x for x in z.namelist() if x.upper().endswith("/" + n + ".TSV") or x.upper() == n + ".TSV")
        return pl.read_csv(io.BytesIO(z.read(f)), separator="\t", quote_char=None, infer_schema=False, columns=cols, truncate_ragged_lines=True, encoding="utf8-lossy")
    day = lambda c: pl.col(c).str.to_date("%d-%b-%Y", strict=False)
    s = rd("SUBMISSION", ["ACCESSION_NUMBER", "FILING_DATE", "SUBMISSIONTYPE", "CIK", "PERIODOFREPORT"]).filter(pl.col("SUBMISSIONTYPE").str.starts_with("13F-HR"))
    s = s.with_columns(pl.col("CIK").cast(pl.Int64), day("FILING_DATE").alias("d"), day("PERIODOFREPORT").cast(pl.String).alias("p"), pl.col("SUBMISSIONTYPE").str.ends_with("/A").alias("fix")).filter(pl.col("p").is_between(pl.lit("2018-03-31"), pl.lit(end)))
    s = s.join(rd("COVERPAGE", ["ACCESSION_NUMBER", "AMENDMENTTYPE", "FILINGMANAGER_NAME", "FILINGMANAGER_CITY", "FILINGMANAGER_STATEORCOUNTRY"]), on="ACCESSION_NUMBER", how="left")
    s = s.select(pl.col("ACCESSION_NUMBER").alias("a"), "CIK", "d", "p", (pl.col("fix") & pl.col("AMENDMENTTYPE").fill_null("").str.contains("NEW")).alias("add"),
                 pl.col("FILINGMANAGER_NAME").str.strip_chars().alias("name"), pl.col("FILINGMANAGER_CITY").alias("city"), pl.col("FILINGMANAGER_STATEORCOUNTRY").alias("st"))
    h = rd("INFOTABLE", ["ACCESSION_NUMBER", "NAMEOFISSUER", "TITLEOFCLASS", "CUSIP", "VALUE", "SSHPRNAMT", "SSHPRNAMTTYPE", "PUTCALL"]).rename({"ACCESSION_NUMBER": "a"}).filter((pl.col("PUTCALL").fill_null("") == "") & (pl.col("SSHPRNAMTTYPE") == "SH")).join(s.select("a", "CIK", "d", "p"), on="a")
    h = h.with_columns(pl.col("VALUE").cast(pl.Float64, strict=False).alias("v"), pl.col("SSHPRNAMT").cast(pl.Float64, strict=False).alias("s"), pl.col("CUSIP").str.to_uppercase().str.zfill(9).alias("c")).filter((pl.col("s") > 0) & (pl.col("v") > 0))
    h = h.filter(~(pl.col("TITLEOFCLASS").fill_null("").str.strip_chars().str.to_uppercase().str.contains(OPT) & (pl.col("s") % 100 == 0)))          # 종목 칸에만 옵션이라고 적은 줄
    h = h.with_columns(pl.col("v") * pl.when(pl.col("d") < datetime.date(2023, 1, 1)).then(1000.).otherwise(1.))          # 23년 1월 전에 낸 것은 천 달러 단위
    h = h.group_by("a", "CIK", "p", "c").agg(pl.col("v").sum(), pl.col("s").sum(), pl.col("NAMEOFISSUER").first().alias("n"))
    k = h.filter(pl.col("p") == end)
    if k.height < 5e5 or k["CIK"].n_unique() < 4000: raise RuntimeError("%s 묶음이 너무 작음: %d줄 %d곳" % (end, k.height, k["CIK"].n_unique()))
    h.write_parquet(f[0]); s.write_parquet(f[1]); os.remove(p)
    return end


def quarter(q, qs):
    """한 분기에 낸 것과 뒤늦게 낸 것을 합친 (제출자·CUSIP 별 금액과 주식 수, 제출자)"""
    L = [e for e in qs if e >= q]; rd = lambda x: pl.concat([pl.scan_parquet(os.path.join(DIR, e + x)).filter(pl.col("p") == q) for e in L]).collect()
    h, s = rd(".x.parquet"), rd(".s.parquet").sort("CIK", "d", "a"); w = pl.scan_parquet(os.path.join(DIR, q + ".s.parquet")).filter(pl.col("p") == q).select("a").collect()
    for _ in range(2):                                                            # 단위를 잘못 낸 신고서: 종목별 가운데 값과 천 배 차이
        m = h.join(w, on="a").group_by("c").agg((pl.col("v") / pl.col("s")).median().alias("m"), pl.len().alias("k")).filter(pl.col("k") > 4)
        r = h.join(m, on="c").group_by("a").agg((pl.col("v") / pl.col("s") / pl.col("m")).median().alias("r")).with_columns(pl.when(pl.col("r") < .03).then(1000.).when(pl.col("r") > 30).then(.001).otherwise(1.).alias("f"))
        h = h.join(r.select("a", "f"), on="a", how="left").with_columns(pl.col("v") * pl.col("f").fill_null(1.)).drop("f")
    many = s.group_by("CIK").len().filter(pl.col("len") > 1).select("CIK"); H = {}
    for a, c, v, x, n in h.join(many, on="CIK").select("a", "c", "v", "s", "n").iter_rows(): H.setdefault(a, {})[c] = (v, x, n)
    rows = []
    for (cik,), g in s.join(many, on="CIK").group_by("CIK", maintain_order=True):       # 여러 번 낸 곳: 다시 낸 것은 바꾸고 추가분은 더한다. 추가분이라면서 전부 다시 낸 것도 바꾼다
        B = {}
        for a, add in g.select("a", "add").iter_rows():
            A = H.get(a, {}); again = sum(c in B and abs(B[c][1] - x) <= .005 * x for c, (_, x, _) in A.items())
            if add and not (B and 2 * again >= len(B)):
                for c, (v, x, n) in A.items():
                    if c not in B: B[c] = (v, x, n)
                    elif abs(B[c][1] - x) >= 1: B[c] = (B[c][0] + v, B[c][1] + x, n)
            elif A or not B: B = dict(A)
        rows += [(cik, c, *e) for c, e in B.items()]
    h = pl.concat([h.join(many, on="CIK", how="anti").select("CIK", "c", "v", "s", "n"), pl.DataFrame(rows, schema=["CIK", "c", "v", "s", "n"], orient="row", schema_overrides={"CIK": pl.Int64, "v": pl.Float64, "s": pl.Float64})])
    return h, s.group_by("CIK").agg(pl.col("name").last(), pl.col("city").last(), pl.col("st").last())


SPL = [10, 20, 5, 15, 4, 2, 3, 25, 30, 8, 12, 50, 40, 6, 7, 1.5, 1.25, 2.5, 35, 100]       # 점수가 똑같으면 흔한 배수로 본다
SPL += [k for k in (*range(2, 41), 45, 60, 70, 75, 80, 90, 120, 125, 150, 200, 250) if k not in SPL]
SPL += [1 / k for k in SPL]


word = lambda n: (re.findall(r"[A-Z0-9]{2,}", re.sub(r"\b(THE|NEW)\b", "", n.upper())) or [""])[0]
words = lambda n: set(re.findall(r"[A-Z]{2,}", n.upper()))
plain = lambda n: re.sub(r"\b(INC|CORP|CORPORATION|CO|LTD|LIMITED|PLC|N ?V|S ?A|AG|LP|LLC|HLDGS?|HOLDINGS?|NEW|COM|THE|DEL)\b|[^A-Z0-9]", "", n.upper())


def moved(A, B, seen, spac):
    """두 분기를 다 낸 곳만 견주어, 모두의 명세에서 한꺼번에 사라진 종목을 찾는다. 들고 있던 곳들이 똑같은 주식 수(또는 딱 떨어지는 배수)로
    새 종목을 들고 있으면 코드만 바뀐 회사, 아니면 인수·상장폐지. 앞 분기에 아무도 없다시피 하던 종목은 새로 상장한 회사. 스팩(spac)이 합병한 회사도 새로 상장한 것이다.
    seen 은 앞 분기까지 거래된 적이 있는 종목. ({옛 코드: (새 코드, 주식 수 배수, 옛 코드를 들고 있던 곳)}, {사라진 코드}, {새로 상장한 코드})"""
    both = A.select("CIK").unique().join(B.select("CIK").unique(), on="CIK"); A, B = A.join(both, on="CIK"), B.join(both, on="CIK")
    tot = lambda X, e: X.group_by("t").agg(pl.len().cast(pl.Int64).alias("n" + e), pl.col("s").sum().alias("s" + e), pl.col("v").sum().alias("v" + e), pl.col("n").mode().sort().first().alias("m" + e))
    x = tot(A, "a").join(tot(B, "b"), on="t", how="full", coalesce=True).with_columns(pl.col("na", "sa", "va", "nb", "sb", "vb").fill_null(0)); na, nb = pl.col("na"), pl.col("nb")
    left = x.filter((na >= 4) & (nb <= .4 * na)); on = x.filter((nb >= 3) & (na <= .12 * nb))
    off = left.filter((nb <= .12 * na) | (pl.col("sb") <= .12 * pl.col("sa")) & (pl.col("vb") <= .12 * pl.col("va")))          # 상장폐지된 주식은 몇 달 동안 몇십 곳이 그대로 적어 낸다(디지털브리지 285곳에서 40곳)
    J = A.join(left.select("t", "na"), on="t").join(B.join(on.select("t"), on="t"), on="CIK", suffix="1").with_columns((pl.col("s1") / pl.col("s")).alias("r"), (pl.col("v1") / pl.col("s1") / (pl.col("v") / pl.col("s"))).alias("q"))
    H = pl.concat([J.group_by("t", "t1").agg(((pl.col("r") / k - 1).abs() < .004).sum().cast(pl.Int64).alias("hit"), pl.len().alias("n"), pl.col("na").first(), (pl.col("q").median() * k).alias("q"), pl.lit(float(k)).alias("k")) for k in [1.] + SPL])
    # 모두가 조금씩 사고파는 큰 회사(엑슨모빌)는 딱 맞는 곳이 다섯에 하나쯤이다. 아무 관계 없는 두 종목이면 백에 하나도 안 맞는다
    H = H.filter(((pl.col("hit") >= 3) & (pl.col("hit") >= .25 * pl.col("n")) | (pl.col("hit") >= 8) & (pl.col("hit") >= .08 * pl.col("n"))) & (pl.col("n") >= .35 * na) & pl.col("q").is_between(.2, 5) & ~(pl.col("k").is_in([2.5, .4]) & pl.col("t").is_in(list(spac)))).sort(-pl.col("hit"), pl.col("q").log().abs(), "t1").unique("t", keep="first", maintain_order=True)          # 맞는 곳 수가 같으면 한 주 값이 가까운 쪽(스팩이 바뀌며 나온 주식과 신주인수권 가운데 주식)
    same = {t: (n, k, a) for t, n, k, a in H.select("t", "t1", "k", "na").iter_rows()}; into, was, new = {}, {}, set()
    for t, (n, _, _) in same.items(): into.setdefault(n, []).append(t)
    for t, m, v, gap in x.filter(na >= 4).select("t", "ma", "va", nb <= .4 * na).iter_rows(): was.setdefault(word(m), []).append((t, plain(m), v, gap))
    for t, a, b, v, m in on.select("t", "na", "nb", "vb", "mb").iter_rows():
        if t in into:
            if any(o in spac for o in into[t]): new.add(t)
            continue
        L = was.get(word(m), ())                         # 번호를 바꿨는데 주식 수가 안 맞는 회사(주식을 0.97대 1로 합친 퀴아젠). 이름이 같은 종목이 그 분기에 사라졌고 총액이 비슷하면 새로 상장한 것이 아니다
        if any(gap and o not in same and v >= .4 * w and (p == plain(m) or len(L) == 1 and len(word(m)) > 7) for o, p, w, gap in L): continue
        if a <= .02 * b or b >= 90 or t not in seen: new.add(t)
    return same, set(off["t"]) - set(same), new


def merged(A, B, K, gone):
    """주식을 주고받은 합병. 들고 있던 곳마다 사라진 종목 한 주에 똑같은 비율로 다른 종목이 늘었으면 산 것이 아니라 받은 것이다(CCR 한 주에 콘솔에너지 0.73주). 현금을 섞어 준 것도 잡힌다.
    종목이 많은 곳은 이것저것 사고팔아서 빼고 본다. {사라진 종목: [인수한 회사, 한 주에 받은 주식 수]}"""
    few = lambda x: x.join(x.group_by("CIK").len().filter(pl.col("len") <= 1500).select("CIK"), on="CIK").select("CIK", "t", "v", "s"); A, B, out = few(A), few(B), {}
    k = pl.DataFrame({"t": list(K) or ["-"], "k": list(K.values()) or [1.]}, schema={"t": pl.String, "k": pl.Float64})
    X = B.join(A.select("CIK", "t", pl.col("s").alias("s0")), on=["CIK", "t"], how="left").join(k, on="t", how="left").with_columns((pl.col("s") - pl.col("s0").fill_null(0) * pl.col("k").fill_null(1)).alias("d")).filter(pl.col("d") > 0)
    def look(t, X):
        z = A.filter(pl.col("t") == t).select("CIK", pl.col("s").alias("st"), pl.col("v").alias("vt"))
        if z.height < 4: return
        J = z.join(X, on="CIK").with_columns((pl.col("d") / pl.col("st")).alias("r"), (pl.col("v") / pl.col("s") * pl.col("d") / pl.col("vt")).alias("val")).filter(pl.col("r").is_between(.002, 50))
        G = pl.concat([J.with_columns((pl.col("r").log() / .002 + o).floor().cast(pl.Int64).alias("g")).group_by("t", "g").agg(pl.len().cast(pl.Int64).alias("hit"), pl.col("r").median(), pl.col("val").median()).with_columns((pl.col("hit").sum().over("t", pl.col("g") // 100) / 100).alias("by")) for o in (0, .5)])
        ok = (pl.col("hit") >= .12 * z.height) & (pl.col("val") < 2) | (pl.col("hit") >= .08 * z.height) & pl.col("val").is_between(.4, 1.7) | (pl.col("hit") >= 6) & (pl.col("hit") >= .03 * z.height)
        G = G.filter(pl.col("val").is_between(.15, 6) & (pl.col("hit") >= 3) & (ok | (pl.col("hit") >= 8) & (pl.col("hit") > 12 * pl.col("by")))).sort(-pl.col("hit"), "t", "r")          # by 는 둘레 비율에 흩어진 수. 그보다 훨씬 많이 몰려 있어도 합병
        if G.height: out[t] = [G["t"][0], float("%.4g" % G["r"][0])]
    for t in sorted(gone): look(t, X)
    if out:                                               # 두 회사가 한 회사로 합치면(CBS 와 바이어컴) 먼저 찾은 쪽에서 받은 만큼을 덜어내고 나머지를 다시 본다
        o = pl.DataFrame([(a, b, r) for a, (b, r) in out.items()], schema=["o", "t", "r"], orient="row"); g = A.rename({"t": "o"}).join(o, on="o").group_by("CIK", "t").agg((pl.col("s") * pl.col("r")).sum().alias("in"))
        X = X.join(o.select("t").unique(), on="t").join(g, on=["CIK", "t"], how="left").with_columns(pl.col("d") - pl.col("in").fill_null(0)).filter(pl.col("d") > 0)
        for t in sorted(set(gone) - set(out)): look(t, X)
    return out


def spun(A, B, K, no, P, unit):
    """회사를 쪼개며 주주에게 나눠 준 주식(GE 네 주에 GE버노바 한 주). 든 곳이 갑자기 늘어난 종목마다, 늘어난 주식 수가 앞 분기에 들고 있던 어느 종목의 주식 수에 똑같은 비율이면 산 것이 아니라 받은 것이다.
    이미 상장해 있던 자회사 주식을 나눠 준 것(델의 VM웨어)도 잡힌다. 지수를 따라 사는 곳은 아무 두 종목이나 비율이 같아서 종목이 많은 곳은 빼고 본다.
    번호만 바뀐 같은 회사(값이 똑같다)와, 다음 분기에 나눠 줄 주식을 미리 적어 낸 몇 곳(든 곳이 나눠 준 회사의 8%도 안 된다)은 뺀다.
    unit 은 이번에 유닛에서 보통주로 바뀐 스팩 {보통주: 유닛}. 같은 회사의 신주인수권만 받은 것으로 본다. P 는 종목마다 앞뒤 분기 한 주 값과 배수. {받은 종목: [[나눠 준 회사, 한 주에 받은 주식 수, 딱 맞는 곳, 둘 다 든 곳]]}"""
    nm = {t: word(n) for t, n in B.group_by("t").agg(pl.col("n").mode().sort().first()).iter_rows()}
    few = lambda x: x.join(x.group_by("CIK").len().filter(pl.col("len") <= 500).select("CIK"), on="CIK").select("CIK", "t", "v", "s"); A, B = few(A), few(B); both = A.select("CIK").unique().join(B.select("CIK").unique(), on="CIK"); A, B, out = A.join(both, on="CIK"), B.join(both, on="CIK"), {}
    kid = B.group_by("t").agg(pl.len().cast(pl.Int64).alias("b")).join(A.group_by("t").agg(pl.len().cast(pl.Int64).alias("a")), on="t", how="left").filter((pl.col("b") >= 4) & ((pl.col("a").fill_null(0) <= .12 * pl.col("b")) | (pl.col("b") >= 1.2 * pl.col("a") + 10))).select("t")
    k = pl.DataFrame({"t": list(K) or ["-"], "k": list(K.values()) or [1.]}, schema={"t": pl.String, "k": pl.Float64})
    X = B.join(kid, on="t").join(A.select("CIK", "t", pl.col("s").alias("s0")), on=["CIK", "t"], how="left").join(k, on="t", how="left").with_columns((pl.col("s") - pl.col("s0").fill_null(0) * pl.col("k").fill_null(1)).alias("d")).filter(pl.col("d") > 0)
    J = X.select("CIK", pl.col("t").alias("kid"), "d", (pl.col("d") * pl.col("v") / pl.col("s")).alias("vd")).join(A.filter(~pl.col("t").is_in(list(no))), on="CIK").filter(pl.col("t") != pl.col("kid"))
    J = J.select("CIK", "kid", "t", (pl.col("d") / pl.col("s")).alias("r"), (pl.col("vd") / pl.col("v")).alias("val")).filter(pl.col("r").is_between(.002, 50) & (pl.col("val") < 3))
    J = J.filter(~pl.col("t").is_in(list(unit)) | ~pl.col("kid").is_in(list(unit.values())) & (pl.col("t").replace_strict(nm, default="-") == pl.col("kid").replace_strict(nm, default="")))
    tidy = pl.any_horizontal([(pl.col("r") * n).round().is_between(1, 5) & (((pl.col("r") * n).round() - pl.col("r") * n).abs() < .005 * n * pl.col("r")) for n in range(1, 11)])          # 네 주에 한 주처럼 떨어지는 비율
    px, had, m = B.group_by("t").agg((pl.col("v") / pl.col("s")).median().alias("pk"), pl.len().cast(pl.Int64).alias("nb")).rename({"t": "kid"}), A.group_by("t").agg(pl.len().cast(pl.Int64).alias("na")), P.filter(pl.col("t") == "SPY")["g"][0]
    for i in range(3):                                    # 나눠 준 회사의 주식이 두 종류면(리버티글로벌) 앞에서 찾은 것을 안 든 곳만 다시 본다
        n = J.group_by("kid", "t").agg(pl.len().cast(pl.Int64).alias("n"))
        G = pl.concat([J.with_columns((pl.col("r").log() / .002 + o).floor().cast(pl.Int64).alias("bin")).group_by("kid", "t", "bin").agg(pl.len().cast(pl.Int64).alias("hit"), pl.col("r").median()) for o in (0, .5)])
        G = G.filter((pl.col("hit") >= 6) | (pl.col("hit") >= 4) & tidy).sort(-pl.col("hit"), "r").unique(["kid", "t"], keep="first", maintain_order=True).join(n, on=["kid", "t"]).join(P.select("t", "p0", "g"), on="t").join(px, on="kid").join(had, on="t").with_columns((pl.col("r") * pl.col("pk") / pl.col("p0")).alias("val"), (pl.col("pk") / pl.col("p0") / pl.col("g")).alias("eq"))
        G = G.filter((pl.col("nb") >= .08 * pl.col("na")) & ((pl.col("eq") - 1).abs() > .003) & ((pl.col("r") * pl.col("eq") - 1).abs() > .003))
        G = G.filter((pl.col("val") < .95) & ((pl.col("g") + pl.col("val")) / m).is_between(.4, 1.9)).with_columns(pl.col("hit").max().over("kid").alias("top"))          # 나눠 준 만큼 회사 값이 내렸어야 한다
        G = G.with_columns((pl.col("hit") >= .6 * pl.col("top")).sum().over("kid").alias("like")).filter((pl.col("hit") == pl.col("top")) & (pl.col("like") < 4) & (pl.col("hit") >= (.08 if not i else .25) * pl.col("n"))).sort("kid", "t").unique("kid", keep="first", maintain_order=True)          # 한 회사가 여러 이름으로 낸 명세는 모든 종목의 비율이 같다
        if i: G = G.filter(pl.col("kid").is_in(list(out)))
        if not G.height: break
        for a, t, *e in G.select("kid", "t", "r", "hit", "n").iter_rows(): out.setdefault(a, []).append([t, float("%.4g" % e[0]), *e[1:]])
        J = J.join(G.select("kid"), on="kid").join(J.join(G.select("kid", "t"), on=["kid", "t"]).select("CIK", "kid"), on=["CIK", "kid"], how="anti")
    return out


def twins(qs, C):
    """같은 종목 코드를 돌려쓴 다른 회사의 옛 CUSIP(판도라가 쓰던 P 를 퓨어스토리지가, 슈퍼너스를 산 인디비어가 SUPN 을 이어받음). 회사 번호도 이름도 다르고,
    둘이 값이 다른 채로 두 분기 넘게 같이 있었거나, 하나가 사라지고 두 분기 넘게 지나 다른 하나가 나온 것. 나중까지 있는 쪽(같으면 나중에 나온 쪽)이 코드를 갖는다"""
    by, R, word, out = {}, {}, lambda n: (re.findall(r"[A-Z0-9]+", n.upper().replace("THE ", "")) or [""])[0], []
    for c in C:
        if tick(c, C) not in ("", c): by.setdefault(tick(c, C), []).append(c)
    by = {t: L for t, L in by.items() if len({c[:6] for c in L}) > 1}; W = [c for L in by.values() for c in L]
    for i, q in enumerate(qs):
        for c, k, p, n in pl.scan_parquet(os.path.join(DIR, q + ".x.parquet")).filter((pl.col("p") == q) & pl.col("c").is_in(W)).group_by("c").agg(pl.col("CIK").n_unique().alias("k"), (pl.col("v") / pl.col("s")).median().alias("m"), pl.col("n").mode().sort().first()).collect().iter_rows():
            if k > 2: R.setdefault(c, {})[i] = (k, p, word(n))
    for t, L in by.items():
        L = sorted((c for c in L if c in R), key=lambda c: (max(R[c]), min(R[c]), c))
        for a, b in ((a, b) for i, a in enumerate(L) for b in L[i + 1:] if a[:6] != b[:6] and R[a][max(R[a])][2] != R[b][min(R[b])][2]):
            both = [i for i in R[a] if i in R[b] and .25 < R[a][i][0] / R[b][i][0] < 4 and not .97 < R[a][i][1] / R[b][i][1] < 1.03]
            if len(both) > 1 or min(R[b]) - max(R[a]) > 1: out.append(a)
    return sorted(set(out))


def ends(q, want, seen):
    """석 달 동안의 값. 결제 불이행 파일에 날마다 전날 종가가 같이 적혀 있다. {CUSIP: {날짜: 한 주 값}}. 읽는 김에 거래된 적이 있는 CUSIP 을 seen 에 모은다"""
    y, m, P = int(q[:4]), int(q[5:7]), {}; last = q.replace("-", ""); nx = "%d%02da" % ((y, m + 1) if m < 12 else (y + 1, 1))
    for n in ["%d%02d%s" % (y, k, h) for k in range(m - 2, m + 1) for h in "ab"] + [nx]:
        p = os.path.join(DIR, "cnsfails" + n + ".zip")
        if not os.path.exists(p):
            if n not in fails():
                if n != nx: print("결제 불이행 파일 없음", n, flush=True)
                continue
            open(p + ".t", "wb").write(get(fails()[n])); os.replace(p + ".t", p)
        z = zipfile.ZipFile(p)
        for ln in z.read(z.namelist()[0]).decode("latin-1").splitlines()[1:]:
            r = ln.split("|")
            if len(r) < 6: continue
            if n != nx: seen.add(r[1])
            if r[1] in want and re.fullmatch(r"\d*\.?\d+", r[5].strip()): P.setdefault(r[1], {})[r[0]] = float(r[5])
    end = (datetime.date(y, m, int(q[8:])) + datetime.timedelta(5)).strftime("%Y%m%d")
    for D in P.values():                                  # 분기 마지막 날 종가는 다음 분기 첫 줄에 적혀 있다. 장외로 옮겨 계속 거래되는 회사(디디글로벌, 인텔샛)의 분기말 값
        for x in sorted(x for x in D if x > last)[0 if min(x for x in [*D, "9"] if x > last) > end else 1:]: del D[x]
    return {c: D for c, D in P.items() if D}


def close(D, N, r, p1, pure):
    """사라진 종목 한 주가 분기말에 얼마가 되었나. D 는 그 종목의 날마다 값, N 은 인수한 회사의 날마다 값, r 은 한 주에 받은 주식 수, p1 은 인수한 회사의 분기말 값.
    받은 주식은 분기말까지 들고 간 것으로, 현금은 받은 그대로 센다. 현금은 마지막 값에서 그날 받은 주식 값을 뺀 나머지(8%도 안 되면 주식으로만 바꿔 준 합병). 합치며 새로 생긴 회사는 첫날 값이 1.00 으로 적혀 있어 뺀다(케스트럴, 새 시그나).
    pure 는 현금이 없는 것이 분명한 것. 앞 분기에 없던 회사나 이번에 이름을 바꾼 회사의 주식으로 한 주씩 바꿨거나(스팩 합병), 같은 회사가 주식을 합치며 번호만 바꿨다(컨테이너스토어). 전부터 있던 회사와 한 주씩 바꾼 합병에는 현금을 얹어 준 것도 있다(셀진)"""
    if p1 and pure: return r * p1
    N = {x: v for x, v in (N or {}).items() if p1 and .3 * p1 < v < 3 * p1}
    L = sorted(D); e = D[L[-1]]; d = next(x for i, x in enumerate(L) if all(D[y] == e for y in L[i:]))          # 거래가 끝난 뒤에도 몇 주 동안 마지막 값이 그대로 적힌다
    day = lambda x: datetime.date(int(x[:4]), int(x[4:6]), int(x[6:8])); n = min(N or (), key=lambda x: abs(day(x) - day(d)), default=None)
    if not p1 or not n or abs(day(n) - day(d)).days > 7: return e
    s = r * N[n] / e; return r * p1 + (e * (1 - s) if s < .92 else 0) if s < 1.5 else e


def splits(A, B):
    """두 분기를 다 낸 곳의 주식 수가 한꺼번에 k배가 된 종목. {종목: k}. 값도 그만큼 거꾸로 움직였어야 한다. 회사 재무 자료에 적힌 분할과 맞춰 보고 정한 기준"""
    J = A.join(B, on=["CIK", "t"], suffix="1").with_columns((pl.col("s1") / pl.col("s")).alias("r"), (pl.col("v1") / pl.col("s1") / (pl.col("v") / pl.col("s"))).alias("q"))
    near = lambda k, d: ((pl.col("r") / k - 1).abs() < d).sum()
    # 주식으로 준 배당(이타우 100주에 10주)은 비율이 제각각이라 목록에 없다. 다섯 곳 넘게 똑같이 늘었고 그대로인 곳보다 훨씬 많은 것
    d = pl.concat([J.filter(pl.col("r").is_between(1.02, 1.6)).with_columns((pl.col("r").log() / .003 + o).floor().alias("bin")).group_by("t", "bin").agg(pl.len().cast(pl.Int64).alias("hit"), pl.col("r").median().alias("k")) for o in (0, .5)]).sort("hit", "k", descending=[True, False]).unique("t", keep="first", maintain_order=True)
    d = d.join(J.group_by("t").agg(pl.len().cast(pl.Int64).alias("n"), pl.col("q").median(), near(1, .003).cast(pl.Int64).alias("one")), on="t").filter((pl.col("hit") >= 5) & (pl.col("hit") >= .12 * pl.col("n")) & (pl.col("hit") >= 3 * pl.col("one")) & (pl.col("q") * pl.col("k")).is_between(.5, 1.6))
    paid = {t: round(k, 3) for t, k in d.select("t", "k").iter_rows()}
    # 1% 안팎으로 조금씩 주는 배당(서던코퍼는 분기마다 준다). 천 주 넘게 든 곳 가운데 똑같이 늘어난 곳이 그대로인 곳의 세 배를 넘는 것. 받은 것뿐인데 더 산 것으로 보이면 안 된다
    J1 = J.filter(pl.col("s") >= 1000); d = pl.concat([J1.filter(pl.col("r").is_between(1.004, 1.03)).with_columns((pl.col("r") / .0006 + o).floor().alias("bin")).group_by("t", "bin").agg(pl.len().cast(pl.Int64).alias("hit"), pl.col("r").median().alias("k")) for o in (0, .5)]).sort("hit", "k", descending=[True, False]).unique("t", keep="first", maintain_order=True)
    d = d.join(J1.group_by("t").agg(pl.len().cast(pl.Int64).alias("n"), near(1, .0003).cast(pl.Int64).alias("one")), on="t").filter((pl.col("hit") >= 6) & (pl.col("hit") >= .05 * pl.col("n")) & (pl.col("hit") >= 3 * pl.col("one")))
    paid = {**{t: round(k, 4) for t, k in d.select("t", "k").iter_rows()}, **paid}
    g = J.group_by("t").agg(pl.len().alias("n"), pl.col("q").median().alias("qm"), (3 * near(1, .006) + near(1, .15)).alias("one"), near(1, .15).alias("st"))
    g = g.filter((pl.col("qm") < .82) | (pl.col("qm") > 1.22) | (pl.col("n") >= 5) & (pl.col("st") < .3 * pl.col("n")))       # 값은 그대로인데 모두의 주식 수가 바뀐 것도 본다(주식을 합치면서 회사도 쪼갠 허니웰)
    J = J.join(g, on="t").select("t", "r", "qm", "n", "one")
    C = pl.concat([J.filter((pl.col("qm") * k).is_between(.12, 6)).group_by("t").agg(near(k, .006).alias("hit"), (3 * near(k, .006) + near(k, .15)).alias("sc"), pl.col("n").first(), pl.col("one").first(), pl.col("qm").first()).with_columns(pl.lit(float(k)).alias("k"), pl.lit(i).alias("o")) for i, k in enumerate(SPL)])
    C = C.filter(pl.col("hit") >= 1).sort("sc", "hit", "o", descending=[True, True, False]).unique("t", keep="first"); hit, n = pl.col("hit"), pl.col("n")
    big, fit = ~pl.col("k").is_between(.26, 3.9), (pl.col("qm") * pl.col("k")).is_between(.3, 3.4) & ~pl.col("qm").is_between(.82, 1.22)
    ok = (pl.col("sc") > 1.3 * pl.col("one")) & ((n < 5) | (pl.col("sc") >= .25 * n))
    ok &= pl.when(big).then((n < 5) | (hit >= .03 * n)).otherwise((hit >= 2) & ((hit >= .12 * n) | (hit >= 15)))       # 두세 배까지는 사고팔다가도 우연히 맞는 곳이 나온다
    ok &= fit | (hit >= 3) & ((hit >= .2 * n) | (hit >= 12) & (hit >= .1 * n))       # 값만 보면 분할 같지 않은 것은 주식 수가 더 딱 맞아야 한다
    return {**paid, **dict(C.filter(ok | big & fit & (hit >= 2) & (hit >= .15 * n)).select("t", "k").iter_rows())}


def brief(n):
    """영문 이름에서 꼬리말을 뗀다. 한글 이름과 소개는 who.json 에 적고 화면이 붙인다"""
    s = re.sub(r"[,.]|\b(LLC|L P|LP|LLP|LTDA?|LIMITED|INC|PTE|PTY|GMBH|CORP|CO|JOINT STOCK)\b|[/(].*", " ", re.sub(r"\bL\.P\.|\bL\.L\.C\.", " ", n), flags=re.I).strip()
    x = re.sub(r"\s+(((LIFE|SCIENCES?|GLOBAL|CAPITAL|MANAGEMENT|PARTNERS|ADVISORS|ADVISORY|ADVISERS?|INVESTMENTS?|ASSET|FUNDS?|ASSOCIATES|SOLUTIONS|INVESTORS|COMPANY|II)\b\s*)+)$", "", s, flags=re.I) or s
    return " ".join(w.capitalize() if w == w.upper() and len(w) > 4 else w for w in (x if len(x) > 1 else s).split())


def main():
    old = load("scout.json", {}); L = bundles(); qs = list(L); ids = [F[0] for F in FUNDS]
    need = old.get("end") != qs[-1] or "redo" in old or set(ids) != set(load("perf.json", {"f": {}})["f"]) or "force" in sys.argv       # 새 묶음이 나왔거나 펀드 목록이 바뀐 날
    if "check" in sys.argv: return print("need=%d" % need)
    if not need: return print("할 일 없음", qs[-1])
    print("분기", len(qs), qs[0], qs[-1], flush=True)
    with concurrent.futures.ThreadPoolExecutor(3) as ex:
        for q in ex.map(lambda q: table(q, L[q]), qs[::-1]): print("읽음", q, flush=True)         # 새 묶음부터 읽어 이상하면 바로 멈춘다
    C = symbols(set()); T = sorted({*load("corp.json", {}).get("twin", ()), *twins(qs, C)}); C.update({c: c for c in T})
    # CUSIP 자리에 0만 적은 줄은 회사가 제각각이라 뺀다(보유 종목을 한 줄로 뭉쳐 낸 곳이 있다)
    cm = pl.DataFrame({"c": list(C), "t": [tick(c, C) or c for c in C]})
    coded = lambda h: h.filter(~pl.col("c").str.contains("^0{6}")).join(cm, on="c", how="left").with_columns(pl.col("t").fill_null(pl.col("c"))).group_by("CIK", "t").agg(pl.col("v").sum(), pl.col("s").sum(), pl.len().alias("u"), pl.col("n").first())
    inv = {}
    for c in C: inv.setdefault(tick(c, C) or c, []).append(c)
    K, RET, META, WHO, SP, REN, GO, ON, G, PX, INTO, NEXT, SPIN = {}, [], [], [], {}, {}, {}, {}, {}, {}, {}, {}, {}; D = {F[0]: load("f/%s.json" % F[0], {"raw": {}}) for F in FUNDS}
    prev, seen, life = None, set(), {}                    # life 는 종목마다 [처음 값, 가장 싼 값]
    for q in qs:
        h, man = quarter(q, qs); strange(q, h, C, D, PX); h = coded(h)
        px = h.group_by("t").agg((pl.col("v") / pl.col("s")).median().alias("p"), pl.len().alias("k"), pl.col("n").mode().sort().first().alias("n"))
        e = h.join(px.select("t", pl.col("n").str.contains(ETF).alias("etf")), on="t").with_columns((pl.col("v") / pl.col("v").sum().over("CIK")).alias("w"))
        META.append(e.group_by("CIK").agg(pl.col("v").sum().alias("aum"), pl.len().alias("cnt"), (1 / (pl.col("w") ** 2).sum()).alias("en"), pl.col("w").filter(pl.col("etf")).sum().alias("etf"), pl.col("w").max().alias("w1")).with_columns(pl.lit(q).alias("q")))
        WHO.append(man.with_columns(pl.lit(q).alias("q")))
        spy = h.filter(pl.col("t") == "SPY"); SP[q] = float((spy["v"] / spy["s"]).median())
        if prev is not None:
            a_, h0, px0 = prev; one = lambda x: x.filter(pl.col("u") == 1).select("CIK", "t", "v", "s")
            # 스팩은 이름에 ACQUISITION 이 들어 있거나, 10달러 언저리에서 나와 그 밑으로 안 내려간다(주주가 10달러를 돌려받을 수 있다)
            spac = {t for t, (p, low) in life.items() if p and p <= 12.5 and low >= 9.5} | {t for t, n in px0.select("t", "n").iter_rows() if SHELL.search(n.upper())}
            ren, off, ON[q] = moved(h0, h, {t for t in inv if not seen.isdisjoint(inv[t])}, spac); GO[q] = off; on = dict(h.group_by("t").len().iter_rows())
            for t, (n, _, a) in ren.items():              # 분기가 끝나고 바뀐 번호를 미리 적어 낸 곳들 때문에 앞 분기에 새로 상장한 것처럼 보이던 회사
                if a > .3 * on[n]: ON.get(a_, set()).discard(n)
            for t in MOVE:
                for b, n in MOVE[t]:
                    if b == q: ren[t] = (n, 1, 0); off.discard(t); ON.get(a_, set()).discard(n); (ON[q].add if t in spac else ON[q].discard)(n)
            off |= set(LOST.get(q, ())); ON[q] -= TRADED.get(q, set()); rk = {n: k for t, (n, k, _) in ren.items() if k != 1 and t not in APART}; ren = {t: n for t, (n, _, _) in ren.items()}
            for t in APART & set(ren): off.add(t); ON[q].add(ren.pop(t))
            for t in ren: REN.setdefault(t, []).append([q, ren[t]])
            unit = {ren[t]: t for t in spac & set(ren)}
            if ren:                                                               # 코드가 바뀐 회사는 앞 분기 명세도 새 코드로
                h0 = h0.with_columns(pl.col("t").replace(ren)).group_by("CIK", "t").agg(pl.col("v").sum(), pl.col("s").sum(), pl.col("u").sum(), pl.col("n").first()); px0 = px0.with_columns(pl.col("t").replace(ren)).sort("k", "p", descending=True).unique("t", keep="first", maintain_order=True)
            k = K[q] = {**rk, **splits(one(h0), one(h)), **{t: x for (b, t), x in FIX.items() if b == q}}; cd = lambda x: tick(x, C) or x if x in C else x; kd = pl.DataFrame({"t": list(k) or ["-"], "k": list(k.values()) or [1.]}, schema={"t": pl.String, "k": pl.Float64})
            P = px0.select("t", pl.col("p").alias("p0"), pl.col("k").alias("k0")).join(px.select("t", pl.col("p").alias("p1"), pl.col("k").alias("k1")), on="t").join(kd, on="t", how="left").with_columns(pl.col("k").fill_null(1.)).with_columns((pl.col("p1") * pl.col("k") / pl.col("p0")).alias("g"))
            P = P.with_columns(pl.when(pl.col("t").is_in(list(HALT))).then(1.).when((pl.col("k0") > 2) & (pl.col("k1") > 2) & (pl.col("g").is_between(.02, 12) | (pl.min_horizontal("k0", "k1") >= 20))).then(pl.col("g")).otherwise(None).alias("g")).filter(~pl.col("t").is_in(list(off)))          # 스무 곳 넘게 든 종목은 99% 내린 것도 열 배 오른 것도 진짜다
            sp = {**spun(h0, h, k, off | spac, P, unit), **{cd(t): [[cd(o), r] for o, r in L] for t, L in SPUN.get(q, {}).items()}}; SPIN[q] = {t: [e[:2] for e in L if e[0] in inv] for t, L in sp.items() if t in inv and any(e[0] in inv for e in L)}
            sp = pl.DataFrame([(a, t, r) for t, L in sp.items() for a, r, *_ in L] or [("-", "-", 0.)], schema=["t", "kid", "r"], orient="row").join(px.select(pl.col("t").alias("kid"), "p"), on="kid").group_by("t").agg((pl.col("r") * pl.col("p")).sum().alias("in"))
            P = P.join(sp, on="t", how="left").with_columns(pl.col("g") + pl.col("in").fill_null(0) / pl.col("p0")).select("t", "g", "k")          # 회사를 쪼개며 받은 주식 값도 수익이다
            n0, n1 = (dict(x.select("t", "n").iter_rows()) for x in (px0, px)); swap = merged(h0, h, k, off if q in qs[-13:] else off & set(inv))
            swap = {t: e for t, e in swap.items() if not SHELL.search(n1.get(e[0], "").upper()) or n1[e[0]].split()[0] == n0.get(t, "-").split()[0]}          # 갓 상장한 스팩은 남의 회사를 인수하지 않는다. 똑같은 수를 산 것이 우연히 겹쳤다(소셜캐피탈5 와 페리도트2)
            INTO[q] = {t: e for t, e in swap.items() if t in inv and e[0] in inv}          # 최근 3년은 우리 펀드가 안 든 회사의 합병도 본다(개인 표)
            NEXT[q] = {**swap, **{cd(t): (cd(n), r) for t, (n, r) in DEAL.get(q, {}).items()}}; hand = {cd(t) for t in DEAL.get(q, {})}; deal = {t: e for t, e in NEXT[q].items() if t in off and (e[0] not in k or t in hand)}
            who = {c: t for t in off | {n for n, _ in deal.values()} for c in inv.get(t, [t])}; day = {}; p1 = dict(px.select("t", "p").iter_rows())
            for c, D1 in ends(q, set(who), seen).items(): d = day.setdefault(who[c], {}); d.update({x: v for x, v in D1.items() if v != 1 or x not in d})          # 번호가 바뀐 첫날의 1.00 이 옛 번호의 값을 덮지 않게
            own = lambda t: {c[:6] for c in inv.get(t, [t])}; big = dict(px0.select("t", "k").iter_rows())
            fin, paid, was = {}, PAID.get(q, {}), dict(px0.select("t", "p").iter_rows())
            for t in off:
                n, r = deal.get(t, (None, 0)); s = p1.get(n)
                if t in paid and (s or not n) or s and t not in day and was.get(t) and .5 < r * s / was[t] < 1.6: fin[t] = r * (s or 0) + paid.get(t, 0)          # 조건을 아는 합병이거나, 분기 첫날 합병해서 거래된 값이 없는 것(아테네홀딩)
                elif t in day: fin[t] = close(day[t], day.get(n), r, s, bool(n) and (r == 1 and (big.get(n, 0) < 3 or n in ren.values()) or not own(t).isdisjoint(own(n)))) + CASH.get(q, {}).get(t, 0)
            z = pl.DataFrame({"t": list(fin) or ["-"], "e": list(fin.values()) or [0.]}, schema={"t": pl.String, "e": pl.Float64}).join(px0.select("t", "p"), on="t").with_columns((pl.col("e") / pl.col("p")).alias("g"), pl.lit(1.).alias("k")).filter(pl.col("g") < 6)
            P = pl.concat([P, z.select("t", "g", "k")])                           # 사라진 종목은 마지막 값이나 바꿔 받은 주식으로 셈을 닫는다
            G[q] = dict(P.filter(pl.col("g").is_not_null()).select("t", "g").iter_rows())
            X = h0.select("CIK", "t", "v", "s").join(P, on="t", how="left").join(h.select("CIK", "t", pl.col("v").alias("v1"), pl.col("s").alias("s1")), on=["CIK", "t"], how="full", coalesce=True)
            X = X.with_columns(pl.col("k").fill_null(1.), pl.col("s").fill_null(0.), pl.col("s1").fill_null(0.), pl.col("v").fill_null(0.), pl.col("v1").fill_null(0.))
            X = X.with_columns((pl.col("s") * pl.col("k")).alias("s0"), (~pl.col("t").is_in(list(off)) & ((pl.col("s") > 0) | ~pl.col("t").is_in(list(ON[q])))).alias("use"))
            X = X.with_columns(pl.when(pl.col("s1") > 0).then(pl.col("v1") * pl.col("s0") / pl.col("s1")).otherwise(pl.col("v") * pl.col("g").fill_null(1.)).alias("nt"))          # 하나도 안 사고팔았다면 지금 얼마였을지
            part = lambda c: pl.col(c) / pl.col(c).filter(pl.col("use")).sum()          # 갈아탄 몫은 그 비중과 실제 비중의 차이. update.py 의 stay() 와 같은 셈
            RET.append(X.group_by("CIK").agg((pl.col("v") * pl.col("g")).sum().alias("up"), pl.col("v").filter(pl.col("g").is_not_null()).sum().alias("dn"), pl.col("v").sum().alias("v0"), pl.col("v1").sum().alias("v1"), ((part("v1") - part("nt")).abs().filter(pl.col("use")).sum() / 2).fill_nan(None).alias("to"))
                .filter((pl.col("v0") > 0) & (pl.col("v1") > 0)).with_columns(pl.lit(q).alias("q"), pl.when(pl.col("dn") > .6 * pl.col("v0")).then(pl.col("up") / pl.col("dn") - 1).alias("r")))
        for t, p in px.select("t", "p").iter_rows(): e = life.setdefault(t, [p if prev else None, p]); e[1] = min(e[1], p)
        prev = (q, h, px); print(qn(q), "제출", man.height, "총액", round(h["v"].sum() / 1e12, 1), "조 달러, 분할", len(K.get(q, {})), "코드 바뀜", sum(e[-1][0] == q for e in REN.values()), "사라짐", len(GO.get(q, [])), "새로 상장", len(ON.get(q, [])), "마지막 값", len(fin) if len(K) else 0, flush=True)
    R, M, W = pl.concat(RET), pl.concat(META), pl.concat(WHO)
    mine = {tick(c, C) or c for c in C}; pick = lambda D: {q: sorted(t for t in D[q] if t in mine) for q in D}
    save("corp.json", {"twin": T, "gone": pick(GO), "into": INTO, "spun": SPIN, "new": pick(ON), "same": {t: L for t, L in sorted(REN.items()) if t in mine and all(n in mine for _, n in L)}, "px": PX})
    out(qs, K, R, M, W, SP, prev, C, G, REN, NEXT)
    if BAD and "GITHUB_OUTPUT" in os.environ: open(os.environ["GITHUB_OUTPUT"], "a").write("bad=1\n")          # 나머지는 올리고, 작업은 실패로 남긴다


def strange(q, h, C, D, PX):
    """우리 펀드 명세에서 한 주 값이 다른 제출자들과 크게 다른 줄. 금액이나 주식 수를 잘못 적은 것이라 update.py 가 여기 적은 값으로 고쳐 센다. {분기: {CUSIP: 한 주 값}}"""
    m = {c: p for c, p in h.filter(pl.col("c").is_in(list(C))).group_by("c").agg((pl.col("v") / pl.col("s")).median().alias("p"), pl.len().alias("k")).filter(pl.col("k") > 4).select("c", "p").iter_rows()}
    L = {c: round(m[c], 4) for d in D.values() for c, (_, v, s) in d["raw"].get(q, {"h": {}})["h"].items() if c in m and v >= .02 and c[6:8].isdigit() and not .6 < 1e6 * v / s / m[c] < 1.67}          # 채권 번호로 적은 주식은 값이 아니라 번호가 틀린 것
    for f, d in D.items():                                # 신고서 한 장이 통째로 다른 날 값이거나(아크 2Q22) 금액 줄이 밀린 것(링고토 4Q22)
        X = [(c, v, abs(1e6 * v / s / m[c] - 1) > .05) for c, (_, v, s) in d["raw"].get(q, {"h": {}})["h"].items() if c in m and v > 0]
        if len(X) > 9 and sum(v for _, v, x in X if x) > .5 * sum(v for _, v, _ in X): L.update({c: round(m[c], 4) for c, _, _ in X}); L.setdefault("~", []).append(f)
    if L: PX[q] = dict(sorted(L.items()))


def renamed(L, qs):
    """새 번호로 냈을 뿐 전부터 내던 곳(이름을 바꾼 아이온·크라이거, 다른 번호로 잘못 낸 AEW). 처음 낸 명세가 다른 번호의 그 분기나 앞 분기 명세와 크게 겹친다"""
    out, word = set(), lambda n: (re.findall(r"[A-Z0-9&]+", n.upper()) or [""])[0]
    for q in {e["first"] for e in L}:
        B, nm = [], {}
        for e in (q, qs[qs.index(q) - 1]):
            h, m = quarter(e, qs); nm.update(m.select("CIK", "name").iter_rows()); B.append(h.with_columns((pl.col("v") / pl.col("v").sum().over("CIK")).alias("w")).select("CIK", "c", "w"))
        a = B[0].filter(pl.col("CIK").is_in([e["CIK"] for e in L if e["first"] == q]))
        for b in B:
            x = a.join(b, on="c", suffix="2").filter(pl.col("CIK") != pl.col("CIK2")).group_by("CIK", "CIK2").agg(pl.min_horizontal("w", "w2").sum().alias("x")).filter(pl.col("x") > .3)
            out |= {c for c, d, v in x.iter_rows() if v > .7 or word(nm[c]) == word(nm[d])}
    return out


# 사람 이름이 아닌 것(회사·펀드·기관)
FIRM = (r"(?i)[^A-Za-z'. -]|\b(INC|LLC|LP|LLP|LTD|LTDA|LIMITED|CORP|CORPORATION|CO|COMPANY|COMPANIES|PLC|TRUST|BANK|GROUP|PARTNERS|PARTNERSHIP|HOLDINGS?|HOLDCO|CAPITAL|MANAGEMENT|ADVIS[OE]RS?|ADVISORY|FUNDS?|INVEST\w*|ASSETS?|SA|S\.A|AG|NV|N\.V|SE|AB|KG|ASA|SPA|GMBH|PTE|BV|B\.V|L\.P|SCA|SARL|ZRT|\w*BANCORP\w*"
        r"|BANCSHARES|PBC|FOUNDATION|ASSOCIATES|INTERNATIONAL|GLOBAL|FINANCIAL|INSURANCE|SECURITIES|VENTURES?|EQUITY|REALTY|PROPERTIES|TECHNOLOG\w+|PHARMA\w*|THERAPEUTICS|BIO\w*|ENERGY|RESOURCES|INDUSTRIES|SYSTEMS?|SOLUTIONS|SERVICES|ENTERPRISES|ACQUISITION|SPONSOR|MEDICAL|HEALTH\w*|PENSION\w*|SUPERANNUATION|AKTIENGESELLSCHAFT|\w+AKTIEBOLAGET|STRS)\b")
BOSS = r"(?i)\b(chief (executive|financial|operating)|executive chairman|chairman of the board|president|founder|CEO)\b[^.;]{0,70}\b(issuer|the company)\b"


def kept(name, url):
    p = os.path.join(DIR, name)
    if not os.path.exists(p): b = get(url); t = "%s.%d" % (p, threading.get_ident()); open(t, "wb").write(b); os.replace(t, p)
    return open(p, "rb").read()


def stake(acc, cik, xml, who):
    """13D·13G 한 장에서 (CUSIP, 지분율, 주식 수, 돈 주고 산 지분인가, 고쳐 낸 것인가, 이 사람 이름이 있나, 낸 사람들 이름). who 는 이 사람 이름에 든 말이고, 여럿이 같이 낸 공시에서는 이 사람 줄을 읽는다.
    13G 는 13d-1(c)로 낸 것, 13D 는 자기 돈으로 샀다고 적은 것만 산 지분으로 본다(13d-1(b)는 운용사, (d)는 상장 전부터 들고 있던 주주). 안 적혀 있으면 None, 회사 경영진이 낸 것은 "boss".
    24년 12월부터는 XML 이고 그 앞은 글이라 표지에 적힌 것을 찾아 읽는다"""
    paid = {"PF", "WC", "AF", "BK"}
    if xml:
        g, _, c, _, p = notice(kept(acc + ".xml", "https://www.sec.gov/Archives/edgar/data/%d/%s/primary_doc.xml" % (cik, acc.replace("-", "")))); N, r, F = g("reportingPersonName"), g("designateRulePursuantThisScheduleFiled"), set(g("fundType"))
        num = lambda *k: [float(e) for e in g(*k) if re.fullmatch(r"\d*\.?\d+|\d+\.", e)]; s, L, k = num("reportingPersonBeneficiallyOwnedAggregateNumberOfShares", "aggregateAmountOwned"), num("classPercent", "percentOfClass"), next((k for k, n in enumerate(N) if len(who & words(n)) > 1), None)
        ok = "(c)" in r[0] if r else "boss" if re.search(BOSS, " ".join(g("principalJob", "commentText", "commentContent", "transactionPurpose"))) else bool(paid & F) if F else None
        return c, L[k] if k is not None and len(L) == len(N) else p, s[k] if k is not None and len(s) == len(N) else max(s, default=0), ok, False, k is not None, N
    x = kept(acc + ".txt", "https://www.sec.gov/Archives/edgar/data/%d/%s.txt" % (cik, acc)).decode("utf-8", "ignore").split("</SEC-HEADER>")[-1].split("<TYPE>EX")[0]; T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", x)))
    def good(c): n = [int(e, 36) * (1 + i % 2) for i, e in enumerate(c[:8])]; return len(c) == 9 and str(-sum(e // 10 + e % 10 for e in n) % 10) == c[8]          # CUSIP 끝자리는 앞 여덟 자리로 셈한 숫자다
    c = collections.Counter(e for e in (re.sub(r"\W", "", m) for m in re.findall(r"\b[0-9A-Z]{3}[ -]?[0-9][0-9A-Z][0-9A-Z][ -]?[0-9A-Z]{2}[ -]?\d\b", T)) if good(e)).most_common(1)
    p = [float(m) for m in re.findall(r"(?i)percent(?:age)? of (?:the )?class.{0,160}?(\d{1,3}(?:\.\d+)?|\.\d+)\s*%", T)]; s = [float(m.replace(",", "")) for m in re.findall(r"(?i)aggregate amount beneficially owned.{0,90}?(\d[\d,]{3,})", T)]
    am = bool(re.search(r"(?i)amendment\s+(no\.?|number)\s*:?[\s\[(_]*[1-9]", T[:3000]))          # 양식 이름은 처음 내는 것인데 표지에는 몇 번째로 고쳐 낸 것이라고 적은 공시(레먼의 스마트파이낸셜)
    if re.search(r"(?i)schedule 13D\b", T[:3000]): F = {f for m in re.findall(r"(?i:source of funds)(.{0,120})", T) for f in re.findall(r"\b(PF|WC|AF|BK|OO|SC)\b", m)}; ok = "boss" if re.search(BOSS, T) else bool(paid & F) if F or not am else None
    else: r = re.findall(r"(?i)[x☒☑þ✓✔]\s*\]?\s*rule\s*13d-1\s*(\([bcd]\))", T); ok = "(c)" in r[0] if r else None
    return c[0][0] if c else "", max(p, default=None), max(s, default=0), ok, am, len(who & words(T)) > 1, []


def tape(Q, want):
    """13F 에 값이 없는 장외 종목의 분기말 값. 결제 불이행 파일에 날마다 적힌 전날 종가로 잇는다. 번호가 바뀌면서 값이 몇 배로 뛴 것은 주식을 합친 것이라 되돌려 센다(아테나골드 9.9주를 1주로).
    want 는 {회사: 공시에 적은 CUSIP 과 지금 종목 코드}. {회사: {분기말: (맨 처음 한 주에 맞춘 값, 그 한 주가 그때는 몇 주인가)}}"""
    L, by, out = [], {}, {}
    for p in (os.path.join(DIR, "cnsfails%s%02d%s.zip" % (q[:4], k, h)) for q in Q for k in range(int(q[5:7]) - 2, int(q[5:7]) + 1) for h in "ab"):
        if os.path.exists(p): z = zipfile.ZipFile(p); L.append(pl.read_csv(io.BytesIO(z.read(z.namelist()[0])), separator="|", quote_char=None, infer_schema=False, has_header=False, skip_rows=1, new_columns=list("dctsnp"), truncate_ragged_lines=True, encoding="utf8-lossy").select("d", "c", "t", pl.col("p").str.strip_chars().cast(pl.Float64, strict=False)).filter(pl.col("p") > 0))
    T = pl.concat(L)
    for c, t in T.select("c", "t").unique().iter_rows(): by.setdefault(c, set()).add(t); by.setdefault(t, set()).add(c)
    want = {i: S | {y for x in S for y in by.get(x, ())} | {z for x in S for y in by.get(x, ()) for z in by.get(y, ())} for i, S in want.items()}; row = {}          # 번호로 코드를, 코드로 다른 번호를 찾는다
    for d, c, p in T.filter(pl.col("c").is_in(list(set().union(*want.values())))).select("d", "c", "p").iter_rows(): row.setdefault(c, []).append((d, c, p))
    for i, S in want.items():
        k, was, V = 1., None, {}
        for d, c, p in sorted({e for c in S for e in row.get(c, ())}):
            if was and c != was[0] and not .6 < p / was[1] < 1.6: k *= was[1] / p
            was = c, p; V[d] = p * k, k
        for q in Q:                                       # 거래가 뜸하면 그 전에 마지막으로 거래된 값. 석 달 동안 값이 없고 그 뒤로도 없으면 모르는 것
            a, L = q.replace("-", ""), [d for d in V if d <= q.replace("-", "")]
            if L and (max(V) > a or max(L) >= str(datetime.date.fromisoformat(q) - datetime.timedelta(days=92)).replace("-", "")): out.setdefault(i, {})[q] = V[max(L)]
    return out


def people(qs, K, G, SP, REN, NEXT, W, last, C, names):
    """13F 는 안 내고 5% 공시만 내는 개인 가운데 시장보다 잘한 사람. 최근 3년 동안 세 회사 넘게 공시한 사람을 SEC 목차에서 찾아 그 사람과 그 사람 회사가 낸 공시를 모두 읽고,
    공시가 나온 뒤 첫 분기말에 따라 샀다가 5% 밑으로 내려갔다는 공시가 나온 분기말에 팔았다면(안 나왔으면 지금까지) S&P 500 보다 얼마나 더 벌었을지 견준다. 회사 경영진이 낸 것은 뺀다"""
    Q = qs[-13:]; y, n = int(Q[0][:4]), (int(Q[0][5:7]) + 2) // 3; day = datetime.date.today(); end = day.year, (day.month + 2) // 3; firm, by, inside = set(), {}, {}
    while (y, n) < end:
        y, n = (y, n + 1) if n < 4 else (y + 1, 1)
        for ln in gzip.decompress(kept("form%dq%d%s.gz" % (y, n, "" if (y, n) < end else "." + str(day)), "https://www.sec.gov/Archives/edgar/full-index/%d/QTR%d/form.gz" % (y, n))).decode("latin-1").splitlines():
            m = re.match(r"(SCHEDULE 13[DG]|SC 13[DG]|10-[KQ]|20-F|40-F|6-K|8-K|DEF 14A|[345])(/A)? +(\S.*?) +(\d+) +(\d{4}-\d\d-\d\d) +edgar/\S+?(\d{10}-\d\d-\d{6})\.txt", ln)
            if not m: continue
            if "13" in m[1]: by.setdefault(m[6], {})[int(m[4])] = (m[3], m[5], bool(m[2]), m[1][:3] == "SCH")
            elif len(m[1]) == 1: inside.setdefault(m[6], []).append(int(m[4]))
            else: firm.add(int(m[4]))                     # 실적이나 공시를 내는 회사. 지분 공시에서 사람과 회사를 가른다
    A, nm, pals, near = {}, {}, {}, {}                    # A 는 {낸 곳: {회사: {접수번호: (낸 날, 고쳐 낸 것인가, XML 인가, 회사 이름)}}}, near 는 {회사: 그 회사 지분을 공시한 곳}
    for a, L in by.items():
        for c in L:
            if c in firm: continue
            nm[c] = L[c][0]; pals.setdefault(c, set()).update(L)
            for i in L:
                if i in firm: A.setdefault(c, {}).setdefault(i, {})[a] = (*L[c][1:], L[i][0]); near.setdefault(i, set()).add(c)
    late = W.filter(pl.col("q") >= qs[-4]); filer, big = set(late["CIK"]) | {c for F in FUNDS for c in F[5]} | {c for L in ALSO.values() for c in L}, {plain(n) for n in late["name"].unique()}
    who = {c: words(nm[c]) for c in A if 1 < len(nm[c].split()) < 6 and not re.search(FIRM, nm[c])}
    # 자기 회사 이름으로 낸 공시도 그 사람 것이다. 그 회사 접속 번호로 본인 공시를 냈거나(에이킨의 탤컷캐피털), 같은 회사 지분을 공시했고 이름에 성이 들어간 곳(코프먼캐피털) 가운데 공시에 그 사람 이름이 있는 것
    kin = {c: [x for x in sorted({int(a[:10]) for D in A[c].values() for a in D} | {x for i in A[c] for x in near[i] if {w for w in who[c] if len(w) > 3} & words(nm[x])}) if x in A and x not in who] for c in who if not filer & (pals[c] - set(A[c]))}          # 투자한 회사가 13F 를 내는 것은 괜찮다
    def join(c):
        D = {i: dict(N) for i, N in A[c].items()}
        for x in kin[c]:
            for i, N in A[x].items(): D.setdefault(i, {}).update(N)
        return {i: sorted((d, am, xml, a, n) for a, (d, am, xml, n) in N.items()) for i, N in D.items()}
    lost = []                                             # 못 받은 공시. SEC 가 막으면 지난번 표를 두고 내일 다시 한다. 몇 장 빠진 채로 셈하면 엉뚱한 사람이 들어오고 나간다
    def read(f, *k):
        if lost: return None
        try: return f(*k)
        except RuntimeError as e: lost.append(str(e))
        except Exception as e: print("지분 공시 못 읽음", k, e, flush=True)
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        some = [c for c in kin if len(join(c)) > 2]; ask = [(c, x, i, max((d, am, xml, a, n) for a, (d, am, xml, n) in A[x][i].items())) for c in some for x in kin[c] for i in [max(A[x], key=lambda i: max(A[x][i].values()))]]
        named = {(c, x) for (c, x, _, _), r in zip(ask, ex.map(lambda e: read(stake, e[3][3], e[2], e[3][2], who[e[0]]), ask)) if r and r[5]}; kin = {c: [x for x in kin[c] if (c, x) in named] for c in some}
        P = {c: D for c in some for D in [join(c)] if len(D) > 2 and not filer & set(kin[c])}
        pair = {(c, i): a for a, L in inside.items() for c in L if c in P for i in L if i in P[c]}          # 내부자 거래 신고(3·4·5)를 낸 회사. 10% 주주도 내니 임원인지 열어 본다
        jobs = [(c, i, n) for c in P for i in P[c] for n in P[c][i]]; X = {}
        for (c, i, n), r in zip(jobs, ex.map(lambda e: read(stake, e[2][3], e[1], e[2][2], who[e[0]]), jobs)):
            if r and r[1] is not None: X.setdefault((c, i), []).append((n[0], n[1] or r[4], *r[:4], r[6]))          # [(낸 날, 고쳐 낸 것인가, CUSIP, 지분율, 주식 수, 산 지분인가, 이름)]
        own = lambda e: e in pair and read(kept, pair[e] + ".own", "https://www.sec.gov/Archives/edgar/data/%d/%s.txt" % (e[1], pair[e])) or b""
        boss = {e for e, b in zip(X, ex.map(own, X)) if re.search(rb"<is(Officer%s)>\s*(1|true)" % (b"|Director" if X[e][0][1] else b""), b)}          # 이사이면서 3년 전부터 들고 있던 것은 창업자 집안이다(매디슨스퀘어가든의 돌란)
    if lost: raise RuntimeError("지분 공시 못 받음. " + lost[0])
    old = {(q, n): t for t, L in REN.items() for q, n in L}; price = dict(last[2].select("t", "p").iter_rows()); live = {t for q in Q[1:] for t in G[q]}; T = tickers(listed()); sym = {}
    z = zipfile.ZipFile(os.path.join(DIR, "cnsfails%s%sb.zip" % (Q[-1][:4], Q[-1][5:7])))
    for r in (ln.split("|") for ln in z.read(z.namelist()[0]).decode("latin-1").splitlines()): sym[r[2] if len(r) > 5 else ""] = r[1] if len(r) > 5 else ""
    def code(c, i, e):
        """공시에 적은 CUSIP 의 분기말 e 무렵 종목 코드. 옛 번호를 그대로 적은 것(하이크로프트, 아메리카스골드앤실버)은 바뀐 코드를 따라가거나 회사 번호로 찾는다"""
        t = tick(c, C) or c; u = sym.get(T.get(i), ""); u = tick(u, C) or u
        if t not in live: t = u or t
        for q in [q for q in Q if q <= e]: t = next((n for d, n in REN.get(t, ()) if d == q), t)
        return u if e == Q[-1] and t not in price and u in price else t
    otc = tape(Q, {i: {c for (_, j), L in X.items() if j == i for e in L for c in (e[2], T.get(i)) if c} for i in {i for _, i in X}}); then = lambda i, q: otc.get(i, {}).get(q, (None, 1))
    def path(t, e):
        """분기말 e 무렵 코드가 t 인 주식의 분기마다 코드와, 합병해서 바뀐 코드. 이름이 바뀌거나 주식으로 바꿔 준 합병을 따라간다"""
        U, u, new = {}, t, None
        for q in reversed([q for q in Q if q <= e]): U[q] = u; u = old.get((q, u), u)
        u = t
        for q in [q for q in Q if q > e]:
            U[q] = u = next((n for d, n in REN.get(u, ()) if d == q), u)
            if u in NEXT.get(q, {}): new = u = NEXT[q][u][0]
        return U, new
    def run(i, U, new, Z):
        """Z [(산 분기말, 판 분기말)] 동안 들고 있었으면 (몇 배, 그동안 S&P 500 은 몇 배, 값을 아나). 공시한 뒤에 상장한 회사는 값이 처음 나온 때부터, 인수됐거나 거래가 끊긴 회사는 마지막 값까지 센다.
        값을 전혀 모르는 장외 종목은 다 잃은 것으로 센다(빼면 망한 종목만 빠져서 성적이 좋아 보인다). 사기도 전에 인수되어 없어진 회사는 세지 않는다(GSE시스템즈)"""
        def up(o, q): y, z = then(i, q)[0], then(i, o)[0]; return G[q].get(U[q]) or (y / z if y and z and not new else None)
        S = [(up(o, q), SP[q] / SP[o]) for a, b in Z for o, q in zip(Q, Q[1:]) if a < q <= b]; V = S[:]; seen = any(U[d] in G[d] or then(i, d)[0] for d in Q)
        while V and V[0][0] is None: V.pop(0)
        while V and V[-1][0] is None: V.pop()
        if V and all(g for g, _ in V): return math.prod(g for g, _ in V), math.prod(m for _, m in V), True
        return (0, 0, True) if not S or not V and seen and i not in T else (0, math.prod(m for _, m in S), False)
    took = {(n, q) for q in NEXT for n, _ in NEXT[q].values()}; R, none = [], []
    for c in P:
        if any(plain(n) in big for i in P[c] for e in X.get((c, i), ()) for n in e[6]): continue          # 자기 회사 이름으로 13F 를 내는 사람(허시먼의 AIGH)
        E, L = {}, []                                     # E 는 회사마다 S&P 500 보다 몇 %p 더 벌었나
        for i in P[c]:
            N = X.get((c, i), []); u = next((e[2] for e in N[::-1] if e[2]), "")
            if not u or (c, i) in boss: continue
            at = lambda d: next((q for q in Q if q >= d), Q[-1]); Z, a, e = [], None, at(N[-1][0]); p, s, t, now_ = N[-1][3], N[-1][4], code(u, i, e), code(u, i, Q[-1]); U, new = path(t, e)
            for k, (d, am, _, w, *_) in enumerate(N):
                if a is None and (w >= 5 or not k and am): a = Q[0] if not k and am else at(d)          # 처음 보는 것이 고쳐 낸 공시면 3년 전부터 들고 있던 것
                if a and w < 5: Z.append((a, at(d))); a = None
            if a: Z.append((a, Q[-1]))
            ok = {e[5] for e in N}; ok = "boss" not in ok and next((e[5] for e in N if e[5] is not None), True)
            if Z and not N[0][1] and {(t, Z[0][0]), (t, Q[max(0, Q.index(Z[0][0]) - 1)])} & took: ok = False          # 합병한 때 처음 낸 공시는 산 것이 아니라 받은 것일 수 있다(레먼의 버크앤허버트)
            if ok and Z:
                g, m, know = run(i, U, new, Z); E[i] = (100 * (g - m), now_, new)
                if not know: none.append((nm[c], P[c][i][-1][4]))
            # 지금 든 종목: 회사가 아직 있고(합병된 빌리지뱅크는 뺀다) 두 해 안에 낸 공시에 5%가 넘는 것
            if p >= 5 and N[-1][0] >= str(day - datetime.timedelta(days=730)) and (now_ in price or u == sym.get(T.get(i))):
                for q in Q: s *= K.get(q, {}).get(U[q], 1) if q > e and now_ in price else 1          # 공시한 뒤에 나누거나 합친 주식
                L.append((s * (price.get(now_) or (then(i, Q[-1])[0] or 0) / then(i, e)[1]), names.get(now_) or nice(P[c][i][-1][4]), now_, p))
        heir = {n for _, _, n in E.values() if n}; E = [x for x, t, n in E.values() if x and (n or t not in heir)]; tot = sum(e[0] for e in L)          # 합병해서 받은 주식을 새로 공시한 것은 앞의 것과 이어서 하나로 센다(에이킨의 메이든과 케스트럴)
        if len(E) > 2 and sum(E) > 0 and 2 * sum(e > 0 for e in E) >= len(E) and tot >= 1e7:
            a, *b = nm[c].title().split()                 # 목차에는 성을 앞에 적는다(LEHMAN KENNETH R)
            R.append({"c": c, **({"v": kin[c]} if kin[c] else {}), "n": " ".join([*b, a]), "x": round(sum(E) / len(E)), "w": sum(e > 0 for e in E), "m": len(E), "k": len(L), "tot": round(tot / 1e6), "top": [[n, t, round(p, 1)] for _, n, t, p in sorted(L, key=lambda e: (-e[0], -e[3]))[:10]]})
    print("5% 공시를 내는 개인", len(P), "공시", len(jobs), "시장보다 잘한 사람", len(R), "값을 모르는 것", none, flush=True); return sorted(R, key=lambda r: -r["x"])


def out(qs, K, R, M, W, SP, last, C, G, REN, NEXT):
    # 1. 분할: 우리 펀드가 들고 있는 종목만. "~" 는 전체 자료로 판정이 끝난 분기라는 표시
    same, mine, S = corp()["same"], {tick(c, C) or c for c in C}, load("split.json", {})
    for q in K: S[q] = {"~": 1, **{now(t, q, same): round(k, 6) for t, k in sorted(K[q].items()) if t in mine}}
    save("split.json", {q: S[q] for q in sorted(S)})
    # 2. 화면에 나오는 펀드의 수익률. 화면과 같은 명세(f/)를 쓴다
    D = {F[0]: load("f/%s.json" % F[0], {"raw": {}}) for F in FUNDS}; mend(D, coder(D, C)); perf = {}
    for f, d in D.items():
        perf[f] = []
        for a, b in zip(qs, qs[1:]):
            V = [(v, ALONE.get((f, b, t)) or G[b].get(next((n for q, n in REN.get(t, []) if q == b), t))) for c, (n, v, s) in d["raw"].get(a, {"h": {}})["h"].items() for t in [tick(c, C) or c] if t not in OWN.get(f, ())]
            up, dn, al = sum(v * g for v, g in V if g is not None), sum(v for v, g in V if g is not None), sum(v for v, _ in V)
            perf[f].append(round(100 * (up / dn - 1), 2) if b in d["raw"] and al and dn > .6 * al else None)
    save("perf.json", {"q": [qn(q) for q in qs[1:]], "spy": [round(100 * (SP[b] / SP[a] - 1), 2) for a, b in zip(qs, qs[1:])], "f": perf})
    # 3. 아직 없는 곳 가운데 고르기
    own = {c for F in FUNDS for c in F[5]}; N = len(qs) - 1
    def span(n):
        x = R.filter(pl.col("q").is_in(qs[-n:]) & pl.col("r").is_not_null()).group_by("CIK").agg(pl.len().alias("k"), (1 + pl.col("r")).product().alias("g")).filter(pl.col("k") == n)
        return x.select("CIK", (100 * (pl.col("g") ** (4 / n) - 1)).alias("y%d" % n))
    cur = M.filter(pl.col("q") == qs[-1]); t12 = R.filter(pl.col("q").is_in(qs[-12:])).group_by("CIK").agg(pl.col("to").mean())
    med = M.filter(pl.col("q").is_in(qs[-12:])).group_by("CIK").agg(pl.col("aum").mean().alias("aumavg"), pl.col("en").median().alias("enm"), pl.col("etf").mean().alias("etfm"), pl.col("w1").median().alias("w1m"))
    first = W.group_by("CIK").agg(pl.col("q").min().alias("first")); nm = W.filter(pl.col("q") == qs[-1]).select("CIK", "name", "city", "st")
    D = cur.join(med, on="CIK").join(t12, on="CIK", how="left").join(first, on="CIK").join(nm, on="CIK")
    for n in (4, 12, 20, N): D = D.join(span(n), on="CIK", how="left")
    D = D.rename({"y%d" % N: "yall"}); D.write_parquet(os.path.join(DIR, "all.parquet"))
    D = D.filter(~pl.col("CIK").is_in(list(own)))
    names = korean(); h, px = last[1], last[2]; un = dict(px.select("t", "n").iter_rows())
    def row(e):
        t = h.filter(pl.col("CIK") == e["CIK"]).sort("v", descending=True).head(10); f = lambda x: None if x is None else round(x)
        return {"c": e["CIK"], "n": brief(e["name"]), "s": qn(e["first"]), "tot": round(e["aum"] / 1e6), "k": e["cnt"], "to": None if e["to"] is None else round(100 * e["to"], 1), "r": [f(e["y4"]), f(e["y12"]), f(e["y20"]), f(e["yall"])],
                "top": [[names.get(x["t"]) or nice(un[x["t"]]), x["t"], round(100 * x["v"] / e["aum"], 1)] for x in t.iter_rows(named=True)]}
    # 성적: 3년 넘게 냈고, 2억 달러 넘고, 한두 종목에 몰리지 않고, 상장지수펀드를 담는 자산관리사가 아니고, 분기마다 다 갈아엎지 않는 곳
    good = D.filter((pl.col("aum") >= 2e8) & (pl.col("aumavg") >= 1e8) & (pl.col("enm") >= 3) & (pl.col("w1m") < .5) & (pl.col("w1") < .5) & (pl.col("cnt").is_between(5, 150)) & (pl.col("etfm") < .1) & (pl.col("to") < .6) & pl.col("y12").is_not_null())
    good = good.with_columns(pl.mean_horizontal(pl.col(c).rank("ordinal", descending=True) for c in ("y12", "y20")).alias("rk")).sort("y12", descending=True)
    new = D.filter((pl.col("first") >= qs[-4]) & (pl.col("aum") >= 5e8) & (pl.col("cnt").is_between(3, 100)) & (pl.col("etf") < .1) & (pl.col("w1") < .7)).sort("aum", descending=True)
    new = new.filter(~pl.col("CIK").is_in(list(renamed(list(new.iter_rows(named=True)), qs))))
    best, fresh = [row(e) for e in good.head(40).iter_rows(named=True)], [row(e) for e in new.head(25).iter_rows(named=True)]
    try: solo = people(qs, K, G, SP, REN, NEXT, W, last, C, names)
    except Exception as e: BAD.append("개인 표: %s" % e); print("개인 표 못 만듦", repr(e), flush=True); solo = load("scout.json", {}).get("solo", [])          # 지난번 것을 두고 내일 다시 한다
    C = symbols({x[1] for e in best + fresh + solo for x in e["top"] if len(x[1]) == 9})          # 우리 펀드가 안 든 종목은 아직 CUSIP 이다. 코드를 찾아 한글 이름을 붙인다
    for x in (x for e in best + fresh + solo for x in e["top"] if len(x[1]) == 9 and tick(x[1], C)): x[1] = tick(x[1], C); x[0] = names.get(x[1]) or x[0]
    save("scout.json", {"at": datetime.datetime.now(KST).strftime("%Y-%m-%d"), "end": qs[-1], "q": qn(qs[-1]), "n": cur.height, "spy": [round(100 * ((SP[qs[-1]] / SP[qs[-1 - n]]) ** (4 / n) - 1)) for n in (4, 12, 20, N)],
         "best": best, "new": fresh, "solo": solo, **({"redo": 1} if BAD else {})})
    print("성적 대상", good.height, "새 얼굴", new.height)


if __name__ == "__main__":
    main()
