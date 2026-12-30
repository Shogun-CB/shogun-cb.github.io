"""경영진 장내 매매(Form 4)를 ins/회사.json 에 달마다 모은다. 미국 증권거래위원회 공개 자료, 키 없음.
증권거래위원회가 서버를 막은 날(403)은 같은 신고서를 옮겨 싣는 오픈인사이더에서 받는다.
ins/us-XXX.json 이 있는 회사만 돈다. 새 회사는 {"cik": 숫자, "m": {}, "b": [], "f": {}} 만 넣어 두면 된다.
P(장내 매수)·S(장내 매도)만 센다. 옵션 행사·보상·세금 원천은 뺀다. f 는 이미 읽은 신고서라 다시 안 받는다."""
import gzip
import hashlib
import html
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
UA = {"User-Agent": "Keychart Samurai parkcb96@naver.com", "Accept-Encoding": "gzip, deflate"}      # 증권거래위원회가 안내한 형식


def get(u):
    time.sleep(.13)
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20) as r:
            b = r.read()
            return gzip.decompress(b) if r.headers.get("Content-Encoding") == "gzip" else b
    except urllib.error.HTTPError as e:
        b = e.read()
        b = gzip.decompress(b) if e.headers.get("Content-Encoding") == "gzip" else b
        raise RuntimeError(f"{e.code} {re.sub(r'(?s)<(style|script).*?</[a-z]+>|<[^>]+>|[^ -~]+', ' ', b.decode('utf-8', 'ignore'))}") from None


def form4(x):
    """[[P/S, 주식 수, 가격]], 계획 매매인가"""
    r, v = ET.fromstring(x), lambda t, p: (t.findtext(p + "/value") or t.findtext(p) or "").strip()
    L = []
    for t in r.iter("nonDerivativeTransaction"):
        c = v(t, "transactionCoding/transactionCode")
        n, p = v(t, "transactionAmounts/transactionShares"), v(t, "transactionAmounts/transactionPricePerShare")
        if c in "PS" and c and n and p and float(p):
            L.append([c, v(t, "transactionDate"), float(n), float(p)])
    plan = v(r, "aff10b5One") in ("1", "true") or b"10b5-1" in x
    return L, plan


FUND = re.compile(r"TPG|Access Industries|Silver Lake|SL SPV|SLTA|Partners Group|Green LTF|KL Pattern|General Atlantic|KKR|Lilly Endowment|Volkswagen|Fund|Capital|Ventures|L\.?P\b|LLC", re.I)


def oi_rows(ts, a, b):
    """오픈인사이더(증권거래위원회 신고서를 그대로 옮겨 싣는 공개 사이트)에서 [신고일, 거래일, 종목, 이름, 직함, P/S, 가격, 주식 수, 금액]"""
    q = urllib.parse.urlencode({"s": " ".join(ts), "fd": -1, "fdr": f"{a:%m/%d/%Y} - {b:%m/%d/%Y}", "xp": 1, "xs": 1, "cnt": 1000, "page": 1})
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request("http://openinsider.com/screener?" + q, headers={"User-Agent": UA["User-Agent"]}), timeout=60) as r:
                h = r.read().decode("utf-8", "ignore")
            break
        except Exception as e:
            if i == 2:
                raise
            print("다시 받음", repr(e)[:100])
            time.sleep(10)
    t = re.search(r'(?s)<table[^>]*class="tinytable".*?</table>', h)
    if not t:
        raise RuntimeError("표가 없음 " + " ".join(re.sub(r"<[^>]+>", " ", h).split())[:200])
    tx = lambda x: " ".join(html.unescape(re.sub(r"""<(?:"[^"]*"|'[^']*'|[^>"'])*>""", "", x)).split())      # 종목 칸은 태그 속성 안에 또 태그가 들어 있다
    H, R = [tx(x) for x in re.findall(r"(?s)<th[^>]*>(.*?)</th>", t[0])], []
    ix = {n: H.index(n) for n in ("X", "Filing Date", "Trade Date", "Ticker", "Insider Name", "Title", "Trade Type", "Price", "Qty", "Value")}
    num = lambda x: abs(float(re.sub(r"[^\d.]", "", x) or 0))
    for tr in re.findall(r"(?s)<tr[^>]*>(.*?)</tr>", t[0]):
        c = [tx(x) for x in re.findall(r"(?s)<td[^>]*>(.*?)</td>", tr)]
        if len(c) < len(H) - 4 or not re.match(r"20\d\d-", c[ix["Filing Date"]]) or "A" in c[ix["X"]]:      # 고쳐 낸 신고서는 두 번 세지 않는다
            continue
        g = lambda n: c[ix[n]]
        if g("Trade Type")[:1] in "PS":
            R.append([g("Filing Date")[:10], g("Trade Date"), g("Ticker"), g("Insider Name"), g("Title"), g("Trade Type")[0], num(g("Price")), num(g("Qty")), num(g("Value"))])
    if len(R) >= 1000:
        raise RuntimeError("1000줄을 넘어 잘림")
    return R


def quick(R=[]):
    """회사를 올릴 때(push)는 비어 있는 새 회사만 받는다. 전부 새로 받는 일은 하루 두 번 정해진 시간에 한다. 이 파일을 고쳤을 때는 올릴 때도 전부 돈다"""
    if not R:
        p, h = HERE / "data/ran-insup.txt", hashlib.sha1(Path(__file__).read_bytes()).hexdigest()
        R.append(os.environ.get("GITHUB_EVENT_NAME") == "push" and p.exists() and p.read_text() == h)
        p.write_text(h)
    return R[0]


def oi_main():
    """증권거래위원회가 막힌 날. 이번 달과 지난달을 새로 셈하고, 비어 있는 새 회사는 1년 치를 채운다"""
    T, J = date.today(), {}
    for p in sorted((HERE / "ins").glob("us-*.json")):
        J[p.stem[3:]] = json.loads(p.read_text(encoding="utf-8"))
    p0 = (T.replace(day=1) - timedelta(days=1)).replace(day=1)
    y0 = (T.replace(day=1) - timedelta(days=334)).replace(day=1)
    new, old = [t for t in J if not J[t]["m"]], [t for t in J if J[t]["m"]]
    if quick():
        old = []
        new = [t for t in new if not J[t].get("d")]            # 한 번 물어본 회사는 정해진 시간에만
    jobs = [(old[i:i + 30], p0) for i in range(0, len(old), 30)] + [([t], y0) for t in new]
    for ts, a in jobs:
        time.sleep(3)
        try:
            R = oi_rows(ts, a, T)
        except Exception as e:
            print("오픈인사이더 못 받음", ts[:3], repr(e)[:300])
            continue
        G, dup, ex = {t: [{}, {}] for t in ts}, set(), set()
        for fd, td, t, nm, ro, k, pr, q, v in R:
            if t not in G or (t, td, k, pr, q) in dup:           # 같은 거래를 여러 사람이 함께 신고한 것은 한 번만
                continue
            dup.add((t, td, k, pr, q))
            if t != "ANET" and (("10%" in ro and not re.search(r"Dir|CEO|CFO|COO|CTO|Pres|Chair|Officer|VP|GC|Founder", ro)) or FUND.search(nm)):
                ex.add(t)
                continue
            m = G[t][0].setdefault(fd[:7], [0, 0])
            m[k == "S"] += v / 1e6
            if k == "P":
                G[t][1][fd] = G[t][1].get(fd, 0) + v / 1e6
        if R and not any(M for M, _ in G.values()) and not ex:
            print("종목 이름을 못 읽음", ts[:3], R[0])
            continue
        for t in ts:
            j, (M, B) = J[t], G[t]
            for k, v in M.items():
                o = j["m"].get(k, [0, 0])
                n = [round(max(x, y), 2) for x, y in zip(v, o)]          # 늦게 실리는 신고서가 있어, 이미 센 것보다 줄이지 않는다
                if any(x and abs(x - y) > .05 * x + .05 for x, y in zip(o, v)):
                    print("다름", t, k, "전", o, "새로", [round(x, 2) for x in v])
                if any(n):
                    j["m"][k] = n
            j["m"] = {k: j["m"][k] for k in sorted(j["m"]) if k >= f"{y0:%Y-%m}"}
            b = {d: v for d, v in j.get("b", []) if d >= y0.isoformat()}
            b.update({d: round(v, 2) for d, v in B.items() if round(v, 2)})
            j["b"] = [[d, b[d]] for d in sorted(b)]
            j["d"], j["src"] = T.isoformat(), "SEC, 오픈인사이더"
            if "pl" in j and j.setdefault("pd", T.isoformat()) < (T - timedelta(days=60)).isoformat():       # 계획 매도 비중은 여기서 못 받으니 오래되면 뺀다
                j.pop("pl"), j.pop("pd")
            if t in ex and t in new:
                j["nt"] = "10% 이상 대주주와 투자사 제외"
            j.pop("err", None)
            (HERE / "ins" / f"us-{t}.json").write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print("오픈인사이더", ts[0], "~", ts[-1], len(R), "줄")


def main():
    lo = (date.today().replace(day=1) - timedelta(days=370)).isoformat()
    for p in sorted((HERE / "ins").glob("us-*.json")):
        j, bad = json.loads(p.read_text(encoding="utf-8")), 0
        if quick() and (j["m"] or j.get("d")):
            continue
        try:
            r = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(j['cik']):010d}.json"))["filings"]["recent"]
        except Exception as e:
            try:
                ip = urllib.request.urlopen("https://api.ipify.org", timeout=10).read().decode()       # 문의할 때 필요한 서버 주소
            except Exception:
                ip = "?"
            j["err"] = f"{ip} {date.today()} {type(e).__name__} {' '.join(str(e).split())[:1500]}"      # 왜 못 받았는지 남김. 화면에는 안 나옴
            print("못 받음", p.name, j["err"])
            if "403" in j["err"]:                 # 막힌 날은 한 번만 물어보고 멈춘다. 오픈인사이더에서 대신 받는다
                return oi_main()
            continue
        j.pop("err", None)
        j.pop("nt", None)
        j.pop("src", None)
        j.pop("pd", None)
        F = {a: x for a, x in j.get("f", {}).items() if x[0] >= lo}
        for a, k, d, doc in zip(r["accessionNumber"], r["form"], r["filingDate"], r["primaryDocument"]):
            if k != "4" or d < lo or a in F:
                continue
            try:
                L, plan = form4(get(f"https://www.sec.gov/Archives/edgar/data/{int(j['cik'])}/{a.replace('-', '')}/{doc.split('/')[-1]}"))
                F[a] = [d, round(sum(n * q for c, _, n, q in L if c == "P") / 1e6, 4), round(sum(n * q for c, _, n, q in L if c == "S") / 1e6, 4), int(plan), re.sub(r"\W", "", str(L))[:80] if L else ""]
            except Exception as e:
                bad += 1
                print("못 읽음", p.name, a, repr(e)[:100])
        if bad > 2 or (r["filingDate"] and min(r["filingDate"]) > lo and len(r["form"]) >= 1000):
            print("덜 받아서 그대로 둠", p.name, bad)
            j["f"] = F
            p.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
            continue
        M, B, seen, sp, sa = {}, {}, set(), 0, 0
        for a, (d, b, s, plan, sig) in sorted(F.items()):
            if not (b or s) or (sig in seen):          # 같은 거래를 여러 사람이 함께 신고한 것은 한 번만
                continue
            seen.add(sig)
            m = M.setdefault(d[:7], [0, 0])
            m[0] += b
            m[1] += s
            sa += s
            sp += s * plan
            if b:
                B[d] = B.get(d, 0) + b
        j.update(d=date.today().isoformat(), f=F, m={k: [round(x, 2) for x in M[k]] for k in sorted(M)}, b=[[d, round(v, 2)] for d, v in sorted(B.items())])
        if sa:
            j["pl"] = round(sp / sa * 100)
        p.write_text(json.dumps(j, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(p.name, len(F), "건", {k: v for k, v in list(j["m"].items())[-3:]}, j.get("pl"))


main()
