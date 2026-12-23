"""다음 분기 가이던스(guide.json). GitHub Actions(.github/workflows/tech-guide.yml)가 하루 네 번 돌린다.

회사가 직접 밝힌 전망만 쓴다. 증권사 컨센서스는 쓰지 않는다(야후 파이낸스는 옮겨 싣기를 금지한다).
  미국 증권거래위원회   실적 보도자료(8-K 2.02 첨부 99)에 적힌 다음 분기 매출·영업이익률·연간 반복 매출·수주잔고, 연간 설비투자
  마이크로소프트 IR     컨퍼런스콜 원고: 다음 분기 설비투자와 애저 성장률 (보도자료에는 전망을 싣지 않는다)
  알파벳 IR             컨퍼런스콜 원고 PDF: 연간 설비투자 (위와 같음). pdftotext 가 있어야 한다

읽은 것은 r 에 회사·발표 분기별로 쌓고, 화면이 쓰는 값 g[항목][회사][분기]는 매번 최신 실적으로 다시 계산한다.
  범위로 말한 전망은 가운데 값
  연간만 말한 회사(설비투자, GE버노바·콴타서비스 매출, 델 AI 서버)는 이미 나온 분기를 빼고 남은 분기에 나눈다(spread)
  설비투자 기준이 우리 차트(현금흐름표의 유형자산 취득)와 다른 회사(마이크로소프트·메타·아마존)는 가장 최근 비율로 맞춘다
  구독 매출만 말하는 회사(스노우플레이크·서비스나우)는 가장 최근 분기의 전체 매출 비율로 맞춘다
실적이 나온 분기는 화면이 실제 값을 쓰고 가이던스는 저절로 빠진다.
새 보도자료에서 전망을 못 읽으면 그때 한 번 실패로 남는다. 문장이 바뀐 것이니 아래 표의 문구를 고치고 그 회사를 다시 읽는다: python3 guide.py redo 회사이름
사용: python3 guide.py          새 발표만 읽고 다시 계산
      python3 guide.py check    쌓아 둔 옛 가이던스가 실제 실적과 얼마나 맞았는지 표로 본다
"""
import collections, datetime, html, json, os, re, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from update import get

OUT = os.path.join(HERE, "guide.json")
KST = datetime.timezone(datetime.timedelta(hours=9))
BACK = 6                                    # 처음 읽을 때 거슬러 올라갈 발표 수

# ---------- 금액 읽기 ----------
NUM = r"\$?\s?(\d[\d,]*(?:\.\d+)?)\s*(billion|million|B|M)?\b"
AMT = re.compile(r"\s*(?:approximately |about |roughly |over |between |of |a range of |the range of )*" + NUM +
                 r"(?:\s*(?:to|and|-|–|—|‑)\s*" + NUM + r"|\s*,?\s*(?:±|\+/-|plus or minus)\s*\$?\s?(\d[\d,.]*)\s*(billion|million|B|M|%)?)?", re.I)
UNIT = {"billion": 1e3, "b": 1e3, "million": 1, "m": 1}


def amt(s, i, unit=None):
    """i 자리의 금액 → [아래, 위] 백만 달러. 단위를 모르면 None"""
    m = AMT.match(s, i)
    if not m:
        return None
    f = lambda x: float(x.replace(",", "").rstrip("."))
    a, ua, b, ub, d, ud = m.groups()
    ua = (ua or ub or unit or "").lower()
    ub = (ub or ua).lower()
    if ua not in UNIT:
        return None
    lo = hi = f(a) * UNIT[ua]
    if b:
        hi = f(b) * UNIT[ub]
    elif d:
        e = lo * f(d) / 100 if ud == "%" else f(d) * UNIT[(ud or ua).lower()]
        lo, hi = lo - e, hi + e
    return [round(lo, 1), round(hi, 1)] if 0 < lo <= hi <= lo * 1.4 else None


Q = r"(?:[Ff]irst|[Ss]econd|[Tt]hird|[Ff]ourth)"
TOT = r"Total (?:net )?revenues? "
# 회사: (증권거래위원회 번호, 다음 분기 매출 금액 바로 앞에 오는 문구들, 단위가 안 적힌 표의 단위)
REV = {
    "엔비디아": (1045810, [r"Revenue is expected to be "]),
    "브로드컴": (1730168, [r"quarter (?:fiscal year \d+ )?revenue guidance of approximately "]),
    "마이크론": (723125, [r"Outlook Revenue "]),
    "인텔": (50863, [r"Q\d \d{4} GAAP Non-GAAP Revenue (?:\(\$B\) )?"], "billion"),
    "AMD": (2488, [r"AMD expects revenue to be approximately "]),
    "퀄컴": (804328, [r"Estimates(?: ?\(?1\)?)? Revenues? "]),
    "어플라이드": (6951, [r"per share amounts\) " + TOT], "million"),
    "램리서치": (707549, [r"Non-GAAP Revenue "]),
    "KLA": (319201, [r"Total revenues? (?:are|is) expected to be in a range of "]),
    "코히런트": (820318, [r"Revenue for the " + Q + r" quarter of fiscal \d+ is expected to be between "]),
    "루멘텀": (1633978, [r"Net revenue in the range of "]),
    "시에나": (936395, [r"fiscal " + Q + r" quarter \d{4} (?:financial performance )?to include: • Revenue (?:of|in the range of) "]),
    "패브리넷": (1408710, [r"expects " + Q + r" quarter revenue to be in the range of "]),
    "크레도": (1807794, [r"Revenue is expected to be between "]),
    "아리스타": (1596532, [r"we expect: • Revenue (?:of|between) "]),
    "샌디스크": (2023554, [Q + r" quarter (?:\d{4} )?revenue to be in the range of ", r"Quarter of \d{4}[^.]{0,70}GAAP ?(?:\(1\) )?Non-GAAP ?\(1\) Revenue (?:\(\$B\) )?"], "million"),
    "웨스턴디지털": (106040, [r"Non-GAAP ?\(1\) Revenue "]),
    "시게이트": (1137789, [r"quarter \d{4}: • Revenue of "]),
    "팔로알토": (1327567, [r"quarter \d{4}, we expect:.{0,400}?Total revenue in the range of "]),
    "포티넷": (1262039, [r"quarter of \d{4}, Fortinet currently expects: • Revenue in the range of "]),
    "크라우드스트라이크": (1535527, [r"Total revenue (?=\$[\d.,]+ - \$[\d.,]+ million)"]),
    "지스케일러": (1713683, [r"quarter of fiscal \d{4}.{0,40}?[Rr]evenue of "]),
    "옥타": (1660134, [r"quarter of fiscal \d{4}, the Company expects: • Total revenue of "]),
    "센티넬원": (1583708, [r"Guidance Revenue "]),
    "팔란티어": (1321655, [r"For Q\d \d{4}, we expect: • Revenue of between "]),
    "스노우플레이크": (1640147, [r"quarter of fiscal \d{4}, the company expects: • Product revenue of ", r"Year/Year Growth Product revenue (?=\$[\d,.]+ - )"], "million"),
    "데이터독": (1561550, [Q + r" Quarter \d{4} Outlook: ◦ Revenue between "]),
    "서비스나우": (1373715, [r"Subscription revenues (?=\$[\d,]+ ?- ?\$[\d,]+)"], "million"),
    "세일즈포스": (1108524, [Q + r" quarter FY\d+ revenue guidance of ", r"Q\d FY\d\d Guidance GAAP Non-GAAP ?\(1\) Revenue "]),
    "어도비": (796343, [Q + r" quarter (?:of )?(?:fiscal (?:year )?|FY)\d{4} targets(?:, which [^:]{0,80}| \d )?:? Total revenue "]),
    "클라우드플레어": (1477333, [r"quarter of (?:fiscal )?\d{4}, we expect: • Total revenue of "]),
    "루브릭": (1943896, [Q + r" Quarter Fiscal \d{4} Outlook: ▪ Revenue of "]),
    "세일포인트": (2030781, [r"SailPoint expects \(in millions.{0,420}?Total revenue "], "million"),
    "테너블": (1660280, [r"quarter of \d{4}, we currently expect: • Revenue in the range of "]),
    "넷스코프": (2063196, [r"quarter of fiscal \d{4}, we expect: [•●] (?:Q\d r|R)evenue of "]),
    "래피드7": (1560327, [r"\(in millions, except per share data\) ARR .{0,160}?Revenue "], "million"),
    "바로니스": (1361113, [r"quarter of \d{4}, the Company expects: .{0,130}?Revenues of "]),
    "퀄리스": (1107843, [r"Management expects revenues for the " + Q + r" quarter of \d{4} to be in the range of "]),
    "버티브": (1674101, [r"Quarter \d{4} Guidance (?:(?:\(\d\))+ )?Net sales "]),
}
# 구독 매출만 전망하는 회사: 이번 분기 구독 매출 앞에 오는 문구. 전체 매출은 차트의 실적을 쓴다
SHARE = {"스노우플레이크": r"Product revenue (?=\$[\d.,]+ \d+ ?%)", "서비스나우": r"Subscription revenues of (?=\$[\d.,]+ (?:million|billion) in Q)"}
# 연간만 전망하는 매출: (번호, 문구(해는 묶음으로), 회계연도 첫 분기)
YEAR = {"GE버노바": ("rev", 1996810, [r"(?P<y>20\d\d) (?:financial )?guidance\. We expect revenue of ", r"For (?P<y>20\d\d), GE Vernova (?:now )?expects revenue of ", r"(?P<y>20\d\d) financial guidance and (?:now )?expects revenue (?:of |to trend towards the higher end of )"], 1),
        "콴타서비스": ("rev", 1050915, [r"year ending December 31, (?P<y>20\d\d), Quanta (?:now )?expects revenues to range "], 1),
        "델 AI 서버": ("dell", 1571996, [r"AI-Optimized Servers revenue \$ [\d.]+ (?=\$ [\d.]+ \d+ ?%)", r"Full-year AI-Optimized Servers revenue expected to be "], 1),
        "아마존": ("capex", 1018724, [r"expect (?P<y>20\d\d) cash capital expenditures to be "], 1),
        "메타": ("capex", 1326801, [r"(?P<y>20\d\d) capital expenditures, including principal payments on finance leases, to be in the range of "], 1),
        "오라클": ("capex", 1341439, [r"fiscal (?:year )?(?P<y>20\d\d)(?: capital expenditures guidance|, we expect revenue of \$[\d.]+ billion and capital expenditures) of "], 3)}
MAY = {"아마존", "오라클"}                 # 보도자료에 연간 설비투자를 늘 싣지는 않는다. 없으면 앞서 말한 숫자를 그대로 쓴다
MON = "January February March April May June July August September October November December".split()

flat = lambda s: re.sub(r"\s+", " ", re.sub("[\u200b\u200c\u2060\ufeff]", "", s))


def text(b):
    b = re.sub(r"(?is)<(script|style).*?</\1>", " ", b)
    return flat(html.unescape(re.sub(r"<[^>]+>", " ", b)).replace("\xa0", " "))


def find(pats, s, unit=None, flags=0):
    for p in pats:
        for m in re.finditer(p, s, flags):
            v = amt(s, m.end(), "billion" if "($B)" in m[0] else unit)
            if v:
                return v, m
    return None, None


def shift(q, k):
    n = int(q[2:]) * 4 + int(q[0]) - 1 + k
    return "%dQ%02d" % (n % 4 + 1, n // 4)


key = lambda q: int(q[2:]) * 4 + int(q[0])


def reported(s, day):
    """발표한 분기: 글에 가장 많이 나오는 최근 마감일로 정한다"""
    c, d0 = collections.Counter(), datetime.date.fromisoformat(day)
    for m, d, y in re.findall(r"\b(%s)[a-z]*\.? (\d{1,2}),? (20\d\d)" % "|".join(m[:3] for m in MON), s):
        try:
            t = datetime.date(int(y), [k[:3] for k in MON].index(m) + 1, int(d))
        except ValueError:
            continue
        if 7 <= (d0 - t).days <= 75:
            c[t] += 1
    if not c or c.most_common(1)[0][1] < 2:      # 재무제표 없는 짧은 예고 발표
        return None
    e = c.most_common(1)[0][0] - datetime.timedelta(days=45)
    return "%dQ%02d" % ((e.month + 2) // 3, e.year % 100)


# ---------- 회사별로 읽기 ----------
def releases(cik):
    r = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % cik))["filings"]["recent"]
    time.sleep(.12)
    return [(r["filingDate"][i], r["accessionNumber"][i]) for i in range(len(r["form"])) if r["form"][i] == "8-K" and "2.02" in r["items"][i]][:BACK]


def filing(cik, acc):
    x = get("https://www.sec.gov/Archives/edgar/data/%d/%s/%s.txt" % (cik, acc.replace("-", ""), acc)).decode("utf-8", "replace")
    time.sleep(.12)
    return " ".join(text(d) for d in re.findall(r"<TYPE>EX-99.*?<TEXT>(.*?)</TEXT>", x, re.S) if "<PDF>" not in d[:200])


def nums(s, pat, n=6):
    """표의 한 줄에서 숫자 n개(괄호는 음수라 크기만)"""
    m = re.search(pat + r"((?:\s*\$?\s*\(?[\d,]+\s*\)?){2,%d})" % n, s)
    return [float(v.replace(",", "")) for v in re.findall(r"[\d,]*\d", m[1])] if m else []


def one(n, cik, s, q):
    """보도자료 하나 → 읽은 것"""
    out, miss = {}, []
    if n in REV:
        spec = REV[n]
        v, _ = find(spec[1], s, spec[2] if len(spec) > 2 else None, re.I if n in ("세일즈포스", "어도비") else 0)
        if v: out["rev"] = v
        else: miss.append("매출")
        if n in SHARE and v:
            a, _ = find([SHARE[n]], s, "million")
            if a: out["sub"] = a[0]
            else: miss.append("이번 분기 구독 매출")
    if n in YEAR:
        kind, _, pats, first = YEAR[n]
        v, m = find(pats, s, "billion")
        if v:
            y = int(m["y"]) if "y" in m.re.groupindex else 2000 + int(q[2:]) + (1 if q[0] == "4" else 0)   # 델은 해를 안 적은 표라 발표 분기로 안다
            if n == "델 AI 서버": y = 2000 + int(shift(q, 1)[2:])
            out["year"] = [y] + v
        elif n not in MAY:
            miss.append("연간 전망")
    if n == "아마존":                          # 회사는 판매·보조금으로 돌려받은 돈을 뺀 금액으로 말한다
        a, b = nums(s, r"Purchases of property and equipment"), nums(s, r"Proceeds from property and equipment sales and incentives")
        i = 1 if q[0] == "1" else 3
        if len(a) > i and len(b) > i: out["ytd"] = [a[i], a[i] - b[i]]
        else: miss.append("누계 설비투자")
    if n == "메타":                            # 회사는 금융리스 원금 상환까지 넣은 금액으로 말한다
        a, b = nums(s, r"Purchases of property and equipment", 4), nums(s, r"Principal payments on finance leases", 4)
        i = 0 if q[0] == "1" else 2
        if len(a) > i and len(b) > i: out["ytd"] = [a[i], a[i] + b[i]]
        else: miss.append("누계 설비투자")
    if n == "엔비디아":
        g = re.search(r"GAAP and non-GAAP gross margins are expected to be (?:between )?([\d.]+)%(?: (and|to) ([\d.]+)%)?(, respectively)?", s)
        o = re.search(r"GAAP and non-GAAP operating expenses are expected to be approximately ", s)
        c = o and re.match(r"\$([\d.]+) billion", s[o.end():])
        if g and c and "rev" in out:
            gm = (float(g[1]) + float(g[3])) / 2 if g[3] and not g[4] else float(g[1])
            out["opm"] = round(gm - float(c[1]) * 1e5 / (sum(out["rev"]) / 2), 1)
        else: miss.append("영업이익률")
    if n == "마이크론":                         # 표의 첫 칸이 회계 기준(GAAP)
        g = re.search(r"Outlook Revenue .{0,90}?Gross margin (?:Approximately )?([\d.]+)%.{0,60}?Operating expenses (?:Approximately )?", s)
        c = g and re.match(r"\$([\d.]+) billion", s[g.end():])
        if g and c and "rev" in out: out["opm"] = round(float(g[1]) - float(c[1]) * 1e5 / (sum(out["rev"]) / 2), 1)
        else: miss.append("영업이익률")
    if n == "크라우드스트라이크":
        v, _ = find([r"Annual recurring revenue (?=\$[\d.,]+ - \$[\d.,]+ million)"], s)
        if v: out["arr"] = v
        elif key(q) >= key("4Q25"): miss.append("연간 반복 매출")
    if n == "팔로알토":
        i = re.search(r"quarter \d{4}, we expect:", s)
        t = s[i.end():i.end() + 500] if i else ""
        for k, p in (("arr", r"Next-Generation Security ARR of "), ("rpo", r"[Rr]emaining performance obligations? of ")):
            v, _ = find([p], t)
            if v: out[k] = v
            else: miss.append(k)
    return out, miss


def msft(q):
    """마이크로소프트 콜 원고. 분기 이름은 회계연도(7월 시작) 기준 주소"""
    k = int(q[0])
    fy, fq = (2000 + int(q[2:]) + 1, k - 2) if k > 2 else (2000 + int(q[2:]), k + 2)
    s = text(get("https://www.microsoft.com/en-us/investor/events/fy-%d/earnings-fy-%d-q%d" % (fy, fy, fq), tries=2).decode("utf-8", "replace"))
    if "END" not in s and "Q&A" not in s:
        raise RuntimeError("원고가 아직 없음")
    out, miss = {}, []
    cx = r"(?:capital expenditures|capex)"
    v, _ = find([r"expect %s(?: spend)?(?: will be| to be| to increase to)? (?=(?:over |approximately |roughly |between )*\$)" % cx], s, flags=re.I)
    y, m = find([r"calendar year(?: (?P<y>20\d\d))?,? (?:spend should be|we expect to invest|we expect %s to be) " % cx], s, flags=re.I)
    a, _ = find([r"%s were " % cx], s, flags=re.I)
    c, _ = find([r"cash paid for P, ?P, ?and E was "], s, flags=re.I)
    if v: out["cap"] = v
    if y: out["year"] = [int(m["y"] or 2000 + int(q[2:]))] + y
    if a and c: out["ratio"] = [c[0], a[0]]
    else: miss.append("이번 분기 설비투자")
    if not v and not y: miss.append("설비투자 전망")
    g = re.search(r"In Azure, .{0,200}?expect (?:Q\d )?revenue growth (?:of |to be )?(?:approximately |between |roughly )?(\d+)%?(?: (?:to|and) (\d+))?%", s)
    if g: out["azure"] = [int(g[1]), int(g[2] or g[1])]
    else: miss.append("애저 성장률")
    return out, miss


def google(q, day):
    """알파벳 콜 원고 PDF. 주소에 발표 날짜가 들어간다"""
    d = datetime.date.fromisoformat(day)
    u = "https://s206.q4cdn.com/479360582/files/doc_events/%d/%s/%02d/20%s_Q%s_Earnings_Transcript.pdf" % (d.year, MON[d.month - 1][:3], d.day, q[2:], q[0])
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(get(u, tries=2)); f.flush()
        s = flat(subprocess.run(["pdftotext", f.name, "-"], capture_output=True, text=True, check=True).stdout.replace("‑", "-"))
    best = None
    for m in re.finditer(r"CapEx (?:guidance |investments )?(?:to be |are anticipated to be )?(?:in the )?range (?:of |to )", s):
        v = amt(s, m.end(), "billion")
        y = re.findall(r"20\d\d", s[max(0, m.start() - 60):m.end() + 45])
        if v and y and v[0] > 2e4: best = [int(y[-1] if "in 20" in s[m.end():m.end() + 45] else y[0])] + v
    return ({"year": best}, []) if best else ({}, ["연간 설비투자"])


def read(d, redo):
    R, bad = d.setdefault("r", {}), []
    who = {**{n: v[0] for n, v in REV.items()}, **{n: v[1] for n, v in YEAR.items()}, "마이크로소프트": 789019, "구글": 1652044}
    for n, cik in who.items():
        h = R.setdefault(n, {})
        if n in redo: h.clear(); d.get("skip", {}).pop(n, None)
        seen = {v["acc"] for v in h.values()} | set(d.setdefault("skip", {}).get(n, []))
        try:
            L = releases(cik)
            todo, last = [t for t in L if t[1] not in seen], L[0][1] if L else None
        except Exception as e:
            bad.append("%s 목록: %r" % (n, e)); continue
        for day, acc in reversed(todo):
            try:
                s = filing(cik, acc)
                q = reported(s, day)
                if not q:
                    d["skip"].setdefault(n, []).append(acc); print(n, day, "재무제표 없는 발표, 건너뜀"); continue
                if n == "마이크로소프트": got, miss = msft(q)
                elif n == "구글": got, miss = google(q, day)
                else: got, miss = one(n, cik, s, q)
            except Exception as e:            # 원고가 몇 시간 뒤에 올라오는 회사는 다음 번에 다시 읽는다. 사흘이 지나도 못 받으면 한 번 실패로 남기고 그만 찾는다
                old = (datetime.date.today() - datetime.date.fromisoformat(day)).days
                print(n, day, "못 받음: %r" % e)
                if old > 3:
                    d["skip"].setdefault(n, []).append(acc)
                    if acc == last: bad.append("%s %s: %r" % (n, day, e))
                continue
            h[q] = {"day": day, "acc": acc, **got}
            print(n, q, day, got, "못 읽음: " + ", ".join(miss) if miss else "", flush=True)
            if re.search(r"withdr\w+ (?:its|our) (?:previously issued|prior|financial)|not be providing (?:any |forward-looking )*guidance", s): h[q]["off"] = 1
            elif miss and acc == last: bad.append("%s %s: %s" % (n, day, ", ".join(miss)))
        for q in sorted(h, key=key)[:-BACK]: del h[q]
    return bad


# ---------- 화면이 쓸 값 ----------
def actual():
    L = lambda f: json.load(open(os.path.join(HERE, f), encoding="utf-8"))
    D, I, S = L("data.json"), L("industry.json"), L("security.json")
    ser = lambda x, v: {q: a for q, a in zip(x, v) if a is not None}
    rev = {n: ser(D["rev"]["x"], v) for n, v in D["rev"]["s"].items()}
    for k in ("opt", "sto", "soft", "pow", "sek"): rev.update({n: ser(I[k]["x"], v) for n, v in I[k]["v"].items()})
    rev.update({n: ser(S["stocks"]["x"], v) for n, v in S["stocks"]["rev"].items()})
    return {"rev": rev, "capex": {n: ser(D["capex"]["x"], v) for n, v in D["capex"]["s"].items()}, "dell": {"델 AI 서버": ser(I["dell"]["x"], I["dell"]["v"]["AI 서버"])},
            "arr": {n: ser(S["arr"]["x"], v) for n, v in S["arr"]["v"].items()}, "rpo": {n: ser(S["stocks"]["x"], v) for n, v in S["stocks"]["rpo"].items()},
            "op": {n: ser(D["op"]["x"], v) for n, v in D["op"]["s"].items()}}


mid = lambda v: sum(v[-2:]) / 2


def spread(A, left, total, season):
    """남은 금액을 남은 분기에. 계절을 타는 매출(season)은 1년 전 같은 분기에서 똑같은 비율로 는다고 보고,
    설비투자와 AI 서버는 지난 분기부터 일정한 비율로 느는 것으로 나눈다(줄어드는 경우에는 똑같이 나눈다)"""
    if not left or total <= 0: return {}
    w, last = [A.get(shift(q, -4)) for q in left], A.get(shift(left[0], -1))
    if season and all(w): return {q: total * a / sum(w) for q, a in zip(left, w)}
    n, lo, hi = len(left), 1.0, 4.0
    if season or not last or total <= last * n: return {q: total / n for q in left}
    for _ in range(50):
        r = (lo + hi) / 2
        if last * sum(r ** (i + 1) for i in range(n)) < total: lo = r
        else: hi = r
    return {q: last * lo ** (i + 1) for i, q in enumerate(left)}


def calc(d, A, asof=None):
    """asof: 그 분기 발표까지만 안다고 보고 계산(점검용)"""
    g = {k: {} for k in ("rev", "capex", "dell", "opm", "azure", "arr", "rpo")}
    for n, h in d["r"].items():
        qs = sorted((q for q in h if not asof or key(q) <= key(asof)), key=key)
        if not qs or h[qs[-1]].get("off"): continue
        put = lambda k, m, v: g[k].setdefault(n, {}).update({q: round(x, 1) for q, x in v.items()} if isinstance(v, dict) else {m: round(v, 1)})
        for q in qs[-2:]:                     # 앞 발표도 둔다. 실적 숫자가 늦게 들어오는 동안 그 분기가 비지 않게
            r, nx = h[q], shift(q, 1)
            if n in SHARE:
                p = next((p for p in reversed(qs) if "sub" in h[p] and p in A["rev"][n]), None)
                if p and "rev" in r: put("rev", nx, mid(r["rev"]) * A["rev"][n][p] / h[p]["sub"])
            elif "rev" in r: put("rev", nx, mid(r["rev"]))
            if "opm" in r: put("opm", nx, r["opm"])
            if "azure" in r: put("azure", nx, mid(r["azure"]))
            for k in ("arr", "rpo"):
                if k in r: put(k, nx, mid(r[k]))
            if n == "마이크로소프트" and "cap" in r and "ratio" in r: put("capex", nx, mid(r["cap"]) * r["ratio"][0] / r["ratio"][1])
        q, k, first = qs[-1], YEAR[n][0] if n in YEAR else "capex", YEAR[n][3] if n in YEAR else 1
        ys = [h[p]["year"] for p in qs if "year" in h[p]]
        if not ys: continue
        a = A[k].get(n, {})
        # 회계연도의 네 분기. 오라클(6월 시작)은 27년도가 3Q26부터
        y = ys[-1]
        s0 = "%dQ%02d" % (first, y[0] % 100 - (1 if first > 1 else 0))
        fy = [shift(s0, i) for i in range(4)]
        done, left = [p for p in fy if key(p) <= key(q)], [p for p in fy if key(p) > key(q)]
        if n == "마이크로소프트":
            if "cap" in h[q] or not all("ratio" in h.get(p, {}) for p in done): continue
            t = (mid(y) - sum(h[p]["ratio"][1] for p in done)) * h[q].get("ratio", [1, 1])[0] / h[q].get("ratio", [1, 1])[1]
        elif "ytd" in h[q]:
            c, own = h[q]["ytd"]
            t = (mid(y) - (own if done else 0)) * c / own
        else:
            if any(p not in a for p in done): print("::warning::%s %s 실적이 아직 없어 연간 전망을 나누지 못함" % (n, done)); continue
            t = mid(y) - sum(a[p] for p in done)
        put(k, None, spread(a, left, t, k == "rev"))
    # 지난 분기와 너무 다르면 잘못 읽은 것이다
    bad = []
    for k in ("rev", "capex", "dell", "arr", "rpo"):
        for n, v in g[k].items():
            a = A[k].get(n, {})
            for q in list(v):
                p = next((x for x in (shift(q, -i) for i in range(1, 5)) if x in a), None)
                if p and not .4 < v[q] / a[p] < 2.2:
                    bad.append("%s %s %s: %s (직전 %s %s)" % (k, n, q, v[q], p, a[p])); del v[q]
    return {k: {n: v for n, v in o.items() if v} for k, o in g.items()}, bad


def check(d):
    A = actual()
    A["opm"] = {n: {q: 100 * v / A["rev"][n][q] for q, v in o.items() if A["rev"][n].get(q)} for n, o in A["op"].items()}
    qs = sorted({q for h in d["r"].values() for q in h}, key=key)
    rows = collections.defaultdict(dict)
    for q in qs[:-1]:
        g, _ = calc(d, A, q)
        for k, o in g.items():
            for n, v in o.items():
                nx = shift(q, 1)
                if nx in v and nx in A.get(k, {}).get(n, {}): rows[k + " " + n][nx] = (v[nx], A[k][n][nx])
    for n, r in rows.items():
        print("%-22s" % n, "  ".join("%s %s/%s %+.0f" % (q, round(a, 1), round(b, 1), b - a if n.startswith("opm") else (b / a - 1) * 100) for q, (a, b) in r.items()))


def main():
    d = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    if sys.argv[1:2] == ["check"]: return check(d)
    bad = read(d, sys.argv[2:] if sys.argv[1:2] == ["redo"] else [])
    g, odd = calc(d, actual())
    if len(g["rev"]) < 25 or len(g["capex"]) < 3:
        sys.exit("::error::가이던스를 읽은 회사가 너무 적음: 매출 %d, 설비투자 %d" % (len(g["rev"]), len(g["capex"])))
    if g != d.get("g") or bad:
        d["at"] = datetime.datetime.now(KST).strftime("%Y-%m-%d %H:%M")
    d["g"] = g
    json.dump(d, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    for b in bad + odd: print("::error::" + b)
    if bad or odd: sys.exit(1)


if __name__ == "__main__":
    main()
