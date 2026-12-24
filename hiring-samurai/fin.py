"""하이어링사무라이 회사들의 실적(매출·영업이익) → fin.json

  python3 fin.py earn           어닝사무라이에 있는 회사의 분기 실적을 새로 받는다(워크플로가 부른다)
  python3 fin.py want           새로 받을 것을 적어 준다: 감사보고서 번호(DART 목록에서), 분기가 비거나 늦은 상장사
  python3 fin.py take [파일…]   InvestingWiki 가 준 결과(kr_disclosure_text, kr_financials, kr_earnings_screen)를 읽어 넣는다.
                                파일을 안 적으면 이 컴퓨터의 Claude Code 기록에서 찾는다

fin.json: 열쇠는 상장사 종목코드, 비상장사 DART 고유번호(known.json 의 dart). 금액은 백만 원
  q  분기 {a 첫 분기, b 연결·별도, k 기준이 바뀐 분기, n 연결·별도가 아닌 다른 까닭이면 그 말, s 어닝사무라이에서 온 것, r 매출, o 영업이익}
  y  연간 [[결산 달, 매출, 영업이익, 매출 YoY, 연결이면 1, 열두 달이 아니면 달 수], …]. 상장사는 네 분기를 더해 만들 수 없는 해만(상장 전, 분기가 빠졌거나 기준이 해 중간에 바뀐 해)
"""
import datetime, glob, html, json, os, re, sys, tempfile, time, urllib.parse, urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
FIN, DATA, KNOWN = (os.path.join(HERE, f) for f in ("fin.json", "data.json", "known.json"))
EARN = "https://raw.githubusercontent.com/CBturbomax/Earning-Samurai-Calendar/main/data/financials_kr.json"
DART = "https://dart.fss.or.kr/dsab007/detailSearch.ax"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
TODO = os.path.join(tempfile.gettempdir(), "hire-want.json")   # want 가 적은 보고서 번호 → [DART 고유번호, 결산 달]. take 가 읽는다
SINCE = 2018

sq = lambda s: re.sub(r"\s", "", s)
mil = lambda x: None if x is None else round(x / 1e6)


def read(path, empty):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else empty


def write(F):
    s = ",\n".join(f"{json.dumps(k)}:{json.dumps(F[k], ensure_ascii=False, separators=(',', ':'))}" for k in sorted(F))
    open(FIN, "w", encoding="utf-8").write("{\n" + s + "\n}\n")


# ---------- 감사보고서 본문 읽기 ----------
NUM = r"(?:\(\s*[\d,]+\s*\)|[-△▲]?\s*\(?\d[\d,]*\)?|[-–—])"
HEAD = re.compile(r"^(?:[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩIVX\d]+\s*[.．]?\s*)?")
NOTE = re.compile(r"\(\s*(?:주\s*석?|Note|note)[\s\d,.및과~\-주석]*\)|<\s*주[^<>]*>|\[\s*주[^\[\]]*\]")
REV = re.compile(r"(매출액|매출|영업수익|수익|수익\(매출액\)|매출\(?영업수익\)?|총?영업수익|매출액\(영업수익\)|영업수익\(매출액\)|고객과의계약에서생기는수익|수입금액|공사수입|용역수익|매출및영업수익|수익합계|매출액합계|총매출액|순매출액)$")
OPI = re.compile(r"(영업이익|영업손실|영업손익|영업이익\(손실\)?|영업손실\(이익\)|영업\(손실\)이익|영업\(이익\)손실|영업순손익)$")
UNIT = {"원": 1, "천원": 1e3, "백만원": 1e6}


def num(t):
    t = t.strip()
    if re.fullmatch(r"[-–—]", t):
        return 0
    d = re.sub(r"\D", "", t)
    return (-1 if re.search(r"^\s*[-△▲(]", t) else 1) * int(d) if d else None


def label(c):
    return re.sub(r"\(주석?[\d,.\s주석및]*\)|주석?[\d,.\s]*$", "", HEAD.sub("", sq(c))).strip(".")


def table(t):
    """손익계산서: 제목 뒤에 '단위'가 곧 나오고 영업손익 줄이 있는 첫 곳. 고치기 전후를 견준 표는 건너뛴다"""
    for m in re.finditer(r"(?:포\s*괄\s*)?손\s*익\s*계\s*산\s*서", t):
        a = t[m.end():m.end() + 9000]
        u = re.search(r"단\s*위\s*[:：]?\s*(천\s*원|백\s*만\s*원|원)", a[:900])
        if u and re.search(r"영\s*업\s*(이\s*익|손\s*실|손\s*익)", a) and not re.search(r"정\s*정\s*전", a[:900]):
            return a.replace("&cr;", " "), UNIT[sq(u[1])], bool(re.search(r"연\s*결\s*$", t[:m.start()]))
    return None, None, None


def vals(C, i):
    o = []
    for c in C[i + 1:i + 13]:
        if re.fullmatch(NUM, c):
            if not o and c != "0" and re.fullmatch(r"\d{1,2}(\s*,\s*\d{1,3})*", c) and not re.fullmatch(r"\d{1,3}(,\d{3})+", c):
                continue                  # 주석 번호
            o.append(num(c))
        elif not o and (re.fullmatch(r"[\d,\s.주석()~]+", c) or re.fullmatch(r"\(주석?.*\)|주석.*", c)):
            continue
        else:
            break
    while len(o) > 2 and abs(o[0]) < 1000:
        o.pop(0)
    return o


def months(a, b):
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[5:7]) - int(a[5:7])


def audit(t, ym=""):
    """감사보고서 한 건(ym: DART 목록에 적힌 결산 달) → {con 연결이면 1, end 결산 달, r·o 당기, r0·o0 전기, m·m0 달 수, head 첫 장에 적힌 매출(백만 원)}"""
    a, u, two = table(t)
    if not a:
        return None
    b = NOTE.sub(" ", a)
    b = re.sub(r"영\s*업\s*(이\s*익|손\s*실|손\s*익)(\s*\(\s*(손\s*실|이\s*익)\s*\))?", lambda m: sq(m[0]), b)
    b = re.sub(r"영\s*업\s*\(\s*(이\s*익|손\s*실)\s*\)\s*(손\s*실|이\s*익)", lambda m: sq(m[0]), b)
    C = [x.strip() for x in re.split(r"\s*\n\s*", b) if x.strip()]
    R = O = None
    for i, x in enumerate(C):
        l = label(x)
        if R is None and REV.match(l):
            R = vals(C, i) or None
        if OPI.match(l) and vals(C, i):
            O = vals(C, i)
            if l.startswith(("영업손실(이익", "영업(이익)손실")):
                O = [-x for x in O]
            elif l == "영업손실":         # 괄호를 치지 않고 적는 회사도 있다. 부호가 엇갈리면 한 해는 이익
                O = [-x for x in O] if O[0] > 0 else O if len(O) > 1 and O[1] > 0 else [-abs(x) for x in O]
            break
    if not O:
        return None
    k = a.find("단")
    p = ["%s-%02d-%02d" % (y, int(m), int(d)) for y, m, d in re.findall(r"(20\d\d)\s*[년.\-/]\s*(\d{1,2})\s*[월.\-/]\s*(\d{1,2})", re.split(r"과\s*목", a[:k + 40 if 0 < k < 900 else 900])[0])]
    if len(p) >= 4:
        s, e, s0, e0 = p[:4]
        m, m0 = months(s, e) + 1, months(s0, e0) + 1
    elif len(p) == 2 and p[0] > p[1]:     # 끝나는 날만 적은 것
        e, e0, m, m0 = p[0], p[1], min(12, months(p[1], p[0])), 12
    elif len(p) == 2:                     # 첫 해
        e, m, m0 = p[1], months(p[0], p[1]) + 1, None
    elif p:
        e, m, m0 = max(p), 12, 12
    else:
        return None
    if ym and e[:7] != ym:                # 날짜를 잘못 적은 보고서가 있다
        e, m = ym, 12
    m, m0 = m if 0 < m < 13 else 12, m0 if m0 is None or 0 < m0 < 13 else 12
    g = lambda L, i: L[i] * u if L and len(L) > i else None
    H = [int(x) for x in re.findall(r"\n (\d{1,9})(?= \n)", t[:600])]
    r = g(R, 0)
    biz = not re.match(r"\s*(연결)?\s*감사\s*보고서", t)   # 사업보고서는 첫 장이 없고, 연결인지는 표 제목에 있다
    return {"con": int(two if biz else t[:20].startswith("연결")), "end": e[:7], "r": r, "o": g(O, 0), "m": m, "m0": m0,
            "r0": g(R, 1) if m0 else None, "o0": g(O, 1) if m0 else None, "head": biz or r is None or any(abs(x - r / 1e6) <= 1.5 for x in H)}


def back(e):
    return f"{int(e[:4]) - 1}{e[4:]}"


def yearly(old, A, con=1):
    """감사보고서들(한 회사) → 연간. con 은 먼저 찾을 기준(1 연결). 끝에서부터 연결로 이어지는 해까지는 연결, 그 앞은 별도(기준은 한 번만 바뀐다). YoY 는 한 보고서 안의 당기와 전기로 센다"""
    V, Y = {}, {}
    for e, r, o, y, c, *m in old:
        V[e, c] = [r, o, m[0] if m else 12]
        Y[e, c] = y
    for a in sorted(A, key=lambda a: a["end"]):
        if a["m"] < 3:                    # 막 세운 회사의 며칠치
            continue
        full = a["m"] == 12 and a["m0"] == 12
        V[a["end"], a["con"]] = [mil(a["r"]), mil(a["o"]), a["m"]]
        Y[a["end"], a["con"]] = round((a["r"] / a["r0"] - 1) * 100) if full and a["r"] is not None and (a["r0"] or 0) > 0 else None
    for a in sorted(A, key=lambda a: a["end"], reverse=True):
        if (a["m0"] or 0) > 2 and a["o0"] is not None and a["m"] > 10:
            V.setdefault((back(a["end"]), a["con"]), [mil(a["r0"]), mil(a["o0"]), a["m0"]])
    E = sorted({e for e, _ in V})
    if not E:
        return []
    swap, use = 0, {}
    for e in reversed(E):
        if (e, con) not in V:
            if swap:
                continue
            con, swap = 1 - con, 1 if use else 0
        use[e] = con
    out = []
    for e in sorted(use):
        c, (r, o, m) = use[e], V[e, use[e]]
        y = Y.get((e, c)) if Y.get((e, c)) is not None else Y.get((e, 1 - c))   # 연결로 바뀐 해는 별도끼리 센 값이라도
        if y is None and m == 12 and out and out[-1][0] == back(e) and out[-1][4] == c and len(out[-1]) == 5 and (out[-1][1] or 0) > 0 and r is not None:
            y = round((r / out[-1][1] - 1) * 100)
        out.append([e, r, o, y, c] + ([m] if m != 12 else []))
    return [d for d in out if int(d[0][:4]) >= SINCE]


# ---------- 분기 ----------
qk = lambda s: int(s[2:]) * 4 + int(s[0])
qn = lambda k: f"{(k - 1) % 4 + 1}Q{(k - 1) // 4:02d}"


def quarterly(q, new, basis):
    """q 에 새 분기 {'3Q26': (매출, 영업이익)} 를 더한다"""
    D = {qn(qk(q["a"]) + i): (r, o) for i, (r, o) in enumerate(zip(q["r"], q["o"]))} if q else {}
    D.update({k: v for k, v in new.items() if v[0] is not None or v[1] is not None})
    K = [qk(k) for k in D]
    if not K:
        return q
    K = [qn(k) for k in range(min(K), max(K) + 1)]
    return {**{x: q[x] for x in "kn" if q and q.get(x)}, "a": K[0], "b": basis, "r": [D.get(k, (None, None))[0] for k in K], "o": [D.get(k, (None, None))[1] for k in K]}


def annual(f, Y, back):
    """상장사에서 네 분기를 더할 수 없는 해를 사업보고서 값으로 채운다. Y {해: (매출, 영업이익, 연결이면 1)}, back 다음 해 보고서가 고쳐 실은 매출"""
    q, L = f["q"], {int(e[0][:4]): e for e in f.get("y", [])}
    V, k, con = dict(zip(range(qk(q["a"]), 999), q["r"])), qk(q["k"]) if q.get("k") else 0, 1 if q["b"] == "연결" else 0
    S = {}
    for y in Y:
        w = [V.get(i) for i in range(y % 100 * 4 + 1, y % 100 * 4 + 5)]
        if None not in w and not w_mid(y, k):
            S[y] = con if y % 100 * 4 + 1 >= k or q.get("n") else 1 - con
    turn, last, new = 0, None, []
    for y in sorted({*Y, *L, *S}, reverse=True):
        c = S[y] if y in S else L[y][4] if y in L else Y[y][2]
        turn += last is not None and c != last
        last = c
        if turn > 1:                      # 기준이 두 번 바뀌면 그 앞은 두지 않는다
            L.pop(y, None)
        elif y not in S and y not in L and Y[y][0]:
            L[y] = [f"{y}-12", *Y[y][:2], None, c]
            new.append(y)
    for y in new:
        p = L.get(y - 1) or [0, *Y.get(y - 1, (0, 0, 9))[:2], 0, Y.get(y - 1, (0, 0, 9))[2]]
        b = (back.get(y - 1) if w_mid(y, k) else None) or (p[1] if p[4] == L[y][4] and len(p) == 5 else 0)
        L[y][3] = round((L[y][1] / b - 1) * 100) if b and b > 0 else None
    if L:
        f["y"] = [L[y] for y in sorted(L)]


w_mid = lambda y, k: (k - 1) // 4 == y % 100 and k % 4 != 1       # 기준이 그해 중간에 바뀌었나


def earn():
    F, D = read(FIN, {}), read(DATA, {"co": []})
    S = json.load(urllib.request.urlopen(urllib.request.Request(EARN, headers={"User-Agent": UA}), timeout=60))["stocks"]
    n = 0
    for c in D["co"]:
        s = S.get("kr:" + c.get("c", "-"))
        if s and s.get("freq") == "Q" and s.get("cur") == "KRW":
            q = quarterly(None, {p["label"]: (mil(p.get("rev")), mil(p.get("opi"))) for p in s["points"]}, "연결" if s.get("basis") == "CFS" else "별도")
            q["s"] = 1                    # 어닝사무라이에서 온 것
            F.setdefault(c["c"], {})["q"] = q
            n += 1
    write(F)
    print(f"어닝사무라이에서 {n}곳")


# ---------- 새로 받을 것 ----------
def filings(corp="", name=""):
    b = [("currentPage", 1), ("maxResults", 100), ("maxLinks", 10), ("sort", "date"), ("series", "desc"), ("textCrpCik", corp), ("textCrpNm", name),
         ("startDate", f"{SINCE}0101"), ("endDate", datetime.date.today().strftime("%Y%m%d")), ("finalReport", "recent"), ("publicType", "F001"), ("publicType", "F002"), ("publicType", "A001")]
    q = urllib.request.Request(DART, urllib.parse.urlencode(b).encode(), {"User-Agent": UA, "Referer": DART.replace("detailSearch.ax", "main.do")})
    for _ in range(15):                    # 자주 끊긴다
        try:
            s = urllib.request.urlopen(q, timeout=8).read().decode()
            break
        except OSError:
            time.sleep(1.2)
    else:
        return None
    o = defaultdict(lambda: defaultdict(dict))
    for t in re.findall(r"<tr>(.*?)</tr>", s, re.S):
        a = re.search(r"openCorpInfoNew\('(\d+)'.*?>\s*([^<]*?)\s*</a>", t, re.S)
        r = re.search(r'rcpNo=(\d{14})"[^>]*>(.*?)</a>', t, re.S)
        if a and r:
            m = re.search(r"\((20\d\d)\.(\d\d)\)", r[2])
            if m:
                d, c = o[a[1], html.unescape(a[2]).strip()][f"{m[1]}-{m[2]}"], 2 if "사업보고서" in r[2] else int("연결감사" in r[2])
                d[c] = max(d.get(c, ""), r[1])   # 고쳐 낸 것이 있으면 나중 것
    return o


def bare(n):
    return re.sub(r"주식회사|유한책임회사|유한회사|\((주|유|합|재|사)\)|\s", "", n)


def pick(Y, have):
    """받을 보고서: 한 해 걸러 하나(전기가 같이 있으므로). 첫 해, 앞 해가 비었거나 연결·별도가 바뀐 해는 모두"""
    E, use, con, swap = sorted(Y, reverse=True), {}, 1, 0
    for e in E:
        if con not in Y[e]:
            if swap:
                continue
            con, swap = 1 - con, 1 if use else 0
        use[e] = con
    E, out = [e for e in E if e in use and int(e[:4]) >= SINCE], []
    for i, e in enumerate(E):
        if e in have or (have and e < max(have)):
            continue
        up, dn = E[i - 1] if i else None, E[i + 1] if i + 1 < len(E) else None   # up: 이 해 숫자가 전기로 실리는 다음 해 보고서
        if up is None or int(up[:4]) != int(e[:4]) + 1 or use[up] != use[e] or not dn or int(dn[:4]) != int(e[:4]) - 1 or use[dn] != use[e] or Y[up][use[up]] not in out:
            out.append(Y[e][use[e]])
    return out


def want():
    F, D, K = read(FIN, {}), read(DATA, {"co": []}), read(KNOWN, {})
    docs, biz, ask, Q, W = [], [], [], [], read(TODO, {})
    for c in D["co"]:
        if c.get("c"):
            q = F.get(c["c"], {}).get("q")
            Q.append((c["c"], q["a"] and qn(qk(q["a"]) + len(q["r"]) - 1) if q else None, q and q.get("s")))
    U = [c for c in D["co"] if not c.get("c") and (c.get("d") or c.get("l"))]
    with ThreadPoolExecutor(3) as ex:
        G = list(ex.map(lambda c: filings(corp=c["d"]) if c.get("d") else filings(name=bare(c["l"])), U))
    for c, o in zip(U, G):
        if o is None:
            print("DART 목록을 못 받음:", c["n"])
            continue
        if not c.get("d"):
            o = {k: v for k, v in o.items() if bare(k[1]).upper() == bare(c["l"]).upper()}
            if o:
                ask.append((c["n"], [f"{k[0]} {k[1]}" for k in o]))
        have = {d[0] for d in F.get(c.get("d"), {}).get("y", [])}
        for (corp, _), Y in o.items():
            Y = {e: {b: r for b, r in d.items() if r not in K.get("skipdoc", [])} for e, d in Y.items()}
            A = {e: {b: r for b, r in d.items() if b < 2} for e, d in Y.items()}
            if any(A.values()):
                L = pick({e: d for e, d in A.items() if d}, have)
                docs += L
            else:                          # 감사보고서 대신 사업보고서를 내는 비상장사
                L = [d[2] for e, d in Y.items() if d and int(e[:4]) >= SINCE and e not in have]
                biz += L
            W.update({r: [corp, e] for e, d in Y.items() for r in d.values() if r in L})
    json.dump(W, open(TODO, "w"))
    last = max((qk(q) for _, q, _ in Q if q), default=0)
    if ask:
        print("known.json 의 dart 에 '회사 열쇠: DART 고유번호'를 적을 회사(여럿이면 kr_company 의 주소·설립일로 가린다. 아니면 \"-\"):")
        for n, L in ask:
            print("  ", n, "→", ", ".join(L))
    print(f"감사보고서 {len(docs)}건. kr_disclosure_text(rcept_no=한 줄, max_chars=13000):")
    for i in range(0, len(docs), 8):
        print("  ", ",".join(docs[i:i + 8]))
    if biz:
        print(f"사업보고서 {len(biz)}건. kr_disclosure_text(rcept_no=한 줄, section='III. 재무에 관한 사항', max_chars=14000):")
        for i in range(0, len(biz), 8):
            print("  ", ",".join(biz[i:i + 8]))
    print("분기 실적이 아예 없는 상장사. kr_financials(mode='quarterly', periods=12)와 (mode='annual', periods=10):", ",".join(c for c, q, _ in Q if not q))
    print(f"{qn(last)}보다 늦거나 새 분기를 볼 상장사. kr_earnings_screen(codes=…, limit=100):")
    L = [c for c, q, s in Q if q and not s]
    for i in range(0, len(L), 100):
        print("  ", ",".join(L[i:i + 100]))


# ---------- 받은 것 넣기 ----------
def results(files):
    """도구가 준 JSON 을 하나씩. Claude Code 는 긴 결과를 tool-results 에, 짧은 것은 기록(jsonl)에 남긴다"""
    def walk(x):
        if isinstance(x, dict):
            if "batch" in x or "rcept_no" in x or "columns" in x or ("periods" in x and "rows" in x):
                yield x
                return
            for v in x.values():
                yield from walk(v)
        elif isinstance(x, list):
            for v in x:
                yield from walk(v)
        elif isinstance(x, str) and x[:1] in "{[" and re.search(r'"(rcept_no|periods|columns)"', x):
            try:
                yield from walk(json.loads(x))
            except ValueError:
                pass
    if not files:
        R = os.path.expanduser("~/.claude/projects")
        files = glob.glob(R + "/**/tool-results/*", recursive=True) + glob.glob(R + "/**/*.jsonl", recursive=True)
    for f in files:
        s = open(f, encoding="utf-8", errors="ignore").read()
        for l in s.split("\n") if f.endswith(".jsonl") else [s]:
            if "rcept_no" in l or "basis_used" in l or "op_yoy_prev3" in l:
                try:
                    yield from walk(json.loads(l))
                except ValueError:
                    pass


def pair(rows):
    """kr_financials 의 줄에서 매출과 영업이익"""
    R = O = None
    for r in rows:
        n = sq(re.sub(r"\((IS|CIS|CF)\)$", "", r["item"]))
        if not r["item"].endswith("(CF)"):
            R = R or (REV.match(n) and r["values"]) or None
            O = O or (OPI.match(n) and r["values"]) or None
    return R, O


def take(files):
    F, D, K = read(FIN, {}), read(DATA, {"co": []}), read(KNOWN, {})
    texts, bad, off, ann, scr = {}, [], [], {}, {}
    kr = {str(c["c"]) for c in D["co"] if c.get("c")}
    t = datetime.date.today()
    now = t.year % 100 * 4 + (t.month - 1) // 3     # 끝난 마지막 분기
    for j in results(files):
        if "columns" in j:                # kr_earnings_screen
            ix = {k: i for i, k in enumerate(j["columns"])}
            for r in j["rows"]:
                v = {c: r[i] for c, i in ix.items()}
                if v["quarter"] >= scr.get(v["code"], v)["quarter"]:
                    scr[v["code"]] = v
                q = F.get(r[ix["code"]], {}).get("q")
                if not q or q.get("s") or r[ix["code"]] not in kr:
                    continue
                k = r[ix["quarter"]]
                k = f"{k[5]}Q{k[2:4]}"
                if qk(k) < qk(q["a"]) + len(q["r"]) or qk(k) > now:
                    continue              # 이미 있는 분기, 12월 결산이 아니라 이름이 앞서간 분기
                if r[ix["basis"]] != q["b"]:
                    off.append(r[ix["name"]])
                    continue
                F[r[ix["code"]]]["q"] = quarterly(q, {k: (round(r[ix["rev"]] * 100) if r[ix["rev"]] is not None else None, round(r[ix["op"]] * 100) if r[ix["op"]] is not None else None)}, q["b"])
            continue
        for d in j.get("batch", [j]):
            if d.get("text") and d.get("rcept_no") and (not d.get("offset") or d["text"].startswith("III. 재무")):
                if len(d["text"]) > len(texts.get(d["rcept_no"], "")):
                    texts[d["rcept_no"]] = d["text"]
            elif d.get("rows") and d.get("stock_code") in kr and d.get("basis") == "auto" and str(d["periods"][0]).endswith("FY"):
                if d.get("fiscal_month", 12) == 12 and not d.get("account_matches"):
                    R, O = pair(d["rows"])
                    B = d.get("basis_by_period") or [d["basis_used"]] * len(d["periods"])
                    short = {x["period"] for x in d.get("short_fiscal_year", [])}      # 막 세운 해의 몇 달치
                    ann[d["stock_code"]] = ({int(p[:4]): (mil(R[i]) if R else None, mil(O[i]) if O else None, int(B[i] == "CFS")) for i, p in enumerate(d["periods"]) if p not in short},
                                            {int(x["period"][:4]): mil(x["restated"]) for x in d.get("restated", []) if REV.match(sq(x["item"]))})
            elif d.get("periods") and d.get("rows") and d.get("stock_code") in kr and "Q" in d["periods"][0] and "FY" not in d["periods"][0]:
                f = F.setdefault(d["stock_code"], {})
                if f.get("q", {}).get("s") or (d.get("basis_used") not in ("CFS", "OFS")):
                    continue
                b = "연결" if d["basis_used"] == "CFS" else "별도"
                if f.get("q") and f["q"]["b"] != b:
                    off.append(d["company"])
                    continue
                R, O = pair(d["rows"])
                E = d.get("period_ends") or [f"{p[:4]}-{int(p[5]) * 3:02d}" for p in d["periods"]]   # periods 는 사업연도 기준이라 12월 결산이 아니면 달력과 어긋난다
                new = {f"{(int(e[5:7]) + 2) // 3}Q{e[2:4]}": (mil(R[i]) if R else None, mil(O[i]) if O else None) for i, e in enumerate(E)}
                f["q"] = quarterly({**f["q"], "r": [], "o": []} if f.get("q") else None, {**new, **({qn(qk(f["q"]["a"]) + i): v for i, v in enumerate(zip(f["q"]["r"], f["q"]["o"])) if v[0] is not None} if f.get("q") else {})}, b)
    A, own, W = defaultdict(list), {v: k for k, v in K.get("dart", {}).items()}, read(TODO, {})
    for n, t in texts.items():
        if n in K.get("skipdoc", []):
            continue                      # 합병 뒤 몇 달치만 있는 것처럼 앞 해와 견줄 수 없는 보고서
        c, ym = W.get(n, ["", ""])
        if c not in own:
            continue
        a = audit(t, ym)
        if not a:
            bad.append(f"{own[c]} {n}")
        else:
            if not a["head"]:
                print("첫 장에 적힌 매출과 다름(회사가 잘못 적은 것일 수도 있다):", own[c], n, a["end"], mil(a["r"]))
            A[c].append(a)
    for c, L in A.items():
        k = own[c]
        f = F.setdefault(k if k in kr else c, {})
        f["y"] = yearly(f.get("y", []), L, int(f.get("q", {}).get("b") != "별도"))
    for k, a in ann.items():
        if F.get(k, {}).get("q"):
            annual(F[k], *a)
    write({k: v for k, v in F.items() if v.get("q") or v.get("y")})
    print(f"보고서 {len(texts)}건에서 {len(A)}곳. fin.json {len(F)}곳")
    if bad:
        print("손익계산서를 못 읽은 것(max_chars 를 22000 으로 다시 받거나, 의견거절이면 그대로 둔다):", "; ".join(bad))
    if off:
        print("연결·별도가 달라 넣지 않은 것:", ", ".join(sorted(set(off))))
    odd = check(F, scr, ann)
    if odd:
        print("눈으로 볼 것(단위·회사가 틀렸는지. 회사가 나중에 고쳐 낸 값이면 그대로 둔다):")
        print("\n".join("  " + o for o in odd))


def check(F, scr, ann):
    """상장사 숫자를 다른 표와 맞춰 본다: 마지막 분기와 최근 네 분기 영업이익은 kr_earnings_screen, 네 분기 합은 사업보고서"""
    far = lambda a, b, p, m: a is not None and b is not None and abs(a - b) > max(m, abs(b) * p)
    out = []
    for c, f in F.items():
        q = f.get("q")
        if not q:
            continue
        a, s, k = qk(q["a"]), scr.get(c), qk(q["k"]) if q.get("k") else 0
        if s and qk(f"{s['quarter'][5]}Q{s['quarter'][2:4]}") == a + len(q["r"]) - 1:
            o = q["o"][-4:]
            if s["basis"] == q["b"] and (far(q["r"][-1], s["rev"] and s["rev"] * 100, .01, 60) or far(q["o"][-1], s["op"] and s["op"] * 100, .01, 60)):
                out.append(f"{s['name']} {c} {s['quarter']} 매출 {q['r'][-1]}, 영업이익 {q['o'][-1]} / 표 {s['rev']}억, {s['op']}억")
            elif len(o) == 4 and None not in o and far(sum(o), s.get("op_ttm") and s["op_ttm"] * 100, .03, 200):
                out.append(f"{s['name']} {c} 최근 네 분기 영업이익 {sum(o)} / 표 {s['op_ttm']}억")
        for y, (R, O, _) in ann.get(c, ({},))[0].items():
            i = y % 100 * 4 + 1 - a
            w = q["r"][i:i + 4] if i >= 0 else []
            if len(w) == 4 and None not in w and not w_mid(y, k) and far(sum(w), R, .03, 100) and far(sum(w), ann[c][1].get(y, R), .03, 100):
                out.append(f"{c} {y}년 분기 매출 합 {sum(w)} / 사업보고서 {R}")
        for i, v in enumerate(q["r"]):
            w = sorted(x for x in q["r"][max(0, i - 4):i] + q["r"][i + 1:i + 5] if x and x > 0)
            if v is not None and i >= len(q["r"]) - 2 and w and (v <= 0 or v > w[len(w) // 2] * 8 or v < w[len(w) // 2] / 8):
                out.append(f"{c} {qn(a + i)} 매출 {v} / 둘레 가운데값 {w[len(w) // 2]}")
    return out


if __name__ == "__main__":
    a = sys.argv[1:] or [""]
    {"earn": earn, "want": want}[a[0]]() if a[0] in ("earn", "want") else take(a[1:]) if a[0] == "take" else print(__doc__)
