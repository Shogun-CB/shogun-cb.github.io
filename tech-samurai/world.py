"""나라별 반도체 생산·출하·재고. 모두 열쇠 없는 정부 공식 자료다. keyed.py 의 world 작업이 불러 keyed.json 의 world 에 담는다.

cn  중국 국가통계국 월간 발표문(집적회로 생산량, 억 개). 출처와 주소(www.stats.gov.cn)를 적으면 인용 가능
tw  대만 경제부 통계처 공개 자료(정부자료 개방 허락 1판). 집적회로·패키징과 테스트·반도체 장비 생산지수, 21년 = 100
jp  일본 경제산업성 광공업지수, 정부통계 창구 e-Stat 파일(출처 표시, 상업 이용 가능). 품목별 지수를 가중치로 묶는다, 20년 = 100
sg  싱가포르 통계청, data.gov.sg(개방 허락). 반도체 생산지수, 25년 = 100
my  말레이시아 통계청 OpenDOSM(CC BY 4.0). 26101 반도체 소자 + 26102 집적회로는 가중치가 없어 26102 가 있으면 그것만
eu  유로스타트(CC BY 4.0). 전자부품·기판(C261) 생산지수, 21년 = 100, 계절 조정
한 곳이 실패하면 그 나라만 전 값을 두고, 마지막에 실패로 남긴다. 미국은 industry.json 의 ip 를 화면에서 같이 쓴다
"""
import csv, html, io, json, re, time, urllib.parse, urllib.request, zipfile

UA = {"User-Agent": "Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"}


def get(u, tries=3, timeout=90):
    for i in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=timeout).read()
        except Exception as e:
            err = e
            if getattr(e, "code", 0) in (401, 403, 404): break
            time.sleep(4 * (i + 1))
    raise RuntimeError("%s 실패: %r" % (u, err))


def months(a, b):
    out, (y, m) = [], (int(a[:4]), int(a[5:7]))
    while "%04d-%02d" % (y, m) <= b:
        out.append("%04d-%02d" % (y, m)); y, m = (y, m + 1) if m < 12 else (y + 1, 1)
    return out


def pack(got, a="2018-01"):
    """{이름: {달: 값}} → {x, v}. 빠진 달은 None"""
    ms = [m for g in got.values() for m in g if m >= a]
    x = months(min(ms), max(ms))
    return {"x": x, "v": {n: [None if g.get(m) is None else round(g[m], 2) for m in x] for n, g in got.items()}}


def text(b):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", b.decode("utf-8", "replace"))))


def cn(old):
    """발표문 하나에 그달 생산량·전년비·올해 누적·누적 전년비가 있다. 1~2월은 묶어서만 나와 2월 자리에 한 달 평균을 둔다"""
    base, got = "https://www.stats.gov.cn/sj/zxfb/", {}
    if old:
        got = {m: (v, y) for m, v, y in zip(old["x"], old["v"], old["y"]) if v is not None}
    links = {}
    for n in range(4 if got else 70):
        try: t = get(base + ("index.html" if not n else "index_%d.html" % n)).decode("utf-8", "replace")
        except RuntimeError:
            if n: break
            raise
        for h, a in re.findall(r"""<a[^>]+href=["']([^"']+)["'][^>]*title=["'](20\d\d年[^"']*规模以上工业增加值[^"']*)""", t):
            q = re.match(r"(20\d\d)年(?:1[—\-－~～至]+)?(\d+)月", a)
            if q: links.setdefault("%s-%02d" % (q[1], int(q[2])), urllib.parse.urljoin(base, h))
        time.sleep(.4)
    if not links: raise RuntimeError("중국 발표문 목록에서 공업 생산을 못 찾음")
    new = sorted(links)[-2:]
    for m in sorted(links):
        if m in got and m not in new: continue
        q = re.search(r"集成电路（亿块） ((?:-?[\d.]+ ){2,4})", text(get(links[m])) + " ")
        if not q:
            print("중국", m, "발표문에 집적회로 줄이 없음"); continue
        w = [float(a) for a in q[1].split()]
        got[m] = (w[0] / 2 if m[5:] == "02" else w[0], w[1]); time.sleep(.4)
    x = months(min(got), max(got))
    return {"x": x, "v": [round(got[m][0], 1) if m in got else None for m in x], "y": [got[m][1] if m in got else None for m in x]}


def tw(old):
    want, got = {"2611": "집적회로", "2613": "패키징·테스트", "2928": "반도체 장비"}, {}
    name = {"2611": "積體電路製造業", "2613": "半導體封裝及測試業", "2928": "電子及半導體生產用機械設備製造業"}
    for r in csv.reader(io.StringIO(get("https://service.moea.gov.tw/EE520/opendata/d.csv", timeout=180).decode("utf-8-sig"))):
        k = r[1].strip()
        if k in want and r[0] == "生產指數":
            if r[2].strip() != name[k] or "110年=100" not in r[5]: raise RuntimeError("대만 업종 이름이나 기준 연도가 바뀜: %s" % r)
            got.setdefault(want[k], {})["%d-%s" % (int(r[3][:3]) + 1911, r[3][3:])] = float(r[4])
    if len(got) < 3: raise RuntimeError("대만 업종을 못 찾음 %s" % list(got))
    return pack(got)


def sheet(z, ss, f):
    for r in re.findall(r"<row[^>]*>(.*?)</row>", z.read(f).decode(), re.S):
        yield {c: ss[int(v)] if 't="s"' in a else v for c, a, v in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)>(?:(?!</c>).)*?<v>(.*?)</v>', r, re.S)}


def jp(old):
    """품목별／月次／原指数 파일. 집적회로 여섯 품목을 각 표의 가중치로 묶는다"""
    site = "https://www.e-stat.go.jp"
    t = get(site + "/stat-search/files?toukei=00550300&tstat=000001022877&page=1").decode("utf-8", "replace")
    a = [(int(re.search(r"(20\d\d)年基準時系列", b)[1]), html.unescape(h)) for h, b in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', t, re.S) if re.search(r"20\d\d年基準時系列", b)]
    by, h = max(a)
    if by != 2020: raise RuntimeError("일본 광공업지수 기준 연도가 %d년으로 바뀜. 화면의 '20년 = 100'도 고칠 것" % by)
    t = get(urllib.parse.urljoin(site, h)).decode("utf-8", "replace")
    i = [re.search(r"stat_infid=(\d+)", h)[1] for h, b in re.findall(r'<a[^>]+href="([^"]*stat_infid=[^"]+)"[^>]*>(.*?)</a>', t, re.S) if re.sub(r"<[^>]+>|\s", "", b) == "品目別／月次／原指数"][0]
    z = zipfile.ZipFile(io.BytesIO(get(site + "/stat-search/file-download?statInfId=%s&fileKind=0" % i, timeout=180)))
    ss = [html.unescape("".join(re.findall(r"<t[^>]*>(.*?)</t>", re.sub(r"<rPh.*?</rPh>", "", q, flags=re.S), re.S))) for q in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
    ic = lambda s: s.startswith("モス型ＩＣ") or s in ("線形ＩＣ", "混成ＩＣ")
    out = {}
    for f in sorted(n for n in z.namelist() if re.match(r"xl/worksheets/sheet\d+\.xml", n)):
        R = list(sheet(z, ss, f)); q = re.search(r"】(付加価値額生産|出荷|在庫)（2020", R[0].get("A", "")) if R else None
        if not q: continue
        n = {"付加価値額生産": "생산", "出荷": "출하", "在庫": "재고"}[q[1]]
        col = {c: v[:4] + "-" + v[4:] for r in R[:4] for c, v in r.items() if re.fullmatch(r"20\d{4}", str(v))}
        num = lambda s: float(s) if re.fullmatch(r"-?[\d.]+(E-?\d+)?", str(s)) else None
        items = [r for r in R if ic(str(r.get("B", ""))) and num(r.get("C")) and any(num(r.get(c)) is not None for c in col)]
        print("일본", n, [(r["B"], r["C"]) for r in items])
        if len(items) < 4: raise RuntimeError("일본 %s 표에서 집적회로 품목이 모자람" % n)
        g = {}
        for c, m in col.items():
            w = [(num(r["C"]), num(r.get(c))) for r in items]
            if all(b is not None for _, b in w): g[m] = sum(a * b for a, b in w) / sum(a for a, _ in w)
        out[n] = g
        mem = [r for r in items if "メモリ）" in r["B"] and "除" not in r["B"]]
        if mem: out["메모리 " + n] = {m: num(mem[0].get(c)) for c, m in col.items() if num(mem[0].get(c)) is not None}
        if n == "생산":
            e = [r for r in R if r.get("B") == "半導体製造装置"][0]; out["장비 생산"] = {m: num(e.get(c)) for c, m in col.items() if num(e.get(c)) is not None}
    if not {"생산", "출하", "재고"} <= set(out): raise RuntimeError("일본 표가 모자람 %s" % list(out))
    return pack(out)


def sg(old):
    j = json.loads(get("https://data.gov.sg/api/action/datastore_search?resource_id=d_52926e784b63ebccae2a9819568b2f0e&limit=100"))["result"]
    r = [r for r in j["records"] if r["DataSeries"].strip() == "Semiconductors"][0]
    M = dict(zip("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), range(1, 13)))
    g = {"%s-%02d" % (k[:4], M[k[4:]]): float(v) for k, v in r.items() if re.fullmatch(r"\d{4}[A-Z][a-z]{2}", k) and re.fullmatch(r"[\d.]+", str(v))}
    return pack({"반도체": g})


def my(old):
    g = {}
    for l in get("https://storage.dosm.gov.my/ipi/ipi_5d.csv").decode().splitlines()[1:]:
        s, t, i, v = l.split(",")
        if s == "abs" and i in ("26101", "26102") and v: g.setdefault(i, {})[t[:7]] = float(v)
    if "26102" not in g: raise RuntimeError("말레이시아 집적회로(26102) 줄이 없음")
    return pack({"집적회로": g["26102"], "반도체 소자": g.get("26101", {})})


def eu(old):
    j = json.loads(get("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/sts_inpr_m?format=JSON&geo=EU27_2020&nace_r2=C261&s_adj=SCA&unit=I21&sinceTimePeriod=2018-01"))
    return pack({"전자부품": {m: j["value"][str(i)] for m, i in j["dimension"]["time"]["category"]["index"].items() if str(i) in j["value"]}})


# 마지막 달이 이보다 오래되면(개월) 멈춘 것으로 본다
LAG = {"cn": 3, "tw": 3, "jp": 3, "sg": 3, "my": 4, "eu": 4}


def world(d, now):
    old, out, bad = d.get("world") or {}, dict(d.get("world") or {}), []
    for n, f in (("cn", cn), ("tw", tw), ("jp", jp), ("sg", sg), ("my", my), ("eu", eu)):
        try:
            g = f(old.get(n)); o = old.get(n)
            if len(months(g["x"][-1], now)) - 1 > LAG[n]: raise RuntimeError("%s에서 멈춤" % g["x"][-1])
            if o and (g["x"][-1] < o["x"][-1] or g["x"][0] > o["x"][0]): raise RuntimeError("전보다 기간이 줄어듦")
            out[n] = g; print(n, g["x"][0], g["x"][-1], {k: v[-3:] for k, v in g["v"].items()} if isinstance(g["v"], dict) else (g["v"][-3:], g["y"][-3:]), flush=True)
        except Exception as e:
            bad.append(n); print("::error::%s 갱신 실패 (기존 값 유지): %r" % (n, e), flush=True)
    d["world"] = out
    return bad
