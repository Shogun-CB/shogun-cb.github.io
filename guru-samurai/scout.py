"""Guru Samurai 고수 찾기. GitHub Actions(.github/workflows/guru-scout.yml)가 돌린다.

미국 증권거래위원회(SEC)가 분기마다 한 묶음으로 내는 13F 전체(분기에 약 8,900곳)를 1Q18부터 읽어
  split.json   종목마다 주식 분할 배수 (모든 제출자의 주식 수로 판정)
  corp.json    코드가 바뀐 회사(same), 인수·상장폐지로 사라진 회사(gone), 새로 상장한 회사(new). 사고판 것과 구분한다
  perf.json    화면에 나오는 펀드가 공시한 종목을 그대로 들고 갔을 때 분기 수익률, S&P500
  scout.json   아직 화면에 없는 곳 가운데 성적이 좋은 곳, 새로 나타난 곳
을 만든다. 새 묶음이 나왔거나 펀드를 더한 날만 일한다. 필요한 것: pip install polars
사용: python3 scout.py          할 일이 있을 때만 셈
      python3 scout.py check    할 일이 있는지만 본다(need=1 또는 0)
      python3 scout.py force    무조건 셈. 자료 폴더를 정하려면 SCOUT_DIR
"""
import concurrent.futures, datetime, io, json, os, re, sys, tempfile, zipfile
try: import polars as pl
except ImportError: pl = None                            # check 만 할 때는 없어도 된다
from update import APART, FUNDS, HERE, KST, MOVE, OPT, OWN, coder, corp, fails, get, korean, load, mend, nice, now, qn, save, symbols, tick

DIR = os.environ.get("SCOUT_DIR") or tempfile.mkdtemp()
PAGE = "https://www.sec.gov/data-research/sec-markets-data/form-13f-data-sets"
MON = {m: i for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
END = {1: "03-31", 2: "06-30", 3: "09-30", 4: "12-31"}
SPY = "78462F103"
ETF = (r"(?i)\b(ETF|ETN|ISHARES|SPDR|VANGUARD (IND|SCOTT|WORLD|TAX|BD|STAR|WHITEHALL|SPECIAL|INTL|MUN|ADMIRAL|WELL)|INVESCO (QQQ|EXCH|EXCHANGE|DB|ACT)|PROSHARES|DIREXION|WISDOMTREE|SCHWAB STRATEGIC|SELECT SECTOR|GLOBAL X"
       r"|FIRST TR|VANECK|J ?P ?MORGAN EXCH|DIMENSIONAL|FLEXSHARES|PACER|INNOVATOR|AMPLIFY|GRANITESHARES|GRAYSCALE|SPROTT|FIDELITY (COMW|COVI|MERR)|CAPITAL GROUP|JANUS DETROIT|EXCHANGE.TRADED)\b")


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


SPL = [10, 20, 5, 15, 4, 2, 3, 25, 30, 8, 12, 50, 40, 6, 7, 1.5, 1.25, 35, 100]       # 점수가 똑같으면 흔한 배수로 본다
SPL += [k for k in (*range(2, 41), 45, 60, 70, 75, 80, 90, 120, 125, 150, 200, 250) if k not in SPL]
SPL += [1 / k for k in SPL]


def moved(A, B):
    """두 분기를 다 낸 곳만 견주어, 모두의 명세에서 한꺼번에 사라진 종목을 찾는다. 들고 있던 곳들이 똑같은 주식 수(또는 딱 떨어지는 배수)로
    새 종목을 들고 있으면 코드만 바뀐 회사, 아니면 인수·상장폐지. 앞 분기에 아무도 없던 종목은 새로 상장한 회사. ({옛 코드: 새 코드}, {사라진 코드}, {새 코드})"""
    both = A.select("CIK").unique().join(B.select("CIK").unique(), on="CIK"); A, B = A.join(both, on="CIK"), B.join(both, on="CIK")
    na, nb = A.group_by("t").agg(pl.len().alias("na")), B.group_by("t").agg(pl.len().alias("nb"))
    x = na.join(nb, on="t", how="full", coalesce=True).with_columns(pl.col("na").fill_null(0), pl.col("nb").fill_null(0))
    off, on = x.filter((pl.col("na") >= 4) & (pl.col("nb") <= .12 * pl.col("na"))), x.filter((pl.col("nb") >= 3) & (pl.col("na") <= .12 * pl.col("nb")))
    J = A.join(off.select("t", "na"), on="t").join(B.join(on.select("t"), on="t"), on="CIK", suffix="1").with_columns((pl.col("s1") / pl.col("s")).alias("r"), (pl.col("v1") / pl.col("s1") / (pl.col("v") / pl.col("s"))).alias("q"))
    H = pl.concat([J.group_by("t", "t1").agg(((pl.col("r") / k - 1).abs() < .004).sum().alias("hit"), pl.len().alias("n"), pl.col("na").first(), (pl.col("q").median() * k).alias("q")) for k in [1.] + SPL])
    # 모두가 조금씩 사고파는 큰 회사(엑슨모빌)는 딱 맞는 곳이 다섯에 하나쯤이다. 아무 관계 없는 두 종목이면 백에 하나도 안 맞는다
    H = H.filter(((pl.col("hit") >= 3) & (pl.col("hit") >= .25 * pl.col("n")) | (pl.col("hit") >= 8) & (pl.col("hit") >= .08 * pl.col("n"))) & (pl.col("n") >= .35 * pl.col("na")) & pl.col("q").is_between(.2, 5)).sort("hit", descending=True).unique("t", keep="first")
    same = dict(H.select("t", "t1").iter_rows())
    return same, set(off["t"]) - set(same), set(on.filter(pl.col("na") <= .02 * pl.col("nb"))["t"]) - set(same.values())


def ends(q, want):
    """사라진 종목의 마지막 값. 결제 불이행 파일에 날마다 전날 종가가 같이 적혀 있다(인수되면 인수가 언저리). {CUSIP: 한 주 값}"""
    y, m, P = int(q[:4]), int(q[5:7]), {}
    for k in range(m - 2, m + 1):
        for h in "ab":
            n = "%d%02d%s" % (y, k, h); p = os.path.join(DIR, "cnsfails" + n + ".zip")
            if not os.path.exists(p):
                if n not in fails(): print("결제 불이행 파일 없음", n, flush=True); continue
                open(p + ".t", "wb").write(get(fails()[n])); os.replace(p + ".t", p)
            z = zipfile.ZipFile(p)
            for ln in z.read(z.namelist()[0]).decode("latin-1").splitlines()[1:]:
                r = ln.split("|")
                if len(r) > 5 and r[1] in want and re.fullmatch(r"\d*\.?\d+", r[5].strip()): P[r[1]] = float(r[5])
    return P


def splits(A, B):
    """두 분기를 다 낸 곳의 주식 수가 한꺼번에 k배가 된 종목. {종목: k}. 값도 그만큼 거꾸로 움직였어야 한다. 회사 재무 자료에 적힌 분할과 맞춰 보고 정한 기준"""
    J = A.join(B, on=["CIK", "t"], suffix="1").with_columns((pl.col("s1") / pl.col("s")).alias("r"), (pl.col("v1") / pl.col("s1") / (pl.col("v") / pl.col("s"))).alias("q"))
    near = lambda k, d: ((pl.col("r") / k - 1).abs() < d).sum()
    g = J.group_by("t").agg(pl.len().alias("n"), pl.col("q").median().alias("qm"), (3 * near(1, .006) + near(1, .15)).alias("one"), near(1, .15).alias("st"))
    g = g.filter((pl.col("qm") < .82) | (pl.col("qm") > 1.22) | (pl.col("n") >= 5) & (pl.col("st") < .3 * pl.col("n")))       # 값은 그대로인데 모두의 주식 수가 바뀐 것도 본다(주식을 합치면서 회사도 쪼갠 허니웰)
    J = J.join(g, on="t").select("t", "r", "qm", "n", "one")
    C = pl.concat([J.filter((pl.col("qm") * k).is_between(.12, 6)).group_by("t").agg(near(k, .006).alias("hit"), (3 * near(k, .006) + near(k, .15)).alias("sc"), pl.col("n").first(), pl.col("one").first(), pl.col("qm").first()).with_columns(pl.lit(float(k)).alias("k"), pl.lit(i).alias("o")) for i, k in enumerate(SPL)])
    C = C.filter(pl.col("hit") >= 1).sort("sc", "hit", "o", descending=[True, True, False]).unique("t", keep="first"); hit, n = pl.col("hit"), pl.col("n")
    big, fit = ~pl.col("k").is_between(.26, 3.9), (pl.col("qm") * pl.col("k")).is_between(.3, 3.4) & ~pl.col("qm").is_between(.82, 1.22)
    ok = (pl.col("sc") > 1.3 * pl.col("one")) & ((n < 5) | (pl.col("sc") >= .25 * n))
    ok &= pl.when(big).then((n < 5) | (hit >= .03 * n)).otherwise((hit >= 2) & ((hit >= .12 * n) | (hit >= 15)))       # 두세 배까지는 사고팔다가도 우연히 맞는 곳이 나온다
    ok &= fit | (hit >= 3) & ((hit >= .2 * n) | (hit >= 12) & (hit >= .1 * n))       # 값만 보면 분할 같지 않은 것은 주식 수가 더 딱 맞아야 한다
    return dict(C.filter(ok | big & fit & (hit >= 2) & (hit >= .15 * n)).select("t", "k").iter_rows())


def brief(n):
    """영문 이름에서 꼬리말을 뗀다. 한글 이름과 소개는 who.json 에 적고 화면이 붙인다"""
    s = re.sub(r"[,.]|\b(LLC|L P|LP|LLP|LTDA?|LIMITED|INC|PTE|PTY|GMBH|CORP|CO|JOINT STOCK)\b|[/(].*", " ", re.sub(r"\bL\.P\.|\bL\.L\.C\.", " ", n), flags=re.I).strip()
    x = re.sub(r"\s+(((LIFE|SCIENCES?|GLOBAL|CAPITAL|MANAGEMENT|PARTNERS|ADVISORS|ADVISORY|ADVISERS?|INVESTMENTS?|ASSET|FUNDS?|ASSOCIATES|SOLUTIONS|INVESTORS|COMPANY|II)\b\s*)+)$", "", s, flags=re.I) or s
    return " ".join(w.capitalize() if w == w.upper() and len(w) > 4 else w for w in (x if len(x) > 1 else s).split())


def main():
    old = load("scout.json", {}); L = bundles(); qs = list(L); ids = [F[0] for F in FUNDS]
    need = old.get("end") != qs[-1] or set(ids) != set(load("perf.json", {"f": {}})["f"]) or "force" in sys.argv       # 새 묶음이 나왔거나 펀드 목록이 바뀐 날
    if "check" in sys.argv: return print("need=%d" % need)
    if not need: return print("새 묶음 없음", qs[-1])
    print("분기", len(qs), qs[0], qs[-1], flush=True)
    with concurrent.futures.ThreadPoolExecutor(3) as ex:
        for q in ex.map(lambda q: table(q, L[q]), qs[::-1]): print("읽음", q, flush=True)         # 새 묶음부터 읽어 이상하면 바로 멈춘다
    C = symbols(set())
    # CUSIP 자리에 0만 적은 줄은 회사가 제각각이라 뺀다(보유 종목을 한 줄로 뭉쳐 낸 곳이 있다)
    cm = pl.DataFrame({"c": list(C), "t": [tick(c, C) or c for c in C]})
    coded = lambda h: h.filter(~pl.col("c").str.contains("^0{6}")).join(cm, on="c", how="left").with_columns(pl.col("t").fill_null(pl.col("c"))).group_by("CIK", "t").agg(pl.col("v").sum(), pl.col("s").sum(), pl.len().alias("u"), pl.col("n").first())
    inv = {}
    for c in C: inv.setdefault(tick(c, C) or c, []).append(c)
    K, RET, META, WHO, SP, REN, GO, ON, G, PX = {}, [], [], [], {}, {}, {}, {}, {}, {}; D = {F[0]: load("f/%s.json" % F[0], {"raw": {}}) for F in FUNDS}
    prev = None
    for q in qs:
        h, man = quarter(q, qs); strange(q, h, C, D, PX); h = coded(h)
        px = h.group_by("t").agg((pl.col("v") / pl.col("s")).median().alias("p"), pl.len().alias("k"), pl.col("n").mode().first().alias("n"))
        e = h.join(px.select("t", pl.col("n").str.contains(ETF).alias("etf")), on="t").with_columns((pl.col("v") / pl.col("v").sum().over("CIK")).alias("w"))
        META.append(e.group_by("CIK").agg(pl.col("v").sum().alias("aum"), pl.len().alias("cnt"), (1 / (pl.col("w") ** 2).sum()).alias("en"), pl.col("w").filter(pl.col("etf")).sum().alias("etf"), pl.col("w").max().alias("w1")).with_columns(pl.lit(q).alias("q")))
        WHO.append(man.with_columns(pl.lit(q).alias("q")))
        spy = h.filter(pl.col("t") == "SPY"); SP[q] = float((spy["v"] / spy["s"]).median())
        if prev is not None:
            a, h0, px0 = prev; one = lambda x: x.filter(pl.col("u") == 1).select("CIK", "t", "v", "s")
            ren, off, ON[q] = moved(h0, h); GO[q] = off
            for t in MOVE:
                for b, n in MOVE[t]:
                    if b == q: ren[t] = n; off.discard(t); ON[q].discard(n)
            for t in APART & set(ren): off.add(t); ON[q].add(ren.pop(t))
            for t in ren: REN.setdefault(t, []).append([q, ren[t]])
            if ren:                                                               # 코드가 바뀐 회사는 앞 분기 명세도 새 코드로
                h0 = h0.with_columns(pl.col("t").replace(ren)).group_by("CIK", "t").agg(pl.col("v").sum(), pl.col("s").sum(), pl.col("u").sum(), pl.col("n").first()); px0 = px0.with_columns(pl.col("t").replace(ren)).sort("k", descending=True).unique("t", keep="first")
            who = {c: t for t in off for c in inv.get(t, [t])}; E = ends(q, set(who)); fin = {who[c]: E[c] for c in E}
            k = K[q] = splits(one(h0), one(h)); kd = pl.DataFrame({"t": list(k) or ["-"], "k": list(k.values()) or [1.]}, schema={"t": pl.String, "k": pl.Float64})
            P = px0.select("t", pl.col("p").alias("p0"), pl.col("k").alias("k0")).join(px.select("t", pl.col("p").alias("p1"), pl.col("k").alias("k1")), on="t").join(kd, on="t", how="left").with_columns(pl.col("k").fill_null(1.)).with_columns((pl.col("p1") * pl.col("k") / pl.col("p0")).alias("g"))
            P = P.with_columns(pl.when((pl.col("k0") > 2) & (pl.col("k1") > 2) & pl.col("g").is_between(.02, 12)).then(pl.col("g")).otherwise(None).alias("g")).select("t", "g", "k").filter(~pl.col("t").is_in(list(off)))
            z = pl.DataFrame({"t": list(fin) or ["-"], "e": list(fin.values()) or [0.]}, schema={"t": pl.String, "e": pl.Float64}).join(px0.select("t", "p"), on="t").with_columns((pl.col("e") / pl.col("p")).alias("g"), pl.lit(1.).alias("k")).filter(pl.col("g") < 6)
            P = pl.concat([P, z.select("t", "g", "k")])                           # 사라진 종목은 마지막 값으로 셈을 닫는다
            G[q] = dict(P.filter(pl.col("g").is_not_null() & pl.col("t").is_in(list(inv))).select("t", "g").iter_rows())
            X = h0.select("CIK", "t", "v", "s").join(P, on="t", how="left").join(h.select("CIK", "t", pl.col("v").alias("v1"), pl.col("s").alias("s1")), on=["CIK", "t"], how="full", coalesce=True)
            X = X.with_columns(pl.col("k").fill_null(1.), pl.col("s").fill_null(0.), pl.col("s1").fill_null(0.), pl.col("v").fill_null(0.), pl.col("v1").fill_null(0.))
            X = X.with_columns((pl.col("s") * pl.col("k")).alias("s0"))
            RET.append(X.group_by("CIK").agg((pl.col("v") * pl.col("g")).sum().alias("up"), pl.col("v").filter(pl.col("g").is_not_null()).sum().alias("dn"), pl.col("v").sum().alias("v0"), pl.col("v1").sum().alias("v1"),
                (pl.col("v1") * (1 - pl.col("s0") / pl.col("s1"))).filter(pl.col("s1") > pl.col("s0") * 1.005).sum().alias("buy"), (pl.col("v") * (1 - pl.col("s1") / pl.col("s0"))).filter((pl.col("s0") > pl.col("s1") * 1.005) & ~pl.col("t").is_in(list(off))).sum().alias("sell"))
                .filter((pl.col("v0") > 0) & (pl.col("v1") > 0)).with_columns(pl.lit(q).alias("q"), pl.when(pl.col("dn") > .6 * pl.col("v0")).then(pl.col("up") / pl.col("dn") - 1).alias("r"), pl.min_horizontal(pl.col("buy") / pl.col("v1"), pl.col("sell") / pl.col("v0")).alias("to")))
        prev = (q, h, px); print(qn(q), "제출", man.height, "총액", round(h["v"].sum() / 1e12, 1), "조 달러, 분할", len(K.get(q, {})), "코드 바뀜", sum(e[-1][0] == q for e in REN.values()), "사라짐", len(GO.get(q, [])), "새로 상장", len(ON.get(q, [])), "마지막 값", len(fin) if len(K) else 0, flush=True)
    R, M, W = pl.concat(RET), pl.concat(META), pl.concat(WHO)
    mine = {tick(c, C) or c for c in C}; pick = lambda D: {q: sorted(t for t in D[q] if t in mine) for q in D}
    save("corp.json", {"gone": pick(GO), "new": pick(ON), "same": {t: L for t, L in sorted(REN.items()) if t in mine and all(n in mine for _, n in L)}, "px": PX})
    out(qs, K, R, M, W, SP, prev, C, G, REN)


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


def out(qs, K, R, M, W, SP, last, C, G, REN):
    # 1. 분할: 우리 펀드가 들고 있는 종목만. "~" 는 전체 자료로 판정이 끝난 분기라는 표시
    same, mine, S = corp()["same"], {tick(c, C) or c for c in C}, load("split.json", {})
    for q in K: S[q] = {"~": 1, **{now(t, q, same): round(k, 6) for t, k in sorted(K[q].items()) if t in mine}}
    save("split.json", {q: S[q] for q in sorted(S)})
    # 2. 화면에 나오는 펀드의 수익률. 화면과 같은 명세(f/)를 쓴다
    D = {F[0]: load("f/%s.json" % F[0], {"raw": {}}) for F in FUNDS}; mend(D, coder(D, C)); perf = {}
    for f, d in D.items():
        perf[f] = []
        for a, b in zip(qs, qs[1:]):
            V = [(v, G[b].get(next((n for q, n in REN.get(t, []) if q == b), t))) for c, (n, v, s) in d["raw"].get(a, {"h": {}})["h"].items() for t in [tick(c, C) or c] if t not in OWN.get(f, ())]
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
    good = D.filter((pl.col("aum") >= 2e8) & (pl.col("aumavg") >= 1e8) & (pl.col("enm") >= 3) & (pl.col("w1m") < .5) & (pl.col("cnt").is_between(5, 150)) & (pl.col("etfm") < .1) & (pl.col("to") < .6) & pl.col("y12").is_not_null())
    good = good.with_columns(pl.mean_horizontal(pl.col(c).rank("ordinal", descending=True) for c in ("y12", "y20")).alias("rk")).sort("y12", descending=True)
    new = D.filter((pl.col("first") >= qs[-4]) & (pl.col("aum") >= 5e8) & (pl.col("cnt").is_between(3, 100)) & (pl.col("etf") < .1) & (pl.col("w1") < .7)).sort("aum", descending=True)
    new = new.filter(~pl.col("CIK").is_in(list(renamed(list(new.iter_rows(named=True)), qs))))
    best, fresh = [row(e) for e in good.head(40).iter_rows(named=True)], [row(e) for e in new.head(25).iter_rows(named=True)]
    C = symbols({x[1] for e in best + fresh for x in e["top"] if len(x[1]) == 9})          # 우리 펀드가 안 든 종목은 아직 CUSIP 이다. 코드를 찾아 한글 이름을 붙인다
    for x in (x for e in best + fresh for x in e["top"] if len(x[1]) == 9 and tick(x[1], C)): x[1] = tick(x[1], C); x[0] = names.get(x[1]) or x[0]
    save("scout.json", {"at": datetime.datetime.now(KST).strftime("%Y-%m-%d"), "end": qs[-1], "q": qn(qs[-1]), "n": cur.height, "spy": [round(100 * ((SP[qs[-1]] / SP[qs[-1 - n]]) ** (4 / n) - 1)) for n in (4, 12, 20, N)],
         "best": best, "new": fresh})
    print("성적 대상", good.height, "새 얼굴", new.height)


if __name__ == "__main__":
    main()
