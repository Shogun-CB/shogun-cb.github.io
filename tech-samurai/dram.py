"""디램 캐파 갱신. GitHub Actions(.github/workflows/tech-dram.yml)가 돌린다.

하나증권·DS투자증권 홈페이지에 공개된 반도체 보고서를 살펴 디램 캐파 표가 새로 실렸는지 확인한다.
사용: python3 dram.py scan 2024-01-01   지난 보고서에서 표가 실린 것을 찾아 보여 주기만 한다
"""
import datetime, html, http.cookiejar, json, os, re, subprocess, sys, tempfile, time, urllib.parse, urllib.request

UA = "Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"
HANA = "https://www.hanaw.com/main/research/research/"
DS = "https://www.ds-sec.co.kr/bbs/board.php?bo_table=sub03_02"
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))


def get(url, ref=None, tries=3):
    err = None
    for i in range(tries):
        try:
            time.sleep(.7)
            r = urllib.request.Request(url, headers={"User-Agent": UA, **({"Referer": ref} if ref else {})})
            return op.open(r, timeout=60).read()
        except Exception as e:
            err = e
            time.sleep(4 * (i + 1))
    raise RuntimeError("%s 실패: %s" % (url, err))


def page(url, ref=None):
    b = get(url, ref)
    for enc in ("utf-8", "cp949"):
        try:
            return b.decode(enc)
        except UnicodeDecodeError:
            pass
    return b.decode("utf-8", "replace")


def text(raw):
    if raw[:4] != b"%PDF":
        raise RuntimeError("PDF가 아님: %r" % raw[:60])
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(raw)
        f.flush()
        return subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, text=True, check=True).stdout


def hana(since):
    h = page(HANA + "list.cmd?pid=3&cid=1")
    opt = re.findall(r'<option[^>]*value="([^"]*)"[^>]*>\s*([^<]+?)\s*</option>', h)
    print("하나 검색 분류", opt)
    who = next((v for v, n in opt if n == "작성자"), None)
    n = 1
    while n < 80:
        u = HANA + "list.cmd?" + urllib.parse.urlencode(dict(pid=3, cid=1, srchTitle=who or "", srchWord="김록호", startDate="1900-01-01", endDate="9999-12-31", curPage=n))
        h = page(u)
        items = re.split(r"<h3", h)[1:]
        k = 0
        for it in items:
            d = re.search(r"(20\d\d)\.(\d\d)\.(\d\d)", it)
            f = re.search(r'href="([^"]*download\.cmd[^"]*)"[^>]*>(.*?)</a>', it, re.S)
            if not d or not f:
                continue
            k += 1
            t = re.sub(r"<[^>]+>|\s+", " ", re.split("</h3>", it)[0].split(">", 1)[1]).strip()
            yield "-".join(d.groups()), html.unescape(t), re.sub(r"<[^>]+>|\s+", "", f[2]), urllib.parse.urljoin(HANA, html.unescape(f[1])), u
        if n == 1:
            print("하나 1쪽", k, "건", len(h))
        if not k:
            return
        n += 1


def ds(since):
    for n in range(1, 12):
        u = DS + "&" + urllib.parse.urlencode(dict(sfl="wr_subject", stx="반도체", page=n))
        h = page(u)
        rows = re.findall(r'<a href="([^"]*wr_id=\d+[^"]*)"[^>]*>(.*?)</a>.*?(20\d\d-\d\d-\d\d)', h, re.S)
        if n == 1:
            print("DS 1쪽", len(rows), "건")
        for a, t, d in rows:
            if d < since:
                return
            a = urllib.parse.urljoin(u, html.unescape(a))
            p = page(a, u)
            for f, nm in re.findall(r'href="([^"]*download\.php[^"]*)"[^>]*>(.*?)</a>', p, re.S):
                yield d, re.sub(r"<[^>]+>|\s+", " ", t).strip(), re.sub(r"<[^>]+>|\s+", " ", nm).strip(), urllib.parse.urljoin(a, html.unescape(f)), a


# ---------- 표 읽기 ----------
FAB = {
    "삼성전자": [(r"Fab\s*11\b|Line\s*11\b", "화성 11"), (r"Fab\s*13\b|Line\s*13\b", "화성 13"), (r"Fab\s*15\b|Line\s*15\b", "화성 15"),
              (r"Line\s*1[67]\b|Fab\s*1[67]\b|S3", "화성 17"), (r"\bP(\d)L?\b", "평택 %s"), (r"기흥|NRD|Giheung", "기흥"), (r"용인|Yongin", "용인")],
    "SK하이닉스": [(r"M10", "M10"), (r"M14", "M14"), (r"M15\s*[xX]", "M15X"), (r"M16", "M16"), (r"용인|Yongin|\bY\d", "용인"), (r"Wuxi|우시|C2", "중국 우시")],
    "마이크론": [(r"ID\s*\d|Idaho|아이다호", "미국 아이다호"), (r"NY\s*\d|New York|뉴욕", "미국 뉴욕"), (r"Dominion|Virginia|Manassas|버지니아|Fab\s*6\b", "미국 버지니아"),
              (r"Fab\s*1[146]\b|Taoyuan|Taichung|Tongluo|대만", "대만"), (r"Fab\s*15\b|Hiroshima|히로시마", "일본 히로시마")],
    "창신메모리": [(r"Phase\s*1|Hefei\s*(Fab)?\s*1", "허페이 1"), (r"Phase\s*2|Hefei\s*(Fab)?\s*2", "허페이 2"), (r"Beijing\s*(Fab)?\s*1", "베이징 1"),
               (r"Beijing\s*(Fab)?\s*2", "베이징 2"), (r"Shanghai|상하이", "상하이")]}
WHO = [("삼성전자", r"\bP1L?\b"), ("SK하이닉스", r"M14"), ("창신메모리", r"Shanghai|Beijing"), ("마이크론", r"ID1|Dominion|Fab\s*11\b|Hiroshima")]
NUM = r"(?<![\w.])(?:\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?|-)(?![\w.%(])"


def val(s):
    return 0 if s == "-" else float(s.replace(",", ""))


def row(line, cols):
    """표 한 줄 → (이름, 값들). cols 는 머리글의 칸 가운데 자리. 칸이 모자라면 자리로 맞춘다."""
    m = [(x.group(), (x.start() + x.end()) / 2, x.start()) for x in re.finditer(NUM, line)]
    if len(m) >= len(cols):
        m = m[-len(cols):]
        return line[:m[0][2]].strip(), [val(x[0]) for x in m]
    m = [x for x in m if x[1] > cols[0] - 6]
    if not m:
        return line.strip(), None
    v = [None] * len(cols)
    for s, c, _ in m:
        k = min(range(len(cols)), key=lambda k: abs(cols[k] - c))
        if v[k] is not None:
            return line[:m[0][2]].strip(), None
        v[k] = val(s)
    return line[:m[0][2]].strip(), v


def fabs(txt):
    """하나증권 '글로벌 주요 DRAM 업체들 Fab별 CAPA 전망' 표. 표가 없으면 None, 있는데 앞뒤가 안 맞으면 오류."""
    L = txt.splitlines()
    for i, l in enumerate(L):
        h = list(re.finditer(r"\b([1-4]Q\d\d)\s?(F|E)?(?!\w)", l))
        body = "\n".join(L[i:i + 60])
        if len(h) < 4 or not (re.search(r"\bP1L?\b", body) and re.search(r"M14", body) and re.search(r"Wuxi|우시", body)):
            continue
        q = [x[1] for x in h]
        n = len(q)
        cols = [(x.start() + x.end()) / 2 for x in h] + [(x.start() + x.end()) / 2 for x in re.finditer(r"\b20\d\d\s?[FE]?(?!\w)", l[h[-1].end():])]
        cols = cols[:n] + [c + h[-1].end() for c in cols[n:]]
        fc = next((x[1] for x in h if x[2]), None)
        co, fab, world, blk = {}, {}, None, []
        for l2 in L[i + 1:i + 70]:
            name, v = row(l2, cols)
            if re.search(r"글로벌|Global|Worldwide", name) and v and v[0]:
                world = v[:n]
                break
            if v is None:
                if re.match(r"\s*자료\s*:", l2):
                    break
                continue
            if re.search(r"합계|TTL|Total|소계", name):
                names = "\n".join(b[0] for b in blk)
                who = next((w for w, p in WHO if re.search(p, names) and w not in co), None)
                if who:
                    f = {}
                    for nm, x in blk:
                        for p, k in FAB[who]:
                            g = re.search(p, nm)
                            if g:
                                k = k % g[1] if "%s" in k else k
                                f[k] = [a + (b or 0) for a, b in zip(f.get(k, [0] * n), x)]
                                break
                    s = [sum(x[j] for x in f.values()) for j in range(n)]
                    if None in v[:n] or any(abs(a - b) > 6 for a, b in zip(s, v)):
                        raise RuntimeError("%s 공장 합과 합계가 다름: %s / %s" % (who, s, v[:n]))
                    co[who], fab[who] = v[:n], f
                blk = []
            else:
                blk.append((name, v))
        if len(co) != 4 or not world or None in world:
            raise RuntimeError("표를 끝까지 못 읽음: 회사 %s, 세계 %s" % (list(co), world))
        if any(sum(co[c][j] for c in co) > world[j] for j in range(n)):
            raise RuntimeError("회사 합이 세계 합계보다 큼")
        return dict(q=q, fc=fc, co=co, fab=fab, world=world)
    return None


def hbm(txt):
    """하나증권 '주요 DRAM 3사의 HBM CAPA' 그림에 적힌 숫자. 못 읽으면 None(예전 값을 그대로 둔다)."""
    m = re.search(r"도표\s*\d+\.[^\n]*HBM CAPA[^\n]*(.*?)자료\s*:", txt, re.S)
    if not m:
        return None
    b = m[1]
    y = [re.findall(r"\b(20\d\d)F?\b", l) for l in b.splitlines()]
    y = max(y, key=len, default=[])
    names = {"삼성전자": r"삼성전자|Samsung", "SK하이닉스": r"SK\s?하이닉스|SK\s?[Hh]ynix", "마이크론": r"Micron|마이크론"}
    leg = next((l for l in b.splitlines() if all(re.search(p, l) for p in names.values())), None)
    if len(y) < 3 or not leg:
        return None
    return y, sorted(names, key=lambda k: re.search(names[k], leg).start()), b


def years(txt):
    """DS투자증권 'DRAM 4사 명목 Wafer CAPA' 표(연말 기준)."""
    L = txt.splitlines()
    for i, l in enumerate(L):
        h = list(re.finditer(r"\b(20\d\d)\s?(F|E)?(?!\w)", l))
        if len(h) < 4 or not re.search(r"명목", "\n".join(L[max(0, i - 4):i + 1])) or not re.search(r"CXMT", "\n".join(L[i:i + 8])):
            continue
        cols = [(x.start() + x.end()) / 2 for x in h]
        out, tot = {}, None
        for l2 in L[i + 1:i + 12]:
            name, v = row(l2, cols)
            who = next((k for k, p in (("삼성전자", "삼성"), ("SK하이닉스", "하이닉스"), ("마이크론", "Micron|마이크론"), ("창신메모리", "CXMT")) if re.search(p, name)), None)
            if v and who and who not in out:
                out[who] = v
            elif v and re.search("Total|합계", name):
                tot = v
                break
        if len(out) != 4 or not tot:
            raise RuntimeError("연말 표를 끝까지 못 읽음: %s" % list(out))
        if any(abs(sum(out[k][j] for k in out) - tot[j]) > 6 for j in range(len(tot))):
            raise RuntimeError("4사 합과 합계가 다름")
        return dict(y=[x[1] for x in h], v=out)
    return None


def scan(which, since):
    from concurrent.futures import ThreadPoolExecutor
    t0 = time.time()
    items = []
    for x in (hana if which == "hana" else ds)(since):
        if x[0] < since or time.time() - t0 > 150:
            break
        items.append(x)
    print(which, "목록", len(items), "건", items[-1][0] if items else "", "%.0f초" % (time.time() - t0))
    items = [x for x in items if "eekly" not in x[2] and re.search("반도체|DRAM|메모리|삼성전자|하이닉스|HBM", x[1])]

    def one(x):
        try:
            return x, text(get(x[3], x[4]))
        except Exception as e:
            return x, e
    with ThreadPoolExecutor(5) as ex:
        for x, t in ex.map(one, items):
            if isinstance(t, Exception):
                print("-", x[:3], "못 읽음", t)
                continue
            r = []
            for f in (fabs, years, hbm):
                try:
                    v = f(t)
                except Exception as e:
                    v = "!! %s" % e
                if v:
                    r.append((f.__name__, v))
            print("*" if r else "-", x[:3], len(t), json.dumps(r, ensure_ascii=False)[:6000])
            if any(isinstance(v, str) for _, v in r):
                L = t.splitlines()
                i = next((i for i, l in enumerate(L) if (len(re.findall(r"[1-4]Q\d\d", l)) >= 4 and re.search(r"P1L?\b", "\n".join(L[i:i + 14])) and "M14" in "\n".join(L[i:i + 30])) or "명목" in l), 0)
                print("\n".join(l[:240] for l in L[max(0, i - 3):i + 50]))
    print("끝 %.0f초" % (time.time() - t0))


if __name__ == "__main__":
    scan(*sys.argv[2:4])
