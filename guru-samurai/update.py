"""Guru Samurai 자료 갱신. GitHub Actions(.github/workflows/guru-samurai.yml)가 돌린다.

미국 증권거래위원회(SEC) 원본만 쓴다.
  13F-HR     분기말 보유 종목 → f/<펀드>.json (1Q18부터)
  13D·13G    지분 5% 넘으면 내는 공시 → guru.json 의 dg
  결제 불이행 파일   CUSIP → 종목 코드 (cusip.json 에 쌓는다)
사용: python3 update.py [펀드 …]   (없으면 전부)
"""
import collections, concurrent.futures, datetime, functools, io, json, math, os, re, statistics, sys, threading, time, urllib.request, zipfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"
KST = datetime.timezone(datetime.timedelta(hours=9))
START = "2018-03-31"

# (주소, 이름, 사람, 묶음, CIK 들). 새 펀드는 한 줄만 더하면 된다
FUNDS = [
    ("duquesne", "듀케인", "스탠리 드러켄밀러", "매크로", [1536411]),
    ("appaloosa", "아팔루사", "데이비드 테퍼", "매크로", [1656456]),
    ("pershing", "퍼싱스퀘어", "빌 애크먼", "매크로", [1336528, 2026053]),
    ("thiel", "틸 매크로", "피터 틸", "매크로", [1562087]),
    ("berkshire", "버크셔", "워런 버핏·그렉 아벨", "가치", [1067983]),
    ("himalaya", "히말라야", "리 루", "가치", [1709323]),
    ("hh", "H&H", "돤융핑", "가치", [1759760]),
    ("dalal", "달랄스트리트", "모니시 파브라이", "가치", [1549575]),
    ("cas", "CAS", "클리프 소신", "가치", [1697591]),
    ("rv", "RV캐피탈", "롭 비날", "가치", [1766596]),
    ("sa", "SA", "레오폴드 아셴브레너, 시추에이셔널 어웨어니스", "테크", [2045724]),
    ("atreides", "아트레이데스", "개빈 베이커", "테크", [1777813]),
    ("coatue", "코아투", "필리프 라퐁", "테크", [1135730]),
    ("whalerock", "웨일록", "알렉스 새서도트", "테크", [1387322]),
    ("nvidia", "엔비디아", "회사 투자분", "테크", [1045810]),
    ("ark", "아크", "캐시 우드", "테크", [1697748]),
    ("baker", "베이커 브러더스", "줄리언·펠릭스 베이커", "바이오", [1263508]),
    ("ra", "RA캐피탈", "피터 콜친스키", "바이오", [1346824]),
    ("perceptive", "퍼셉티브", "조지프 에델먼", "바이오", [1224962]),
    ("orbimed", "오비메드", "스벤 보로", "바이오", [1055951]),
    ("rtw", "RTW", "로더릭 웡", "바이오", [1493215]),
    ("ecor1", "에코알원", "올레그 노델먼", "바이오", [1587114]),
    ("avoro", "아보로", "베자드 아가자데", "바이오", [1633313]),
]

_lock, _next = threading.Lock(), [0.0]


def get(url, timeout=60, tries=4):
    """SEC 는 1초에 10번까지 받는다. 여유를 두고 6번"""
    err = None
    for i in range(tries):
        with _lock:
            w = max(0, _next[0] - time.time()); _next[0] = max(time.time(), _next[0]) + 1 / 6
        time.sleep(w)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: raise
            err = e
        except Exception as e:
            err = e
        time.sleep(4 * (i + 1))
    raise RuntimeError("%s 실패: %s" % (url, err))


def load(name, default):
    p = os.path.join(HERE, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def save(name, d):
    p = os.path.join(HERE, name)
    json.dump(d, open(p + ".t", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); os.replace(p + ".t", p)


qn = lambda day: "%dQ%s" % ((int(day[5:7]) + 2) // 3, day[2:4])


def filings(cik):
    """[(양식, 제출일, 기준일, 접수번호, 문서)]"""
    d = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % cik))
    R = [d["filings"]["recent"]]
    for f in d["filings"]["files"]:
        if f["filingTo"] >= START: R.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
    return d["name"], [t for r in R for t in zip(r["form"], r["filingDate"], r["reportDate"], r["accessionNumber"], r["primaryDocument"])]


loc = lambda e: e.tag.split("}")[-1]


def table(cik, acc):
    """({CUSIP: [이름, 금액, 주식 수]}, {콜: 금액, 풋: 금액}, 정정 방식)"""
    B = "https://www.sec.gov/Archives/edgar/data/%d/%s/" % (cik, acc.replace("-", ""))
    n = [a["name"] for a in json.loads(get(B + "index.json"))["directory"]["item"] if a["name"].lower().endswith(".xml")]
    H, opt, px, kind = {}, collections.Counter(), [], ""
    for name in n:
        t = ET.fromstring(get(B + name))
        if loc(t) == "edgarSubmission":
            kind = next((e.text or "" for e in t.iter() if loc(e) == "amendmentType"), "").strip().upper(); continue
        if loc(t) != "informationTable": continue
        for r in t:
            v = {loc(e): (e.text or "").strip() for e in r.iter()}
            c, val, sh = v["cusip"].upper().zfill(9), float(v["value"].replace(",", "")), float((v.get("sshPrnamt") or "0").replace(",", ""))
            if v.get("putCall"): opt["콜" if v["putCall"].lower() == "call" else "풋"] += val; continue
            if v.get("sshPrnamtType") != "SH" or sh <= 0: continue          # 전환사채 원금은 주식이 아니다
            h = H.setdefault(c, [v["nameOfIssuer"], 0, 0]); h[1] += val; h[2] += sh; px.append(val / sh)
    # 23년 전에는 천 달러 단위, 뒤로는 달러 단위인데 아직 천 달러로 내는 곳이 있다(듀케인). 한 주 값의 가운데가 0.5보다 작으면 천 달러다
    k = 1000 if px and statistics.median(px) < .5 else 1
    for h in H.values(): h[1] *= k
    return H, {a: b * k for a, b in opt.items()}, kind


def fund(F):
    """펀드 하나: 새로 나온 분기만 받아 f/<주소>.json 에 붙인다"""
    fid, name, who, grp, ciks = F
    old = load("f/%s.json" % fid, {"raw": {}})
    raw, dg, last = old["raw"], [], None
    for cik in ciks:
        sec, L = filings(cik)
        per = collections.defaultdict(list)
        for form, day, end, acc, doc in L:
            if form in ("13F-HR", "13F-HR/A") and end >= START: per[end].append((day, form, acc))
            if re.match(r"(SC|SCHEDULE) 13[DG]", form) and day >= str(datetime.date.today() - datetime.timedelta(days=200)) and doc.endswith(".xml"):
                dg.append((day, form, cik, acc))
        for end, fs in sorted(per.items()):
            fs.sort(); key = "+".join(a for _, _, a in fs)
            if raw.get(end, {}).get("k") == key: continue
            if raw.get(end) and cik != ciks[0] and len(ciks) > 1 and raw[end]["cik"] == ciks[0]: continue
            H, O = {}, {}
            for day, form, acc in fs:
                h, o, kind = table(cik, acc)
                if form.endswith("/A") and "NEW" in kind:
                    for c, (n, v, s) in h.items():
                        if c in H and abs(H[c][2] - s) < 1: continue          # '추가분'이라면서 전부 다시 낸 정정 공시가 있다(퍼셉티브 2Q21·4Q21)
                        e = H.setdefault(c, [n, 0, 0]); e[1] += v; e[2] += s
                    for a, b in o.items(): O[a] = O.get(a, 0) + b
                elif h or not H: H, O = h, o
            if not H: continue
            raw[end] = {"k": key, "cik": cik, "day": fs[0][0], "h": {c: [n, round(v / 1e6, 3), round(s)] for c, (n, v, s) in H.items()}, "o": {a: round(b / 1e6, 1) for a, b in O.items()}}
    print(name, sec, len(raw), "분기", max(raw), round(sum(h[1] for h in raw[max(raw)]["h"].values())), "mil USD", flush=True)
    return fid, {"raw": dict(sorted(raw.items()))}, dg


def holders(F, dg, seen):
    """13D·13G 원문(XML)에서 회사 이름과 지분율"""
    out = []
    for day, form, cik, acc in sorted(dg, reverse=True)[:40]:
        m = {"m": 1} if form.endswith("/A") else {}          # 앞서 낸 것을 고쳐 낸 공시
        if acc in seen: out.append({**seen[acc], **m}); continue
        try:
            t = ET.fromstring(get("https://www.sec.gov/Archives/edgar/data/%d/%s/primary_doc.xml" % (cik, acc.replace("-", ""))))
        except Exception as e:
            print("13D/G 못 읽음", F[1], acc, e, flush=True); continue
        g = lambda *k: [(e.text or "").strip() for e in t.iter() if loc(e) in k and (e.text or "").strip()]
        p = [float(x) for x in g("classPercent", "percentOfClass") if re.fullmatch(r"[\d.]+", x)]
        n, c = g("issuerName"), g("issuerCusip", "issuerCusipNumber")
        if n and p: out.append({"a": acc, "d": day, "f": F[0], "n": n[0], "c": c[0].upper().zfill(9) if c else "", "p": max(p), "k": "D" if "13D" in form else "G", "cik": cik, **m})
    return out


def symbols(want):
    """CUSIP → 종목 코드. SEC 결제 불이행 파일에 둘이 같이 적혀 있다. 새 것부터 옛 것으로"""
    M = load("cusip.json", {}); left = {c for c in want if c not in M}
    t = datetime.date.today().replace(day=1)
    for k in range(0, 108):
        if not left: break
        y, m = divmod(t.year * 12 + t.month - 1 - k, 12); m += 1
        if k > 6 and m % 3: continue                      # 옛 파일은 분기에 하나씩
        for h in "ba":
            try: z = zipfile.ZipFile(io.BytesIO(get("https://www.sec.gov/files/data/fails-deliver-data/cnsfails%d%02d%s.zip" % (y, m, h))))
            except urllib.error.HTTPError: continue
            for ln in z.read(z.namelist()[0]).decode("latin-1").splitlines()[1:]:
                p = ln.split("|")
                if len(p) > 4 and p[1] in left: M[p[1]] = p[2].strip(); left.discard(p[1])
            if k > 6: break
    for c in left: M[c] = ""                              # 어디에도 없으면 빈칸으로 두고 이름으로 보인다
    save("cusip.json", dict(sorted(M.items())))
    return M


# ---------- 페이지가 읽는 자료 ----------
ES = "https://raw.githubusercontent.com/CBturbomax/Earning-Samurai-Calendar/main/"
SAME = {"GOOG": "GOOGL", "BRKA": "BRKB", "BRK.A": "BRKB", "BRK.B": "BRKB", "FOX": "FOXA", "LBRDK": "LBRDA", "LSXMK": "LSXMA", "LILAK": "LILA", "UHALB": "UHAL", "BGNE": "ONC", "FB": "META", "SQ": "XYZ",
        "LENB": "LEN", "LLYVK": "LLYVA", "LBTYK": "LBTYA", "VLD": "VELO", "VLDX": "VELO", "CMAXQ": "CMAX", "NKLAQ": "NKLA"}
# 어닝사무라이 이름표에 없는 것(새로 상장한 곳, 상장지수펀드, 없어진 회사)
KO = json.load(open(os.path.join(HERE, "ko.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "ko.json")) else {}


def korean():
    """종목 코드 → 한글 이름. 어닝사무라이의 사람이 고른 이름, 그다음 나머지 이름표"""
    M = {}
    for i in range(6):
        for k, v in json.loads(get(ES + "data/names_ko_ai_s%d.json" % i))["ko"].items():
            if k.startswith("us:"): M[k[3:].replace(".", "")] = v
    M.update(re.findall(r'^\s*"([A-Z.]+)": \("([^"]+)"', get(ES + "companies_us.py").decode(), re.M))
    M.update(KO)
    if len(M) < 3000: raise RuntimeError("이름표가 비었음")
    return M


SPLIT = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 18, 20, 25, 30, 35, 40, 50, 60, 75, 100]
SPLIT += [1 / k for k in SPLIT]
SPAN = 12                                                # 보유표에 보이는 분기 수
NEW, UP, SAME_, DOWN, OUT = 1, 2, 3, 4, 5                # 새로 삼, 늘림, 그대로, 줄임, 다 팜. 0 은 없음


@functools.lru_cache(None)
def shares(cik):
    """회사가 공시 표지에 적은 발행주식 수 [(날짜, 수)]. 주식 종류가 여럿이면 총수가 없어서 빈칸"""
    try: u = json.loads(get("https://data.sec.gov/api/xbrl/companyconcept/CIK%010d/dei/EntityCommonStockSharesOutstanding.json" % cik))["units"]["shares"]
    except urllib.error.HTTPError: return []
    return sorted({e["end"]: e["val"] for e in sorted(u, key=lambda e: e["filed"]) if e["val"] > 0}.items())


def split(t, E, a, b, ciks):
    """분기 사이 한 주 값이 크게 바뀐 종목이 정말 분할했는지. 회사가 공시 표지에 적는 발행주식 수가 같은 배수로 바뀌었나를 보고,
    표지에 총수가 없는 회사는 들고 있던 펀드들의 주식 수가 그 배수가 되었나를 본다. E 는 펀드별 (한 주 값 배수, 주식 수 배수, 앞 분기 한 주 값)"""
    ok = lambda k, lo, hi: any(lo < p / k < hi for p, _, _ in E)
    near = lambda k, d: sum(abs(x / k - 1) < d and .6 < p / k < 1.6 for p, x, _ in E)
    big = lambda k: k >= 4 or k <= .25
    held = lambda k: near(k, 3e-3) + (near(k, .1) > 1) + (max(k, 1 / k) >= 10 and near(k, .3) > 0) * .5
    far = lambda k: abs(math.log(k))
    px = statistics.median(e[2] for e in E); L = [k for k in SPLIT if (px > 20 if k > 1 else px < 8)]       # 쪼개는 건 비싼 주식, 합치는 건 싼 주식
    if not L: return 1
    u = shares(ciks[t]) if t in ciks else []
    i, j = [n for n, e in enumerate(u) if e[0] <= a][-1:], [n for n, e in enumerate(u) if e[0] > b][:1]
    if i and j:                                          # 표지 숫자가 한 번에 가장 크게 뛴 배수
        r = max((u[n + 1][1] / u[n][1] for n in range(i[0], j[0])), key=far); k = min(L, key=lambda k: far(r / k)); d = abs(r / k - 1)
        if not big(k): return k if d < .04 and held(k) or d < .01 and ok(k, .75, 1.3) else 1       # 두세 배는 유상증자로도 늘어나니 더 까다롭게
        if d > .15 or not ok(k, .5, 2): return 1
        return max((c for c in L if far(c / k) < .4), key=lambda c: (near(c, 3e-3), c == k and d < .03, near(c, .03), -far(r / c)))       # 분할하면서 주식을 더 찍은 회사는 배수가 어긋난다. 펀드 주식 수가 딱 맞는 쪽으로
    k = max(L, key=lambda k: (held(k), -min(far(p / k) for p, _, _ in E)))
    return k if held(k) and (big(k) or near(k, .1) * 2 >= len(E)) else 1


def splits(P, qs):
    """{(분기, 종목): 배수}. 보유표에 나오는 분기만. 지난 분기에 물어본 것은 split.json 에 남겨 다시 묻지 않는다"""
    memo, want = load("split.json", {}), []
    for a, b in list(zip(qs, qs[1:]))[-SPAN:]:
        J = collections.defaultdict(list)
        for f in P:
            for t, (v, s) in P[f].get(b, {}).items():
                if v > 0 and P[f].get(a, {}).get(t, [0])[0] > 0: J[t].append((P[f][a][t][0] / P[f][a][t][1] / (v / s), s / P[f][a][t][1], 1e6 * P[f][a][t][0] / P[f][a][t][1]))
        want += [(a, b, t, L) for t, L in J.items() if any(not .62 < p < 1.4 for p, _, _ in L) and (b == qs[-1] or t not in memo.get(b, {}))]
    ciks = {e["ticker"].replace("-", ""): e["cik_str"] for e in json.loads(get("https://www.sec.gov/files/company_tickers.json")).values()} if want else {}
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        for (a, b, t, _), k in zip(want, ex.map(lambda w: split(w[2], w[3], w[0], w[1], ciks), want)): memo.setdefault(b, {})[t] = k
    save("split.json", {b: dict(sorted(memo[b].items())) for b in sorted(memo)})
    K = {(b, t): k for b, d in memo.items() for t, k in d.items() if k != 1}
    print("한 주 값이 크게 바뀐 종목", len(want), "그중 분할", {qn(b) + " " + t: round(k, 3) for (b, t), k in K.items()}, flush=True)
    return K


def coder(R, C):
    """(CUSIP, 회사 이름) → 종목 코드. CUSIP 을 잘못 적은 줄(0 대신 O, 000000000)은 같은 이름을 쓴 다른 줄에서 찾는다"""
    key = lambda n: re.sub(r"[^A-Z0-9]", "", nice(n).upper()); by = {}
    for d in R.values():
        for q, r in sorted(d["raw"].items()):
            for c, h in r["h"].items():
                if C.get(c): by[key(h[0])] = C[c]
    def f(c, n):
        t = C.get(c) or C.get(c.replace("O", "0")) or by.get(key(n)) or c
        return SAME.get(t, t)
    return f


def nice(n):
    """이름표에 없는 회사: 대문자 원문에서 꼬리말만 떼고 읽기 좋게"""
    n = re.sub(r"[,.]", " ", n); n = re.sub(r"\b(INC|CORP|CO|LTD|PLC|HLDGS?|HOLDINGS?|GROUP|NV|N V|SA|S A|AG|LLC|LP|COM|NEW|DEL|CL [A-C]|ADR|SPONSORED|THE|LIMITED|CORPORATION)\b", " ", n, flags=re.I)
    return " ".join(w if len(w) < 3 or w != w.upper() else w.capitalize() for w in n.split()) or n


def page(R, C, KN):
    """펀드마다 v/<펀드>.json, 그리고 guru.json 에 들어갈 요약"""
    qs = sorted({q for d in R.values() for q in d["raw"]}); at = {q: i for i, q in enumerate(qs)}
    code, NM, P = coder(R, C), {}, {}
    for f, d in R.items():
        P[f] = {}
        for q, r in sorted(d["raw"].items()):
            o = P[f][q] = {}
            for c, (n, v, s) in r["h"].items():
                t = code(c, n); e = o.setdefault(t, [0, 0]); e[0] += v; e[1] += s
                if t not in NM or q >= NM[t][1]: NM[t] = (n, q)
    K = splits(P, qs); name = lambda t: KN.get(t) or KN.get(t.replace(".", "")) or nice(NM[t][0])
    TOT = {f: {q: sum(v for v, _ in h.values()) for q, h in P[f].items()} for f in P}
    wt = lambda f, q, t: 100 * P[f][q][t][0] / TOT[f][q] if t in P[f].get(q, {}) else 0

    def act(f, q, t):
        """(한 일, 주식 수 변화 %, 사고판 금액 mil USD). 앞 분기 공시가 없으면 한 일을 모른다"""
        i = at[q]; A = P[f].get(qs[i - 1]) if i else None; B = P[f].get(q)
        if B is None or A is None: return 0, None, 0
        if t not in B: return (OUT, None, -A[t][0]) if t in A else (0, None, 0)
        if t not in A: return NEW, None, B[t][0]
        (v0, s0), (v1, s1), k = A[t], B[t], K.get((q, t), 1)
        if k != 1 and v0 > 0 and v1 > 0 and not .5 < v0 / s0 / (v1 / s1) / k < 2: k = 1       # 벌써 분할 뒤 숫자로 낸 펀드
        c = s1 / (s0 * k) - 1
        return (SAME_, 0, 0) if abs(c) < .005 else (UP if c > 0 else DOWN, 100 * c, (s1 - s0 * k) * v1 / s1)

    ids, grp, top3 = [F[0] for F in FUNDS if F[0] in P], {F[0]: F[3] for F in FUNDS}, {}
    for f in ids:
        Q = sorted(P[f]); last = Q[-1]; span = qs[at[Q[0]]:at[last] + 1]; win = qs[max(0, at[last] - SPAN + 1):at[last] + 1]
        now = sorted(P[f][last], key=lambda t: -P[f][last][t][0])
        held = {t: q for q in win if q in P[f] for t in P[f][q]}              # 마지막으로 들고 있던 분기
        rows = now + sorted((t for t in held if t not in P[f][last]), key=lambda t: (-at[held[t]], -max(wt(f, q, t) for q in win)))
        has = lambda q, x: x if q in P[f] else None; o = lambda k: [has(q, 0) if q not in P[f] else R[f]["raw"][q]["o"].get(k, 0) for q in span]
        tr = sorted(((t, *act(f, last, t)) for t in {*P[f][last], *P[f].get(qs[at[last] - 1], {})}), key=lambda e: -abs(e[3]))
        buy, sell = [e for e in tr if e[1] in (NEW, UP)], [e for e in tr if e[1] in (DOWN, OUT)]
        cell = lambda e: [name(e[0]), e[0], e[1], None if e[2] is None else round(e[2]), round(e[3], 1), round(wt(f, last, e[0]), 2)]
        save("v/%s.json" % f, {"q": [qn(q) for q in span], "day": R[f]["raw"][last]["day"], "tot": [has(q, 0) if q not in P[f] else round(TOT[f][q], 1) for q in span], "call": o("콜"), "put": o("풋"),
             "win": [qn(q) for q in win], "top": [[name(t), t, [None if q not in P[f] else round(wt(f, q, t), 1) for q in span]] for t in now[:6]],
             "rows": [[name(t), t, [None if q not in P[f] else round(wt(f, q, t), 2) for q in win], "".join(str(act(f, q, t)[0]) for q in win)] for t in rows], "n": len(now), "buy": [cell(e) for e in buy[:40]], "sell": [cell(e) for e in sell[:40]]})
        top3[f] = {"q": qn(last), "day": R[f]["raw"][last]["day"], "tot": round(TOT[f][last]), "top": [[name(t), t, round(wt(f, last, t), 1)] for t in now[:3]], "buy": [cell(e) for e in buy[:1]], "sell": [cell(e) for e in sell[:1]]}

    # 요약은 열에 여섯 곳 넘게 낸 가장 최근 분기로. 먼저 낸 곳의 새 분기는 그 펀드 화면에서 보인다
    q1 = next(q for q in reversed(qs) if sum(q in P[f] for f in ids) >= .6 * len(ids)); win = qs[max(0, at[q1] - SPAN + 1):at[q1] + 1]
    many = lambda L, q: collections.Counter(t for f in L for t in P[f].get(q, {})); heavy = lambda L, t: sum(wt(f, q1, t) for f in L if q1 in P[f])

    def hold(L):
        n = many(L, q1); H = [many(L, q) for q in win]
        return [[name(t), t, [h[t] for h in H]] for t in sorted(n, key=lambda t: (-n[t], -heavy(L, t)))[:25] if n[t] > 1]

    def grid(L):
        n = many(L, q1); top = sorted((t for t in n if n[t] > 1), key=lambda t: (-n[t], -heavy(L, t)))[:40]
        return [[name(t), t, [None if q1 not in P[f] else [round(wt(f, q1, t), 2), act(f, q1, t)[0]] for f in L]] for t in top]

    def moves(L):
        M = {}
        for f in L:
            for t in {*P[f].get(q1, {}), *P[f].get(qs[at[q1] - 1], {})}:
                k, _, v = act(f, q1, t)
                if k not in (0, SAME_) and max(wt(f, q1, t), wt(f, qs[at[q1] - 1], t)) >= .1: M.setdefault(t, []).append((f, k, v))       # 비중 0.1%도 안 되는 것은 세지 않는다
        row = lambda t: [name(t), t, [[f, k] for f, k, v in sorted(M[t], key=lambda e: -abs(e[2]))], round(sum(v for _, _, v in M[t]), 1)]
        net = {t: sum(1 if k in (NEW, UP) else -1 for _, k, _ in M[t]) for t in M}; usd = {t: sum(v for _, _, v in M[t]) for t in M}
        return {"buy": [row(t) for t in sorted(M, key=lambda t: (-net[t], -usd[t])) if net[t] > 1][:15], "sell": [row(t) for t in sorted(M, key=lambda t: (net[t], usd[t])) if net[t] < -1][:15]}
    big, bio = [f for f in ids if grp[f] != "바이오"], [f for f in ids if grp[f] == "바이오"]; gs = list(dict.fromkeys(grp[f] for f in ids))
    return {"q": qn(q1), "win": [qn(q) for q in win], "funds": [{"id": F[0], "n": F[1], "w": F[2], "g": F[3], **top3[F[0]]} for F in FUNDS if F[0] in P], "hold": {"전체": hold(big), "바이오": hold(bio)}, "moves": {"전체": moves(big), "바이오": moves(bio)},
            "grid": {g: {"f": [f for f in ids if grp[f] == g], "rows": grid([f for f in ids if grp[f] == g])} for g in gs}}, {t: name(t) for t in NM}, code


OWN = {"berkshire": "BRKB", "nvidia": "NVDA", "pershing": "PS PSUS"}       # 자기 회사 지분 공시는 뺀다


def feed(DG, NM, KN, code):
    """13D·13G. 같은 펀드가 같은 종목에 앞서 낸 지분율을 옆에 붙인다"""
    out = sorted({r["a"]: r for r in DG}.values(), key=lambda r: (r["d"], r["a"]), reverse=True)
    for r in out: r["t"] = code(r["c"], r["n"]); r["ko"] = NM.get(r["t"]) or KN.get(r["t"]) or nice(r["n"])
    out = [r for r in out if r["t"] not in OWN.get(r["f"], "").split()]
    at = {}
    for r in out: at.setdefault((r["f"], r["t"], r["d"]), r)          # 같은 날 같은 종목을 두 번 냈으면 나중 것만
    out = [r for r in out if at[r["f"], r["t"], r["d"]] is r]
    for i, r in enumerate(out): r["b"] = next((e["p"] for e in out[i + 1:] if (e["f"], e["t"]) == (r["f"], r["t"])), None)
    return out


def main():
    ids = sys.argv[1:]
    G = load("guru.json", {}); seen = {r["a"]: r for r in G.get("dg", [])}; bad = []; DG = []; R = {}
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        jobs = {ex.submit(fund, F): F for F in FUNDS if not ids or F[0] in ids}
        for j in concurrent.futures.as_completed(jobs):
            F = jobs[j]
            try: fid, d, dg = j.result()
            except Exception as e: bad.append("%s: %s" % (F[1], e)); print("실패", F[1], e, flush=True); DG += [r for r in G.get("dg", []) if r["f"] == F[0]]; continue
            save("f/%s.json" % fid, d); R[fid] = d; DG += holders(F, dg, seen)
    if ids: DG += [r for r in G.get("dg", []) if r["f"] not in ids]
    for F in FUNDS:
        if F[0] not in R and os.path.exists(os.path.join(HERE, "f/%s.json" % F[0])): R[F[0]] = load("f/%s.json" % F[0], None)
    C = symbols({c for d in R.values() for q in d["raw"].values() for c in q["h"]} | {r["c"] for r in DG if r["c"]})
    KN = korean(); S, NM, code = page(R, C, KN)
    new = json.loads(json.dumps({**S, "dg": feed(DG, NM, KN, code)}))
    if new != {k: v for k, v in G.items() if k != "at"}: save("guru.json", {"at": datetime.datetime.now(KST).strftime("%Y-%m-%d %H:%M"), **new})
    else: print("새 공시 없음")
    if bad: sys.exit("받지 못한 곳: " + " / ".join(bad))


if __name__ == "__main__":
    main()
