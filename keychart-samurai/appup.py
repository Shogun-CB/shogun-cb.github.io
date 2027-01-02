#!/usr/bin/env python3
"""앱 순위와 별점(app/회사.json). GitHub Actions 가 build.py 앞에서 날마다 돌린다. 키 없음, 애플이 공개하는 순위·후기 피드만 읽는다.
볼 앱은 dig/회사.json 의 "app": [{"id": 애플 앱 번호, "n": "화면 이름", "cc": ["us", ...], "g": 장르 번호(선택), "gn": "장르 이름"}].
app/회사.json: {"앱 번호": {"rk": {나라: {"free"|"grossing": {"d": 마지막 날, "v": [날마다 순위, 100위 밖은 null]}}},
  "st": {나라: {"2026-12": [후기 평균 별점, 후기 수, 1~2점 수]}}, "lr": {나라: 마지막으로 센 후기 시각}, "rt": {나라: [[날짜, 누적 별점, 평점 수], ...]}}}
한 곳을 못 받아도 옛 값을 두고 다음으로 간다."""
import json
import random
import time
import urllib.error
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TODAY = datetime.now(timezone(timedelta(hours=9))).date()
T0 = time.time()
CH = {"free": "topfreeapplications", "grossing": "topgrossingapplications"}


def get(u):
    for w in (0, 3, 10):
        if w and time.time() - T0 > 200:  # 늦어지면 다시 묻지 않는다
            break
        time.sleep(w)
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python-urllib"}), timeout=20) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code in (400, 404):
                return {}
        except Exception:
            pass
    return None


def rows(j):
    e = (j or {}).get("feed", {}).get("entry", [])
    return e if isinstance(e, list) else [e]


def push(o, ch, n):
    """날마다 한 칸. 못 받은 날은 비운다. 같은 날 다시 돌면 새 값으로."""
    x = o.setdefault(ch, {"d": (TODAY - timedelta(days=1)).isoformat(), "v": []})
    g = (TODAY - date.fromisoformat(x["d"])).days
    if g <= 0:
        x["v"][-1:] = [n]
    else:
        x["v"] += [None] * (g - 1 if x["v"] else 0) + [n]
        x["d"] = TODAY.isoformat()
    x["v"] = x["v"][-800:]


def reviews(a, cc, last):
    """last 뒤에 올라온 후기(애플은 나라마다 가까운 500개까지만 준다). 중간에 끊기면 None."""
    R = []
    for p in range(1, 11):
        if time.time() - T0 > 330:
            return None
        j = get(f"https://itunes.apple.com/{cc}/rss/customerreviews/page={p}/id={a}/sortby=mostrecent/json")
        E = [e for e in rows(j) if "im:rating" in e]
        if j is None:
            return None
        N = [(e["updated"]["label"], int(e["im:rating"]["label"])) for e in E]
        R += [x for x in N if x[0] > last]
        if len(N) < 40 or any(x[0] <= last for x in N):
            break
    return R


def main():
    A = {p.stem: json.loads(p.read_text(encoding="utf-8")).get("app", []) for p in sorted((HERE / "dig").glob("*.json"))}
    A = {k: v for k, v in A.items() if v}
    D = {k: json.loads(q.read_text(encoding="utf-8")) if (q := HERE / f"app/{k}.json").exists() else {} for k in A}
    need, ids = set(), defaultdict(set)
    # 매출 순위는 그 앱이 어느 나라에서든 100위 안에 든 적이 있을 때만 나라를 넓혀 받는다(그 밖엔 앞 네 나라만)
    PAY = {a["id"] for k, v in A.items() for a in v if any(n for x in D[k].get(str(a["id"]), {}).get("rk", {}).values() for n in x.get("grossing", {}).get("v", []))}
    for v in A.values():
        for a in v:
            for c in a["cc"]:
                ids[c].add(a["id"])
                need |= {(c, ch, a.get("g", 0)) for ch in CH if ch == "free" or a["id"] in PAY or c in a["cc"][:4]}
    need = sorted(need)
    with ThreadPoolExecutor(10) as ex:
        L = list(ex.map(lambda q: get(f"https://itunes.apple.com/{q[0]}/rss/{CH[q[1]]}/limit=100/" + (f"genre={q[2]}/" if q[2] else "") + "json"), need))
        RK = {q: {int(e["id"]["attributes"]["im:id"]): i + 1 for i, e in enumerate(rows(j))} for q, j in zip(need, L)}
        LK = {c: {r["trackId"]: r for r in (j or {}).get("results", []) if "trackId" in r} for c, j in zip(ids, ex.map(lambda c: get(f"https://itunes.apple.com/lookup?country={c}&id=" + ",".join(map(str, sorted(ids[c])))), ids))}
        T = [(k, a["id"], c) for k, v in A.items() for a in v for c in a["cc"][:4]]
        random.shuffle(T)  # 시간이 모자라 끊겨도 늘 같은 앱이 빠지지 않게
        RV = dict(zip(T, ex.map(lambda t: reviews(t[1], t[2], D[t[0]].get(str(t[1]), {}).get("lr", {}).get(t[2], "")), T)))
    print("순위 피드", sum(bool(x) for x in RK.values()), "/", len(need), " 후기", sum(v is not None for v in RV.values()), "/", len(T), "새 후기", sum(len(v or []) for v in RV.values()))
    for k, v in A.items():
        for a in v:
            o = D[k].setdefault(str(a["id"]), {})
            for c in a["cc"]:
                for ch in CH:
                    if F := RK.get((c, ch, a.get("g", 0))):
                        push(o.setdefault("rk", {}).setdefault(c, {}), ch, F.get(a["id"]))
                if (r := LK.get(c, {}).get(a["id"])) and r.get("userRatingCount"):
                    L = o.setdefault("rt", {}).setdefault(c, [])
                    if not L or (TODAY - date.fromisoformat(L[-1][0])).days >= 7:          # 주마다 한 칸
                        L.append([TODAY.isoformat(), round(r["averageUserRating"], 5), r["userRatingCount"]])
                for t, s in RV.get((k, a["id"], c)) or []:
                    m = o.setdefault("st", {}).setdefault(c, {}).setdefault(t[:7], [0, 0, 0])
                    m[0] = round((m[0] * m[1] + s) / (m[1] + 1), 4)
                    m[1] += 1
                    m[2] += s <= 2
                    o.setdefault("lr", {})[c] = max(o.get("lr", {}).get(c, ""), t)
        (HERE / "app").mkdir(exist_ok=True)
        (HERE / f"app/{k}.json").write_text(json.dumps(D[k], ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("앱", sum(map(len, A.values())), "개, 회사", len(A), "곳")


if __name__ == "__main__":
    main()
