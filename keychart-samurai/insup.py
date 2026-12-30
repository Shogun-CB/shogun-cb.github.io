"""경영진 장내 매매(Form 4)를 ins/회사.json 에 달마다 모은다. 미국 증권거래위원회 공개 자료, 키 없음.
ins/us-XXX.json 이 있는 회사만 돈다. 새 회사는 {"cik": 숫자, "m": {}, "b": [], "f": {}} 만 넣어 두면 된다.
P(장내 매수)·S(장내 매도)만 센다. 옵션 행사·보상·세금 원천은 뺀다. f 는 이미 읽은 신고서라 다시 안 받는다."""
import gzip
import json
import re
import time
import urllib.error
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


def main():
    lo = (date.today().replace(day=1) - timedelta(days=370)).isoformat()
    for p in sorted((HERE / "ins").glob("us-*.json")):
        j, bad = json.loads(p.read_text(encoding="utf-8")), 0
        try:
            r = json.loads(get(f"https://data.sec.gov/submissions/CIK{int(j['cik']):010d}.json"))["filings"]["recent"]
        except Exception as e:
            try:
                ip = urllib.request.urlopen("https://api.ipify.org", timeout=10).read().decode()       # 문의할 때 필요한 서버 주소
            except Exception:
                ip = "?"
            j["err"] = f"{ip} {date.today()} {type(e).__name__} {' '.join(str(e).split())[:1500]}"      # 왜 못 받았는지 남김. 화면에는 안 나옴
            print("못 받음", p.name, j["err"])
            if "403" in j["err"]:                 # 막힌 날은 한 번만 물어보고 멈춘다. 옛 숫자는 그대로 둔다
                break
            continue
        j.pop("err", None)
        j.pop("nt", None)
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
