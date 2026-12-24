"""미국 의약품 수입과 관세, 제약 공장, 약값, 연구개발 일자리, AI 를 쓰는 회사 비중. 채용 공고는 인디드, 약값·일자리·생산량은 세인트루이스 연방준비은행(FRED), 나머지는 미국 통계청 자료

imp     미국 의약품 수입: 종류별·나라별, 실제로 걷은 관세, 비만약 원료의 무게와 세관에 적은 값 (통관 파일)
made    미국 제약 공장 출하액과 의약품 수입액 (제조업 조사 M3)
fab     미국 화학·제약 공장 건설비 (건설 조사 C30)
firms   미국 제약사가 가진 공장·설비의 장부값, 제약사와 도매상이 쌓아 둔 의약품 (기업 재무 조사 QFR, 도매 조사 MWTS)
dxlab   미국 진단 검사소 매출 (분기 서비스 조사 QSS)
aiuse   AI 를 쓰는 회사 비중: 의료·제약·연구 업종 (기업 동향 조사 BTOS)
hire    직종별 채용 공고: 연구직·의료직과 소프트웨어 개발 (인디드 채용연구소, CC BY 4.0)
work    연구개발 회사 일자리: 바이오 회사가 많은 여섯 주, 달마다 (노동통계국)
price   처방약 출고가와 전체 물가 지수, 달마다 (노동통계국)
output  미국 공장이 만든 의약품의 양, 달마다 (연방준비제도 산업생산지수)"""
import collections, concurrent.futures, csv, datetime, io, json, os, re, struct, sys, time, urllib.error, urllib.parse, urllib.request, zipfile, zlib
import xml.etree.ElementTree as ET

from kit import *

span, add_m = I.span, I.add_m
THIS = TODAY.strftime("%Y-%m")
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


# ---------- 달과 분기 ----------
Q = lambda m: "%dQ%s" % ((int(m[5:]) + 2) // 3, m[2:4])                                   # 2026-09 → 3Q26
MS = lambda q: ["20%s-%02d" % (q[2:], int(q[0]) * 3 - k) for k in (2, 1, 0)]              # 3Q26 → 7·8·9월


def byq(S, start="1Q18", nd=1, f=sum):
    """{줄 이름: {달: 값}} → 분기. 석 달이 다 나온 분기까지만 보인다"""
    last = max((q for q in {Q(m) for m in next(iter(S.values()))} if all(m in s for s in S.values() for m in MS(q))), key=qkey)
    x = quarters(start, last)
    return {"x": x, "v": {n: [round(f([s[m] for m in MS(q)]), nd) if all(m in s for m in MS(q)) else None for q in x] for n, s in S.items()}}


def bym(S, start="2018-01", nd=1):
    """{줄 이름: {달: 값}} → 달. 모든 줄이 나온 마지막 달까지. 화면이 넓은 기간은 알아서 분기 평균으로 묶는다"""
    x = span(start, min(max(s) for s in S.values()))
    return {"x": x, "v": {n: [round(s[m], nd) if m in s else None for m in x] for n, s in S.items()}}


def fresh(last, days, name):
    """마지막 달(2026-10)이나 분기(3Q26)가 끝나고 days 일이 넘었으면 자료가 멈춘 것"""
    y, m = (2000 + int(last[2:]), int(last[0]) * 3) if "Q" in last else (int(last[:4]), int(last[5:7]))
    if (TODAY - datetime.date(y + m // 12, m % 12 + 1, 1)).days > days: raise RuntimeError("%s 자료가 %s에서 멈춤" % (name, last))


def put(d, k, t, lo=None, hi=None, days=150):
    """빈 끝값, 터무니없는 값, 묵은 자료를 막고 담는다. lo·hi 는 첫 줄 마지막 값의 범위"""
    fresh(t["x"][-1], days, k); a = next(iter(t["v"].values()))[-1]
    if a is None or lo is not None and not lo <= a <= hi: raise RuntimeError("%s 마지막 값이 이상함: %s" % (k, a))
    if any(len(v) != len(t["x"]) for v in t["v"].values()): raise RuntimeError("%s 길이가 안 맞음" % k)
    d[k] = t if "force" in sys.argv else I.keep(d.get(k), t, k)


# ---------- 미국 통관 파일 ----------
CTY = {"4190": "아일랜드", "4280": "독일", "4419": "스위스", "4759": "이탈리아", "4231": "벨기에", "4120": "영국", "4210": "네덜란드", "4099": "덴마크", "4279": "프랑스", "4330": "오스트리아", "4700": "스페인", "4010": "스웨덴",
       "4370": "헝가리", "4792": "슬로베니아", "4050": "핀란드", "4710": "포르투갈", "5330": "인도", "5590": "싱가포르", "5880": "일본", "5800": "한국", "5700": "중국", "5081": "이스라엘", "1220": "캐나다", "2010": "멕시코"}
EURO = ["아일랜드", "독일", "스위스", "이탈리아", "벨기에", "영국", "네덜란드", "덴마크", "프랑스", "오스트리아", "스페인", "스웨덴", "헝가리", "슬로베니아", "핀란드", "포르투갈"]
KIND = {"b": "항체·백신 등 바이오의약품", "d": "알약·주사제", "h": "비만약 등 호르몬 원료", "r": "그 밖의 원료"}


def members(m, way, tries=14):
    """200MB 짜리 통관 ZIP 을 앞에서부터 한 번에 받으며 (파일 이름, 풀린 조각들)을 차례로 내준다. 쓸 파일이 이름 순서로 앞 30MB 안에 있어서 다 읽으면 끊는다.
    여기저기 조각을 요청하는 방식보다 빠르다(뒤쪽 조각을 달라고 하면 서버가 앞에서부터 훑어서 20~50초 걸린다).
    앞단 서버가 '없는 파일(404)'이라는 옛 답을 몇 시간씩 붙들고 있는 달이 많다. 주소 뒤에 물음표를 붙이면 원래 서버에 물어서 열린다. 원래 서버도 몇 번에 한 번은 404 를 주니 다시 묻는다"""
    u = "https://www.census.gov/trade/downloads/%s/Merch/%s%s%s.ZIP" % (m[:4], way, m[2:4], m[5:]); r = None
    for k in range(tries):
        try: r = urllib.request.urlopen(urllib.request.Request(u + ("?r=%d" % k if k else ""), headers={"User-Agent": I.U.UA}), timeout=90); break
        except urllib.error.HTTPError as e:
            if e.code != 404 and k == tries - 1: raise
            time.sleep(min(.3 + k * .7, 4))
    if not r: raise FileNotFoundError(u)
    buf = b""

    def read(n):
        nonlocal buf
        while len(buf) < n:
            c = r.read(1 << 18); buf += c
            if not c: raise EOFError("받다가 끊김")
        a, buf = buf[:n], buf[n:]; return a
    with r:
        while True:
            h = read(30)
            if h[:4] != b"PK\3\4": raise RuntimeError("%s ZIP 에 찾는 파일이 없음" % m)
            flag, how, size, a, b = struct.unpack("<6xHH8xI4xHH", h); name = read(a).decode("latin-1").upper(); read(b)

            def body():
                nonlocal buf
                if how != 8: read(size); return
                z = zlib.decompressobj(-15)
                while not z.eof:
                    c, buf = buf or r.read(1 << 18), b""
                    if not c: raise EOFError("받다가 끊김")
                    yield z.decompress(c); buf = z.unused_data
                if flag & 8: read(12 if read(4) == b"PK\7\x08" else 8)                    # 크기를 뒤에 적어 둔 달도 있다
            g = body(); yield name, g
            for _ in g: pass                                                              # 덜 읽은 파일은 건너뛴다


def medicine(m, way, body=None):
    """미국 통계청이 '의약품(최종 용도 40100)'으로 묶은 품목 번호. 이렇게 묶은 합이 정부가 발표하는 의약품 수출입액과 똑같다.
    분류표가 ZIP 맨 뒤에 들어 있는 달(2025년 7월 등)은 앞뒤 달의 표를 합쳐 쓴다"""
    if body: med = {l[:10] for l in b"".join(body).splitlines() if l[221:226] == b"40100"}
    else:
        med = set()
        for s in (1, -1):
            for k in (1, 2, 3, 4):
                try: e = next((medicine(m, way, b) if n == "CONCORD.TXT" else None) for n, b in members(add_m(m, s * k), way, 5) if n == "CONCORD.TXT" or "_COMM" in n)
                except FileNotFoundError: break                                           # 아직 안 나온 달
                if e: med |= e; break
    if len(med) < 150: raise RuntimeError("%s 품목 분류표가 바뀜 (%d개)" % (m, len(med)))
    return med


def imp_read(m, tries=14):
    """k: 종류별 [수입액, 통관액, 관세], c: 나라별 [수입액, 바이오의약품, 통관액, 관세, 완제약 톤, 호르몬 원료 수입액, 호르몬 원료 kg]. 돈은 mil USD"""
    ym = m.replace("-", "").encode(); k = collections.defaultdict(lambda: [0, 0, 0]); c = collections.defaultdict(lambda: [0] * 7)
    med = None
    for name, body in members(m, "im_m/IMDB", tries):
        if name == "CONCORD.TXT": med = medicine(m, "im_m/IMDB", body)
        if name == "IMP_COMM.TXT":                                                        # 품목 합계표: 품목 1~10, 연월 67~72, 통관액 118~132, 관세 148~162, 수입액 223~237
            med = med or medicine(m, "im_m/IMDB")
            for l in b"".join(body).splitlines():
                if l[66:72] != ym: raise RuntimeError("미국 수입 %s 파일에 다른 달" % m)
                if l[:10] in med:
                    e = k["b" if l[:4] == b"3002" else "h" if l[:4] == b"2937" else "d" if l[:2] == b"30" else "r"]
                    for i, a in enumerate((222, 117, 147)): e[i] += int(l[a:a + 15])
                if l[:6] == b"300251": k["cell"][0] += int(l[222:237])
        if name == "IMP_DETL.TXT":                                                        # 품목·나라별: 나라 11~14, 통관액 74~88, 관세 104~118, 수량 149~163, 수입액 179~193. 품목 번호 순서라 30류가 끝나면 끊는다
            b = b""
            for z in body:
                b += z; n = b.index(b"\n") + 1; e = len(b) // n * n; t, b = b[:e], b[e:]
                if t[-n:][:2] < b"29": continue
                for i in range(0, e, n):
                    if t[i:i + 2] in (b"29", b"30") and t[i:i + 10] in med:
                        r = t[i:i + n]; y = c[CTY.get(r[10:14].decode(), "기타")]; v, q = int(r[178:193]), int(r[148:163])
                        y[0] += v; y[2] += int(r[73:88]); y[3] += int(r[103:118])
                        if r[:4] == b"3002": y[1] += v
                        if r[:4] == b"3004": y[4] += q
                        if r[:6] == b"293719": y[5] += v; y[6] += q
                if t[-n:][:2] > b"30": break
            break
    if sum(e[0] for e in c.values()) < .97 * sum(k[i][0] for i in "bdhr"): raise RuntimeError("미국 수입 %s: 나라 합이 전체보다 너무 적음" % m)
    return {"k": {i: [round(v / 1e6, 2) for v in e] for i, e in k.items()}, "c": {i: [round(v / s, 2) for v, s in zip(e, (1e6, 1e6, 1e6, 1e6, 1e3, 1e6, 1e3))] for i, e in c.items()}}


def months(R, read, name, raw, box="raw/trade.json"):
    """안 받은 달을 받아 raw 에 둔다. 새 달이 나오면 고쳐 나온 앞 석 달도, 4월분이 나오는 6월(해마다 하는 정정)에는 지난해 전체도 다시 받는다.
    한 달치는 다음다음 달 첫 주에 나온다. 그 전에는 묻지 않는다"""
    end = add_m(THIS, -2 if TODAY.day > 2 else -3); had = max(R, default=""); err = {}

    def one(m):
        for k in range(3):
            try: return m, read(m, 14 if had and m <= had or m < end else 5)
            except FileNotFoundError: return m, None                                      # 아직 안 나온 달
            except (zlib.error, struct.error, EOFError, OSError, RuntimeError) as e: x = e; time.sleep(3)
        err[m] = str(x); return m, None

    def fetch(want):
        with concurrent.futures.ThreadPoolExecutor(3) as ex:
            for i, (m, r) in enumerate(ex.map(one, sorted(set(want), reverse=True))):
                if r: R[m] = r
                if i % 12 == 11: save(box, raw); print(name, m, flush=True)
    fetch([m for m in span("2018-01", end) if m not in R])
    if had and max(R) > had: fetch([add_m(had, -k) for k in range(3)] + ([m for m in R if m[:4] == str(int(end[:4]) - 1)] if end[5:] == "04" else []))
    gone = [m for m in span("2018-01", max([*R, *err])) if m not in R] if R or err else ["전부"]
    if gone: raise RuntimeError("%s: 못 받은 달 %s %s (다시 돌리면 이어서 받는다)" % (name, gone, err))
    if err: print(name, "고친 값을 못 받아 전 값을 둔 달", err, flush=True)


def imp(d, raw):
    R = raw.setdefault("imp", {}); months(R, imp_read, "미국 수입", raw); X = sorted(R)
    k = lambda i, j=0: {m: R[m]["k"].get(i, [0, 0, 0])[j] / 1e3 for m in X}               # bil USD
    c = lambda n, j, s=1e3: {m: R[m]["c"].get(n, [0] * 7)[j] / s for m in X}
    allc = {m: sum(R[m]["k"][i][0] for i in "bdhr") / 1e3 for m in X}
    put(d, "imp", bym({"전체": allc, **{n: k(i) for i, n in KIND.items()}}, nd=2), 5, 80, 100)                                        # 금액은 달마다
    big = ["아일랜드", "독일", "스위스", "이탈리아", "벨기에", "영국", "네덜란드", "프랑스", "덴마크", "인도", "싱가포르", "일본", "한국", "중국", "캐나다"]
    t = byq({n: c(n, 0) for n in big}, nd=2); rest = byq({"전체": allc}, nd=2)["v"]["전체"]
    t["v"]["기타"] = [round(a - sum(v[i] for v in t["v"].values()), 2) for i, a in enumerate(rest)]; put(d, "impc", t, 1, 80)
    t = byq({n: c(n, 1) for n in ("한국", "싱가포르", "일본", "중국")}, nd=2); a = byq({"a": k("b")}, nd=4)["v"]["a"]
    t["share"] = [round(100 * v / b, 1) for v, b in zip(t["v"]["한국"], a)]; put(d, "impb", t, .2, 10)                                # share: 미국이 사 온 바이오의약품 중 한국산 %
    # 실제로 낸 관세 / 통관액. 달마다 (관세가 바뀐 달이 보이도록)
    x = span("2025-01", X[-1]); K = lambda j, m: sum(R[m]["k"][i][j] for i in "bdhr"); G = lambda ns, j, m: sum(R[m]["c"].get(n, [0] * 7)[j] for n in ns); pc = lambda a, b: round(100 * a / b, 2) if b else None
    put(d, "tar", {"x": x, "imp": [round(allc[m], 1) for m in x], "v": {"전체": [pc(K(2, m), K(1, m)) for m in x], **{n: [pc(G(s, 3, m), G(s, 2, m)) for m in x] for n, s in (("유럽", EURO), ("인도", ["인도"]), ("한국", ["한국"]), ("일본", ["일본"]), ("중국", ["중국"]))}},
                   "usd": [round(K(2, m), 1) for m in x], "hold": [round((K(0, m) - K(1, m)) / 1e3, 1) for m in x]}, 0, 60)          # hold: 그달에 들어왔지만 통관하지 않고 보세창고에 둔 약(bil USD, 음수는 꺼낸 것). 관세는 꺼낼 때 낸다
    # 단백질·펩타이드 호르몬 원료(HS 2937.19, 비만약 원료가 여기 들어간다): 무게(톤)와 아일랜드산 1g 에 적힌 값
    t = byq({n: c(n, 6) for n in ("아일랜드", "중국")}, nd=2)
    a, b = (byq({"a": c("아일랜드", j)}, nd=4)["v"]["a"] for j in (5, 6)); t["p"] = [round(1e3 * p / w) if w > .1 else None for p, w in zip(a, b)]       # bil USD ÷ 톤 x 1000 = 1g 값(USD)
    t["usd"] = [round(p, 2) for p in a]; put(d, "imph", t, 0, 60)


def imported(d, raw, need=""):
    """달마다의 수입 자료. 없거나 빈 달이 있거나 need 달까지 없으면 먼저 받는다"""
    M = raw.get("imp", {})
    if not M or max(M) < need or len(M) != len(span("2018-01", max(M))): imp(d, raw)
    return raw["imp"]


# ---------- 미국 통계청 경제지표 ----------
BOX = {}


def econ(prog, cat, dt, adj="0"):
    """프로그램마다 ZIP 하나에 전 기간이 들어 있다. {달이나 분기: 값}. adj 0 은 받은 그대로, 1 은 계절 조정. S·NA 는 뺀다"""
    if prog not in BOX:
        z = zipfile.ZipFile(io.BytesIO(get("https://www.census.gov/econ_getzippedfile/?programCode=" + prog, timeout=180))); s, cur = {}, None
        for r in csv.reader(io.StringIO(z.read(prog + "-mf.csv").decode("utf-8", "replace"))):
            if len(r) == 1 and r[0].strip() in ("CATEGORIES", "DATA TYPES", "ERROR TYPES", "GEO LEVELS", "TIME PERIODS", "NOTES", "DATA", "DATA UPDATED ON"): cur = r[0].strip(); s[cur] = []
            elif r and cur: s[cur].append(r)
        BOX[prog] = s
    s = BOX[prog]; no = lambda t, k: next(r[0] for r in s[t][1:] if r[1] == k); P = {r[0]: r[1] for r in s["TIME PERIODS"][1:]}; h = s["DATA"][0]
    c, t, p, a, v = (h.index(k) for k in ("cat_idx", "dt_idx", "per_idx", "is_adj", "val")); er = h.index("et_idx") if "et_idx" in h else None; cat, dt, o = no("CATEGORIES", cat), no("DATA TYPES", dt), {}
    for r in s["DATA"][1:]:
        if r[c] == cat and r[t] == dt and r[a] == adj and (er is None or r[er] == "0") and re.fullmatch(r"-?[\d.]+", r[v]):
            w, y = P[r[p]].split("-"); o["%s-%02d" % (y, MON.index(w) + 1) if w in MON else w[1] + "Q" + y[2:]] = float(r[v])
    if not o: raise RuntimeError("%s %s 이 비어 있음" % (prog, cat))
    return o


def flat(S, start="1Q18", nd=1, scale=1e3):
    """분기 자료를 그대로 표로"""
    x = quarters(start, max((q for q in next(iter(S.values()))), key=qkey)); return {"x": x, "v": {n: [round(s[q] / scale, nd) if q in s else None for q in x] for n, s in S.items()}}


bil = lambda s: {k: v / 1e3 for k, v in s.items()}


def made(d, raw):
    """공장 출하액(제약, 북미산업분류 3254)과 수입액. 최근 두세 달은 잠정치라 매달 다시 받는다"""
    M = imported(d, raw); S = {"미국 공장 출하": bil(econ("M3", "25B", "VS")), "수입": {m: sum(e["k"][k][0] for k in "bdhr") / 1e3 for m, e in M.items()}}
    put(d, "made", bym(S, nd=2), 10, 80, 100)


NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def xlsx(b, want):
    """엑셀 파일에서 이름이 맞는 시트 하나를 줄 목록으로 (표준 라이브러리만)"""
    z = zipfile.ZipFile(io.BytesIO(b)); word = ["".join(t.text or "" for t in s.iter(NS + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml")).iter(NS + "si")] if "xl/sharedStrings.xml" in z.namelist() else []
    rel = {r.get("Id"): r.get("Target") for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    s = next(s for s in ET.fromstring(z.read("xl/workbook.xml")).iter(NS + "sheet") if want in s.get("name")); p, out = rel[s.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")].lstrip("/"), []
    for r in ET.fromstring(z.read(p if p.startswith("xl/") else "xl/" + p)).iter(NS + "row"):
        row = {}
        for c in r.iter(NS + "c"):
            i = 0
            for ch in re.match("[A-Z]+", c.get("r"))[0]: i = i * 26 + ord(ch) - 64
            v = c.find(NS + "v"); row[i - 1] = word[int(v.text)] if c.get("t") == "s" and v is not None else v.text if v is not None else "".join(t.text or "" for t in c.iter(NS + "t"))
        out.append([row.get(i, "") for i in range(max(row, default=-1) + 1)])
    return out


def fab(d, raw):
    """민간 건설비, 계절 조정 전 실제 쓴 돈(mil USD, 달마다). 화학 공장 칸에 제약 공장이 들어 있고 따로 나눠 주지 않는다"""
    T = xlsx(get("https://www.census.gov/construction/c30/xlsx/privtime.xlsx", timeout=120), ""); clean = lambda s: re.sub(r"\s+|_x000D_|\d+$", "", str(s))
    T = [r for r in T if r]; h = next(i for i, r in enumerate(T) if clean(r[0]) == "Date"); col = [clean(c) for c in T[h]]; S = collections.defaultdict(dict)
    for r in T[h + 1:]:
        g = re.match(r"([A-Z][a-z]{2})-(\d\d)[pr]?$", str(r[0]).strip())
        if g and int(g[2]) < 80:
            for n, k in (("화학·제약 공장", "Chemical"), ("병원", "Hospital"), ("의원·진료 건물", "Medicalbuilding")): S[n]["20%s-%02d" % (g[2], MON.index(g[1]) + 1)] = float(r[col.index(k)]) / 1e3
    put(d, "fab", bym(S, nd=2), 1, 15, 100)


def firms(d, raw):
    """미국 법인만(해외 자회사 뺌), 계절 조정 전. 제약 제조사의 공장·설비와 쌓아 둔 의약품"""
    q = lambda c, k: econ("QFR", c, k); D = 190
    put(d, "uspp", flat({"공장·설비": q("385", "219")}), 80, 500, D)
    stock = econ("MWTS", "4242", "IM", "1"); t = flat({"제약사": q("385", "214")}); t["v"]["도매상"] = [round(stock[MS(k)[2]] / 1e3, 1) for k in t["x"]]; put(d, "inv", t, 50, 400, D)      # 도매는 분기 끝 달, 계절 조정


def dxlab(d, raw):
    """진단 검사소 매출(계절 조정 전). 피·조직 검사와 영상 촬영 센터이고 영리 업체만, 병원 안 검사실은 빠진다. 해마다 12월에 지난 몇 해가 고쳐진다"""
    put(d, "dxlab", flat({"진단 검사소": econ("QSS", "6215T", "QREV")}), 10, 80, 190)


# ---------- AI 를 쓰는 회사 ----------
BT = "https://www.census.gov/hfp/btos/downloads/"


def aiuse(d, raw):
    """2주마다 묻는 '지난 2주 동안 AI 를 썼나'의 '예' 비중. 그 달에 끝난 조사들의 평균. 2025년 11월 17일 조사부터 질문이 '제품·서비스 생산에'에서 '어느 업무에든'으로 넓어져 앞뒤를 이으면 안 된다(cut).
    제약이 들어 있는 화학 제조업(325)은 답하는 회사가 적어 새 질문부터 석 달 평균으로만 보인다"""
    day = lambda s: str(datetime.date(1899, 12, 30) + datetime.timedelta(int(s))) if s.isdigit() else ""
    F = {"전체 기업": ("National", None, ""), "의료": ("Sector", "Sector", "62"), "연구·전문 서비스": ("Sector", "Sector", "54"), "의원": ("Subsector", "Subsector", "621"), "제약·화학 제조": ("Subsector", "Subsector", "325")}
    old = get(BT + "AI%20Core%20Questions.xlsx", timeout=120); files = {f: get(BT + f + ".xlsx", timeout=120) for f in ("National", "Sector", "Subsector")}; end = {}
    for r in xlsx(files["National"], "Collection and Reference"):
        for i, c in enumerate(r[:-2]):
            if re.fullmatch(r"20\d{4}", c) and day(r[i + 2]): end[c] = day(r[i + 2])
    S = collections.defaultdict(lambda: collections.defaultdict(list))

    def read(T, key, code, n, ask):
        h = T[0]; a, w = h.index("Answer"), h.index("Question"); g = h.index(key) if key else None
        for r in T[1:]:
            if len(r) > a and r[a] == "Yes" and r[w].startswith("In the last two weeks") and ask in r[w] and (g is None or r[g] == code):
                for c, v in zip(h, r):
                    if c in end and re.fullmatch(r"[\d.]+%", v): S[n][end[c][:7]].append(float(v[:-1]))
    T = {f: xlsx(b, "Response Estimates") for f, b in files.items()}
    for n, (f, key, code) in F.items():
        read(T[f], key, code, n, "in any of its business functions")
        if n != "제약·화학 제조": read(xlsx(old, "%s Estimates" % f), key, code, n, "in producing goods or services")
    x = span("2023-09", max(S["전체 기업"])); mean = lambda v: round(sum(v) / len(v), 1) if v else None
    v = {n: [mean(s.get(m, [])) for m in x] for n, s in S.items() if n != "제약·화학 제조"}; p = S["제약·화학 제조"]
    v["제약·화학 제조"] = [mean([e for k in range(3) for e in p.get(add_m(m, -k), [])]) if m >= "2026-01" else None for m in x]
    if any(None in s[-3:] for s in v.values()) or None in v["전체 기업"]: raise RuntimeError("AI 사용률에 빈 달이 있음")
    put(d, "aiuse", {"x": x, "v": v, "cut": x.index("2025-11"), "last": max(end[c] for c in T["National"][0] if c in end)}, 10, 90, 75)


# ---------- 채용 공고 ----------
JOBS_ = {"Scientific Research & Development": "과학 연구직", "Software Development": "소프트웨어 개발", "Pharmacy": "약사·약국", "Medical Technician": "의료기사", "Physicians & Surgeons": "의사", "Medical Information": "의료 사무", "Production & Manufacturing": "생산직"}


def hire(d, raw):
    """인디드 채용 공고 지수(2020년 2월 1일 = 100, 계절 조정). 날마다 있는 값을 달 평균으로. 25일치가 안 되는 달은 뺀다"""
    s = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in csv.DictReader(io.StringIO(get("https://raw.githubusercontent.com/hiring-lab/job_postings_tracker/master/US/job_postings_by_sector_US.csv", timeout=240).decode("utf-8-sig"))):
        if r["variable"] == "total postings" and r["display_name"] in JOBS_ and r["indeed_job_postings_index"]: s[JOBS_[r["display_name"]]][r["date"][:7]].append(float(r["indeed_job_postings_index"]))
    if len(s) != len(JOBS_): raise RuntimeError("직종 이름이 바뀜: %s" % (set(JOBS_.values()) - set(s)))
    x = span("2020-02", max(m for m, v in s["과학 연구직"].items() if len(v) >= 25)); put(d, "hire", {"x": x, "v": {n: [round(sum(s[n][m]) / len(s[n][m]), 1) for m in x] for n in JOBS_.values()}}, 20, 500, 50)


# ---------- 세인트루이스 연방준비은행(FRED)이 모아 둔 미국 정부 통계 ----------
# 바이오 회사가 많은 여섯 주. 연구개발 서비스업(NAICS 5417) 일자리는 전국 합계가 올라와 있지 않다
STATE = {"캘리포니아": "06", "매사추세츠": "25", "펜실베이니아": "42", "뉴저지": "34", "뉴욕": "36", "메릴랜드": "24"}


def fred(*ids):
    """{번호: {달: 값}}. 여러 줄을 한 번에 받는다. 조사를 못 해 빈 달은 없다"""
    R = list(csv.DictReader(io.StringIO(get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=" + ",".join(ids), timeout=120).decode("utf-8-sig"))))
    S = {i: {r["observation_date"][:7]: float(r[i]) for r in R if r["observation_date"] >= "2016" and r[i] not in ("", ".")} for i in ids}
    if any(len(s) < 120 for s in S.values()): raise RuntimeError("FRED 자료가 모자람: %s" % {i: len(s) for i, s in S.items()})
    return S


def work(d, raw):
    """연구개발 서비스 회사(신약 벤처, 연구소, 임상 대행) 일자리, 천 명, 계절 조정. 바이오가 아닌 연구소도 들어 있다"""
    N = {n: "SMU%s000006054170001SA" % c for n, c in STATE.items()}; S = fred(*N.values())
    put(d, "work", bym({n: S[i] for n, i in N.items()}), 100, 300, 110)


def price(d, raw):
    """처방약 출고가와 전체 물가 지수. 한 해 전과 견주는 셈은 화면이 한다. 25년 10월 전체 물가는 정부가 멈춰 조사하지 못해서 비어 있다"""
    N = {"처방약 출고가": "WPUSI07003", "전체 물가": "CPIAUCSL"}; S = fred(*N.values())
    put(d, "price", bym({n: S[i] for n, i in N.items()}, "2017-01"), 300, 1500, 110)


def output(d, raw):
    """미국 공장이 만든 의약품의 양(2022년 = 100, 계절 조정). 약값이 오르내린 것은 뺀 숫자. 연방준비제도가 몇 해마다 100 으로 두는 해를 바꾸므로 확인한다"""
    s = fred("IPG3254S")["IPG3254S"]; m = sum(s.get("2022-%02d" % k, 0) for k in range(1, 13)) / 12
    if abs(m - 100) > .5: raise RuntimeError("생산량을 100 으로 두는 해가 2022년에서 바뀜. 차트 단위(tabs.js)도 고칠 것: 2022년 평균 %.1f" % m)
    put(d, "out", bym({"의약품 생산량": s}), 60, 250, 110)


JOBS = [imp, made, fab, firms, dxlab, aiuse, hire, work, price, output]
