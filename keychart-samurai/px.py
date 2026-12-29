#!/usr/bin/env python3
"""'주가와 사건' 칸이 쓰는 10년치 주가를 미리 받아 px/회사.json 에 줄여 둔다. GitHub Actions 가 build.py 앞에서 돌린다.
예전에는 회사를 누를 때마다 어닝사무라이 서버에 물어 1~3초 걸렸다. 이제 화면은 여기 담긴 것으로 바로 그리고, 그 뒤에 장이 열렸을 때만 서버에 다시 묻는다.
서버에는 한 번에 한 곳씩, 그 시장의 장이 한 번 끝날 때마다 한 번만 묻는다. 못 받으면 지난번 것을 그대로 둔다.

파일: s 값에 곱한 수 · d 날짜(앞 거래일과의 간격) · c 종가(앞 거래일과의 차이) · o h l 주마다 시가·고가·저가(그 주 첫 종가와의 차이) · v 주마다 거래량
      ev 실적 발표일 · at 받은 때(1970년부터 몇 분). 서버에 주가가 없는 회사는 {"no": 1}"""
import gzip
import json
import os
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / "px"
URL = "https://earning-samurai-calendar-production.up.railway.app/api/px?key="
END = {"jp": 420, "hk": 510, "us": 1290}      # 장이 끝나고 30분 뒤(세계 표준시, 분). template.html 의 PXM 과 같게
SECS = int(os.environ.get("PX_SECS", "300"))


def day(s):
    return (date.fromisoformat(s) - date(1970, 1, 1)).days


def due(k, at, now):
    """at 에 받은 뒤로 그 시장의 장이 끝난 적이 있나"""
    return any((d + 4) % 7 in range(1, 6) and at < d * 1440 + END[k[:2]] <= now for d in range(int(at // 1440), int(now // 1440) + 1))


def shrink(d, at):
    P = d["pts"]
    s = next((s for s in (1, 10, 100, 1000, 10000) if all(abs(x * s - round(x * s)) < 1e-4 for p in P for x in p[1:5])), 10000)
    out, D, C, wk = {"cur": d["cur"], "s": s, "d": [], "c": [], "o": [], "h": [], "l": [], "v": [], "ev": d["ev"], "at": int(at)}, 0, 0, None
    for p in P:
        n, c, hi, lo = day(p[0]), round(p[1] * s), round((p[3] or p[1]) * s), round((p[4] or p[1]) * s)
        out["d"].append(n - D)
        out["c"].append(c - C)
        D, C = n, c
        if (n + 3) // 7 != wk:
            wk, c0 = (n + 3) // 7, c
            for x, v in zip("ohlv", (round((p[2] or p[1]) * s) - c, hi - c, lo - c, p[5] or 0)):
                out[x].append(v)
        else:
            out["h"][-1] = max(out["h"][-1], hi - c0)
            out["l"][-1] = min(out["l"][-1], lo - c0)
            out["v"][-1] += p[5] or 0
    out["v"] = [int(float(f"{v:.4g}")) for v in out["v"]]
    return out


def ask(k):
    r = urllib.request.Request(URL + k, headers={"Accept-Encoding": "gzip", "User-Agent": "keychart-samurai"})
    with urllib.request.urlopen(r, timeout=45) as f:
        b = f.read()
        return json.loads(gzip.decompress(b) if f.headers.get("Content-Encoding") == "gzip" else b)


def main():
    OUT.mkdir(exist_ok=True)
    keys = [c["k"] for c in json.loads((HERE / "companies.json").read_text(encoding="utf-8")) if c["k"][:2] in END]
    name, now, todo = lambda k: OUT / (k.replace(":", "-") + ".json"), time.time() / 60, []
    for f in set(OUT.glob("*.json")) - {name(k) for k in keys}:      # 빠진 회사
        f.unlink()
    for k in keys:
        old = json.loads(name(k).read_text(encoding="utf-8")) if name(k).exists() else None
        if not old or due(k, old["at"], now):
            todo.append((old["at"] if old else 0, k, old))
    t0, ok, bad, row = time.time(), 0, [], 0
    for _, k, old in sorted(todo, key=lambda x: x[0]):               # 처음 보는 회사, 오래된 회사부터
        if time.time() - t0 > SECS or row > 4:                       # 서버가 거듭 못 주면 그만두고 다음 번에
            break
        at = time.time() / 60 - 60                                   # 서버는 한 시간 안에 받아 둔 것을 줄 수 있다
        try:
            d = ask(k)
            if len(d.get("pts") or []) < 10:
                if old and "no" not in old:
                    raise ValueError("빈 답")
                new = {"no": 1, "at": int(at)}
            else:
                new = shrink(d, at)
                if old and "no" not in old:
                    if sum(new["d"]) < sum(old["d"]):
                        raise ValueError("지난번보다 옛 주가")
                    if len(new["ev"]) < len(old["ev"]) - 1:          # 서버가 발표일을 덜 채운 답. 지난번 발표일을 살린다
                        new["ev"] = old["ev"] + [e for e in new["ev"] if e[0] > old["ev"][-1][0]]
            name(k).write_text(json.dumps(new, separators=(",", ":")), encoding="utf-8")
            ok, row = ok + 1, 0
        except Exception as e:                                       # noqa: BLE001
            bad.append(k)
            row += 1
            print("못 받음", k, repr(e)[:120], flush=True)
        time.sleep(0.4)
    print(f"주가: 받을 곳 {len(todo)}, 받음 {ok}, 못 받음 {len(bad)}, 다음 번에 {len(todo) - ok - len(bad)}, {time.time() - t0:.0f}초")


if __name__ == "__main__":
    sys.exit(main())
