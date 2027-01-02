#!/usr/bin/env python3
"""깊이 보기의 다섯 꼭지(dig/회사.json) 도구. 쓰는 법은 DIG.md.
  python3 dig.py show us:ARQT     쓰기 전에 보는 것: 이미 화면에 있는 차트 제목, 회사 전망 기록, 컨콜 톤
  python3 dig.py s us:ARQT [이름] 화면에 있는 분기 시계열 이름(이름을 주면 값. '|'로 여러 개)
  python3 dig.py check [us:ARQT]  꼴과 문구 검사 (안 적으면 전부)"""
import json
import re
import sys

from issue import BAD, HERE, OKEN, rd, titles

KN = {"soc": "소셜 트렌드", "voc": "고객의 목소리", "dbt": "숫자 다시 보기", "ppl": "현장 반응", "prm": "경영진 약속과 결과"}
OK2 = OKEN | set("PC CPI SSS RPO".split())
COL = set("ybogpx")


def show(f):
    c = next((c for c in rd("companies.json") if c["k"].replace(":", "-") == f), {})
    print("■", f, c.get("name"), "|", c.get("desc"), "| 지금 쓴 것:", [k for k in rd(f"dig/{f}.json", {}) if k in KN])
    for z in ("issue", "call", "tone", "ext", "mk1", "seen", "deep"):
        T = list(dict.fromkeys(titles(rd(f"{z}/{f}.json", {}), [])))
        if T:
            print(f"{z}:", " / ".join(T)[:900])
    t = (HERE / f"story/{f}.js").read_text(encoding="utf-8")
    print("story 차트:", " / ".join(dict.fromkeys(re.findall(r"(?:box|sec|A\.key)\(['`]([^'`$]{6,60})['`]", t)))[:900])
    g = rd(f"guide/{f}.json")
    if g:
        print("guide(가이던스 추이 칸에 이미 있음):", json.dumps({k: g[k] for k in ("m", "u", "fy", "sum", "cut") if k in g}, ensure_ascii=False)[:700])
    b = rd(f"base/{f}.json", {}).get("now")
    if b:
        print("다음 실적:", json.dumps(b, ensure_ascii=False)[:300])


def series(f, nm):
    d = json.loads((HERE / "data/site.json").read_text(encoding="utf-8"))
    c = next(c for c in d["cos"] if c["k"].replace(":", "-") == f)
    Q = lambda i: f"{i % 4 + 1}Q{16 + i // 4}"
    S = {**{"매출": c["rev"], "영업이익": c.get("op") or []}, **{f"사업 {s[0]}": s[1] for s in c.get("seg") or []}, **{f"지역 {s[0]}": s[1] for s in c.get("geo") or []}, **(c.get("deep") or {}).get("s", {})}
    for k, v in S.items():
        if not isinstance(v, list) or nm and not re.search(nm, k):
            continue
        P = [(Q(i), x) for i, x in enumerate(v) if isinstance(x, (int, float))]
        if P:
            print(k, f"{len(P)}칸", " ".join(f"{q}={x:.6g}" for q, x in (P if nm else P[-5:])))


def words(n, s, E):
    if m := re.search(BAD, s):
        E.append(f"{n}: 쓰지 않는 말 '{m[0]}'")
    if en := [a for a in re.findall(r"[A-Za-z]{2,}", s) if a not in OK2]:
        E.append(f"{n}: 영어 {en} (한글로)")


def check(f):
    w, E = rd(f"dig/{f}.json"), []
    if not w:
        return ["파일 없음"]
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", w.get("d", "")):
        E.append("d 꼴")
    if len(w.get("src", [])) < 2:
        E.append("src 2개 이상")
    have = [k for k in KN if k in w]
    for k in ("dbt", "ppl", "prm"):
        if k not in w and k not in w.get("none", {}):
            E.append(f"{KN[k]} 없음(정말 못 쓰면 none 에 이유)")
    if "soc" not in w and "voc" not in w and not {"soc", "voc"} <= set(w.get("none", {})):
        E.append("소셜 트렌드와 고객의 목소리가 둘 다 없음(정말 못 쓰면 none 에 둘 다 이유)")
    for a in w.get("app", []):
        if not isinstance(a.get("id"), int) or not a.get("n") or not 1 <= len(a.get("cc", [])) <= 25:
            E.append("app: id 숫자, n, cc 1~25개")
    T = []
    for k in have:
        n, z = KN[k], w[k]
        if len(z["h"]) > 34:
            E.append(f"{n}: h 34자 넘음({len(z['h'])})")
        words(n, z["h"], E)
        if not 1 <= len(z["x"]) <= 4 and not (k in ("soc", "voc") and w.get("app")):
            E.append(f"{n}: 그림 1~4개")
        if k == "ppl" and not any(q["f"] == "say" for q in z["x"]) or k == "prm" and not any(q["f"] == "prm" for q in z["x"]) :
            E.append(f"{n}: 기본 그림(say/prm) 없음")
        for q in z["x"]:
            t = q["t"]
            m = f"{n} '{t[:14]}'"
            T.append(t)
            if len(t) > 46:
                E.append(f"{m}: 제목 46자 넘음")
            if len(q.get("nt", "")) > 60:
                E.append(f"{m}: nt 60자 넘음")
            F, txt = q["f"], [t, q.get("nt", ""), q.get("u", "")]
            if F in "lb" and len(F) == 1:
                x, L = q["x"], q["L"]
                if not 1 <= len(L) <= 5 or any(len(l[1]) != len(x) for l in L):
                    E.append(f"{m}: L 1~5개, 길이는 x 와 같게")
                if any(len(l) > 2 and l[2] not in COL for l in L):
                    E.append(f"{m}: 색 글자")
                if len(x) < 6:
                    E.append(f"{m}: 시계열이 6칸보다 짧음")
                if not all(re.fullmatch(r"\d[QH]\d\d|\d{4}(-\d\d){0,2}", s) for s in x) or len({len(s) for s in x}) > 1:
                    E.append(f"{m}: x 는 3Q26, 1H26, 2026, 2026-11, 2026-11-02 가운데 한 가지 꼴")
                elif len(x[0]) > 4 and x != sorted(x):
                    E.append(f"{m}: 날짜 순서")
                elif len(x[0]) == 4 and x[0][1] in "QH" and [(int(b[2:]) * (4 if "Q" in b else 2) + int(b[0])) for b in x] != list(range(a := int(x[0][2:]) * (4 if "Q" in x[0] else 2) + int(x[0][0]), a + len(x))):
                    E.append(f"{m}: 빠진 분기가 있음(칸은 두고 null)")
                elif len(x[0]) == 7 and len(x) != (int(x[-1][:4]) - int(x[0][:4])) * 12 + int(x[-1][5:]) - int(x[0][5:]) + 1:
                    E.append(f"{m}: 빠진 달이 있음(칸은 두고 null)")
                if all(l[1][0] is None for l in L):
                    E.append(f"{m}: 첫 칸이 비었음")
                txt += [l[0] for l in L]
            elif F == "cmp":
                if not 2 <= len(q["r"]) <= 4 or any(len(r) not in (6, 7) or not all(isinstance(v, (int, float)) for v in (r[3], r[5])) for r in q["r"]):
                    E.append(f"{m}: r 2~4개, [지표,때,이름,값,이름,값]")
                txt += [str(v) for r in q["r"] for v in r]
            elif F == "dot":
                if not 3 <= len(q["r"]) <= 8 or not q.get("a") or not q.get("z"):
                    E.append(f"{m}: r 3~8개와 a, z(앞뒤 때 이름)")
                txt += [r[0] for r in q["r"]] + [q.get("a", ""), q.get("z", "")]
            elif F == "rk":
                if not 2 <= len(q["r"]) <= 8 or any(len([v for v in r[1] if v is not None]) < 7 for r in q["r"]):
                    E.append(f"{m}: r 2~8개, 순위 7칸 이상")
                txt += [r[0] for r in q["r"]]
            elif F == "say":
                if not 2 <= len(q["r"]) <= 6 or len({r[2] > 0 for r in q["r"]}) < 2 and k == "ppl":
                    E.append(f"{m}: 말 2~6개, 좋은 말과 나쁜 말이 다 있게(정말 한쪽뿐이면 voc 에)")
                for r in q["r"]:
                    if len(r) != 4 or len(r[3]) > 72 or len(r[0]) > 20:
                        E.append(f"{m}: [누구 20자,때·출처,1/0,말 72자] '{r[3][:12]}'({len(r[3])})")
                txt += [x for r in q["r"] for x in (r[0], r[1], r[3])]
            elif F == "prm":
                C = q["c"]
                if not 4 <= len(C) <= 6 or not 3 <= len(q["r"]) <= 7:
                    E.append(f"{m}: 발표 4~6번, 약속 3~7줄")
                for r in q["r"]:
                    if len(r) != 4 or len(r[1]) != len(C) or r[3] not in COL or len(r[0]) > 18 or len(r[2]) > 14:
                        E.append(f"{m}: '{r[0]}' 줄 꼴(약속 18자, 결과 14자, 칸 수는 c 와 같게)")
                    if any(z and (len(z) != 2 or z[1] not in "gyobxd" or len(z[0]) > 14) for z in r[1]):
                        E.append(f"{m}: '{r[0]}' 칸은 [14자 안, g/y/o/b/x/d] 또는 0")
                    if sum(bool(z) for z in r[1]) < 2:
                        E.append(f"{m}: '{r[0]}' 은 한 번만 나옴(이어지는 말만)")
                    txt += [r[0], r[2]] + [z[0] for z in r[1] if z]
            else:
                E.append(f"{m}: 모르는 f {F}")
            words(m, " ".join(txt), E)
    if len(T) != len(set(T)):
        E.append("같은 제목의 그림이 둘")
    return E


if __name__ == "__main__":
    a, ks = sys.argv[1], [k.replace(":", "-") for k in sys.argv[2:]]
    if a == "s":
        series(ks[0], sys.argv[3] if len(sys.argv) > 3 else "")
    elif a == "show":
        [show(k) for k in ks]
    else:
        bad = 0
        for k in ks or sorted(p.stem for p in (HERE / "dig").glob("*.json")):
            try:
                e = check(k)
            except Exception as x:
                e = [f"꼴이 틀려 읽지 못함: {x}"]
            if e:
                bad += 1
                print(k, *e, sep="\n   ")
        print("고칠 회사", bad, "곳")
        sys.exit(bool(bad))
