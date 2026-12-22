"""실적 발표 즉시 반영. 회사가 미국 증권거래위원회에 올리는 보도자료(8-K 2.02)의 표를 바로 읽는다.

표에는 이번 분기 옆에 작년 같은 분기가 있다. 그 값이 우리가 가진 정식 공시 값과 맞는 줄·열만 쓴다.
맞는 곳이 없으면 넣지 않는다. 나중에 정식 분기보고서가 나오면 update.py 가 그 값으로 바꾼다.
사용: python3 live.py [몇 초 동안]   (없으면 한 번만, 기다리는 회사가 없으면 바로 끝남)
      python3 live.py check         (이미 가진 최근 분기를 보도자료에서 다시 읽어 맞는지 점검)
"""
import collections, datetime, json, re, subprocess, sys, time
import update as U
from pr_table import ascending, row_split, tables

CIK = {**{n: c for n, (c, _) in U.CAPEX.items()}, **U.CHIPS}
FY3 = {"마이크로소프트", "오라클"}      # 회계연도가 3분기에 시작
REV = (re.compile(r"revenue|net sales|^sales", re.I), re.compile(r"cost|expense|%|percent|growth|deferred|other", re.I))
OP = (re.compile(r"operating (income|profit|\(?loss)|(income|loss|\(loss\)) from operations", re.I),
      re.compile(r"margin|%|percent|non-?gaap|adjust|before|other", re.I))
CAP = (re.compile(r"(purchases?|additions?|acquisitions?).*property|capital expenditures", re.I),
       re.compile(r"proceeds|accrued|unpaid|included|non-?cash|net of|lease", re.I))


def shift(q, k):
    n = int(q[2:]) * 4 + int(q[0]) - 1 + k
    return "%dQ%02d" % (n % 4 + 1, n // 4)


def pick(tabs, rule, ref, known, tol=1.5, lo=.2, hi=8):
    """작년 값(ref, 백만 달러)과 맞는 열의 짝인 이번 값. 여러 표가 엇갈리면 None."""
    got = collections.Counter()
    for t in tabs:
        if any(sum(c.strip() in ("Q1", "Q2", "Q3", "Q4") for c in r) >= 4 for r in t[:4]):
            continue                       # 여러 분기 추이 표(오라클)는 12개월 합계가 섞여 있어 쓰지 않는다
        step = 1 if ascending(t) else -1
        for label, nums in map(row_split, t):
            if not rule[0].search(label) or rule[1].search(label):
                continue
            for sc in (1, 1e-3):
                if abs(ref) < 20:
                    continue
                for j, v in enumerate(nums):
                    if abs(abs(v) * sc - abs(ref)) > tol or (rule is not CAP and v * ref < 0):
                        continue
                    i = j + step
                    while 0 <= i < len(nums) and any(k and abs(abs(nums[i]) * sc - abs(k)) <= tol for k in known):
                        i += step
                    if 0 <= i < len(nums):
                        c = nums[i] * sc if rule is not CAP else abs(nums[i]) * sc
                        if rule is OP or lo < c / ref < hi:
                            got[round(c)] += 1
    if not got or (len(got) > 1 and got.most_common(2)[0][1] == got.most_common(2)[1][1]):
        return None
    return got.most_common(1)[0][0]


def at(d, key, n, q):
    T = d[key]
    return T["s"][n][T["x"].index(q)] if n in T["s"] and q in T["x"] else None


def read(d, n, q, txt):
    """보도자료 → {"rev": , "op": , "capex": } (읽힌 것만)"""
    tabs = [t for doc in re.findall(r"<DOCUMENT>\s*<TYPE>EX-99.*?</DOCUMENT>", txt, re.S) for t in tables(doc)]
    out = {}
    for key, rule in (("rev", REV), ("op", OP)):
        ref = at(d, key, n, shift(q, -4))
        if ref is not None:
            out[key] = pick(tabs, rule, ref, [at(d, key, n, shift(q, -k)) for k in (1, 2, 3)])
    if n in U.CAPEX:
        val = lambda k: at(d, "capex", n, shift(q, k))
        if val(-4):
            out["capex"] = pick(tabs, CAP, val(-4), [val(-1), val(-2), val(-3)])
            i = (int(q[0]) - (3 if n in FY3 else 1)) % 4      # 올해 들어 앞서 지난 분기 수
            past, prev = [val(-k) for k in range(1, i + 1)], [val(-4 - k) for k in range(i + 1)]
            if out["capex"] is None and i and None not in past + prev:      # 누계만 실은 회사
                y = pick(tabs, CAP, sum(prev), [], tol=3)
                if y is not None and y > sum(past):
                    out["capex"] = y - sum(past)
    if out.get("rev") and out.get("op") is not None and out["op"] >= out["rev"]:
        out["op"] = None
    return {k: v for k, v in out.items() if v is not None}


def due(d, today):
    """[(회사, 분기, 마감 예상일)] 발표가 아직 안 들어온 곳"""
    out = []
    for n in CIK:
        q = list(d["ends"][n])[-1]
        if all(at(d, k, n, shift(q, 1)) is not None for k in ("rev", "op", "capex") if n in d[k]["s"]):
            q = shift(q, 1)
        q = shift(q, 1)
        e = d["ends"][n].get(shift(q, -4))
        if e:
            e = datetime.date.fromisoformat(e) + datetime.timedelta(days=364)
            if e + datetime.timedelta(days=5) <= today:
                out.append((n, q, e))
    return out


def releases(cik):
    r = json.loads(U.get("https://data.sec.gov/submissions/CIK%010d.json" % cik))["filings"]["recent"]
    return [(r["filingDate"][i], r["accessionNumber"][i], r["acceptanceDateTime"][i])
            for i in range(len(r["form"])) if r["form"][i] == "8-K" and "2.02" in r["items"][i]]


def filing(cik, acc):
    return U.get("https://www.sec.gov/Archives/edgar/data/%d/%s/%s.txt" % (cik, acc.replace("-", ""), acc)).decode("utf-8", "replace")


def put(d, n, q, got):
    new = []
    for key, v in got.items():
        T = d[key]
        if at(d, key, n, q) is not None:
            continue
        while q not in T["x"]:
            T["x"].append(shift(T["x"][-1], 1))
            for s in T["s"].values(): s.append(None)
        T["s"][n][T["x"].index(q)] = v
        d.setdefault("live", []).append([key, n, q]); new.append(key)
    return new


def once(tried):
    d = json.load(open(U.DATA, encoding="utf-8"))
    new = []
    for n, q, end in due(d, datetime.datetime.now(datetime.timezone.utc).date()):
        try:
            for day, acc, when in releases(CIK[n]):
                if not end - datetime.timedelta(days=7) < datetime.date.fromisoformat(day) <= end + datetime.timedelta(days=80) or tried[acc] >= 5:
                    continue
                tried[acc] += 1
                got = read(d, n, q, filing(CIK[n], acc))
                keys = put(d, n, q, got)
                if keys:
                    new.append("%s %s" % (n, q))
                    print("반영", n, q, got, "접수", when, flush=True)
                elif tried[acc] == 5:
                    print("::warning::%s %s 보도자료에서 숫자를 못 맞춤 %s" % (n, q, acc), flush=True)
        except Exception as e:
            print("다음 바퀴에 다시:", n, e, flush=True)
        time.sleep(.2)
    if new:
        open(U.DATA, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, separators=(",", ":")))
    return new


def git(*c):
    return subprocess.run(["git", *c], cwd=U.HERE).returncode == 0


def check():
    d, bad = json.load(open(U.DATA, encoding="utf-8")), 0
    for n in CIK:
        q, end = list(d["ends"][n].items())[-1]
        end = datetime.date.fromisoformat(end)
        old = json.loads(json.dumps(d))
        want = {k: at(d, k, n, q) for k in ("rev", "op", "capex") if n in d[k]["s"]}
        for k in want:
            old[k]["s"][n][old[k]["x"].index(q)] = None
        got = {}
        for day, acc, _ in releases(CIK[n]):
            if 5 <= (datetime.date.fromisoformat(day) - end).days <= 80:
                got = {**read(old, n, q, filing(CIK[n], acc)), **got}
        ok = all(k in got and abs(got[k] - v) <= 1 for k, v in want.items())
        bad += not ok
        print("일치" if ok else "::warning::불일치", n, q, got, "" if ok else want)
    return bad


if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        sys.exit(check() > 0)
    tried, stop = collections.Counter(), time.time() + int((sys.argv[1:] or [0])[0])
    while True:
        t = time.time()
        if len(sys.argv) > 1:
            git("fetch", "-q", "origin", "main") and git("reset", "-q", "--hard", "origin/main")
        if not due(json.load(open(U.DATA, encoding="utf-8")), datetime.datetime.now(datetime.timezone.utc).date()):
            print("발표를 기다리는 회사가 없음"); break
        new = once(tried)
        if new and len(sys.argv) > 1:
            if not (git("commit", "-qam", "실적 발표 반영: " + ", ".join(new)) and git("push", "-q", "origin", "HEAD:main")):
                tried.clear()              # 그사이 다른 갱신이 먼저 올라감. 새로 받아 바로 다시 한다
                continue
        if time.time() + 60 > stop:
            break
        time.sleep(max(1, 60 - (time.time() - t)))
