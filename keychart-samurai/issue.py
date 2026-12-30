#!/usr/bin/env python3
"""최근 이슈(issue/회사.json) 도구.
  python3 keychart-samurai/issue.py show us:ARQT     쓰기 전에 보는 것: 주가 흐름, 크게 움직인 날, 이미 화면에 있는 차트 제목
  python3 keychart-samurai/issue.py check [us:ARQT]  꼴과 문구 검사 (안 적으면 전부)
  python3 keychart-samurai/issue.py todo             다시 쓸 때가 된 회사를 data/issue_todo.json 에 적음. GitHub Actions 가 날마다 돌림
다시 쓸 때: 쓴 뒤로 하루 8% 이상 움직임, 쓴 뒤로 실적이 나옴, 쓴 지 30일이 지남."""
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
MOVE, OLD = 8, 30


def rd(p, d=None):
    p = HERE / p
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else d


def px(f):
    p, L, a, b = rd(f"px/{f}.json", {}), [], 0, 0
    for x, y in zip(p.get("d", []), p.get("c", [])):
        a, b = a + x, b + y
        L.append(((date(1970, 1, 1) + timedelta(days=a)).isoformat(), b / p["s"]))
    return L, p.get("ev", []), p.get("cur")


def moves(P, a, m):
    return [(P[i][0], P[i][1], (P[i][1] / P[i - 1][1] - 1) * 100) for i in range(1, len(P)) if P[i][0] >= a and abs(P[i][1] / P[i - 1][1] - 1) * 100 >= m]


def titles(o, out):
    if isinstance(o, dict):
        out += [o[z] for z in ("t", "h", "k") if isinstance(o.get(z), str) and len(o[z]) > 5 and re.search("[가-힣]", o[z])]
        for v in o.values():
            titles(v, out)
    elif isinstance(o, list):
        for v in o:
            titles(v, out)
    return out


def show(f):
    P, ev, cur = px(f)
    c = next((c for c in rd("companies.json") if c["k"].replace(":", "-") == f), {})
    print("■", f, c.get("name"), "|", c.get("by") or "", "|", c.get("desc"))
    if P:
        last = P[-1]
        ago = lambda n: next((p[1] for p in reversed(P) if p[0] <= (date.fromisoformat(last[0]) - timedelta(days=n)).isoformat()), None)
        print(f"주가 {last[1]:.5g} {cur} ({last[0]}) ", " ".join(f"{n}일 {100 * (last[1] / ago(n) - 1):+.0f}%" for n in (7, 30, 90, 180, 365) if ago(n)))
        print("최근 실적 발표일", [e[0] if isinstance(e, list) else e for e in ev[-3:]])
        print("90일 안 5% 넘게 움직인 날:", " / ".join(f"{d} {m:+.1f}%" for d, _, m in moves(P, (date.today() - timedelta(days=90)).isoformat(), 5)))
    for z in ("call", "seen", "ext", "mk1", "aix", "deep"):
        T = list(dict.fromkeys(titles(rd(f"{z}/{f}.json", {}), [])))
        if T:
            print(f"{z}:", " / ".join(T)[:900])


BAD = r"최신|미확인|확인하지|공개하지 않|자료 없음|실력|속마음|까닭|돈줄|인공지능|유일한|밀어 올|한다(?=[.,]|$)|이다(?=[.,]|$)|있다(?=[.,]|$)|된다(?=[.,]|$)|했다|①|②|[一-鿿ぁ-んァ-ヶ]"
OKEN = set("YoY PER PSR GPM OPM AI FDA USD JPY HKD EUR TWD SEK AUD CHF GBP CNY mil bil EBITDA ARR NRR GPU CPU HBM LLM EV PC IP ETF SKU CEO CFO GLP CGM CDMO MRI CT ADC HW SW DAU MAU GMV TPV RPO GWh MWh MW GW kW EPS FCF UN ROE QoQ TV VR OTT IPO S P IT API DRAM NAND PCB LNG BNPL US PMI RNA DNA EMA PDUFA MLCC DAP CAPEX LED SSD OLED CPI KRW x X ".split())


def check(f):
    w, E = rd(f"issue/{f}.json"), []
    if not w:
        return ["파일 없음"]
    P, _, _ = px(f)
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", w.get("d", "")):
        E.append("d 꼴")
    if not 2 <= len(w["x"]) <= 4:
        E.append("이슈는 2~4개")
    if len(w.get("h", "")) > 34:
        E.append("h 가 34자 넘음")
    if len(w.get("src", [])) < 2:
        E.append("src 2개 이상")
    if sum(x["g"]["f"] == "p" for x in w["x"]) > 1:
        E.append("주가 차트는 한 개까지")
    if all(x["d"] < (date.fromisoformat(w["d"]) - timedelta(days=60)).isoformat() for x in w["x"]):
        E.append("60일 안 이슈가 하나도 없음")
    for x in w["x"]:
        n, g = x["k"], x["g"]
        if len(x["k"].replace(" USD","").replace(" JPY","").replace(" CNY","").replace(" EUR","")) > 15:
            E.append(f"{n}: k 15자 넘음")
        if len(x["q"]) > 62:
            E.append(f"{n}: q 62자 넘음({len(x['q'])})")
        if x["d"] < (date.fromisoformat(w["d"]) - timedelta(days=130)).isoformat():
            E.append(f"{n}: 130일보다 오래됨")
        if x["d"] > w["d"]:
            E.append(f"{n}: d 가 앞날(알려진 날을 적을 것)")
        if x.get("e") and not any(p[0] >= x["e"] for p in P):
            E.append(f"{n}: e 에 주가 없음")
        L = {"l": g.get("y"), "b": g.get("y"), "m": g.get("x"), "r": g.get("r"), "p": [0, 0], "w": [0, 0]}.get(g["f"])
        if L is None or len(L) < 2 or (g["f"] == "l" and len(L) < 3):
            E.append(f"{n}: 차트 자료 모자람")
        if g["f"] in "lb" and any(not isinstance(v[1], (int, float)) or len(v) != 2 for v in g["y"]):
            E.append(f"{n}: y 는 [이름, 숫자]")
        if g["f"] in "lb" and len(g["y"]) > 24:
            E.append(f"{n}: 점이 24개 넘음. f 를 m 으로")
        if g["f"] == "m" and any(len(l[1]) != len(g["x"]) for l in g["L"]):
            E.append(f"{n}: x 와 L 길이 다름")
        s = " ".join([x["k"], x["q"], g["t"], json.dumps({z: v for z, v in g.items() if z not in ("f", "w", "a", "u", "t")}, ensure_ascii=False) if g["f"] in "wrm" else ""])
        if m := re.search(BAD, s):
            E.append(f"{n}: 쓰지 않는 말 '{m[0]}'")
        en = [a for a in re.findall(r"[A-Za-z]{2,}", " ".join([x["k"], x["q"], g["t"]])) if a not in OKEN]
        if en:
            E.append(f"{n}: 영어 {en} (약 이름·상표는 한글로)")
    if m := re.search(BAD, w["h"]):
        E.append(f"h: 쓰지 않는 말 '{m[0]}'")
    return E


def todo():
    out, now = {}, date.today().isoformat()
    for p in sorted((HERE / "issue").glob("*.json")):
        w, (P, ev, _) = rd(f"issue/{p.name}"), px(p.stem)
        big = [f"{d} {m:+.0f}%" for d, _, m in moves(P, (date.fromisoformat(w["d"]) + timedelta(days=1)).isoformat(), MOVE)]
        er = [e for e in (e[0] if isinstance(e, list) else e for e in ev) if w["d"] < str(e) <= now]
        why = [*(["주가 " + ", ".join(big)] if big else []), *(["실적 " + str(er[-1])] if er else []), *(["30일 지남"] if (date.today() - date.fromisoformat(w["d"])).days >= OLD else [])]
        if why:
            out[p.stem] = why
    # 급한 것(주가, 실적)이 앞
    out = dict(sorted(out.items(), key=lambda q: (q[1][0] == "30일 지남", q[0])))
    (HERE / "data/issue_todo.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    print("최근 이슈를 다시 쓸 회사", len(out), "곳", list(out)[:12])


if __name__ == "__main__":
    c, F = sys.argv[1], [a.replace(":", "-") for a in sys.argv[2:]]
    if c == "todo":
        todo()
    elif c == "show":
        for f in F:
            show(f)
    else:
        bad = 0
        for f in F or [p.stem for p in sorted((HERE / "issue").glob("*.json"))]:
            if e := check(f):
                bad += 1
                print(f, "|", " | ".join(e))
        print("고칠 회사", bad, "곳")
        sys.exit(1 if bad else 0)
