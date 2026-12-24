"""국내 상장사 손익계산서. 금융감독원 전자공시(OpenDART)가 분기마다 묶어 내는 파일 하나에 상장사 전부의 이번 값과 1년 전 값이 같이 들어 있다

krx    kall 상장 제약·바이오 회사 전체의 매출, 매출 YoY(합계와 한가운데 회사), 영업이익률, kmed AI 의료 회사 매출, kdrug AI 신약 회사 매출

파일은 dart.mjs 가 브라우저로 받아 둔 폴더(DART_DIR)에서 읽고, 읽은 분기는 raw/korea.json 에 남긴다. 폴더가 비어 있으면 남긴 것으로만 만든다"""
import re, statistics, tempfile, zipfile

import firm
from kit import *

DIR = os.environ.get("DART_DIR") or os.path.join(tempfile.gettempdir(), "dart")
MED = {"루닛": "328130", "씨어스": "458870", "뷰노": "338220", "쓰리빌리언": "394800", "코어라인": "384470", "딥노이드": "315640", "제이엘케이": "322510"}
DRUG = {"신테카바이오": "226330", "온코크로스": "382150", "프로티나": "468530", "파로스아이바이오": "388870"}
MORE = set()                                             # 회사 지도에 나오는 국내 회사 (update.py 가 채운다)
PHARM = {"211", "212"}                                   # 업종 번호: 기초 의약물질 제조업, 의약품 제조업
# 전체 합계에서 빼는 곳. 지주회사(대웅, 종근당홀딩스, 일동홀딩스, 휴온스글로벌)와 모회사 연결 실적에 이미 들어간 자회사(셀트리온제약, 한올바이오파마, 동국생명과학, 옵투스제약, 에이프로젠바이오로직스)는 두 번 세게 되고, 차바이오텍은 매출의 60%가 병원이다
SKIP = {"003090", "001630", "000230", "084110", "068760", "009420", "303810", "131030", "003060", "085660"}
NAME = re.compile(r"(?:[ⅠI1]\.)?(?:매출액?|영업수익|수익)(?:\((?:매출액?|영업수익|수익)\))?$")
OPER = re.compile(r"(?:[ⅠⅡⅢⅣⅤIV\d]+\.)?영업(?:이익|손익)(?:\(손실\))?$")          # 표준 이름표(dart_OperatingIncomeLoss)를 안 붙인 영업이익. '영업손실'은 부호를 알 수 없어 안 읽는다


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
            if len(c) <= A[-1] or not re.fullmatch(r"\[\w{6}\]", c[1]) or c[6] != "12": continue          # 12월에 한 해를 닫는 회사만. 다른 회사는 분기가 달력과 어긋난다
            code, tag, t = c[1][1:-1], c[10], c[11].replace(" ", ""); f = "o" if tag == "dart_OperatingIncomeLoss" else "r" if tag in ("ifrs-full_Revenue", "ifrs_Revenue") or tag.startswith("entity") and NAME.match(t) else "p" if OPER.match(t) else None
            if not f: continue
            S = O.setdefault(code, [c[4], c[2], {}])[2].setdefault(k, {}); v = [round(int(a.replace(",", "")) / 1e6, 1) if a else None for a in (c[j] for j in A)]
            if c[9] == "KRW" and any(a is not None for a in v) and (f not in S or tag in ("ifrs-full_Revenue", "ifrs_Revenue")): S[f] = v
    if len(O) < 1500: raise RuntimeError("회사가 너무 적음 %s %d" % (path, len(O)))
    for e in O.values():
        for S in e[2].values():
            p = S.pop("p", None)
            if p: S.setdefault("o", p)
    return O


def krx(d, raw):
    """v {종목코드+기준(c 연결, s 별도): {분기: [매출, 영업이익] 또는 1년 전 값을 고쳐 낸 분기는 [매출, 영업이익, 1년 전 매출, 1년 전 영업이익]}}, n 아홉 달 값 {.. {해: [올해 둘, 작년 둘]}}. 백만 원"""
    R = raw.setdefault("krx", {"file": {}, "co": {}, "v": {}, "n": {}}); V, N = R["v"], R["n"]; keep = set(MED.values()) | set(DRUG.values()) | set(firm.KR.values()) | MORE
    got = sorted((f[:4] for f in os.listdir(DIR) if re.fullmatch(r"\dQ\d\d\.zip", f)), key=qkey) if os.path.isdir(DIR) else []
    for q in got:
        O, name, n, y = read(os.path.join(DIR, q + ".zip")), open(os.path.join(DIR, q + ".txt")).read().strip(), 0, q[2:]
        for c, (ind, who, S) in O.items():
            if c not in keep and ind not in PHARM: continue
            n += 1
            if c not in R["co"] or qkey(q) >= qkey(max(R["file"], key=qkey, default=q)): R["co"][c] = [ind, who]
            for k in "cs":                                  # 연결부터
                e, m = S.get(k, {}), N.get(c + k, {}).get(y)
                if "r" not in e: continue
                r, o = e["r"], e.get("o") or [None] * 4
                if q[0] == "3": N.setdefault(c + k, {})[y] = [r[1], o[1], r[3], o[3]]          # 아홉 달 값은 두 기준 다 둔다. 사업보고서에서 연결과 별도를 바꿔 내는 회사가 있다
                if c not in keep and k == "s" and q in V.get(c + "c", {}): continue          # 연결이 있으면 연결만. 이름을 따로 쓰는 회사는 둘 다
                if q[0] == "4":                             # 4분기 = 한 해 − 아홉 달
                    if not m: continue
                    a = [None if None in w else round(w[0] - w[1], 1) for w in zip((r[0], o[0], r[1], o[1]), m)]
                    for i in (0, 2):                        # 한 해 숫자만 나중에 고쳐 낸 회사는 4분기 매출이 0 아래로 나온다. 버린다
                        if (a[i] or 0) < 0 and m[i] > 1e4: a[i:i + 2] = [None, None]
                else: a = [r[0], o[0], r[2], o[2]]
                if a[0] is None: continue
                T = V.setdefault(c + k, {}); b = T.get(back(q, 4))
                if b is None and a[2] is not None: T[back(q, 4)] = b = a[2:]
                T[q] = a[:2] if a[2] is None or b[:2] == a[2:] else a
        if n < 90: raise RuntimeError("제약·바이오 회사가 너무 적음 %s %d" % (q, n))
        R["file"][q] = [name, TODAY.isoformat()]
    V.get("007570c", {}).update({"4Q22": [101120.7, 7338.9], "4Q23": [104226.0, 9509.5], "4Q24": [82395.4, 2083.9]})          # 일양약품은 25년 3월에 옛 한 해 숫자만 고쳐 냈다. 처음 낸 숫자로 셈한 값(24년은 한 해와 아홉 달 모두 고친 숫자)
    for T in filter(None, V.values()):                      # 천 원을 원으로 잘못 적어 낸 보고서는 천 배로 튄다 (CMG제약 1Q24)
        m = statistics.median(v[0] for v in T.values())
        for v in T.values():
            for i in range(0, len(v), 2):
                if m > 100 and v[i] is not None and v[i] > 300 * m: v[i:i + 2] = [None if a is None else round(a / 1000, 1) for a in v[i:i + 2]]
    R["n"] = {k: {y: e[y] for y in sorted(e)[-2:]} for k, e in N.items()}          # 다음 사업보고서에만 쓴다
    x = quarters("1Q19", max(R["file"], key=qkey)); P = [c for c, (ind, _) in R["co"].items() if ind in PHARM and c not in SKIP]
    if qkey(x[-1]) < qkey(done(130)): raise RuntimeError("전자공시 파일이 %s 에서 멈춤" % x[-1])

    def val(c, q):
        """(매출, 영업이익, 1년 전 매출). 연결이 있으면 연결. 삼성바이오로직스는 약을 파는 자회사를 떼어 내 연결 숫자가 이어지지 않아 별도"""
        e, k = next(((V[c + k][q], k) for k in ("s" if c == "207940" else "cs") if q in V.get(c + k, {})), (None, 0))
        return (None, None, None) if e is None else (e[0], e[1], e[2] if len(e) > 2 else (V[c + k].get(back(q, 4)) or [None])[0])

    def yoy(L, q, least=0):
        """1년 전 값이 있는 회사끼리만 견준다"""
        E = [(a, b) for a, _, b in (val(c, q) for c in L) if a is not None and b is not None]; b = sum(e[1] for e in E); return round(100 * (sum(e[0] for e in E) / b - 1), 1) if b > least else None
    A = {q: [e for e in (val(c, q) for c in P) if e[0] is not None] for q in x}; few = {q: len(e) for q, e in A.items() if len(e) < 90}
    if few: raise RuntimeError("비어 있는 분기가 있음 %s" % few)
    d["kall"] = {"x": x, "n": len(A[x[-1]]), "v": {"매출": [round(sum(e[0] for e in A[q]) / 1e6, 2) for q in x], "매출 YoY": [yoy(P, q) for q in x], "영업이익률": [round(100 * sum(e[1] for e in A[q] if e[1] is not None) / sum(e[0] for e in A[q] if e[1] is not None), 1) for q in x]}}
    # 합계는 큰 회사 둘이 끌고 가므로 회사들의 YoY 를 줄 세운 한가운데 값(1년 전 분기 매출 10억 원 넘는 곳만)과, 최근 1년 늘어난 매출에서 두 회사 몫을 같이 둔다
    gap = {q: [(c, a, b) for c in P for a, _, b in [val(c, q)] if a is not None and b is not None] for q in x}
    d["kall"]["v"]["한가운데 회사"] = [round(statistics.median(100 * (a / b - 1) for _, a, b in gap[q] if b > 1000), 1) for q in x]
    d["kall"]["more"] = [round(sum(a - b for q in x[-4:] for c, a, b in gap[q] if c in L) / 1e6, 1) for L in (P, ("068270", "207940"))]          # [모든 회사, 셀트리온과 삼성바이오로직스] 조 원
    t = d["kall"]["v"]["매출"]; odd = [q for q, a, b in zip(x[1:], t, t[1:]) if not .75 < b / a < 1.35]
    if odd: raise RuntimeError("국내 합계가 갑자기 튐 %s" % odd)
    x = x[x.index("1Q21"):]
    for k, L in (("kmed", MED), ("kdrug", DRUG)):
        g = lambda i: {n: [None if val(c, q)[i] is None else round(val(c, q)[i] / 100, 1) for q in x] for n, c in L.items()}
        d[k] = {"x": x, "v": g(0), "o": g(1), "y": {n: [yoy([c], q, 500) for q in x] for n, c in L.items()}}          # YoY 는 1년 전 매출이 5억 원을 넘을 때만
        miss = [n for n, v in d[k]["v"].items() if v[-1] is None and n != "파로스아이바이오"]
        if len(miss) > 1: raise RuntimeError("최근 분기가 빈 회사 %s" % miss)


JOBS = [krx]
