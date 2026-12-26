"""하이어링사무라이 '채용·실적' 탭: 매출과 영업이익이 늘어난 회사 가운데 직원도 늘어난 곳과 줄어든 곳 → eff.json

  python3 eff.py krx <폴더>    bio-samurai/dart.mjs 가 받은 상장사 손익계산서 묶음(3Q26.zip …)을 읽어 raw/krx.json.gz 에 더한다
  python3 eff.py audit [분]    비상장사 감사보고서를 DART 에서 읽어 raw/audit.json.gz 에 더한다. 정한 분이 지나면 멈추고 다음에 이어서 한다
  python3 eff.py build         둘과 panel.tsv.gz(국민연금 가입자)로 eff.json 을 만든다

직원 수가 본사 것이라 매출과 영업이익도 본사만의 것(별도 재무제표)을 쓴다. 금액은 백만 원
"""
import collections, glob, gzip, html, json, os, re, sys, time, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor

import fin, nps

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(HERE, "raw")
KRX, AUD, OUT = os.path.join(RAW, "krx.json.gz"), os.path.join(RAW, "audit.json.gz"), os.path.join(HERE, "eff.json")
WEB = "https://dart.fss.or.kr/"
DOWN, UP, TOP = 95, 105, 2         # 직원은 1년 전의 95% 이하 또는 105% 이상, 매출은 105% 이상. 두 배 넘게 뛴 매출은 합병·분양 때문일 때가 많아 뺀다
SKIP = {"지주회사", "은행·카드", "보험", "증권·자산운용", "금융 기타", "부동산", "서비스·기타", "기타 IT"}
# 이름이 같은 다른 회사가 있어 themes.json 에 이름으로 못 적는 비상장사의 업종. DART 고유번호로 적는다
FIX = {"00658649": "건설사", "00407160": "식품", "01152975": "식품", "01501913": "물류·택배·창고", "01587649": "기계", "00891828": "방산·항공우주",
       "01369098": "반도체 장비", "00837635": "자동차·부품", "00975403": "자동차·부품", "01141049": "건강기능식품"}
HOLD = re.compile(r"홀딩스$|지주$|지주회사$")
START = 2016 * 4 + 3               # 4Q16. 해×4+분기−1


def read(f):
    return json.loads(gzip.open(f, "rt", encoding="utf-8").read()) if os.path.exists(f) else {}


def write(f, d):
    os.makedirs(RAW, exist_ok=True)
    with open(f, "wb") as h, gzip.GzipFile(fileobj=h, mode="wb", mtime=0, filename="") as g:
        g.write(json.dumps(d, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode())


# ---------- 상장사: 전자공시가 분기마다 내는 손익계산서 묶음 ----------
RC = {"ifrs-full_Revenue", "ifrs_Revenue"}
RN = re.compile(r"(매출액?|영업수익|수익|수익\(매출액\)|매출및영업수익|매출액\(영업수익\)|영업수익\(매출액\)|매출\(영업수익\))$")
ON = re.compile(r"영업(이익|손실|손익|순손익)(\((손실|이익)\))?$")


def bundle(f, last):
    """묶음 하나 → {코드: {'r'|'o': [당기 석 달, 전기 석 달, 당기 누적, 전기 누적]}}. last 는 사업보고서(누적만 있다)"""
    D = {}
    z = zipfile.ZipFile(f)
    for i in z.infolist():
        n = i.filename if i.flag_bits & 0x800 else i.filename.encode("cp437", "replace").decode("cp949", "replace")
        if "연결" in n:
            continue
        H = None
        for l in z.open(i):
            c = l.decode("cp949", "replace").rstrip("\r\n").split("\t")
            if H is None:
                h = [x.replace(" ", "") for x in c]
                at = lambda a, b: next((j for j, x in enumerate(h) if x.startswith(a) and x.endswith(b)), None)
                eq = lambda a: next((j for j, x in enumerate(h) if x == a), None)
                H = [None, None, eq("당기"), eq("전기")] if last else [at("당기", "3개월"), at("전기", "3개월"), at("당기", "누적"), at("전기", "누적")]
                if not last and all(x is None for x in H):
                    H = [12, 14, 13, 15]
                continue
            if len(c) < 13 or c[6].strip() != "12" or c[9] != "KRW":     # 12월 결산만
                continue
            nm = re.sub(r"\s|^[ⅠⅡⅢⅣIVX\d]+\.", "", c[11]).strip()
            nm = re.sub(r"\(주석?.*\)$", "", re.sub(r"^[ⅠⅡⅢⅣIVX\d]+\.", "", nm))
            t = ("r", 0) if c[10] in RC else ("o", 0) if c[10] == "dart_OperatingIncomeLoss" else ("r", 1) if RN.match(nm) else ("o", 1) if ON.match(nm) else None
            if not t:
                continue
            v = []
            for j in H:
                s = c[j].replace(",", "").strip() if j is not None and j < len(c) else ""
                v.append(float(s) if re.fullmatch(r"-?\d+(\.\d+)?", s) else None)
            e = D.setdefault(c[1].strip("[]"), {})
            if any(x is not None for x in v) and (t[0] not in e or e[t[0]][0] > t[1]):
                e[t[0]] = [t[1], v]
    return {c: {k: v[1] for k, v in e.items()} for c, e in D.items() if len(e) == 2}


def krx(folder):
    """raw/krx.json.gz: {'2026_3': {코드: [매출, 영업이익]}} 한 분기 값. 4분기는 한 해에서 앞의 세 분기를 뺀다. 다음 해 묶음에 실린 전기 값이 있으면 그것을 쓴다(회사가 고쳐 낸 값이라 올해와 바로 견줄 수 있다)"""
    K = read(KRX)
    B = {}
    for f in glob.glob(os.path.join(folder, "*.zip")):
        n = os.path.basename(f)
        m = re.match(r"(\d)Q(\d\d)\.", n) or re.match(r"20(\d\d)_(\d)Q_", n)
        y, q = (int(m[2]), int(m[1])) if n[1] == "Q" else (int(m[1]), int(m[2]))
        if zipfile.is_zipfile(f):
            B[2000 + y, q] = bundle(f, q == 4)
    mil = lambda a: None if a is None else round(a / 1e6)
    for old in (0, 1):                     # 먼저 그해 묶음, 그다음 다음 해 묶음의 전기로 고친다
        for (y, q), d in sorted(B.items()):
            y -= old
            for c, e in d.items():
                if q < 4:
                    v = [e[k][old] if e[k][old] is not None else e[k][2 + old] if q == 1 else None for k in "ro"]
                    v = [mil(x) for x in v]
                else:
                    P = [K.get(f"{y}_{i}", {}).get(c) for i in (1, 2, 3)]
                    if not all(P):
                        continue
                    v = [None if e[k][2 + old] is None or any(p[i] is None for p in P) else mil(e[k][2 + old]) - sum(p[i] for p in P) for i, k in enumerate("ro")]
                s = K.setdefault(f"{y}_{q}", {})
                if v[0] is not None and v[1] is not None:
                    s[c] = v
    write(KRX, K)
    print("상장사 분기", min(K), "~", max(K), {k: len(v) for k, v in sorted(K.items())[-4:]})


# ---------- 비상장사: 감사보고서 ----------
def get(u, d=None, n=14):
    for _ in range(n):                     # 자주 끊긴다
        try:
            q = urllib.request.Request(WEB + u, urllib.parse.urlencode(d).encode() if d else None, {"User-Agent": fin.UA, "Referer": fin.DART.replace("detailSearch.ax", "main.do")})
            return urllib.request.urlopen(q, timeout=6).read().decode("utf-8", "replace")
        except OSError:
            time.sleep(1)
    return ""


def listing(a, b, page=1):
    """a~b 에 나온 별도 감사보고서: [[DART 고유번호, 회사, 접수번호, 결산 달]], 쪽 수"""
    s = get("dsab007/detailSearch.ax", [("currentPage", page), ("maxResults", 100), ("maxLinks", 10), ("sort", "date"), ("series", "desc"), ("textCrpCik", ""), ("textCrpNm", ""),
                                        ("startDate", a), ("endDate", b), ("finalReport", "recent"), ("publicType", "F001")])
    n, o = re.search(r"\[\d+/([\d,]+)\] \[총", s), []
    for t in re.findall(r"<tr>(.*?)</tr>", s, re.S):
        c, r = re.search(r"openCorpInfoNew\('(\d+)'.*?>\s*([^<]*?)\s*</a>", t, re.S), re.search(r'rcpNo=(\d{14})"[^>]*>(.*?)</a>', t, re.S)
        m = r and re.search(r"\((20\d\d)\.(\d\d)\)", r[2])
        if c and m:
            o.append([c[1], html.unescape(c[2]).strip(), r[1], f"{m[1]}-{m[2]}"])
    return o, int(n[1].replace(",", "")) if n else 0


def plain(s):
    s = re.sub(r"\s*\n\s*", " ", re.sub(r"<(style|script|head|title).*?</\1>", "", s, flags=re.S | re.I))
    s = re.sub(r"</?(td|th|tr|p|div|table|h\d)[^>]*>", "\n", re.sub(r"<br[^>]*>", " ", s, flags=re.I), flags=re.I)
    return re.sub(r"[ \t]+", " ", html.unescape(re.sub(r"<[^>]+>", "", s)).replace("\xa0", " "))


def report(r, ym):
    """감사보고서 한 건 → {결산 달: [매출, 영업이익]} 당기와 전기. 못 읽으면 {}"""
    m = get("dsaf001/main.do?rcpNo=" + r)
    for b in re.split(r"node\d = \{\};", m)[1:]:
        n = dict(re.findall(r"node\d\['(text|dcmNo|eleId|offset|length|dtd)'\]\s*=\s*\"(.*?)\"", b))
        if n.get("dcmNo") and re.search(r"첨부.*재\s*무\s*제\s*표", n["text"]):
            s = get("report/viewer.do?rcpNo=%s&dcmNo=%s&eleId=%s&offset=%s&length=%s&dtd=%s" % (r, *(n[k] for k in ("dcmNo", "eleId", "offset", "length", "dtd"))))
            a = s and fin.audit("감사보고서\n" + plain(s), ym)
            if a and a["m"] == 12 and a["r"] is not None:
                o = {a["end"]: [fin.mil(a["r"]), fin.mil(a["o"])]}
                if a["m0"] == 12 and a["r0"] is not None and a["o0"] is not None:
                    o[fin.back(a["end"])] = [fin.mil(a["r0"]), fin.mil(a["o0"])]
                return o
            return {}
    return {} if m else None


def key(s):
    return re.sub(r"[^0-9A-Z가-힣]", "", nps.canon(fin.bare(s)).upper())


smooth = lambda w: not any(x and y and not .8 < x / y < 1.25 for x, y in zip(w, w[1:]))      # 한 달 새 뛴 회사는 합병·분할


def shrunk(v, m):
    w = v[m:m + 13]
    return len(w) == 13 and w[0] and w[12] and w[12] >= 50 and w[0] * 100 <= w[12] * DOWN and smooth(w)


def rose(v, m):
    w = v[m:m + 13]
    return len(w) == 13 and w[0] and w[12] and w[12] >= 50 and w[0] * 100 >= w[12] * UP and smooth(w)


def turn(v, m):
    """m 달 전 기준 1년 새 직원이 늘었으면 1, 줄었으면 -1. 지금까지도 그대로여야 한다. 아니면 0"""
    if not v[0]:
        return 0
    return 1 if rose(v, m) and v[0] * 100 >= v[m + 12] * UP else -1 if shrunk(v, m) and v[0] * 100 <= v[m + 12] * DOWN else 0


def firms():
    k, L = nps.knows(), nps.listing()
    to, P = nps.load()
    return k, {r["Code"]: r for r in L}, int(to[:4]) * 12 + int(to[5:]) - 1, P


grew = lambda a, b: b[0] > 0 and a[0] * 100 >= b[0] * UP and a[0] <= b[0] * TOP and a[1] is not None and b[1] is not None and a[1] > max(b[1], 0)


def audit(limit=60):
    """raw/audit.json.gz: seen 목록을 본 날, doc {고유번호: [회사, {결산 달: 접수번호}]}(직원 50명 넘는 비상장사만), fin {고유번호: {결산 달: [매출, 영업이익]}}, done 읽은 접수번호, bz {고유번호: 사업자번호 앞 여섯 자리}"""
    t0, S = time.time(), read(AUD) or {"seen": "", "doc": {}, "fin": {}, "done": [], "bz": {}}
    left = lambda: time.time() - t0 < limit * 60
    k, R, T, P = firms()
    U = collections.defaultdict(list)
    for p in P:
        if not p["code"] and max([x or 0 for x in p["v"][:40]]) >= 50:
            for n in {key(p["name"]), key(p["root"])}:
                U[n].append(p)
    today = time.strftime("%Y%m%d")
    a = S["seen"] or f"{int(today[:4]) - 1}0101"
    while a < today and left():            # 두 주씩
        b = min(today, time.strftime("%Y%m%d", time.localtime(time.mktime(time.strptime(a, "%Y%m%d")) + 14 * 86400 + 7200)))
        L, n = listing(a, b)
        with ThreadPoolExecutor(4) as x:
            Q = [L] + [q[0] for q in x.map(lambda i: listing(a, b, i), range(2, n + 1))]
        if not all(Q) and n:
            print("목록이 비어 멈춤", a, b, n)
            break
        for c, nm, r, e in (d for q in Q for d in q):
            if key(nm) in U:
                D = S["doc"].setdefault(c, [nm, {}])
                D[1][e] = max(D[1].get(e, ""), r)
        print(a, b, n, "쪽, 견줄 비상장사", len(S["doc"]), flush=True)
        S["seen"] = a = b
        write(AUD, S)
    done, todo = set(S["done"]), []
    for c, (nm, Y) in S["doc"].items():
        e = max(Y)
        m = T - (int(e[:4]) * 12 + int(e[5:]) - 1)
        if Y[e] not in done and any(m >= 0 and (shrunk(p["v"], m) or rose(p["v"], m)) for p in U[key(nm)]):
            todo.append((c, e, Y[e]))
    print("읽을 감사보고서", len(todo), flush=True)
    pull(S, todo, left)
    more = []                              # 뽑힌 회사는 지난 보고서까지 읽어 시계열을 잇는다
    for c, F in S["fin"].items():
        E = sorted(F)
        if len(E) > 1 and grew(F[E[-1]], F[E[-2]]) and c not in S["bz"]:
            more.append(c)
    print("지난 보고서를 읽을 회사", len(more), flush=True)

    def past(c):
        if not left():
            return c, None, None
        h = re.sub(r"\s+", " ", re.sub("<[^>]*>", " ", get("dsae001/selectPopup.ax?selectKey=" + c)))
        b = re.search(r"사업자등록번호 (\d{3})-(\d\d)-(\d)", h)
        return c, fin.filings(corp=c), b and b[1] + b[2] + b[3]
    old = []
    with ThreadPoolExecutor(4) as x:
        for c, G, b in x.map(past, more):
            if G is None or b is None:
                continue
            S["bz"][c] = b
            for (corp, _), Y in G.items():
                if corp == c:
                    use = sorted((e for e in Y if 0 in Y[e] and e not in S["fin"][c]), reverse=True)
                    old += [(c, e, Y[e][0]) for e in use[::2] + use[-1:]]
    pull(S, sorted(set(old)), left)
    write(AUD, S)


def pull(S, todo, left):
    done, n = set(S["done"]), 0
    with ThreadPoolExecutor(8) as x:
        for (c, e, r), d in x.map(lambda q: (q, report(q[2], q[1]) if q[2] not in done and left() else None), todo):
            if d is None:
                continue
            done.add(r)
            F = S["fin"].setdefault(c, {})
            for i, (k, v) in enumerate(d.items()):
                if i == 0 or k not in F or e >= max(F):       # 가장 새 보고서의 전기는 고쳐 낸 값
                    F[k] = v
            n += 1
            if n % 100 == 0:
                S["done"] = sorted(done)
                write(AUD, S)
                print(n, "/", len(todo), flush=True)
    S["done"] = sorted(done)
    write(AUD, S)


# ---------- eff.json ----------
def build():
    k, R, T, P = firms()
    TH, K, A = nps.themes(), read(KRX), read(AUD)
    Q = list(range(START, T // 3 + 1))
    # q: 해×4+분기−1 → 그 분기 마지막 달의 가입자(아직 안 끝난 분기는 가장 최근 달)
    def heads(v):
        o = []
        for q in Q:
            m = max(0, T - (q * 3 + 2))
            o.append(v[m] if m < len(v) else None)
        return o
    def row(p, s, n, r, o, **x):
        return {"n": n, "s": s, "h": heads(p["v"]), "r": r, "o": o, **x}
    say = lambda p, r: k.get("name", {}).get(p["code"] or p["root"]) or (r["Name"] if r else nps.show(p["name"]))
    out = []
    end = max(int(a[:4]) * 4 + int(a[5]) - 1 for a, d in K.items() if len(d) > 1500)     # 거의 다 낸 마지막 분기
    m = T - (end * 3 + 2)
    for p in P:
        r = R.get(p["code"])
        if not r or p["code"] in k.get("skip", []) or HOLD.search(r["Name"]):
            continue
        s = nps.fine(p, r, k, TH)
        t = turn(p["v"], m)
        if s in SKIP or not t:
            continue
        g = lambda q: K.get(f"{q // 4}_{q % 4 + 1}", {}).get(p["code"])
        def ttm(q):                         # 최근 네 분기 합
            w = [g(i) for i in range(q - 3, q + 1)]
            return [sum(x[0] for x in w), sum(x[1] for x in w)] if all(w) else None
        a, b = ttm(end), ttm(end - 4)
        if a and b and grew(a, b):
            V = [ttm(q) if q <= end else None for q in Q]
            out.append(row(p, s, say(p, r), [v and v[0] for v in V], [v and v[1] for v in V], u=t, c=p["code"]))
    N, SAME = len(out), {nps.canon(r["Name"]) for r in R.values()}      # 상장사와 이름이 같은 비상장사는 따로 적는다
    U = collections.defaultdict(list)
    for p in P:
        if not p["code"] and p["root"] not in k.get("skip", []):
            for n in {key(p["name"]), key(p["root"])}:
                U[n].append(p)
    for c, F in A.get("fin", {}).items():
        E = sorted(F)
        if len(E) < 2 or E[-2] != fin.back(E[-1]) or not grew(F[E[-1]], F[E[-2]]) or c not in A["bz"]:
            continue
        mm = T - (int(E[-1][:4]) * 12 + int(E[-1][5:]) - 1)
        L = [p for p in U[key(A["doc"][c][0])] if (p["bz"] == A["bz"][c] or not p["bz"] and len(U[key(A["doc"][c][0])]) == 1)]
        if len(L) != 1 or mm > 23:          # 사업자번호가 다른 같은 이름은 뺀다
            continue
        p = L[0]
        s = FIX.get(c) or nps.fine(p, None, k, TH)
        t = turn(p["v"], mm)
        if s in SKIP or HOLD.search(A["doc"][c][0]) or not t:
            continue
        r, o = [None] * len(Q), [None] * len(Q)
        for e, v in F.items():
            i = int(e[:4]) * 4 + (int(e[5:]) - 1) // 3 - START
            if 0 <= i < len(Q) and v[0] > 0:             # 매출이 아직 없던 해는 비운다
                r[i], o[i] = v
        w = say(p, None)
        out.append(row(p, s, w + "(비상장)" * (nps.canon(w) in SAME), r, o, u=t, d=c))
    had = json.load(open(OUT, encoding="utf-8"))["co"] if os.path.exists(OUT) else []
    if len(out) < len(had) * .4:
        sys.exit(f"회사가 {len(had)}곳에서 {len(out)}곳으로 줄어 올리지 않음")
    json.dump({"from": "4Q16", "to": nps_ym(T), "end": f"{end % 4 + 1}Q{end // 4 % 100:02d}", "co": out}, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("상장", N, "비상장", len(out) - N, "직원 늘린 곳", sum(c["u"] > 0 for c in out), "마지막 분기", end // 4, end % 4 + 1)


nps_ym = lambda t: f"{t // 12}-{t % 12 + 1:02d}"

if __name__ == "__main__":
    a = sys.argv[1:]
    {"krx": lambda: krx(a[1]), "audit": lambda: audit(float(a[1]) if len(a) > 1 else 60), "build": build}[a[0]]() if a and a[0] in ("krx", "audit", "build") else print(__doc__)
