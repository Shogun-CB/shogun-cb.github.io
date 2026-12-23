"""디램 캐파 갱신. GitHub Actions(.github/workflows/tech-dram.yml)가 돌린다.

하나증권·DS투자증권 홈페이지에 공개된 반도체 보고서를 살펴 디램 캐파 표가 새로 실렸는지 확인한다.
사용: python3 dram.py scan 2024-01-01   지난 보고서에서 표가 실린 것을 찾아 보여 주기만 한다
"""
import datetime, html, http.cookiejar, os, re, subprocess, sys, tempfile, time, urllib.parse, urllib.request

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
        if not k or "-".join(d.groups() if d else ("9999",)) < since:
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


def scan(since):
    for name, src in (("하나", hana), ("DS", ds)):
        print("=====", name)
        try:
            for d, t, f, u, ref in src(since):
                if d < since:
                    break
                if "eekly" in f:
                    continue
                try:
                    x = text(get(u, ref))
                except Exception as e:
                    print("-", d, t, f, "못 읽음", e)
                    continue
                L = x.splitlines()
                hit = [i for i, l in enumerate(L) if len(re.findall(r"[1-4]Q\d\d|20[23]\dF?\b", l)) >= 4 and re.search(r"P1L?|M14|CXMT|DRAM", "\n".join(L[max(0, i - 3):i + 12])) and re.search(r"CAPA|Capa|capa|천장|K/Month|Fab", "\n".join(L[max(0, i - 6):i + 4]))]
                print("*" if hit else "-", d, t, "|", f, len(L), hit[:12])
                last = -99
                for i in hit[:12]:
                    if re.search(r"P1L?\b|M14|CXMT", "\n".join(L[i:i + 14])) and i - last > 25:
                        print("\n".join(l[:230] for l in L[max(0, i - 4):i + 45]))
                        last = i
        except Exception as e:
            print("!!", name, repr(e))


if __name__ == "__main__":
    scan(sys.argv[2])
