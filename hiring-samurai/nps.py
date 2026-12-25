"""국민연금 가입 사업장 내역(공공데이터포털 15083277)을 회사별 달마다 가입자로 묶고, 신고가 회사를 고른다.

  python3 nps.py update          새 달 파일이 나왔으면 받아서 panel.tsv.gz 와 data.json 을 고친다(워크플로가 부른다)
  python3 nps.py pick            쌓아 둔 panel.tsv.gz 로 data.json 만 다시 만든다
  python3 nps.py build <폴더>    지난 파일 전부를 받아 panel.tsv.gz 를 처음부터 다시 만든다(12GB, 한 시간 남짓)

panel.tsv.gz: 회사마다 한 줄, 달마다 가입자. 크기가 있어 저장소의 nps 가지에 커밋 하나로 덮어쓴다.
known.json: 사람이 확인한 것. sector 회사별 업종, old 이름을 바꾸는 중인 회사, name 화면 이름, legal 목록과 이름이 다른 상장사의 정식 이름, skip 뺄 회사, what 하는 일 한 줄, before 회사를 나누기 전의 최고 인원(이보다 많아야 신고가)
"""
import csv, datetime, gzip, io, json, math, multiprocessing, os, re, subprocess, sys, tempfile, time, unicodedata
from collections import defaultdict

import dart

HERE = os.path.dirname(os.path.abspath(__file__))
PANEL, DATA, KNOWN = (os.path.join(HERE, f) for f in ("panel.tsv.gz", "data.json", "known.json"))
PK, WEB = "15083277", "https://www.data.go.kr"
PAGE = f"{WEB}/data/{PK}/fileData.do"
LIST = "https://raw.githubusercontent.com/FinanceData/fdr_krx_data_cache/refs/heads/master/data/listing/desc/%s.csv"   # 거래소 상장법인 목록을 날마다 받아 둔 것
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
FLOOR = 50                               # 이보다 작은 비상장사는 쌓아 두지 않는다
JUMP = .25
PROFIT = {"81", "84", "86", "87", "88"}  # 사업자번호 가운데 두 자리: 영리법인 본점(84 는 외국법인). 85 는 다른 번호를 쓰는 지점

PUBLIC = r"한국전력공사|한국가스공사$|한국지역난방공사$"   # 상장한 공기업(번호가 82)

# ---------- 이름 ----------
LET = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "에이 비 시 디 이 에프 지 에이치 아이 제이 케이 엘 엠 엔 오 피 큐 알 에스 티 유 브이 더블유 엑스 와이 제트".split()))
CORP = re.compile(r"농업회사법인|어업회사법인|주식회사|유한책임회사|유한회사|\((주|유|합|재|사|의|학)\)")
SITE = re.compile(r"일용|상용")           # 공사마다 따로 여는 일용·상용 사업장은 회사 인원으로 세지 않는다
PLACE = re.compile(r"(공장|지점|지사|사업장|사업부|사업부문|연구소|연구원|기술원|센터|캠퍼스|본사|본점|영업소|사업소|출장소|관리소|사무소|본부|부문|제련소|제철소|조선소|발전소|연수원|매장|호텔|점|현장)[0-9]*$")
AREA = re.compile(r"(서울|부산|대구|인천|광주|대전|울산|세종|경기|강원|충북|충남|전북|전남|경북|경남|제주|수원|성남|판교|용인|기흥|화성|동탄|발안|오산|평택|안성|이천|여주|안산|시화|시흥|반월|안양|군포|부천|김포|파주|고양|일산|남양주|양주|포천|천안|아산|탕정|당진|서산|대산|공주|논산|청주|오창|오송|진천|음성|충주|증평|구미|포항|경주|경산|영천|김천|칠곡|창원|마산|진해|김해|양산|진주|사천|거제|밀양|함안|여수|광양|순천|목포|군산|전주|익산|완주|정읍|원주|춘천|강릉|본사|국내|해외|임원|주재원)$")
_p, _c, OLD = {}, {}, {}


def plain(s):
    if s not in _p:
        t = CORP.sub("", unicodedata.normalize("NFKC", s).upper().replace(" ", "").replace("&", "앤"))
        t = re.sub(r"(?<=[가-힣])\([A-Z0-9.,'’`앤-]*[A-Z][A-Z0-9.,'’`앤-]*\)?$", "", t)      # 뒤에 붙은 영문 이름 괄호
        _p[s] = re.sub(r"[^0-9A-Z가-힣]", "", t)
    return _p[s]


def canon(s):
    """견주기 좋은 이름: 주식회사·괄호·띄어쓰기를 떼고, 영문은 한글 소리로, 헷갈리는 표기는 하나로"""
    if s not in _c:
        t = "".join(LET.get(c, c) for c in plain(s))
        for a, b in (("씨", "시"), ("더블류", "더블유"), ("앤드", "앤"), ("엔", "앤"), ("러지", "로지"), ("쎄", "세"), ("컨", "콘"), ("싸이", "사이")):
            t = t.replace(a, b)
        for a, b in OLD.items():
            t = b + t[len(a):] if t.startswith(a) else t
        _c[s] = t
    return _c[s]


def place(rest):
    """회사 이름 뒤에 남은 말이 없거나 공장·지점·지역인가"""
    return not rest or bool(PLACE.search(rest) or AREA.search(rest))


def same(x, y):
    """사업자번호 앞 여섯 자리가 같은 두 사업장이 한 회사인가. x, y 는 이름"""
    a, b = sorted((canon(x), canon(y)), key=len)
    if not a:
        return False
    if a == b or (b.startswith(a) and (len(a) >= 5 or place(b[len(a):]))):
        return True
    p, q = plain(x), plain(y)             # '쿠팡풀필먼트서비스'와 '쿠팡풀필먼트 인천센터', '에이치알에스 평택'과 '에이치알에스 아산'
    n = next((i for i, (c, d) in enumerate(zip(p, q)) if c != d), min(len(p), len(q)))
    if n >= 5 and (PLACE.search(p[n:]) or PLACE.search(q[n:])):
        return True
    p, q = AREA.sub("", p), AREA.sub("", q)
    return len(p) > 2 and p == q and (p != plain(x) or q != plain(y))

ONLY = re.compile("(?:%s|%s|알앤디|제?[0-9]+|[가-힣]{2}(?=공장|지점|지사|사업장|센터))+" % (PLACE.pattern[1:PLACE.pattern.index(")")], AREA.pattern[1:-2]))

_b = {}


def base(s):
    """회사 이름만: '한화에어로스페이스 (주)-임원' → '한화에어로스페이스', '(주)비케이알(버거킹)' → '(주)비케이알'"""
    if s not in _b:
        t = unicodedata.normalize("NFKC", s)
        u = re.sub(r"\s*\([^()]*\)?\s*$", "", t)
        if len(canon(u)) > 2:
            t = u
        m = CORP.search(t)
        _b[s] = t[:m.start()] if m and m.start() > 0 and len(plain(t[:m.start()])) > 1 else t
    return _b[s]


# ---------- 한 달 ----------
def month(rows, names={}, own=None):
    """rows: (이름, 사업자, 상태, 법인1, 업종, 적용일, 가입자, …). names: 상장사 이름(canon) → 본점 번호(모르면 빈칸). own: 지점 번호 → 본점 번호들(이미 아는 것).
    회사 묶음 [{bz, root, name, …, n}] 을 돌려준다. 본점 사업장이 없는 회사는 bz 가 빈칸"""
    by, br = defaultdict(list), []
    for q in rows:
        nm, bz = q[0], q[1]
        if q[3] != "1" or not q[6] or q[6] == "0" or SITE.search(nm):
            continue
        k, r = bz[3:5], (nm, q[4], q[5], int(q[6]), *(q[9:11] if len(q) > 10 else ("", "")))
        if k in PROFIT or (k == "82" and re.match(PUBLIC, canon(nm))):
            by[bz].append(r)
        elif k == "85":
            br.append((bz, r))
    out, head, at = [], defaultdict(list), defaultdict(list)

    def add(bz, g, root, name):
        m = max(g, key=lambda r: r[3])
        c = {"bz": bz, "root": root, "name": name, "up": m[1], "ap": {r[2] for r in g}, "ap0": m[2], "n": sum(r[3] for r in g), "sido": m[4], "upn": m[5], "br": set()}
        out.append(c)
        return c

    for bz, L in by.items():
        G = defaultdict(list)             # 앞 두 글자가 같은 것끼리만 견준다
        for r in sorted(L, key=lambda r: (len(canon(base(r[0]))), len(canon(r[0])), -r[3])):
            H = G[canon(r[0])[:2]]
            g = next((g for g in H if any(same(base(r[0]), base(q[0])) for q in g[:6])), None)
            g.append(r) if g else H.append([r])
        for g in (g for H in G.values() for g in H):
            name = base(g[0][0])
            if len({canon(base(r[0])) for r in g}) > 1:   # '대우건설 본사'·'대우건설 국내' 뿐이면 '대우건설'
                w = name.split(" ")
                for k in range(1, len(w)):
                    t = " ".join(w[:k])
                    if len(canon(t)) >= 3 and all(b.startswith(canon(t)) and place(b[len(canon(t)):]) for b in (canon(base(r[0])) for r in g)):
                        name = t
                        break
            root = canon(name)
            for k in range(len(root) - 1, 1, -1):   # 상장사 이름 + 공장·지점·지역
                if root[:k] in names and ONLY.fullmatch(root[k:]):
                    root = root[:k]
                    break
            o = next((c for c in at[bz] if c["root"] == root), None)
            if o:                         # '신세계'와 '신세계-2'
                o["n"] += sum(r[3] for r in g); o["ap"] |= {r[2] for r in g}
            elif root:
                c = add(bz, g, root, name)
                at[bz].append(c); head[root].append(c)
    lone = defaultdict(list)
    for bz, r in br:                      # 지점: 이름이 '회사 이름 + 공장·지점…' 이면 그 회사 몫. 같은 이름의 회사가 여럿이면 앞서 가졌던 곳, 없으면 업종까지 같은 곳
        nm, up, n = r[0], r[1], r[3]
        cn, b, c = canon(nm), canon(base(nm)), None
        for k in range(len(cn), 1, -1):
            H = head.get(cn[:k])
            if not (H or cn[:k] in names) or not (k == len(cn) or b == cn[:k] or PLACE.search(cn[k:]) or (cn[:k] in names and AREA.search(cn[k:]))):
                continue
            if H and (len(H) > 1 or k == 2):
                S = [h for h in H if h["up"][:4] == up[:4] and up[:4] not in ("0000", "9999")]
                O = [h for h in H if h["bz"] in (own or {}).get(bz, ())]   # 앞서 이 지점을 가졌던 본점
                H = (len(O) == 1 and O) or S or [h for h in H if h["bz"] and h["bz"] == names.get(h["root"])] or [h for h in H if len(H) > 1 and h["n"] >= 100 and all(h is o or o["n"] * 10 < h["n"] for o in H) and k > 2]
            if H and len(H) == 1:
                c = H[0]
            elif not H and k > 2 and cn[:k] in names:
                b = cn[:k]
            break
        if c:
            c["n"] += n; c["br"].add(bz)
        elif len(b) > 2:
            lone[b].append((bz, r))
    for b, L in lone.items():
        t = [base(r[0]) for _, r in L]
        c = add("", [r for _, r in L], b, next((x for x in t if canon(x) == b), min(t, key=len)))
        c["br"] = {z for z, _ in L}
    return out


def grow(P, now, back, prev):
    """회사 줄마다 now 달의 인원을 붙인다(back 이면 과거 쪽으로). prev 는 이웃 달에 있던 이름. 사명을 바꾼 회사는 적용일과 인원으로,
    본점 사업장이 생기거나 없어진 회사는 지점 번호로, 사업자번호가 바뀐 회사(스팩 합병·재등록)는 이름과 인원으로 잇는다"""
    by, bb, br, used = defaultdict(list), defaultdict(list), defaultdict(list), set()
    for c in now:
        br[c["root"]].append(c)
        by[(c["bz"], c["root"] if not c["bz"] else "")].append(c)
        for z in c["br"]:
            bb[(z, c["root"])].append(c)
    for step in (0, 1, 2, 3):
        for e in P:
            if e.get("_c"):
                continue
            n = e["v"][-1] if back else e["v"][0]
            L = [c for c in by.get((e["bz"], e["root"] if not e["bz"] else ""), ()) if id(c) not in used]
            if step == 0:
                C = [c for c in L if c["root"] == e["root"]]
            elif step == 1:
                C = [c for c in L if same(c["root"], e["root"])]
            elif step == 3:
                C = [c for c in br[e["root"]] if n and n >= 30 and len(e["root"]) > 1 and .8 <= c["n"] / n <= 1.25 and id(c) not in used and (c["bz"], c["root"]) not in prev]
                C = C if len(C) == 1 else []
            elif n and n >= 15:
                C = [c for c in L if e["bz"] and e["ap0"] in c["ap"] and .6 <= c["n"] / n <= 1.6 and (e["bz"], c["root"]) not in prev]
                C = C if len(C) == 1 else [c for z in e["br"] for c in bb.get((z, e["root"]), ()) if id(c) not in used and .6 <= c["n"] / n <= 1.6]
            else:
                C = []
            if C:
                e["_c"] = max(C, key=lambda c: c["n"]); used.add(id(e["_c"]))
    for e in P:
        c = e.pop("_c", None)
        if c:
            if not same(c["root"], e["root"]):
                e["old"].append(e["name"])    # 이름을 바꾼 회사: 지금 이름은 두고 옛 이름을 적어 둔다
                if back:
                    e["old"][-1] = c["name"]
                else:
                    e["name"] = c["name"]
            e["bz"], e["root"], e["ap0"] = c["bz"], c["root"], c["ap0"]
            e["br"] = e["br"] | c["br"] if back else set(c["br"])   # 표에는 마지막 달의 지점만 남긴다
        x = c["n"] if c else None
        e["v"].append(x) if back else e["v"].insert(0, x)
    return {(c["bz"], c["root"]) for c in now}


def fresh(c, pad=0):
    return {"bz": c["bz"], "root": c["root"], "ap0": c["ap0"], "name": c["name"], "up": c["up"], "upn": c["upn"], "br": set(c["br"]), "old": [], "code": "", "v": [c["n"]] + [None] * pad}


# ---------- 받기 ----------
class Down(RuntimeError):
    """사이트가 안 열림"""


def curl(*a, out=None, tries=5, sec=900):
    for i in range(tries):
        p = subprocess.run(["curl", "-sSfL", "--connect-timeout", "30", "-m", str(sec), "-A", UA, "-e", PAGE, *(["-o", out] if out else []), *a], capture_output=True)
        if not p.returncode:
            return p.stdout.decode("utf-8", "replace")
        time.sleep(6 * (i + 1))
    raise Down(f"못 받음 {a[-1][:90]}: {p.stderr.decode('utf-8', 'replace')[-200:]}")


def files():
    """[(파일 번호, 이름)] 최신부터. 이름 끝의 날짜는 올린 날이고 내용은 그 전달 것"""
    h = curl(PAGE)
    m = re.search(r"fn_fileDataDown\('%s', *'(uddi:[^']+)'" % PK, h)
    n = re.search(r'"alternateName":"([^"]+)"', h)
    if not m or not n:
        raise RuntimeError("공공데이터포털 화면이 바뀌어 최신 파일을 못 찾음")
    t = curl("--data-urlencode", "publicDataPk=" + PK, "--data-urlencode", "publicDataDetailPk=" + m[1], WEB + "/tcs/dss/selectHistAndCsvData.do")
    return [(m[1], n[1])] + re.findall(r'data-public-pk="(uddi:[^"]+)"[^>]*>\s*([^<]+?)\s*<', t)


def before(ym, k=1):
    y, m = map(int, ym.split("-"))
    y, m = divmod(y * 12 + m - 1 - k, 12)
    return f"{y}-{m + 1:02d}"


def ymof(name):
    """파일 이름의 올린 날 → 내용의 달(그 전달)"""
    m = re.search(r"_(20\d\d)(\d\d)\d\d$", name)
    if m:
        return before(f"{m[1]}-{m[2]}")


COL = dict(ym="자료생성년월", name="사업장명", biz="사업자등록번호", st="가입상태", form="형태구분", up="업종코드", ap="적용일", n="가입자수", new="신규취득", loss="상실", sido="광역시도코드", upn="업종코드명")


def slim(pk):
    """한 달 파일을 받아 필요한 칸만: (달, [(이름, 사업자, 상태, 법인1, 업종, 적용일, 가입자, 취득, 상실, 시도, 업종명)])"""
    j = json.loads(curl("--data-urlencode", "publicDataPk=" + PK, "--data-urlencode", "publicDataDetailPk=" + pk, "-d", "atchFileId=&fileDetailSn=1&publicDataTyCode=PR0051", WEB + "/tcs/dss/selectFileDataDownload.do"))
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "f")
        curl(f"{WEB}/cmm/cmm/fileDownload.do?atchFileId={j['atchFileId']}&fileDetailSn={j['fileDetailSn']}&insertDataPrcus=N", out=f)
        enc = "utf-8-sig"
        try:
            open(f, "rb").read(300).decode("utf-8")
        except UnicodeDecodeError as e:
            enc = "cp949" if e.start < 290 else enc
        with open(f, encoding=enc, errors="replace", newline="") as h:
            r = csv.reader(h)
            H = [re.sub(r"\s", "", x) for x in next(r)]
            at = {k: next((i for i, x in enumerate(H) if v in x), None) for k, v in COL.items()}
            miss = [k for k, i in at.items() if i is None and k not in ("sido", "upn")]
            if miss:
                raise RuntimeError(f"파일의 칸 이름이 바뀜: {miss} / {H}")
            K = [at[k] for k in ("name", "biz", "st", "form", "up", "ap", "n", "new", "loss", "sido", "upn")]
            R, yms = [], defaultdict(int)
            for q in r:
                if len(q) >= len(H):
                    yms[q[at["ym"]]] += 1
                    R.append(tuple(q[i].strip().replace("\t", " ") if i is not None else "" for i in K))
    ym = re.sub(r"\D", "", max(yms, key=yms.get))
    return f"{ym[:4]}-{ym[4:6]}", R


def listing():
    """상장사 [(코드, 이름, 업종, 주요 제품, 지역)]"""
    for k in range(12):
        d = datetime.date.today() - datetime.timedelta(k)
        try:
            t = curl(LIST % d, tries=1, sec=60)
        except RuntimeError:
            continue
        R = [r for r in csv.DictReader(io.StringIO(t.lstrip("\ufeff"))) if r.get("Industry") and re.fullmatch(r"\w{6}", r["Code"])]
        if len(R) > 2000:
            return R
    raise RuntimeError("상장사 목록을 못 받음")


# ---------- 쌓아 둔 표 ----------
def load():
    P = []
    with gzip.open(PANEL, "rt", encoding="utf-8") as h:
        to = next(h).strip()
        for l in h:
            q = l.rstrip("\n").split("\t")
            P.append({"bz": q[0], "ap0": q[1], "root": q[2], "name": q[3], "up": q[4], "upn": q[5], "br": set(filter(None, q[6].split(","))), "old": list(filter(None, q[7].split("|"))), "code": q[8], "v": [int(x) if x else None for x in q[9].split(",")]})
    n = max(len(e["v"]) for e in P)
    for e in P:
        e["v"] += [None] * (n - len(e["v"]))
    return to, P


def save(to, P):
    with open(PANEL, "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
        g.write((to + "\n").encode())
        for e in sorted(P, key=lambda e: (e["bz"], e["root"])):
            v = ",".join("" if x is None else str(x) for x in e["v"]).rstrip(",")
            g.write(("\t".join([e["bz"], e["ap0"], e["root"], e["name"], e["up"], e.get("upn", ""), ",".join(sorted(e["br"])), "|".join(e["old"]), e["code"], v]) + "\n").encode())


SIDO = {"서울": "11", "부산": "26", "대구": "27", "인천": "28", "광주": "29", "대전": "30", "울산": "31", "세종": "36", "경기": "41", "강원": "51 42", "충청북": "43", "충북": "43", "충청남": "44", "충남": "44", "전라북": "52 45", "전북": "52 45", "전라남": "46", "전남": "46", "경상북": "47", "경북": "47", "경상남": "48", "경남": "48", "제주": "50"}


FULL = re.compile(r"공업|산업|엔터테인먼트|코퍼레이션|테크놀로지스?".replace("엔", "앤"))
MORE = re.compile(r"(공업|산업|산업개발|개발|건설|그룹|홀딩스|코퍼레이션|엔터테인먼트|인터내셔널|네트웍스?|네트워크|바이오|바이오사이언스|사이언스|사이언시스|사이앤스|제네틱스|테크|테크놀로지스?|앤지니어링|시스템즈?|일렉트로닉스|머티리얼즈|메디칼|메드|제약|음료|식품|보험|생명보험|화재보험|해상보험|해상화재보험|증권|파트너스|인베스트먼트|코리아|글로벌|스튜디오|솔루션|연구소|플레이|스|드)$")


def tag(now, L, had, known):
    """상장사 코드 붙이기: 이미 아는 것(had) → 정식 이름(known.json 의 legal, 없으면 목록 이름)이 같은 묶음 → '목록 이름 + 공업·산업…' 인 묶음 하나.
    같은 이름이 여럿이면 본사 지역, 그다음 인원. {묶음 번호: 코드}"""
    by, pre = defaultdict(list), defaultdict(list)
    for c in now:
        by[c["root"]].append(c); pre[c["root"][:3]].append(c)
    out, miss = {}, []

    def best(H, r):
        s = next((v.split() for k, v in SIDO.items() if (r.get("Region") or "").startswith(k)), [])
        H = [c for c in H if c["n"] >= 5 and id(c) not in out]
        big = lambda Q: max(Q, key=lambda c: c["n"], default=None)
        A, B = [c for c in H if c["sido"] in s], [c for c in H if c["bz"]]
        a, b = big([c for c in A if c["bz"]] or A), big(H)
        if a:                             # 지역이 맞는 곳. 다만 다른 본점이 열 배 넘게 크면 그쪽(본사는 서울, 사람은 공장에 있는 회사)
            b = big(B) if B and big(B)["n"] > a["n"] * 10 else a
        k = canon(r["Name"])              # 목록에는 '태양금속', 정식 이름은 '태양금속공업'
        U = [c for c in pre.get(k[:3], ()) if len(k) > 2 and c["root"].startswith(k) and FULL.fullmatch(c["root"][len(k):]) and c["sido"] in s and id(c) not in out]
        u = max(U, key=lambda c: c["n"], default=None)
        return u if u and b and u["n"] > b["n"] * 3 else b

    for turn in (0, 1, 2):
        for r in list(L) if not turn else list(miss):
            code, k, c = r["Code"], canon(r["Name"]), None
            if turn == 0:                 # known.json 의 bz: 이름이 같은 회사가 여럿이라 본점 번호를 정해 둔 회사
                b = known.get("bz", {}).get(code)
                c = next((c for c in by.get(k, ()) if c["bz"] == b), None) if b else had.get(code)
            elif turn == 1:
                for x in known.get("legal", {}).get(code, r["Name"]).split("|"):
                    c = c or best(by.get(canon(x), ()), r)
            elif len(k) > 2 and code not in known.get("legal", {}):
                H = [c for c in pre.get(k[:3], ()) if c["root"].startswith(k) and MORE.fullmatch(c["root"][len(k):]) and c["n"] >= 30 and id(c) not in out]
                c = H[0] if len({c["root"] for c in H}) == 1 else None
            if c and id(c) not in out:
                out[id(c)] = code
                if turn:
                    miss.remove(r)
            elif not turn:
                miss.append(r)
    return out, miss


def knows():
    """known.json. old 는 사업장마다 새 이름으로 바꿔 가는 중인 회사라 옛 이름을 새 이름으로 읽을 것"""
    k = json.load(open(KNOWN, encoding="utf-8"))
    for a, b in k.get("old", {}).items():
        a, b = canon(a), canon(b)
        _c.clear(); OLD[a] = b
    return k


def names(L, known, P=()):
    o = {canon(x): "" for r in L for x in known.get("legal", {}).get(r["Code"], r["Name"]).split("|")}
    o.update((e["root"], e["bz"]) for e in P if e["code"])
    return o


# ---------- 업종 ----------
RULE = [("반도체", "반도체|웨이퍼|세미콘|세미텍"), ("전자·부품", "디스플레이|OLED|PCB|인쇄회로"), ("전력기기·2차전지", "2차전지|이차전지|축전지|배터리|변압기|배전|전동기|발전기|태양광|연료전지|양극재|음극재|전선|에너지 ?저장|일렉트릭"),
        ("바이오·의료", "의약|의료|제약|바이오|치과|진단|의학|임상|병원|메디|헬스"), ("자동차·부품", "자동차용|자동차 부품|자동차부품|자동차 신품|자동차 및 트레일러|차체|타이어|모빌리티|오토모티브"),
        ("로봇·자율주행", "로봇|로보|자율주행|라이다"), ("조선·방산·기계", "조선|선박|항공기|방산|무기(?! ?(화학|화합|안료))|기계|엔진|중공업|철도|펌프|밸브|공작"), ("여행·레저", "숙박|호텔|카지노|여행|리조트|골프|오락|스포츠 ?시설|항공 ?여객"),
        ("소비재·유통·식품", "식품|사료|음료|화장품|가죽|잡화|코스메틱|의복|의류|패션|소매|백화점|편의점|음식|주류|담배|신발|가구|가전|안경|커피|제과|도축|생활용품|리테일|프랜차이즈|면세|푸드|섬유제품"),
        ("플랫폼·게임·엔터", "게임|방송 ?프로그램|방송업|영화|엔터|음악|음반|연예|웹툰|포털"), ("소프트웨어", "인공지능|소프트웨어|플랫폼|프로그래밍|정보 ?서비스|시스템 통합|정보통신|온라인|방송|오디오|콘텐츠|광고|데이터|클라우드|테크놀로지서비스|컴퓨터 및 주변"),
        ("금융", "은행|증권|보험|손해사정|카드|캐피탈|저축|자산운용|대부|신용|금융판매"), ("전자·부품", "전자 ?부품|전자부품|통신 및 방송 장비|통신장비|컴퓨터|영상 및 음향|측정|광학|센서|전자코일"), ("건설", "건설|건축|토목|공사업|엔지니어링|종합건설"),
        ("화학·소재·철강", "화학|철강|금속|플라스틱|합성|고무|유리|시멘트|콘크리트|종이|펄프|섬유|석유|도료|비철|제철|제강|주물|소재|케미|접착제|머티리얼|머터리얼"),
        ("물류·운송", "물류|로지스|창고|화물|운송|여객|택배|풀필먼트|항공"), ("인력·시설관리", "고용 ?알선|인력|용역|청소|부동산 관리|시설 ?관리|시설 유지|경비|경호|콜센터|텔레마케팅|맨파워|에이치알")]


def sector(e, r, known):
    k = known.get("sector", {}).get(e["code"] or e["root"])
    if k:
        return k
    for t in ([r["Products"], r["Industry"], r["Name"]] if r else [e["name"], e.get("upn", "")]):
        for s, w in RULE:
            if re.search(w, t or ""):
                return s
    return "서비스·기타"


# 업종별 탭에서만 더 잘게 나눈다. themes.json 의 한 줄 = [세부 업종, 이 큰 업종 안에서만, 하는 일에 이 말, 신고 업종에 이 말, 회사 이름]
# 위에서부터 처음 맞는 줄로 정한다. 회사 이름이 가장 먼저고, 뒤의 세 칸이 다 비면 그 큰 업종의 나머지
NOTFINE = "교원|교육|에듀|출판|아카데미|예스24"   # 방문판매·온라인몰로 신고했지만 화장품 회사가 아닌 곳


def themes():
    T = json.load(open(os.path.join(HERE, "themes.json"), encoding="utf-8"))
    return {canon(n): t[0] for t in reversed(T) for n in t[4].split("|") if n}, [t[:4] for t in T if t[1] or t[2] or t[3]]


def fine(e, r, known, T):
    name = r["Name"] if r else e["name"]
    if canon(name) in T[0]:
        return T[0][canon(name)]
    k = sector(e, r, known)
    what = known.get("what", {}).get(e["code"] or e["root"])
    does = [what if isinstance(what, str) else "", r["Products"] if r else "", name]
    kind = (r["Industry"] if r else e.get("upn", "")) or ""
    for s, within, a, b in T[1]:
        if within and k not in within.split("|") or s == "화장품" and re.search(NOTFINE, name):
            continue
        if not a and not b or a and any(re.search(a, t or "") for t in does) or b and re.search(b, kind):
            return s
    return k


# ---------- 고르기 ----------
TREND = "2016-11"      # 업종별 추이가 시작하는 달. 자료가 2015-11부터라 1년 전과 견줄 수 있는 첫 달


def caps():
    """시가총액 {종목코드: 억 원}. 못 받으면 빈칸"""
    for k in range(12):
        try:
            t = curl(LIST.replace("/desc/", "/krx/") % (datetime.date.today() - datetime.timedelta(k)), tries=1, sec=60)
        except RuntimeError:
            continue
        C = {r["Code"]: round(int(r["Marcap"]) / 1e8) for r in csv.DictReader(io.StringIO(t.lstrip("\ufeff"))) if (r.get("Marcap") or "").isdigit()}
        if len(C) > 2000:
            return C
    return {}


def weigh(v, cap, star, known):
    """먼저 보여 줄 회사일수록 큰 값. 인원 규모, 1년 증가율, 3년 증가율, 시가총액(상장사), 이름난 정도(known.json 의 star 0~3)를 더한다"""
    lg = lambda x: math.log10(max(x, 1))
    up = lambda a, b, k: min(max((a / b) ** (1 / k) - 1, 0), 1) ** .5 if a and b else 0
    s = lg(v[0] / 100) + 1.5 * up(v[0], v[12], 1) + (.6 * up(v[0], v[36], 3) if len(v) > 36 else 0)
    if cap:                               # 1천억 0, 1조 1, 10조 2
        s += min(max(lg(cap / 1000), 0), 2.5) * .9
    return s + .75 * star - (0 if known else .6)   # 하는 일을 아직 모르는 회사는 뒤로


def record(v, listed):
    """신고가인가. v 는 최신 달부터. 작은 회사는 더 빨리 늘 때만 넣는다. 한 달 새 JUMP 넘게 뛴 회사는 합병·계열사 이동으로 보고 뺀다"""
    small, big = (50, 100) if listed else (100, 300)
    if len(v) < 13 or not v[0] or not v[12] or v[0] < small or v[0] < max(x for x in v if x is not None):
        return ""
    if not (v[0] >= v[12] * (1.1 if v[0] >= big else 1.3) or (v[0] - v[12] >= 300 and v[0] >= v[12] * 1.05)):
        return ""
    return "jump" if any(a and b and a - b >= max(20 if v[0] >= big else 45, b * JUMP) for a, b in zip(v[:12], v[1:13])) else "ok"


def show(name):
    t = CORP.sub("", re.sub(r"\s*\([^()가-힣]*\)?\s*$", "", unicodedata.normalize("NFKC", name)))
    return re.sub(r"\s+", " ", re.sub(r"(아일랜드)?리미티드(\(영업소\))?$|인크$|피티이엘티디한국지점$|한국지점$", "", t)).strip(" -/") or name


def trend(P, R, known, n):
    """업종별 직원 수와 증가율. TREND 부터 지금까지, 상장·비상장을 합친다.
    q: 실적의 가장 새 분기, e: {업종: [매출 YoY, 영업이익률, 회사 수]}(earned). co 의 상장사는 뒤에 매출 YoY, 영업이익률이 붙는다
    s: {업종: [[달마다 1년 새 증가율(%)], [달마다 직원 수], 견준 회사 수]}, all: 전체 증가율, co: {업종: [[회사, 직원 수, 1년 새 늘어난 사람]]}
    회사는 가장 많던 때 상장 50명·비상장 100명(청소·경비·인력은 300명) 이상.
    증가율은 1년 전에도 있던 같은 회사끼리 견준다. 한 달에 25% 넘게 뛰거나 20% 넘게 준 회사는 합병·분할일 때가 많아 그 해에는 뺀다"""
    A, C, T, K = {}, defaultdict(list), themes(), {}
    for e in P:
        r, key = R.get(e["code"]), e["code"] or e["root"]
        if (e["code"] and not r) or key in known.get("skip", []):
            continue
        kind, v = fine(e, r, known, T), e["v"]
        if r:
            K[e["code"]] = kind
        least = 50 if r else 300 if kind in ("청소·경비·시설관리", "인력·콜센터") else 100
        if max(x or 0 for x in v) < least:
            continue
        a = A.setdefault(kind, [[0] * n, [0] * n, [0] * n, [0] * n])   # 지금, 1년 전, 회사 수, 직원 수
        gain = None
        for m in range(min(n, len(v))):
            q, w = n - 1 - m, v[m:m + 13]
            a[3][q] += w[0] or 0
            if len(w) < 13 or not w[0] or not w[12] or max(w[0], w[12]) < least or any(x and y and not .8 < x / y < 1.25 for x, y in zip(w, w[1:])):
                continue
            a[0][q] += w[0]; a[1][q] += w[12]; a[2][q] += 1
            if not m:
                gain = w[0] - w[12]
        if (v[0] or 0) >= least or gain is not None:
            C[kind].append([known.get("name", {}).get(key) or (r["Name"] if r else show(e["name"])), v[0], gain, e["code"]])
    X, Q, S = earned(K, set(known.get("mix", {})))
    for L in C.values():                  # 상장사에는 가장 새 분기의 매출 YoY 와 영업이익률을 붙인다
        for c in L:
            if q := c.pop():
                w = Q.get(q)
                c += [round(w[0] / w[2] * 100 - 100), round(w[1] / w[0] * 100)] if dart.ok(w) else [None, None]
    up = lambda x, y, c: round(x / y * 100 - 100, 1) if c >= 10 else None   # 견줄 회사가 열 곳이 안 되면 빈칸
    return {"s": {k: [[up(*q) for q in zip(a[0], a[1], a[2])], a[3], a[2][-1]] for k, a in A.items()},
            "all": [up(*(sum(a[i][q] for a in A.values()) for i in range(3))) for q in range(n)],
            "q": X, "e": S, "co": {k: sorted(c, key=lambda x: (-x[1], x[0])) for k, c in C.items()}}


def earned(K, mix):
    """상장사 실적(dart.py)을 업종으로 더한다. K: {종목코드: 업종}, mix: 다른 사업이 매출 대부분이라 뺄 회사
    → 가장 새 분기('3Q26'), 그 분기의 회사별 값, {업종: [[1Q18 부터 분기마다 매출 YoY(%)], [영업이익률(%)], 회사 수]}. 다섯 곳이 안 되는 분기는 빈칸"""
    V = dart.quarters(dart.load())
    new = max(t for v in V.values() for t in v)
    T = [t for y in range(2018, new[0] + 1) for t in ((y, q) for q in (1, 2, 3, 4)) if t <= new]
    S = {}
    for k in sorted(set(K.values()) - {"은행·카드", "증권·자산운용", "보험", "금융 기타", "지주회사"}):
        a = [[V[c][t] for c in K if K[c] == k and c not in mix and c in V and dart.ok(V[c].get(t))] for t in T]
        a = [[sum(x) for x in zip(*L)] + [len(L)] if len(L) >= 5 else None for L in a]
        if a[-1]:
            S[k] = [[x and round(x[0] / x[2] * 100 - 100, 1) for x in a], [x and round(x[1] / x[0] * 100, 1) for x in a], a[-1][4]]
    return f"{new[1]}Q{new[0] % 100}", {c: v[new] for c, v in V.items() if new in v}, S


def pick(to, P, L, known, talk=False):
    R, out, jump, new, C = {r["Code"]: r for r in L}, [], [], [], caps()
    if os.path.exists(DATA):              # 시가총액은 새 달이 올 때만 바꾼다. 날마다 순서가 바뀌어 커밋이 쌓이지 않게
        o = json.load(open(DATA, encoding="utf-8"))
        C.update({d["c"]: d["m"] for d in o["co"] if d.get("m")} if o["to"] == to else {})
    n = max(len(e["v"]) for e in P)
    for e in P:
        r = R.get(e["code"])
        if e["code"] and not r:
            continue                      # 상장폐지·이전 중
        k, key, kind = record(e["v"], bool(r)), e["code"] or e["root"], sector(e, r, known)
        if key in known.get("skip", []) or (e["v"][0] or 0) <= known.get("before", {}).get(key, 0) or (not r and (e["v"][0] or 0) < 300 and kind == "인력·시설관리"):
            k = ""                        # 작은 용역 회사는 계약 하나로 인원이 오르내린다
        if k == "jump":
            jump.append(r["Name"] if r else show(e["name"]))
        if k == "ok":
            d = {"g": "상장" if r else "비상장", "s": kind, "n": known.get("name", {}).get(key) or (r["Name"] if r else show(e["name"]))}
            if r:
                d["c"] = e["code"]
                if C.get(e["code"]):
                    d["m"] = C[e["code"]]
            else:                         # 실적(fin.json)을 찾는 DART 고유번호. 아직 못 정한 회사는 정식 이름
                q = known.get("dart", {}).get(key)
                d.update({} if q == "-" else {"d": q} if q else {"l": e["name"]})
            w = known.get("what", {}).get(key)   # 하는 일 한 줄. 아직 적지 않은 회사는 신고한 업종을 그대로
            if not w:
                w = r["Products"].strip(" -") if r else (e.get("upn") or "").split("/")[-1].strip()
                w = "" if re.search("미존재|해당없음", w) else re.sub(r"\s+", " ", w)[:40]
                w = "신고 업종: " + w if w and not r else w
                new.append((key, d["n"], w))
            if w:
                d["w"] = w
            d["q"] = round(weigh(e["v"], d.get("m"), known.get("star", {}).get(key, 0), key in known.get("what", {}) or r) * 100)
            d["v"] = e["v"][::-1]
            while d["v"][0] is None:
                d["v"].pop(0)
            out.append(d)
    out.sort(key=lambda d: (d["g"] != "상장", -d["v"][-1], d["n"]))
    seen = defaultdict(int)
    for d in out:                         # 이름이 같은 두 회사
        seen[d["n"]] += 1
        if seen[d["n"]] > 1:
            d["n"] += f" {seen[d['n']]}"
    k = (int(to[:4]) - int(TREND[:4])) * 12 + int(to[5:]) - int(TREND[5:]) + 1
    json.dump({"from": before(to, n - 1), "to": to, "ind": {"from": TREND, **trend(P, R, known, k)}, "co": out}, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(f"{to}: 상장 {sum(d['g'] == '상장' for d in out)}곳, 비상장 {sum(d['g'] != '상장' for d in out)}곳. 한 번에 뛴 {len(jump)}곳은 뺌: {', '.join(jump)}")
    print(f"설명이 없는 회사 {len(new)}곳(known.json 의 what 에 적는다):", "; ".join(" | ".join(q) for q in new))
    return out, new


def code(P, now, L, known):
    """새 달 묶음 now 에 상장 코드를 붙이고, 아직 안 쌓던 회사를 더한다"""
    at = {(c["bz"], c["root"]): c for c in now}
    ref = {(e["bz"], e["root"]): e for e in P if e["v"][0]}
    T, miss = tag(now, L, {e["code"]: at[k] for k, e in ref.items() if e["code"] and k in at}, known)
    m = max((len(e["v"]) for e in P), default=1)
    for k, c in at.items():
        t, e = T.get(id(c), ""), ref.get(k)
        if not e and (t or c["n"] >= FLOOR):
            e = fresh(c, m - 1); P.append(e)
        if e:
            e["code"], e["up"] = t, c["up"]
            e["upn"] = c.get("upn", "") or e.get("upn", "")
    return miss


def update():
    """새 달이 있으면 표에 붙이고, 있든 없든 data.json 은 다시 고른다. 공공데이터포털이 안 열리면 쌓아 둔 표로 고르고 다음 날 다시 본다"""
    to, P = load()
    known, L, F, was = knows(), listing(), [], to
    try:
        F = [(ymof(n), pk) for pk, n in files()]
    except Down as e:
        print("공공데이터포털이 안 열림:", e)
    if F and not F[0][0]:
        raise RuntimeError("새 파일의 이름 모양이 바뀌어 어느 달인지 모름")
    new = sorted((m, pk) for m, pk in F if m and m > to)
    for m, pk in new:
        try:
            ym, R = slim(pk)
        except Down as e:
            print("새 파일을 못 받음:", e)
            break
        if ym != before(to, -1):
            raise RuntimeError(f"달이 이어지지 않음: {to} 다음에 {ym}")
        a = sum(e["v"][0] or 0 for e in P)
        now = month(R, names(L, known, P), owner(P, known))
        grow(P, now, False, {(e["bz"], e["root"]) for e in P if e["v"][0]})
        b, both = sum(e["v"][0] or 0 for e in P), sum(1 for e in P if e["v"][0] and e["v"][1])
        print(f"{ym}: 사업장 {len(R):,}개, 이어진 회사 {both:,}곳, 인원 {a:,} → {b:,}")
        if len(R) < 450000 or not .97 < b / a < 1.03:
            raise RuntimeError("전달과 너무 달라 넣지 않음. 파일을 눈으로 확인할 것")
        miss = code(P, now, L, known)
        P = [e for e in P if e["code"] or any((x or 0) >= FLOOR for x in e["v"][:24])]
        to = ym
        print("못 찾은 상장사", len(miss), ", ".join(r["Name"] for r in miss))
    pick(to, P, L, known)
    if to != was:
        save(to, P)
        return
    today = datetime.date.today().isoformat()
    print("새 달 없음")
    if today[8:] == "28" and to < before(today[:7]):   # 보통 26일 전에 올라온다. 하루만 알린다
        return f"공공데이터포털에 {before(today[:7])} 자료를 아직 못 받음"


def read(f):
    with gzip.open(f, "rt", encoding="utf-8") as h:
        for l in h:
            yield l.rstrip("\n").split("\t")


def owner(P, known={}):
    o = defaultdict(set, {a: {b} for a, b in known.get("branch", {}).items()})
    for e in P:
        for b in e["br"] if e["bz"] else ():
            o[b].add(e["bz"])
    return dict(o)


def part(a):
    f, nm, own, keep = a                  # keep: 쌓는 회사의 번호와, 번호가 빈 회사의 이름
    return [c for c in month(read(f), nm, own) if (c["bz"] or c["root"]) in keep or c["root"] in keep]


def build(d):
    os.makedirs(d, exist_ok=True)
    ix = os.path.join(d, "index.json")    # 파일 번호 → 달
    have = json.load(open(ix)) if os.path.exists(ix) else {}
    for pk, n in files():
        if pk not in have:
            ym, R = slim(pk)
            f = os.path.join(d, ym.replace("-", "") + ".tsv.gz")
            if not os.path.exists(f):     # 같은 달이 두 번 있으면 나중에 올린 것
                with gzip.open(f, "wt", encoding="utf-8", compresslevel=5) as h:
                    h.writelines("\t".join(q) + "\n" for q in R)
            have[pk] = ym
            json.dump(have, open(ix, "w"))
            print("받음", n, ym, len(R), flush=True)
    M = sorted(set(have.values()), reverse=True)
    if M != [before(M[0], k) for k in range(len(M))]:
        raise RuntimeError(f"빠진 달이 있음: {M}")
    known, L, P, F = knows(), listing(), [], [os.path.join(d, m.replace("-", "") + ".tsv.gz") for m in M]
    for _ in 0, 1, 2:                     # 한 번은 상장사 본점을 찾고, 두 번은 이름이 겹치는 지점을 그 본점에 붙인다
        nm = names(L, known, P)
        P = []
        now = month(read(F[0]), nm, owner(P, known))
        miss = code(P, now, L, known)
    print("회사", len(P), "상장", sum(1 for e in P if e["code"]), "못 찾은 상장사", len(miss), ", ".join(r["Name"] for r in miss), flush=True)
    keep, own, prev = {e["bz"] for e in P if e["bz"]} | {e["root"] for e in P}, owner(P, known), {(c["bz"], c["root"]) for c in now}
    del now
    with multiprocessing.Pool(int(os.environ.get("CPU", 3))) as pool:
        for e in P:
            e["now"] = e["bz"], e["root"], e["ap0"], e["br"]
        for m, now in zip(M[1:], pool.imap(part, [(f, nm, own, keep) for f in F[1:]])):
            prev = grow(P, now, True, prev)
            print(m, sum(1 for e in P if e["v"][-1]), sum(e["v"][-1] or 0 for e in P), flush=True)
    for e in P:
        e["bz"], e["root"], e["ap0"], e["br"] = e.pop("now")
    save(M[0], P)
    pick(M[0], P, L, known)


if __name__ == "__main__":
    a = sys.argv[1:] or ["update"]
    if a[0] == "build":
        build(a[1])
    elif a[0] == "pick":
        t, P = load()
        pick(t, P, listing(), knows())
    else:
        bad = update()
        if bad:
            sys.exit(bad)
