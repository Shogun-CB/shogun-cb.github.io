"""디램 캐파 갱신. GitHub Actions(.github/workflows/tech-dram.yml)가 돌린다.

하나증권·DS투자증권 홈페이지에 공개된 반도체 보고서를 살펴 디램 캐파 표가 새로 실렸으면 dram.json 에 넣는다.
  하나증권   회사·공장별 분기 표(트렌드포스 자료) → q co fab world fc, HBM 그림 → hx hbm big3
  DS투자증권  4사 연말 캐파 표 → yr year 의 전망 해
표의 앞뒤가 안 맞거나(공장 합≠합계) 지금 값과 너무 다르면 넣지 않고 실패로 남긴다. 추측해서 채우지 않는다.
사용: python3 dram.py            최근 21일 보고서 확인
      python3 dram.py update 40  최근 40일 보고서 확인
      python3 dram.py show 3800 명목   DS투자증권 글 하나에서 그 말이 든 곳을 보여 주기(글 번호는 주소의 wr_id)
      python3 dram.py scan hana 2024-01-01   지난 보고서에서 표가 실린 것을 찾아 보여 주기만 한다
"""
import datetime, html, http.cookiejar, json, os, re, subprocess, sys, tempfile, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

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
    """반도체 담당 연구원의 보고서. 한 쪽에 산업·기업 목록이 섞여 있어 날짜순이 아니다"""
    seen = set()
    for n in range(1, 60):
        u = HANA + "list.cmd?" + urllib.parse.urlencode(dict(pid=3, cid=1, srchTitle="USERNAME", srchWord="김록호", startDate="1900-01-01", endDate="9999-12-31", curPage=n))
        new = 0
        for it in re.split(r"<h3", page(u))[1:]:
            d = re.search(r"(20\d\d)\.(\d\d)\.(\d\d)", it)
            f = re.search(r'href="([^"]*download\.cmd[^"]*)"[^>]*>(.*?)</a>', it, re.S)
            if not d or not f:
                continue
            day, link = "-".join(d.groups()), urllib.parse.urljoin(HANA, html.unescape(f[1]))
            if day < since or link in seen:
                continue
            seen.add(link)
            new += 1
            t = re.sub(r"<[^>]+>|\s+", " ", it.split("</h3>")[0].split(">", 1)[1])
            yield day, re.sub(r"\s+", " ", html.unescape(t)).strip(), re.sub(r"<[^>]+>|\s+", "", f[2]), link, u
        if not new:
            return


def ds(since):
    """제목에 반도체가 든 보고서. 파일 주소는 글을 열어야 나와서 여기서는 비워 둔다"""
    for n in range(1, 12):
        u = DS + "&" + urllib.parse.urlencode(dict(sfl="wr_subject", stx="반도체", page=n))
        rows = re.findall(r'<a href="([^"]*wr_id=\d+[^"]*)"[^>]*>(.*?)</a>.*?(20\d\d-\d\d-\d\d)', page(u), re.S)
        for a, t, d in rows:
            if d < since:
                return
            i = re.search(r"wr_id=(\d+)", a)[1]
            yield d, re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(t))).strip(), "", None, DS + "&wr_id=" + i
        if not rows:
            return


def pdf(x):
    """목록의 한 줄 → 보고서 글자"""
    if x[3]:
        return text(get(x[3], x[4]))
    f = [html.unescape(a) for a in re.findall(r'href=["\']([^"\']*download\.php[^"\']*)', page(x[4]))]
    if not f:
        raise RuntimeError("첨부파일을 못 찾음")
    return text(get(urllib.parse.urljoin(x[4], f[0]), x[4]))


# ---------- 표 읽기 ----------
CO = ["삼성전자", "SK하이닉스", "마이크론", "창신메모리"]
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
        co, fab, world, blk, lone = {}, {}, None, [], ""
        for l2 in L[i + 1:i + 70]:
            name, v = row(l2, cols)
            if re.search(r"글로벌|Global|Worldwide", name) and v and v[0]:
                world = v[:n]
                break
            if v is None:
                if re.match(r"\s*자료\s*:", l2):
                    break
                lone = name or lone
                continue
            # 이름이 두 줄로 나뉘면(Dominion / Fab2) 숫자 줄에는 이름이 없다
            name, lone = name or lone, ""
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
        # 창신메모리나 세계 합계 줄이 없는 표도 있다. 그때는 그 줄만 예전 값을 둔다
        if any(c not in co for c in CO[:3]) or (world and None in world):
            raise RuntimeError("표를 끝까지 못 읽음: 회사 %s, 세계 %s" % (list(co), world))
        if world and any(sum(co[c][j] for c in co) > world[j] for j in range(n)):
            raise RuntimeError("회사 합이 세계 합계보다 큼")
        return dict(q=q, fc=fc, co=co, fab=fab, world=world)
    return None


def hbm(txt):
    """하나증권 '주요 DRAM 3사의 HBM CAPA' 막대그림. 해마다 막대 셋이 범례 순서로 선다. 못 읽으면 None(예전 값을 그대로 둔다)."""
    names = {"삼성전자": r"삼성전자|Samsung", "SK하이닉스": r"SK\s?하이닉스|SK\s?[Hh]ynix", "마이크론": r"Micron|마이크론"}
    for m in re.finditer(r"도표\s*\d+\.[^\n]*HBM CAPA[^\n]*(.*?)자료\s*:", txt, re.S):
        L = m[1].splitlines()
        leg = next((l for l in L if all(re.search(p, l) for p in names.values())), None)
        k = next((i for i, l in enumerate(L) if len(re.findall(r"\b20\d\d[FE]?\b", l)) >= 3), None)
        if not leg or k is None:
            continue
        order = sorted(names, key=lambda n: re.search(names[n], leg).start())
        ys = [(x[1], (x.start() + x.end()) / 2) for x in re.finditer(r"\b(20\d\d)[FE]?\b", L[k])]
        gap = min(b[1] - a[1] for a, b in zip(ys, ys[1:]))
        got = {y: [] for y, _ in ys}
        for l in L[:k]:
            for x in re.finditer(r"(?<![\w.,])\d{1,3}(?![\w.,%])", l):
                y, c = min(ys, key=lambda t: abs(t[1] - (x.start() + x.end()) / 2))
                if abs(c - (x.start() + x.end()) / 2) < gap * .5:
                    got[y].append((x.start(), int(x.group())))
        if all(len(v) == 3 for v in got.values()):
            return {y: dict(zip(order, [n for _, n in sorted(v)])) for y, v in got.items()}
    return None


DSN = [("삼성전자", "삼성"), ("SK하이닉스", "하이닉스"), ("마이크론", "Micron|마이크론"), ("창신메모리", "CXMT|창신")]


def years(txt):
    """DS투자증권 연말 캐파. 회사별 'OO DRAM Wafer CAPA 추정 (연말 기준)' 표 넷의 Total, 없으면 'DRAM 4사 명목 Wafer CAPA' 표."""
    L = txt.splitlines()

    def head(i):
        return list(re.finditer(r"\b(20\d\d)\s?(F|E)?(?!\w)", L[i]))
    mid = lambda h: [(x.start() + x.end()) / 2 for x in h]
    out, ys, three, tot = {}, None, None, None
    for i, l in enumerate(L):
        h = head(i)
        if len(h) < 4:
            continue
        y, cols, up = [x[1] for x in h], mid(h), " ".join(L[max(0, i - 3):i])
        one = re.findall(r"(\S+)\s+DRAM\s+Wafer\s+CAPA[^\n]*연말", up)
        who = one and next((k for k, p in DSN if re.search(p, one[-1])), None)
        if who and who not in out:
            for l2 in L[i + 1:i + 25]:
                name, v = row(l2, cols)
                if v and re.match(r"Total|합계", name):
                    if None in v or (ys and ys != y):
                        raise RuntimeError("%s 연말 표를 못 읽음: %s" % (who, v))
                    out[who], ys = v, y
                    break
        for l2 in L[i + 1:i + 5]:
            name, v = row(l2, cols)
            if v and None not in v and re.search(r"3\s*사.*명목", name):
                three = (y, v)
    if len(out) == 4 and three and three[0] == ys:
        if any(abs(sum(out[c][j] for c in CO[:3]) - x) > 6 for j, x in enumerate(three[1])):
            raise RuntimeError("3사 합이 보고서의 3사 합산과 다름")
        return dict(y=ys, v=out)
    for i, l in enumerate(L):
        h = head(i)
        if len(h) < 4 or not re.search(r"4\s*사\s*명목", " ".join(L[max(0, i - 4):i + 1])) or "CXMT" not in " ".join(L[i:i + 8]):
            continue
        out, tot, cols = {}, None, mid(h)
        for l2 in L[i + 1:i + 12]:
            name, v = row(l2, cols)
            who = next((k for k, p in DSN if re.search(p, name)), None)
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
    if out:
        # 한 회사만 다룬 보고서일 수 있어 실패로 보지 않는다
        print("::warning::연말 표가 일부 회사만 있음: %s" % list(out))
    return None


# ---------- dram.json 에 넣기 ----------
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "dram.json")


def qn(q):
    return int(q[2:]) * 4 + int(q[0])


def num(v):
    return None if v is None else int(v) if v == int(v) else v


def near(name, old, new, lim):
    """이미 있는 값과 lim 넘게 다르면 표를 잘못 읽었거나 기준이 바뀐 것이다"""
    if old and new and abs(new / old - 1) > lim:
        raise RuntimeError("%s 값이 너무 다름: %s → %s" % (name, old, new))


def put_fabs(d, t):
    q = d["q"]
    for x in t["q"]:
        if qn(x) == qn(q[-1]) + 1:
            q.append(x)
            for v in [*d["co"].values(), d["world"], *(f for c in d["fab"].values() for f in c.values())]:
                v.append(None)
    if any(x not in q for x in t["q"]):
        raise RuntimeError("분기가 이어지지 않음: %s" % t["q"])
    ix = [q.index(x) for x in t["q"]]
    for c in t["co"]:
        for j, i in enumerate(ix):
            near(c + " " + q[i], d["co"][c][i], t["co"][c][j], .3 if t["fc"] and qn(q[i]) >= qn(t["fc"]) else .12)
        for j, i in enumerate(ix):
            d["co"][c][i] = num(t["co"][c][j])
        for k in {*d["fab"][c], *t["fab"][c]}:
            old = d["fab"][c].setdefault(k, [None] * len(q))
            for j, i in enumerate(ix):
                old[i] = num(t["fab"][c].get(k, [0] * len(ix))[j]) or None
    for j, i in enumerate(ix if t["world"] else []):
        d["world"][i] = num(t["world"][j])
    if t["fc"]:
        d["fc"] = t["fc"]
    # 끝난 해의 연말 값은 분기 표의 4분기로 바꾼다
    f = qn(d["fc"])
    for i, y in enumerate(d["yr"]):
        x = "4Q" + y[2:]
        if x in q and qn(x) < f:
            for c in CO:
                d["year"][c][i] = d["co"][c][q.index(x)]
    d["yfc"] = "20" + d["fc"][2:]


def put_hbm(d, t):
    for a in t:
        if a in d["hx"]:
            i = d["hx"].index(a)
            for c, v in t[a].items():
                if abs(d["hbm"][c][i] - v) > max(25, v * .35):
                    return False
        elif int(a) > int(d["hx"][-1]) + 1:
            return False
    for a in sorted(t):
        if a < d["hx"][0]:
            continue
        if a not in d["hx"]:
            d["hx"].append(a)
            d["big3"].append(None)
            for c in d["hbm"]:
                d["hbm"][c].append(None)
        for c, v in t[a].items():
            d["hbm"][c][d["hx"].index(a)] = v
    return True


def big3(d, qs):
    for i, a in enumerate(d["hx"]):
        if "4Q" + a[2:] in qs or d["big3"][i] is None:
            d["big3"][i] = sum(d["co"][c][d["q"].index("4Q" + a[2:])] for c in CO[:3])


def put_years(d, t, rep):
    end = int(rep[:4]) + 4
    for j, a in enumerate(t["y"]):
        if int(a) > end or int(a) < int(d["yfc"]):
            continue
        if a not in d["yr"]:
            if int(a) != int(d["yr"][-1]) + 1:
                raise RuntimeError("해가 이어지지 않음: %s" % t["y"])
            d["yr"].append(a)
            for c in CO:
                d["year"][c].append(None)
        i = d["yr"].index(a)
        for c in CO:
            near(c + " " + a, d["year"][c][i], t["v"][c][j], .35)
            d["year"][c][i] = num(t["v"][c][j])


def dump(d):
    def rows(o, ind=1):
        if isinstance(o, dict) and any(isinstance(v, (dict, list)) for v in o.values()):
            p = " " * ind
            return "{\n" + ",\n".join(p + json.dumps(k, ensure_ascii=False) + ":" + rows(v, ind + 1) for k, v in o.items()) + "\n" + " " * (ind - 1) + "}"
        return json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    return rows(d) + "\n"


def apply(d, who, x, t):
    """보고서 하나를 넣는다. 넣은 것이 있으면 True"""
    day, title, _, _, ref = x[:5]
    if day <= d["rep"][who]:
        return False
    if who == "hana":
        f = fabs(t)
        if not f:
            return False
        f["fc"] = f["fc"] or "%dQ%s" % ((int(day[5:7]) + 2) // 3, day[2:4])
        put_fabs(d, f)
        b = hbm(t)
        ok = b and put_hbm(d, b)
        if not ok:
            print("::warning::HBM 그림은 못 읽어 예전 값을 둠")
        if all("4Q" + a[2:] in d["q"] for a in d["hx"]):
            big3(d, f["q"])
    else:
        f = years(t)
        if not f:
            return False
        put_years(d, f, day)
    d["rep"][who] = day
    d["asof"] = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).strftime("%Y-%m-%d")
    nm = {"hana": "하나증권", "ds": "DS투자증권"}[who] + " %s년 %d월" % (day[2:4], int(day[5:7]))
    d["src"] = [[nm, x[3] if who == "hana" else ref]] + [s for s in d["src"] if s[0] != nm]
    print("넣음:", nm, title)
    return True


def update(days=21):
    d = json.load(open(DATA, encoding="utf-8"))
    since = (datetime.date.today() - datetime.timedelta(days=int(days))).isoformat()
    bad = []
    for who, src in (("hana", hana), ("ds", ds)):
        try:
            items = []
            for x in src(since):
                if x[0] < since:
                    break
                items.append(x)
            print(who, since, "부터", len(items), "건")
            if not items:
                raise RuntimeError("보고서 목록이 비어 있음")
            # 오래된 것부터 넣어야 마지막 보고서가 남는다
            items = [x for x in sorted(items, key=lambda x: x[0]) if x[0] > d["rep"][who] and (not x[2] or re.search(r"\.pdf", x[2], re.I))]
            with ThreadPoolExecutor(3) as ex:
                got = [ex.submit(pdf, x) for x in items]
            for x, g in zip(items, got):
                keep = json.dumps(d)
                try:
                    hit = apply(d, who, x, g.result())
                    print(" ", x[0], x[1], "→ 새 표" if hit else "→ 표 없음")
                except Exception as e:
                    d = json.loads(keep)
                    bad.append("%s %s %s: %s" % (who, x[0], x[1], e))
        except Exception as e:
            bad.append("%s: %s" % (who, e))
    s = dump(d)
    if s != open(DATA, encoding="utf-8").read():
        open(DATA, "w", encoding="utf-8").write(s)
        print("dram.json 바뀜")
    for b in bad:
        print("::error::디램 캐파 " + b)
    return bad


def scan(which, since):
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
            return x, pdf(x)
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
    if sys.argv[1:2] == ["scan"]:
        scan(*sys.argv[2:4])
    elif sys.argv[1:2] == ["show"]:
        L = pdf(("", "", "", None, DS + "&wr_id=" + sys.argv[2])).splitlines()
        for i, l in enumerate(L):
            if re.search(sys.argv[3], l):
                print("----", i, *(x[:200] for x in L[max(0, i - 4):i + 14]), sep="\n")
    elif update(*sys.argv[2:3]):
        sys.exit(1)
