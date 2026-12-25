"""상장사 전체의 분기 매출·영업이익(금융감독원 재무정보 일괄다운로드) → sales.json.gz. 업종별 탭의 매출 YoY 와 영업이익률에 쓴다

  python3 dart.py update         새 분기나 고쳐 올린 최근 분기가 있으면 받는다(워크플로가 부른다). 열쇠는 없다
  python3 dart.py add <폴더>     받아 둔 zip 들을 넣는다

파일이 느려(4MB에 몇 분) 받은 것은 sales.json.gz 에 쌓고, nps 가지에 panel.tsv.gz 와 함께 둔다.
한 파일에 전년 같은 분기도 있어 2018·2020·2022·2024 년과 최근 두 해만 있으면 모든 분기가 이어진다.
sales.json.gz: {f: {분기: 파일 이름}, d: {분기: {종목코드: [연결이면 1, 매출, 영업이익]}}}. 금액은 원,
  1~3분기는 [석 달, 전년 석 달, 누적, 전년 누적], 4분기는 [한 해, 전년 한 해]
"""
import glob, gzip, json, os, re, subprocess, sys, tempfile, time, zipfile
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SALES = os.path.join(HERE, "sales.json.gz")
WEB = "https://opendart.fss.or.kr"
PAGE = WEB + "/disclosureinfo/fnltt/dwld/main.do"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"
RC = {"ifrs-full_Revenue", "ifrs_Revenue"}
RN = re.compile(r"(매출액?|영업수익|수익|수익\(매출액\)|매출및영업수익|매출액\(영업수익\)|영업수익\(매출액\)|매출\(영업수익\))$")
ON = re.compile(r"영업(이익|손실|손익|순손익)(\((손실|이익)\))?$")


def load():
    return json.load(gzip.open(SALES, "rt", encoding="utf-8")) if os.path.exists(SALES) else {"f": {}, "d": {}}


def save(S):
    with open(SALES, "wb") as f, gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as g:
        g.write(json.dumps(S, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode())


def parse(path, k):
    """손익계산서 zip 하나 → {종목코드: [연결이면 1, 매출, 영업이익]}. 12월 결산, 원화 회사만"""
    D = {}
    for i in (z := zipfile.ZipFile(path)).infolist():
        n = i.filename if i.flag_bits & 0x800 else i.filename.encode("cp437", "replace").decode("cp949", "replace")
        con, H = int("연결" in n), None
        for ln in z.open(i):
            c = ln.decode("cp949", "replace").rstrip("\r\n").split("\t")
            if H is None:
                h = [x.replace(" ", "") for x in c]
                at = lambda a, b="": next((j for j, x in enumerate(h) if x.startswith(a) and x.endswith(b)), None)
                H = [h.index(a) if a in h else None for a in ("당기", "전기")] if k.endswith("4Q") else [at("당기", "3개월"), at("전기", "3개월"), at("당기", "누적"), at("전기", "누적")]
                if H[0] is None and len(h) >= 16 and h[12].startswith("당기") and not k.endswith("4Q"):
                    H = [12, 14, 13, 15]  # 머리글을 재무상태표 것으로 잘못 단 파일. 칸 차례는 같다
                if H[0] is None:
                    raise RuntimeError(f"{k} 표의 머리글이 바뀜: {h[9:]}")
                continue
            if len(c) < 13 or c[6].strip() != "12" or c[9] != "KRW":
                continue
            nm = re.sub(r"^[ⅠⅡⅢⅣIVX\d]+\.", "", re.sub(r"\s", "", c[11]))
            nm = re.sub(r"\(주석?.*\)$", "", nm)
            t = ("r", 0) if c[10] in RC else ("o", 0) if c[10] == "dart_OperatingIncomeLoss" else ("r", 1) if RN.match(nm) else ("o", 1) if ON.match(nm) else None
            if not t:
                continue
            v = []
            for j in H:
                s = c[j].replace(",", "").strip() if j is not None and j < len(c) else ""
                v.append(int(s) if re.fullmatch(r"-?\d+", s) else None)
            e = D.setdefault(c[1].strip("[]"), {}).setdefault(con, {})
            if any(x is not None for x in v) and (t[0] not in e or e[t[0]][0] > t[1]):   # 표준 계정이 먼저, 없으면 이름
                e[t[0]] = t[1], v
    R = {}
    for c, e in D.items():
        s = next((s for s in (1, 0) if len(e.get(s, {})) == 2), None)
        if s is not None:
            R[c] = [s, e[s]["r"][1], e[s]["o"][1]]
    return R


def curl(jar, *a, sec=60):
    p = subprocess.run(["curl", "-sSfL", "--connect-timeout", "30", "-m", str(sec), "-A", UA, "-e", PAGE, "-b", jar, "-c", jar, *a], capture_output=True)
    if p.returncode:
        raise RuntimeError(f"못 받음 {a[-1][:90]}: {p.stderr.decode('utf-8', 'replace')[-200:]}")
    return p.stdout.decode("utf-8", "replace")


def update():
    S = load()
    with tempfile.TemporaryDirectory() as tmp:
        jar = os.path.join(tmp, "c")
        curl(jar, PAGE)
        L = dict(sorted((m[1], m[0]) for m in re.finditer(r"(20\d\d_[1-4]Q)_PL_\d{14}\.zip", curl(jar, "-X", "POST", "-d", "", WEB + "/disclosureinfo/fnltt/dwld/list.do"))))
        if not L:
            raise RuntimeError("일괄다운로드 화면이 바뀌어 목록을 못 찾음")
        for k in list(L)[-2:][::-1]:      # 최근 두 분기만 고쳐 올린 것까지 따라간다
            if S["f"].get(k) == L[k]:
                continue
            f = os.path.join(tmp, L[k])
            for i in range(3):            # 끊기면 받은 데부터 다시
                try:
                    curl(jar, "-o", f, WEB + "/cmm/downloadFnlttZip.do?fl_nm=" + L[k], sec=600)
                    if zipfile.is_zipfile(f):
                        break
                except RuntimeError as e:
                    print(e)
                time.sleep(5)
            else:
                print(k, "못 받음. 다음 날 다시")
                continue
            put(S, k, f)
            save(S)


def put(S, k, f):
    R, old = parse(f, k), S["d"].get(k, {})
    if len(R) < max(1500, len(old) * .95):    # 아직 덜 모인 분기
        print(k, f"{len(R)}곳뿐이라 넣지 않음")
        return
    S["f"][k], S["d"][k] = os.path.basename(f), R
    print(k, f"{len(R):,}곳")


def quarters(S):
    """{종목코드: {(해, 분기): [매출, 영업이익, 전년 매출, 전년 영업이익]}}. 4분기는 한 해에서 3분기 누적을 뺀 것"""
    V, D = defaultdict(dict), S["d"]
    for k, R in D.items():
        y, q = int(k[:4]), int(k[5])
        for c, (s, r, o) in R.items():
            if q < 4:
                n = [r[0], o[0], r[1], o[1]]
                if q == 1:
                    n = [b if a is None else a for a, b in zip(n, [r[2], o[2], r[3], o[3]])]
            else:
                a = D.get(f"{y}_3Q", {}).get(c)
                if not a or a[0] != s:
                    continue
                n = [None if x is None or w is None else x - w for x, w in ((r[0], a[1][2]), (o[0], a[2][2]), (r[1], a[1][3]), (o[1], a[2][3]))]
            if n[0] is not None and n[1] is not None:
                V[c][y, q] = n
    for Q in V.values():                  # 받지 않은 해는 이듬해 보고서에 적힌 전년 값으로
        for (y, q), n in list(Q.items()):
            if (y - 1, q) not in Q and n[2] is not None and n[3] is not None:
                Q[y - 1, q] = [n[2], n[3], None, None]
        for (y, q), n in Q.items():
            if n[2] is None and (y - 1, q) in Q:
                n[2:] = Q[y - 1, q][:2]
    return V


def ok(n):
    """견줄 수 있는 값. 전년의 여섯 배가 넘거나 6분의 1이 안 되면 공시의 단위가 틀린 것일 때가 많다"""
    return n and None not in n and n[0] > 0 and n[2] > 0 and 1 / 6 < n[0] / n[2] < 6


if __name__ == "__main__":
    if sys.argv[1:2] == ["add"]:
        S = load()
        for f in sorted(glob.glob(os.path.join(sys.argv[2], "*.zip"))):
            if zipfile.is_zipfile(f):
                put(S, os.path.basename(f)[:7], f)
        save(S)
    else:
        update()
