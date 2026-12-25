"""Guru Samurai 옛 분기(1Q18 앞). 한 번만 받으면 되는 자료라서 날마다 도는 update.py 와 나눠 둔다.

13F-HR 을 1999년 무렵 것까지 읽어 old/<펀드>.json 에 담는다. 펀드 화면 맨 위 비중 차트에만 쓰고, 수익률·보유 기간·종목 화면에는 섞지 않는다.
2013년 앞의 신고서는 표가 글자로만 되어 있다. 줄마다 CUSIP 뒤의 두 숫자(금액, 주식 수)를 읽고, 합계가 표지에 적힌 합계와 5% 안에서 맞는 분기만 쓴다. 안 맞으면 비워 둔다.
자산의 0.1%가 안 되는 종목은 버리고 합계(t)만 남긴다.
사용: python3 guru-samurai/old.py [펀드 …]   (없으면 old/ 에 아직 없는 펀드만). 화면 자료는 그 뒤에 update.py page 로 다시 만든다
"""
import concurrent.futures, io, json, os, re, statistics, sys, zipfile
import update as u

END, u.START = u.START, "1998-12-31"
# 같은 사람이 전에 쓰던 신고 번호
WAS = {"duquesne": [1008925], "appaloosa": [1006438], "dalal": [1173334], "thiel": [1282816]}
CUS = re.compile(r"(?<![\w.,$])([0-9A-Z]{3}[0-9]{2}[0-9A-Z])[ -]{0,2}([0-9A-Z]{2})[ -]{0,2}([0-9A-Z])?(?![\w])|(?<![\w.,$])([0-9][0-9A-Z]{6,8})(?!\w)")
NUM = r"\$?\s*(\d[\d,]*(?:\.\d+)?)"
num = lambda s: float(s.replace(",", "") or 0)


def digit(c):
    """CUSIP 앞 여덟 자리로 셈한 마지막 자리"""
    t = 0
    for i, x in enumerate(c):
        v = int(x) if x.isdigit() else ord(x) - 55 if x.isalpha() else 36
        v *= 1 + i % 2; t += v // 10 + v % 10
    return str(-t % 10)


def cusip(s):
    """빠진 0이나 마지막 자리를 채운다. 맞는 번호가 안 되면 빈칸"""
    s = s.upper()
    if len(s) == 9 and digit(s[:8]) == s[8]: return s
    if len(s) == 9 and digit(s[:8].replace("O", "0")) == s[8].replace("O", "0"): return s.replace("O", "0")
    if len(s) < 9 and digit(s.zfill(9)[:8]) == s[-1]: return s.zfill(9)
    if len(s) == 8: return s + digit(s)
    return s if len(s) == 9 else ""


def rows(t):
    """[(CUSIP, 이름, 앞 숫자, 뒤 숫자, 옵션)]"""
    out, c, name, above = [], "", "", ""
    for ln in t.splitlines():
        ln = ln.replace("\t", "    ").upper(); hit = None
        if re.search(r"\b(GRAND )?TOTALS?\b[ :$]*[\d,]{4,}", ln): c = ""; continue
        for m in CUS.finditer(ln):
            k = cusip("".join(x for x in m.groups() if x)); p = re.match(r"\s*" + NUM + r"\s+" + NUM, ln[m.end():].replace("|", " "))
            if k and p: hit = (m, k, p); break
        if hit:                                           # 금액 앞에 주가를 따로 적은 신고서(바이킹 2Q10)
            x = re.match(r"\s*" + NUM + r"\s+" + NUM + r"\s+" + NUM, ln[hit[0].end():].replace("|", " "))
            if x and "." in x[1] and num(x[2]) and abs(num(x[1]) * num(x[3]) / num(x[2]) / 1000 - 1) < .03:
                hit = (hit[0], hit[1], re.match(r"\s*[\d,.]+\s+" + NUM + r"\s+" + NUM, ln[hit[0].end():].replace("|", " ")))
        if not hit:                                       # 금액과 주식 수가 붙은 줄은 끝에 다시 적힌 주식 수로 가른다
            m = re.search(r"([0-9A-Z]{9})\s+(\d{9,})\s.*?(\d{4,})\s*$", ln)
            if m and digit(m[1][:8]) == m[1][8] and m[2].endswith(m[3]) and len(m[2]) > len(m[3]):
                p = re.match("(%s)(%s)" % (m[2][:-len(m[3])], m[3]), m[2]); hit = (m, m[1], p)
        if not hit:                                       # 글자가 섞인 번호(인베스코 G491BT108)나 앞 칸과 붙은 번호
            m = re.search(r"([0-9A-Z*@#]{9})(?=\s+\$?\s*\d)", ln); p = m and re.match(r"\s*" + NUM + r"\s+" + NUM, ln[m.end():])
            if p and sum(x.isdigit() for x in m[1]) > 2 and digit(m[1][:8]) == m[1][8]: hit = (m, m[1], p)
        if hit:
            m, c, p = hit; name = re.split(r"\s{2,}|\s(?:COM(?:MON)?|CL A|SPONSORED|CLASS)\b", ln[:m.start()].strip())[0]
            if not name: name = re.split(r"\s{2,}", above.strip())[0]
            rest = ln[m.end() + p.end():]
        else:
            p = re.match(r"\s{12,}" + NUM + r"\s+" + NUM + r"(?=\s|$)", ln) if c else None
            if not p:
                if ln.strip(" -=_"): above = ln
                if re.match(r"\s*[A-Z]{3}", ln) and re.search(r"\d,\d{3}", ln): c = ""          # CUSIP 을 안 적은 다른 회사
                continue
            rest = ln[p.end():]
        o = re.search(r"\b(CALLS?|PUTS?)\b", rest[:60] + " " + ln[:hit[0].start()] if hit else rest[:60]); prn = re.search(r"\bPRN\b", rest[:25]) or hit and re.search(r"\b(NOTES?|BONDS?|DEBT|DBCV|CONV)\b|\d%", ln[:hit[0].start()])
        out.append((c, name, num(p[1]), num(p[2]), "o" if o else "p" if prn else ""))
    return out


LOOSE = []          # 합계가 아니라 줄 수로 받아들인 분기. 끝나고 눈으로 본다
# 한두 줄만 담은 정정본밖에 없는 분기는 버린다
BAD = {(1029160, "1998-12-31")}


def text(cik, acc, end):
    """글자로만 된 신고서. update.table 과 같은 꼴로 돌려준다"""
    t = u.get("https://www.sec.gov/Archives/edgar/data/%d/%s.txt" % (cik, acc)).decode("latin-1")
    t = re.sub(r"&nbsp;?", " ", t).replace("&amp;", "&").replace('"', " ")
    if re.search(r"<TR", t, re.I): t = re.sub(r"<[^>]+>", " ", re.sub(r"</TR>", "\n", re.sub(r"\s*\n\s*", " ", t), flags=re.I))
    kind = "NEW" if re.search(r"\[\s*X\s*\]\s*adds new", t, re.I) else ""
    m = re.search(r"Value\s+Total[^\d]{0,120}([\d,]+(?:\.\d+)?)", t, re.I); want = num(m[1]) if m else 0
    L = rows(t[m.end() if m and len(rows(t[m.end():])) else 0:])
    big = max((r[2] for r in L), default=0)
    if len(L) > 2 and abs(2 * big - sum(r[2] for r in L)) < .02 * big: L = [r for r in L if r[2] != big]          # 이름 없는 합계 줄
    for a, b in ((2, 3), (3, 2)):                         # 주식 수를 먼저 적는 곳도 있다
        s = sum(r[a] for r in L)
        if want and s and min(abs(s * k / want - 1) for k in (1, 1000, .001)) < .05: break
    else:
        if not L and (m and want == 0 or "OMITTED FROM THE PUBLIC FORM" in t.upper()): return {}, {}, kind
        n = sum(bool(re.search(r"(?<!\w)[0-9A-Z]{6}[ -]?[0-9A-Z]{2}[ -]?\d(?!\w)\D{0,30}\d[\d,]{3,}", ln)) for ln in t.upper().splitlines()); ok = sum(.3 < r[2] / r[3] < 3000 for r in L if r[3])
        cnt = re.search(r"Entry\s+Total[^\d]{0,120}(\d[\d,]*)", t, re.I); cnt = num(cnt[1]) if cnt else 0
        if (not m or cnt and .96 * cnt <= len(L) <= 1.1 * cnt) and len(L) > 2 and len(L) >= .95 * n and (ok > .9 * len(L) or sum(r[2] < r[3] for r in L) > .95 * len(L)): a, b = 2, 3; LOOSE.append((cik, end, want, round(sum(r[2] for r in L)), len(L)))          # 표지에 합계를 안 적었거나 잘못 적은 신고서(듀케인 04년까지, 아팔루사 02년)는 줄을 빠짐없이 읽었는지로 가린다
        else:
            raise RuntimeError("합계가 다름: 표지 %s, 읽은 것 %s, %d줄 가운데 %d" % (want, round(sum(r[2] for r in L)), n, len(L)))
    H, opt = {}, {}
    for r in L:
        if r[4] == "o": opt["옵션"] = opt.get("옵션", 0) + r[a]
        elif not r[4] and r[a] and r[b]: h = H.setdefault(r[0], [r[1], 0, 0]); h[1] += r[a]; h[2] += r[b]
    px = [h[1] / h[2] for h in H.values()]; k = 1000 if not px or statistics.median(px) < .5 else 1
    for h in H.values(): h[1] *= k
    return H, opt, kind


xml = u.table
def table(cik, acc, end):
    if end >= "2013-03-31":
        try: return xml(cik, acc, end)
        except RuntimeError as e:
            if "보유표가 없음" not in str(e): raise
    return text(cik, acc, end)
u.table = table


def one(cik, fs, end):
    """한 분기에 낸 것을 합친다. 옛 정정 신고는 빠졌던 몇 줄만 더 내면서 표시를 안 한 것이 있어서, 앞 것의 절반도 안 되면 더한 것으로 본다"""
    H, err = {}, None
    for day, form, acc in fs:
        try: h, _, kind = u.table(cik, acc, end)
        except Exception as e: err = e; continue
        if form.endswith("/A") and H and ("NEW" in kind or sum(e[1] for e in h.values()) < .5 * sum(e[1] for e in H.values())):
            for c, (n, v, s) in h.items():
                if c in H and abs(H[c][2] - s) < 1: continue
                e = H.setdefault(c, [n, 0, 0]); e[1] += v; e[2] += s
        elif h: H = h
    if err and not H: raise err
    return H


def fund(F):
    per, out, bad = {}, {}, []
    for cik in F[5] + WAS.get(F[0], []):
        for form, day, end, acc, doc in u.filings(cik)[1]:
            if form in ("13F-HR", "13F-HR/A") and u.START <= (end or "") < END and acc not in u.WRONG:
                y, m = end[:4], (int(end[5:7]) + 2) // 3; per.setdefault(y + ("-03-31", "-06-30", "-09-30", "-12-31")[m - 1], {}).setdefault(cik, []).append((day, form, acc))
    for q, by in sorted(per.items()):
        H = {}
        try:
            for cik, fs in by.items():
                h = one(cik, sorted(fs, key=lambda e: (e[0], e[1])), q); s, b = sorted((h, H), key=len)
                if s and 2 * sum(c in b and abs(b[c][2] - s[c][2]) < 1 for c in s) >= len(s): H = b; continue
                for c, (n, v, x) in h.items(): e = H.setdefault(c, [n, 0, 0]); e[1] += v; e[2] += x
        except Exception as e: bad.append("%s %s" % (u.qn(q), e)); continue
        tot = 0 if any((c, q) in BAD for c in by) else sum(h[1] for h in H.values())
        if tot > 0: out[q] = {"t": round(tot / 1e6, 1), "h": {c: [n[:40], round(v / 1e6, 2), round(s)] for c, (n, v, s) in sorted(H.items()) if v >= .001 * tot and s > 0}}
    os.makedirs(os.path.join(u.HERE, "old"), exist_ok=True); u.save("old/%s.json" % F[0], out)
    print(F[1], len(out), "분기", min(out, default=""), "못 쓴 분기", len(bad), *bad, sep=" | ", flush=True)


def names():
    """old/~.json {CUSIP: 종목 코드}. 자산의 1%를 넘긴 적 있는 것만. 없어진 회사가 쓰던 코드를 지금 다른 회사가 쓰는 일이 많아서,
    회사 번호(CUSIP 앞 여섯 자리)가 지금 것과 같거나 회사 이름이 SEC 목록과 맞을 때만 코드를 붙인다. 아니면 CUSIP 그대로 둔다.
    손으로 고른 것은 old/ko.json 에 적는다. {CUSIP: 한글 이름} 이고, 지금도 있는 회사의 옛 번호면 이름 대신 =코드 를 적는다"""
    W, N = set(), {}
    for F in u.FUNDS:
        for r in u.load("old/%s.json" % F[0], {}).values():
            for c, (n, v, _) in r["h"].items():
                if v >= .01 * r["t"]: W.add(c); N[c] = n
    M = u.load("cusip.json", {}); M.pop("~", None); T = {c: M[c] for c in W if M.get(c)}; left = W - set(T); L = u.fails(); FT = {}
    for f in sorted(L, reverse=True):                     # 결제 불이행 파일은 2004년부터 있다. 분기에 하나씩 새것부터
        if not left: break
        if not (f[4:6] in ("03", "06", "09", "12") and f[-1] == "b"): continue
        z = zipfile.ZipFile(io.BytesIO(u.get(L[f])))
        for ln in z.read(z.namelist()[0]).decode("latin-1").splitlines()[1:]:
            p = ln.split("|")
            if len(p) > 4 and p[1] in left: FT[p[1]] = p[2].strip(); left.discard(p[1])
    six = {(c[:6], t) for c, t in M.items() if t}; J = json.loads(u.get("https://www.sec.gov/files/company_tickers.json")).values(); title = {}
    for e in J: title.setdefault(e["ticker"].replace("-", ""), e["title"])
    key = lambda n: [w for w in re.sub(r"[^A-Z0-9 ]", " ", u.nice(n).upper()).split() if len(w) > 1]
    for c, t in FT.items():
        a, b = key(N[c]), key(title.get(t, ""))
        if t and ((c[:6], t) in six or a and b and (a[0][:5] == b[0][:5] and (len(a[0]) > 4 or a[:2] == b[:2]))): T[c] = t
    T = {c: t for c, t in T.items() if c not in u.load("old/ko.json", {})}
    u.save("old/~.json", dict(sorted(T.items()))); print("종목", len(W), "코드를 붙인 것", len(T), flush=True)


def main(ids):
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        list(ex.map(fund, [F for F in u.FUNDS if F[5] and (F[0] in ids if ids else not os.path.exists(os.path.join(u.HERE, "old/%s.json" % F[0])))]))
    for e in sorted(LOOSE): print("줄 수로 받아들임", *e)
    names()


if __name__ == "__main__":
    main(sys.argv[1:])
