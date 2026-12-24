"""국내 상장사 손익계산서. 금융감독원 전자공시(OpenDART)가 분기마다 묶어 내는 파일 하나에 상장사 전부의 이번 값과 1년 전 값이 같이 들어 있다

krx    kall 상장 제약·바이오 회사 전체의 매출과 영업이익률, kmed AI 의료 회사 매출, kdrug AI 신약 회사 매출

파일은 dart.mjs 가 브라우저로 받아 둔 폴더(DART_DIR)에서 읽고, 읽은 분기는 raw/korea.json 에 남긴다. 폴더가 비어 있으면 남긴 것으로만 만든다"""
import re, tempfile, zipfile

from kit import *

DIR = os.environ.get("DART_DIR") or os.path.join(tempfile.gettempdir(), "dart")
MED = {"루닛": "328130", "씨어스": "458870", "뷰노": "338220", "쓰리빌리언": "394800", "코어라인": "384470", "딥노이드": "315640", "제이엘케이": "322510"}
DRUG = {"신테카바이오": "226330", "온코크로스": "382150", "프로티나": "468530", "파로스아이바이오": "388870"}
PHARM = {"211", "212"}                                   # 업종 번호: 기초 의약물질 제조업, 의약품 제조업
NAME = re.compile(r"(?:[ⅠI1]\.)?(?:매출액?|영업수익|수익)(?:\((?:매출액?|영업수익|수익)\))?$")


def read(path):
    """파일 하나 → {종목코드: [업종, 이름, {"c" 연결 | "s" 별도: {"r" 매출, "o" 영업이익: [석 달, 올해 누적, 작년 석 달, 작년 누적] 또는 사업보고서 [올해, 작년]}}]}"""
    O, z = {}, zipfile.ZipFile(path)
    for i in z.infolist():
        n = i.filename
        try: n = n.encode("cp437").decode("cp949")
        except UnicodeError: pass
        if not re.search(r"_0[23]_(?:포괄)?손익계산서_(?:연결_)?\d{8}\.txt$", n): continue
        L = z.read(i).decode("cp949", "replace").split("\n"); H = [h.strip() for h in L[0].split("\t")]; k = "c" if "_연결_" in n else "s"
        A = [H.index(h) for h in ("당기", "전기")] if "당기" in H else [next(j for j, h in enumerate(H) if re.match(a + r" .*" + b, h)) for a in ("당기", "전기") for b in ("3개월", "누적")]
        for l in L[1:]:
            c = [a.strip() for a in l.split("\t")]
            if len(c) <= A[-1] or not re.fullmatch(r"\[\w{6}\]", c[1]): continue
            code, tag, t = c[1][1:-1], c[10], c[11].replace(" ", ""); f = "o" if tag == "dart_OperatingIncomeLoss" else "r" if tag in ("ifrs-full_Revenue", "ifrs_Revenue") or tag.startswith("entity") and NAME.match(t) else None
            if not f: continue
            S = O.setdefault(code, [c[4], c[2], {}])[2].setdefault(k, {}); v = [round(int(a.replace(",", "")) / 1e6, 1) if a else None for a in (c[j] for j in A)]
            if c[9] == "KRW" and any(a is not None for a in v) and (f not in S or tag in ("ifrs-full_Revenue", "ifrs_Revenue")): S[f] = v
    if len(O) < 1500: raise RuntimeError("회사가 너무 적음 %s %d" % (path, len(O)))
    return O


def krx(d, raw):
    """v {종목코드: {분기: [매출, 영업이익, 1년 전 매출, 1년 전 영업이익]}}, y9 {종목코드: {해: {연결|별도: [아홉 달 매출, 영업이익]}}}. 백만 원"""
    R = raw.setdefault("krx", {"file": {}, "co": {}, "v": {}, "y9": {}, "yr": {}}); keep = set(MED.values()) | set(DRUG.values())
    got = sorted((f[:4] for f in os.listdir(DIR) if re.fullmatch(r"\dQ\d\d\.zip", f)), key=qkey) if os.path.isdir(DIR) else []
    for q in got:
        O, name = read(os.path.join(DIR, q + ".zip")), open(os.path.join(DIR, q + ".txt")).read().strip(); p, y = back(q, 4), q[2:]; n = 0
        for c, (ind, who, S) in O.items():
            if c not in keep and ind not in PHARM: continue
            k = "c" if S.get("c", {}).get("r") else "s"; r, o = S.get(k, {}).get("r"), S.get(k, {}).get("o"); V = R["v"].setdefault(c, {}); n += 1
            if qkey(q) >= qkey(max(R["file"], key=qkey, default=q)): R["co"][c] = [ind, who]
            else: R["co"].setdefault(c, [ind, who])
            if q[0] == "4":                                 # 한 해 값은 남겨 두고 아홉 달 값을 빼서 4분기를 만든다
                for a, yy in ((0, y), (1, p[2:])): R["yr"].setdefault(c, {}).setdefault(yy, {}).update({s: [(S[s].get(f) or [None, None])[a] for f in "ro"] for s in S})
                continue
            r, o = r or [None] * 4, o or [None] * 4; V[q] = [r[0], o[0], r[2], o[2]]
            if r[2] is not None: V.setdefault(p, [r[2], o[2], None, None])
            if q[0] == "3":
                for a, yy in ((1, y), (3, p[2:])):
                    w = R["y9"].setdefault(c, {}).setdefault(yy, {})
                    for s in S:
                        if a == 1 or s not in w: w[s] = [(S[s].get(f) or [None] * 4)[a] for f in "ro"]
        if n < 100: raise RuntimeError("제약·바이오 회사가 너무 적음 %s %d" % (q, n))
        R["file"][q] = [name, TODAY.isoformat()]
    for c, Y in R["yr"].items():                            # 4분기 = 한 해 − 아홉 달. 연결은 연결끼리, 별도는 별도끼리
        for yy, S in Y.items():
            N = R["y9"].get(c, {}).get(yy, {}); s = next((s for s in "cs" if S.get(s, [None])[0] is not None and N.get(s, [None])[0] is not None), None)
            if s: R["v"].setdefault(c, {})["4Q" + yy] = [round(S[s][0] - N[s][0], 1), None if None in (S[s][1], N[s][1]) else round(S[s][1] - N[s][1], 1), None, None]
    V, x = R["v"], quarters("1Q22", max((q for S in R["v"].values() for q in S), key=qkey)); P = [c for c, (ind, _) in R["co"].items() if ind in PHARM and c in V]
    if qkey(x[-1]) < qkey(done(130)): raise RuntimeError("전자공시 파일이 %s 에서 멈춤" % x[-1])
    val = lambda c, q, i=0: (V[c].get(q) or [None] * 4)[i]
    prev = lambda c, q: val(c, q, 2) if val(c, q, 2) is not None else val(c, back(q, 4))
    def yoy(L, q):
        E = [(val(c, q), prev(c, q)) for c in L]; E = [e for e in E if None not in e]; b = sum(e[1] for e in E); return round(100 * (sum(e[0] for e in E) / b - 1), 1) if b > 0 else None
    total = lambda q, i: sum(val(c, q, i) or 0 for c in P)
    if any(sum(val(c, q) is not None for c in P) < 100 for q in x): raise RuntimeError("비어 있는 분기가 있음 %s" % [(q, sum(val(c, q) is not None for c in P)) for q in x])
    d["kall"] = {"x": x, "v": {"매출": [round(total(q, 0) / 1e6, 2) for q in x], "매출 YoY": [yoy(P, q) for q in x], "영업이익률": [round(100 * total(q, 1) / total(q, 0), 1) for q in x]}, "n": sum(val(c, x[-1]) is not None for c in P)}
    for k, L in (("kmed", MED), ("kdrug", DRUG)):
        d[k] = {"x": x, "v": {n: [None if val(c, q) is None else round(val(c, q) / 100, 1) for q in x] for n, c in L.items()}, "o": {n: [None if val(c, q, 1) is None else round(val(c, q, 1) / 100, 1) for q in x] for n, c in L.items()}, "y": {n: [yoy([c], q) if (prev(c, q) or 0) >= 300 else None for q in x] for n, c in L.items()}}
        miss = [n for n, v in d[k]["v"].items() if v[-1] is None and n != "파로스아이바이오"]
        if len(miss) > 1: raise RuntimeError("최근 분기가 빈 회사 %s" % miss)


JOBS = [krx]
