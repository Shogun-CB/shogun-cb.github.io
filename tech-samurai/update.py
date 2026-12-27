"""Tech Samurai 자료 갱신. GitHub Actions(.github/workflows/tech-samurai.yml)가 돌린다.

lead    트렌드포스 Weekly Radar 표(이미지)를 읽어 새 주를 붙인다. 못 읽으면 추측하지 않고 실패로 남긴다.
sec     미국 증권거래위원회 XBRL: 빅테크 설비투자, 칩 회사 매출·영업이익
census  미국 통계청 민간 건설 지출
customs 관세청 수출 (tradedata.go.kr)
사용: python3 update.py [lead sec census customs]   (없으면 전부)
"""
import datetime, html, io, json, os, re, subprocess, sys, tempfile, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data.json")
UA = "Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"
KST = datetime.timezone(datetime.timedelta(hours=9))


def get(url, data=None, headers=None, timeout=60, tries=4):
    err = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers={"User-Agent": UA, **(headers or {})})
            return urllib.request.urlopen(req, timeout=timeout).read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
            err = e
        except Exception as e:
            err = e
        time.sleep(4 * (i + 1))
    raise RuntimeError("%s 실패: %s" % (url, err))


# ---------- 트렌드포스 리드타임 ----------
ITEMS = ["CPU", "GPU", "DRAM", "eSSD", "HDD", "ABF", "MLCC"]
LABEL = {"CPU": "CPU", "GPU": "GPU", "DRAM": "DRAM", "eSSD": "NAND", "HDD": "HDD", "ABF": "ABF", "MLCC": "MLCC"}
COLORS = {"vt": (184, 41, 48), "t": (230, 72, 77), "tg": (230, 140, 45), "b": (62, 140, 106), "e": (42, 107, 143)}


def ocr(im, white):
    from PIL import Image, ImageOps
    g = ImageOps.grayscale(im)
    g = g.resize((g.width * 3, g.height * 3), Image.LANCZOS).point(lambda p: 0 if p < 150 else 255)
    g = ImageOps.expand(g, 40, 255)
    with tempfile.NamedTemporaryFile(suffix=".png") as f:
        g.save(f.name)
        return subprocess.run(["tesseract", f.name, "-", "--psm", "7", "-c", "tessedit_char_whitelist=" + white],
                              capture_output=True, text=True, check=True).stdout.strip()


def weeks(s):
    s = s.replace("–", "-").replace("—", "-").replace(" ", "")
    m = re.fullmatch(r"(\d{1,2})(?:-(\d{1,2}))?W", s)
    if not m or (m[2] and int(m[2]) <= int(m[1])):
        raise RuntimeError("리드타임을 못 읽음: %r" % s)
    return m[1] + ("~" + m[2] if m[2] else "")


def read_table(raw):
    """4열(품목·상태·현재·정상) 7행 표 이미지 → {품목: (현재, 정상, 상태)}"""
    from PIL import Image
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    im = im.resize((1456, round(im.height * 1456 / im.width)))
    def near(p):
        k = min(COLORS, key=lambda k: sum((a - b) ** 2 for a, b in zip(p, COLORS[k])))
        return k if sum((a - b) ** 2 for a, b in zip(p, COLORS[k])) < 1500 else None
    ys = [y for y in range(im.height) if near(im.getpixel((275, y)))]
    top, bot = ys[0], ys[-1] + 1
    if len(ys) < (bot - top) * .95 or not 500 < bot - top < 900:
        raise RuntimeError("표 모양이 달라짐 (상태 칸 %d~%d)" % (top, bot))
    h = (bot - top) / 7
    out = {}
    for i, name in enumerate(ITEMS):
        y0, y1 = round(top + h * i) + 4, round(top + h * (i + 1)) - 4
        lab = ocr(im.crop((30, y0, 235, y0 + round(h / 2) if name == "eSSD" else y1)), "ABCDFGHLMNPRU")
        if lab != LABEL[name]:
            raise RuntimeError("%d번째 줄이 %s 가 아님: %r" % (i + 1, name, lab))
        cells = [weeks(ocr(im.crop((x, y0 + 16, x + 260, y1 - 16)), "0123456789-W")) for x in (678, 1110)]
        out[name] = (cells[0], cells[1], near(im.getpixel((275, (y0 + y1) // 2))))
    return out


mid = lambda s: sum(map(int, s.split("~"))) / len(s.split("~"))


def lead(d):
    L = d["lead"]
    feed = get("https://insights.trendforce.com/feed").decode()
    new = sorted({int(n) for n in re.findall(r"/p/weekly-radar-(\d{3})\b", feed)} - set(L["issue"]))
    for n in [n for n in new if n > max(L["issue"])]:
        url = "https://insights.trendforce.com/p/weekly-radar-%03d" % n
        t = html.unescape(get(url).decode())
        m = re.search(r'https://substackcdn\.com/image/fetch/[^"\s]+?w_1456[^"\s]+', t[max(t.find("body markup"), 0):])
        day = re.search(r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})', t)
        if not m or not day:
            raise RuntimeError("%03d호 표 이미지나 날짜를 못 찾음 (유료 전환일 수 있음)" % n)
        date = datetime.date.fromisoformat(day[1])
        date -= datetime.timedelta(days=date.weekday())
        row = read_table(get(m[0]))
        for k, (cur, norm, _) in row.items():
            r = mid(cur) / mid(L["items"][k]["v"][-1])
            if not .5 <= r <= 2:
                raise RuntimeError("%03d호 %s %s: 지난주와 차이가 너무 큼, 확인 필요" % (n, k, cur))
        L["issue"].append(n); L["dates"].append(date.isoformat())
        for k, (cur, norm, st) in row.items():
            L["items"][k]["v"].append(cur); L["items"][k]["n"].append(norm); L["items"][k]["s"].append(st)
        print("리드타임 %03d호 %s 추가" % (n, date))


# ---------- 미국 증권거래위원회 ----------
CAPEX = {"아마존": (1018724, ["PaymentsToAcquireProductiveAssets", "PaymentsToAcquirePropertyPlantAndEquipment"]),
         "마이크로소프트": (789019, ["PaymentsToAcquirePropertyPlantAndEquipment"]),
         "구글": (1652044, ["PaymentsToAcquirePropertyPlantAndEquipment"]),
         "메타": (1326801, ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"]),
         "오라클": (1341439, ["PaymentsToAcquirePropertyPlantAndEquipment"])}
# 스페이스X 는 26년 6월에 상장해 공시가 짧다. 5사 합계와 번 돈 대비 비중에는 넣지 않고 회사별 차트에만 그린다.
# 아래 다섯 분기는 투자설명서와 2Q26 보도자료에 적힌 값(mil USD)이고, 3Q25 와 3Q26 부터는 공시에서 저절로 받는다
SPX, SPX0 = 1181412, {"1Q25": 4140, "2Q25": 2825, "4Q25": 6891, "1Q26": 10107, "2Q26": 18369}
CHIPS = {"엔비디아": 1045810, "브로드컴": 1730168, "마이크론": 723125, "인텔": 50863, "AMD": 2488, "퀄컴": 804328,
         "어플라이드": 6951, "램리서치": 707549, "KLA": 319201}
REV = ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet",
       "RevenueFromContractWithCustomerIncludingAssessedTax"]


ENDS = {}      # 회사별 최근 분기 마감일. live.py 가 다음 발표 때를 가늠하는 데 쓴다


def quarters(cik, tags):
    """누계로만 공시되는 항목까지 분기 값으로. 분기 이름은 그 석 달의 가운데 달이 속한 달력 분기."""
    out, ends = {}, {}
    for tag in tags:
        try:
            j = json.loads(get("https://data.sec.gov/api/xbrl/companyconcept/CIK%010d/us-gaap/%s.json" % (cik, tag)))
        except urllib.error.HTTPError:
            continue
        time.sleep(.15)
        per = {}
        for f in sorted(j["units"].get("USD", []), key=lambda f: f["filed"]):
            if "start" in f:
                per[(datetime.date.fromisoformat(f["start"]), datetime.date.fromisoformat(f["end"]))] = f["val"]
        q = {}
        for (s, e), v in per.items():
            n = (e - s).days
            if 80 <= n <= 100:
                q[e] = v
        for (s, e), v in per.items():      # 누계 - 앞 누계
            if (e - s).days <= 100:
                continue
            for (s2, e2), v2 in per.items():
                if s2 == s and 80 <= (e - e2).days <= 100:
                    q.setdefault(e, v - v2)
        for (s, e), v in per.items():      # 연간 - 앞 세 분기
            if 350 <= (e - s).days <= 380 and e not in q:
                p = [q[x] for x in q if s < x < e - datetime.timedelta(days=60)]
                if len(p) == 3:
                    q[e] = v - sum(p)
        for e, v in q.items():
            m = e - datetime.timedelta(days=45)
            k = "%dQ%02d" % ((m.month + 2) // 3, m.year % 100)
            out.setdefault(k, v)
            ends[k] = e.isoformat()
    ENDS[cik] = {k: ends[k] for k in sorted(ends, key=ends.get)[-8:]}
    return out


def sec(d):
    today = datetime.date.today()
    qs = ["%dQ%02d" % (q, y % 100) for y in range(2018, today.year + 1) for q in (1, 2, 3, 4)]
    cap = {n: quarters(c, t) for n, (c, t) in CAPEX.items()}
    rev = {n: quarters(c, REV) for n, c in CHIPS.items()}
    op = {n: quarters(c, ["OperatingIncomeLoss"]) for n, c in CHIPS.items() if n != "KLA"}  # KLA는 영업이익을 따로 공시하지 않음
    mil = lambda v: None if v is None else round(v / 1e6)
    def table(src):
        last = max(i for i, q in enumerate(qs) if any(q in s for s in src.values()))
        return qs[:last + 1], {n: [mil(s.get(q)) for q in qs[:last + 1]] for n, s in src.items()}
    for key, src in (("capex", cap), ("rev", rev), ("op", op)):
        x, s = table(src)
        old = d.get(key)
        if old:
            keep = {(n, q) for k, n, q in d.get("live", []) if k == key}
            for n, q in sorted(keep):      # 보도자료에서 먼저 넣은 값은 정식 공시가 나올 때까지 둔다
                while qs.index(q) >= len(x):
                    x = qs[:len(x) + 1]
                    for v in s.values(): v.append(None)
                if s[n][x.index(q)] is None:
                    s[n][x.index(q)] = old["s"][n][old["x"].index(q)]
                else:
                    d["live"].remove([key, n, q])
            for n in old["s"]:
                have = sum(v is not None for v in old["s"][n])
                if sum(v is not None for v in s[n]) < have:
                    raise RuntimeError("%s %s: 전보다 값이 줄어듦" % (key, n))
        d[key] = {"x": x, "s": s}
    v = {**SPX0, **{q: mil(a) for q, a in quarters(SPX, ["PaymentsToAcquirePropertyPlantAndEquipment"]).items() if int(q[2:]) >= 25}}
    if len(v) < max(7, len(d.get("spx", {}))):
        raise RuntimeError("스페이스X: 전보다 값이 줄어듦")
    d["spx"] = {q: v[q] for q in sorted(v, key=lambda q: (q[2:], q))}
    d["ends"] = {n: ENDS[c] for n, c in [(n, c) for n, (c, _) in CAPEX.items()] + list(CHIPS.items())}


# ---------- 미국 통계청 ----------
CENSUS = {"데이터센터": "Data center", "반도체·전자 공장": "Computer/electronic/electrical", "발전·송배전": "Electric"}
MON = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}


def census(d):
    import openpyxl
    ws = openpyxl.load_workbook(io.BytesIO(get("https://www.census.gov/construction/c30/xlsx/privsatime.xlsx")),
                                read_only=True, data_only=True).worksheets[0]
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    norm = lambda s: re.sub(r"[\s\d]+", "", str(s or "")).lower()
    hi = next(i for i, r in enumerate(rows) if any(norm(c) == "datacenter" for c in r))
    col = {k: [norm(c) for c in rows[hi]].index(norm(v)) for k, v in CENSUS.items()}
    got = {}
    for r in rows[hi + 1:]:
        m = re.match(r"([A-Z][a-z]{2})-(\d{2})", str(r[0] or ""))
        if m and int(m[2]) < 90 and int(m[2]) >= 17:
            got["20%s-%02d" % (m[2], MON[m[1]])] = {k: r[c] for k, c in col.items()}
    x = sorted(got)
    if len(x) < 100 or x[-1] < d.get("census", {"x": [""]})["x"][-1]:
        raise RuntimeError("건설 지출 표가 이상함: %s" % x[-1:])
    d["census"] = {"x": x, "s": {k: [round(float(got[m][k])) for m in x] for k in CENSUS}}


# ---------- 관세청 ----------
HS = {"메모리 반도체": "854232", "프로세서·컨트롤러": "854231", "컴퓨터 부품·모듈": "847330", "SSD": "852351"}


def add_m(m, k):
    y, mo = map(int, m.split("-")); n = y * 12 + mo - 1 + k
    return "%04d-%02d" % (n // 12, n % 12 + 1)


def customs(d):
    C = d["customs"]
    last = add_m(datetime.datetime.now(KST).strftime("%Y-%m"), -1)
    fr = add_m(C["x"][-1], -11)            # 최근 1년은 정정치까지 다시 받는다
    got = {}
    for name, hs in HS.items():
        body = urllib.parse.urlencode({"priodKind": "MON", "priodFr": fr.replace("-", ""), "priodTo": last.replace("-", ""),
            "statsBase": "acptDd", "showPagingLine": "5000", "sortColumn": "", "sortOrder": "",
            "tradeKind": "ETS_MNK_1020000A", "ttwgTpcd": "1000", "hsSgnGrpCol": "HS6_SGN", "hsSgnWhrCol": "HS6_SGN", "hsSgn": hs}).encode()
        j = json.loads(get("https://tradedata.go.kr/cts/hmpg/retrieveTrade.do", body, {
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8", "X-Requested-With": "XMLHttpRequest",
            "Referer": "https://tradedata.go.kr/cts/index.do"}, timeout=30, tries=3))   # 안 되면 워크플로가 다른 서버에서 다시 받는다
        got[name] = {r["priodTitle"].strip().replace(".", "-"): round(float(str(r["expUsdAmt"]).replace(",", "")) / 1e3)
                     for r in j["items"] if re.fullmatch(r"\s*\d{4}\.\d{2}\s*", str(r.get("priodTitle") or ""))}
    months = [m for m in (add_m(fr, i) for i in range(40)) if m <= last and all(got[n].get(m) for n in HS)]
    if not months:
        raise RuntimeError("관세청 응답이 비어 있음")
    i0 = C["x"].index(fr)
    for n in HS:                           # 단위가 어긋나면 넣지 않는다
        r = got[n][fr] / C["s"][n][i0]
        if not .8 < r < 1.25:
            raise RuntimeError("관세청 %s %s 값이 기존과 다름 (%.3f배)" % (n, fr, r))
    for m in months:
        if m not in C["x"]:
            if m != add_m(C["x"][-1], 1):
                raise RuntimeError("중간 달이 빠짐: %s" % m)
            C["x"].append(m)
            for n in HS: C["s"][n].append(None)
        for n in HS: C["s"][n][C["x"].index(m)] = got[n][m]


def main():
    want = sys.argv[1:] or ["lead", "sec", "census", "customs"]
    raw = open(DATA, encoding="utf-8").read()
    bad = []
    for name in want:
        d = json.loads(raw)
        try:
            globals()[name](d)
            raw = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
            print(name, "확인 완료")
        except Exception as e:
            bad.append(name); print("::error::%s 갱신 실패 (기존 값 유지): %s" % (name, e))
    open(DATA, "w", encoding="utf-8").write(raw)
    open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a").write("bad=%s\n" % " ".join(bad))
    if bad and not os.environ.get("GITHUB_OUTPUT"):
        sys.exit(1)


if __name__ == "__main__":
    main()
