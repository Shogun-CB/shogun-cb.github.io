"""업계 지표 자료(industry.json) 갱신. GitHub Actions(.github/workflows/tech-industry.yml)가 매일 돌린다.

flash   관세청 10일 단위 잠정치: 1~10일·1~20일·월 전체 반도체·컴퓨터 주변기기 수출, 반도체 장비 수입
kcs     관세청 확정치: 디램·묶음 메모리(HBM)·낸드 수출액과 kg당 값, 기판·부품, 반도체 장비 수입(나라별)·수출, 변압기·케이블 수출
nl      유로스타트: 네덜란드(ASML) 반도체 장비 수출, 받는 나라별
us      미국 통계청 수입 통계 원자료: 서버(HS 847150·847180)와 대형 변압기(850423), 보낸 나라별
tw      대만 거래소 월매출: 티에스엠시와 AI 공급망 묶음별 합계
cloud   어닝사무라이가 모은 아마존·구글 클라우드 매출, 마이크로소프트 보도자료의 애저 성장률
rpo     미국 증권거래위원회: 클라우드·메모리·전력장비·반도체 설계 소프트웨어 회사 수주잔고. 아마존은 분기보고서 문장에서 읽는다
cash    미국 증권거래위원회: 빅테크 5사 영업현금·설비투자·감가상각비, 칩 회사 재고일수
peers   어닝사무라이가 모은 광통신·저장장치·전력장비 회사 분기 매출
fred    세인트루이스 연준: 변압기·배전반 생산자물가, 전기장비 신규 수주·수주잔고, 반도체·서버 값, 미국 반도체·컴퓨터 생산, 천연가스·우라늄 값
copper  세계은행 월평균 구리 값
plant   미국 에너지정보청 860M: 새로 지을 발전소 계획 용량, 연료별
layoff  챌린저 그레이 월간 보고서 글: 미국 기업 감원 계획과 그중 AI를 까닭으로 든 수
sevco   에포크 AI: 회사별 심각한(7점 이상) 신규 취약점. CVE 공식 기록을 회사별로 나눈 표
gov     미국 연방 지출 공개 사이트: 팔란티어가 받은 정부 계약 금액
debt    미국 증권거래위원회: 빅테크 5사 장기 빚
night   미국 에너지정보청 전력망 시간별 자료(EIA-930): 데이터센터가 몰린 구역의 새벽 전력 수요, 1년 평균
elecp   미국 에너지정보청 861M: 미국·버지니아 전기요금, 데이터센터가 몰리는 주의 상업용 전력 판매
jpx     일본 재무성 무역통계: 반도체 장비 국가별 수출
two     대만 경제부: 서버·통신장비와 반도체·전자부품 수출수주
twx     대만 재정부: 서버·통신장비와 반도체·전자부품 수출
twm     대만 재정부: 반도체 장비 수입(HS 848620)
epoch   에포크 AI(CC BY 4.0): 미국 개발자 취업자, 영국 해킹 유출 신고, 논문에 AI를 썼다고 밝힌 비율, 오픈AI·앤트로픽 채용공고
eci     에포크 AI(CC BY 4.0): AI 모델 벤치마크 종합 점수, 그달까지 최고점
hub     허깅페이스 모델 목록: 공개 모델을 고쳐 올린 사람 수, 바탕이 된 모델별
csco    어닝사무라이가 모은 시스코 보안 매출
fcf     미국 증권거래위원회: 보안 6사 현금흐름과 직원 주식 보상이 매출에서 차지하는 비중
book    미국 증권거래위원회 8-K: 액센츄어·코그니전트 신규 수주
tsm     미국 증권거래위원회 6-K: TSMC 분기 연결 보고서의 용도별·공정별 매출
amat    미국 증권거래위원회 8-K: 어플라이드 장비 매출의 파운드리·로직, 디램, 낸드 구분
gast    미국 증권거래위원회 10-Q·10-K·8-K: GE버노바 가스터빈 수주·출하·신규 계약, 수주잔고와 슬롯 예약(GW)
mpsv    미국 증권거래위원회 8-K: 모놀리식파워 용도별 매출(데이터센터, PC·스토리지, 자동차, 통신, 산업, 소비자 가전)
fabc    미국 증권거래위원회 6-K·10-Q, 삼성전자 IR 발표 자료, 전자공시: 삼성전자·TSMC·SK하이닉스·마이크론·인텔 분기 설비투자
pltr    미국 증권거래위원회 10-Q·10-K·8-K: 팔란티어 부문별 매출(미국·해외, 민간·정부)과 신규 계약액
util    미국 증권거래위원회 6-K, 홍콩거래소 분기 실적 공시: 파운드리 공장 가동률(UMC·SMIC·화홍반도체)
tst     어드반테스트 분기 발표 자료, 미국 증권거래위원회 공시 원자료(XBRL): 어드반테스트·테라다인 테스트 장비 매출(SoC용·메모리용)
hdd     미국 증권거래위원회 10-Q·10-K: 시게이트 하드디스크 출하 용량(엑사바이트)
dello   델 투자자 자료실의 실적 발표 자료와 콜 원고: 델 AI 서버 수주잔고·신규 주문·출하
eme     미국 증권거래위원회 10-Q·10-K, 엠코 실적 발표 자료: 엠코 데이터센터·통신 공사 매출과 수주잔고
fix     미국 증권거래위원회 공시: 컴포트시스템즈 수주잔고와 테크 고객 매출
aph     미국 증권거래위원회 공시: 암페놀 신규 주문과 매출 (1Q26 앞의 주문은 어닝콜)
cls     미국 증권거래위원회: 셀레스티카 네트워크·서버 장비(CCS 부문) 매출
cien    미국 증권거래위원회: 시에나 수주잔고
rli     에포크 AI 벤치마크 묶음의 Remote Labor Index: 프리랜서 일감을 AI 가 끝낸 비율, 회사별 최고
aei     앤트로픽 경제 지수(허깅페이스): 클로드에 맡긴 일의 크기와 직종
mcp     공식 MCP 레지스트리: 처음 MCP 서버를 올린 사이트 수(한 달에 한 번만 받음)
rps     세인트루이스 연준 자료실: 미국인 생성형 AI 사용 설문(업무·전체)
webs    HTTP Archive: 쇼피파이·버셀·윅스 같은 서비스로 만든 웹사이트 수(폰 조사, 매달)
beige   미국 연준 베이지북: 데이터센터·AI를 말한 지역 수(12곳 중, 1년에 8번)
bics    영국 통계청 기업 조사(BICS): 직원 수별 AI 사용 기업 비중(석 달마다)
mlp     MLCommons 저장소: AI 칩 1장당 추론 속도(엔비디아·AMD, 반년마다)
expl    미국 사이버보안청 vulnrichment 와 PoC-in-GitHub: 공격 코드가 공개된 취약점
anet    미국 증권거래위원회 공시 원자료(XBRL): 아리스타 이연매출과 구매 약정
besi    베시 홈페이지 분기 발표문: 반도체 패키징(본딩) 장비 신규 수주
cloudm  미국 증권거래위원회 8-K: AWS·구글 클라우드 부문 매출과 영업이익
metad   미국 증권거래위원회 8-K·10-Q: 메타 광고 매출, 광고 노출 수·평균 단가 증감률
gads    미국 증권거래위원회 10-Q: 구글 검색 광고 클릭 수·클릭당 단가 증감률, 검색 매출
fbil    미국 증권거래위원회 8-K: 포티넷 청구액과 다음 분기 청구액 가이던스
nrr     미국 증권거래위원회 분기·연간 보고서: 보안·소프트웨어 회사의 순매출유지율(NRR)
cust    미국 증권거래위원회 공시 문장: 1년에 10만 달러 넘게 내는 고객 수(루브릭·센티넬원)
lease   미국 증권거래위원회 공시 문장: 빅테크가 맺어 놓고 아직 시작하지 않은 리스 약정
nvsup   미국 증권거래위원회 공시 문장: 엔비디아가 부품·생산 능력에 쓰기로 약속한 돈
dlr     디지털 리얼티 실적 발표문: 데이터센터 신규 임대 계약액(회사 몫)과 재계약 임대료 인상률
fast    미국 국립표준기술연구소·사이버보안청: 공개 일주일 안에 공격이 확인된 취약점
aivul   미국 국립표준기술연구소: AI 제품에서 나온 취약점(설명에 든 말로 찾음)
govs    미국 연방 지출 공개 사이트: 보안 용역과 구독 계약 금액
twe     대만 에너지서 열린 자료: 전자·전력설비 제조업의 월 전기 사용량
seg     미국 증권거래위원회 공시 원자료(XBRL): 데이터센터 매출(브로드컴 AI 반도체는 8-K 문장), 중국 매출 비중, 마이크론 디램·낸드, 델 서버, 광통신 부품, 발전기, 오라클 클라우드 인프라

지난 달까지 다 받아 둔 느린 자료(us·tw·plant)의 원본 합계는 industry_raw.json 에 쌓는다.
사용: python3 industry.py [이름 ...]   (없으면 전부). 실패한 자료는 기존 값을 둔다. 새 숫자가 제때 안 나오면 실패로 남긴다
"""
import calendar, collections, concurrent.futures, csv, datetime, html, io, json, os, re, statistics, subprocess, sys, tarfile, tempfile, time, urllib.error, urllib.parse, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import update as U
from update import get
from world import level, refused

DATA, RAW = os.path.join(HERE, "industry.json"), os.path.join(HERE, "industry_raw.json")
KST = datetime.timezone(datetime.timedelta(hours=9))
NOW = datetime.datetime.now(KST)
THIS = NOW.strftime("%Y-%m")
add_m = U.add_m
ES = "https://raw.githubusercontent.com/CBturbomax/Earning-Samurai-Calendar/main/data/"


def span(a, b):
    out = []
    while a <= b:
        out.append(a); a = add_m(a, 1)
    return out


def num(s):
    s = str(s or "0").replace(",", "").strip()
    return float(s) if s not in ("", "-") else 0.0


def cal(end):
    m = datetime.date.fromisoformat(end) - datetime.timedelta(days=45)
    return "%dQ%02d" % ((m.month + 2) // 3, m.year % 100)


def qkey(q):
    return int(q[2:]) * 4 + int(q[0])


def table(src, scale=1e6, start="1Q18", nd=0):
    """{이름: {분기: 값}} → {"x": [...], "v": {...}} 처음 분기부터 빠짐없이"""
    last = max((q for s in src.values() for q in s), key=qkey)
    x = [start]
    while x[-1] != last:
        n = qkey(x[-1]) + 1
        x.append("%dQ%02d" % ((n - 1) % 4 + 1, (n - 1) // 4))
    r = lambda v: None if v is None else round(v / scale, nd) if nd else round(v / scale)
    return {"x": x, "v": {n: [r(s.get(q)) for q in x] for n, s in src.items()}}


def keep(old, new, name):
    """전보다 값이 줄었으면 자료 모양이 바뀐 것으로 보고 멈춘다"""
    for n, v in (old or {}).get("v", {}).items():
        a, b = sum(z is not None for z in v), sum(z is not None for z in new["v"].get(n, []))
        if b < a:
            raise RuntimeError("%s %s: 전보다 값이 줄어듦 %d → %d" % (name, n, a, b))
    return new


# ---------- 관세청 ----------
def trade(path, params):
    j = json.loads(get("https://tradedata.go.kr/cts/hmpg/" + path, urllib.parse.urlencode(params).encode(), {
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8", "X-Requested-With": "XMLHttpRequest",
        "Referer": "https://tradedata.go.kr/cts/index.do"}, timeout=45, tries=4))
    return j["items"]


def flash(d, raw):
    out = {}
    for io_, cols in (("E", {"반도체": "01", "컴퓨터 주변기기": "08"}), ("I", {"반도체 장비 수입": "05"})):
        got = collections.defaultdict(dict)
        for y in range(2019, NOW.year + 1):
            for r in trade("retrieveTentativeValues.do", {"statsKind": "ETS_MNK_1050000A", "imexTpcd": io_, "priodKind": "MON", "priodFr": "%d01" % y,
                           "priodTo": min("%d12" % y, NOW.strftime("%Y%m")), "priodDate": "", "selectPaging": "1", "showPagingLine": "500", "sortColumn": "", "sortOrder": ""}):
                m = re.sub(r"\D", "", str(r.get("priodMon") or ""))[:6]
                e = re.findall(r"\d+", str(r.get("priodDt") or ""))
                if len(m) == 6 and e:
                    w = {10: "10", 20: "20"}.get(int(e[-1]), "all")
                    for n, c in cols.items():
                        v = num(r.get("itemUsdAmt" + c))
                        if v > 0: got[n][(m[:4] + "-" + m[4:], w)] = round(v / 1e3)
        for n, g in got.items():
            last = max(m for m, _ in g)
            x = span("2019-01", last)
            out[n] = {"x": x, **{w: [g.get((m, w)) for m in x] for w in ("10", "20", "all")}}
    a = out["반도체"]
    if None in a["20"][:-1] or None in a["all"][:-1] or not 5000 < a["20"][-2] < 200000:
        raise RuntimeError("10일 잠정치가 비었거나 이상함: %s" % {k: v[-3:] for k, v in a.items()})
    d["flash"] = out


KCS = {"디램": "8542321010", "묶음 메모리": "8542323000", "낸드": "8542321030", "기판": "853400", "적층세라믹콘덴서": "853224", "동박적층판": "741021",
       "반도체 장비": "848620", "후공정·이송 장비": "848640", "대형 변압기": "850423", "중형 변압기": "850422", "전력 케이블": "854460",
       "서버": "847150", "컴퓨터 부품": "847330", "SSD": "852351", "검사 장비": "903082"}
CTY = {"묶음 메모리": ("exp", ["대만", "홍콩", "중국", "말레이시아", "베트남"]), "반도체 장비": ("imp", ["네덜란드", "일본", "미국", "싱가포르", "말레이시아"]),
       "대형 변압기": ("exp", ["미국"])}


def hs(code, kind, fr, to):
    c = "HS%d_SGN" % len(code)
    return [r for r in trade("retrieveTrade.do", {"priodKind": "MON", "priodFr": fr.replace("-", ""), "priodTo": to.replace("-", ""), "statsBase": "acptDd",
            "showPagingLine": "5000", "sortColumn": "", "sortOrder": "", "tradeKind": "ETS_MNK_1020000" + kind, "ttwgTpcd": "1000",
            "hsSgnGrpCol": c, "hsSgnWhrCol": c, "hsSgn": code}) if re.fullmatch(r"\s*\d{4}\.\d{2}\s*", str(r.get("priodTitle") or ""))]


def kcs(d, raw):
    R = raw.setdefault("kcs", {})
    end = add_m(THIS, -1)
    for n, code in KCS.items():
        for kind in "AE" if n in CTY else "A":
            S = R.setdefault(n + kind, {})
            have = max(S, default="")
            fr = "2018-01" if not have else add_m(have, -5)       # 정정치까지 최근 반년은 다시
            if have == end and NOW.weekday() and "force" not in sys.argv:
                continue
            new = collections.defaultdict(dict)
            while fr <= end:
                to = min(end, fr[:4] + "-12")
                for r in hs(code, kind, fr, to):
                    m = r["priodTitle"].strip().replace(".", "-")
                    if kind == "A":
                        new[m] = {"e": num(r["expUsdAmt"]), "w": num(r["expTtwg"]), "i": num(r["impUsdAmt"])}
                    else:
                        new[m][r["cntyNm"].strip()] = [num(r["expUsdAmt"]), num(r["impUsdAmt"])]
                fr = add_m(to, 1)
                time.sleep(.3)
            for m, v in new.items():
                if m not in S and S and not v:
                    continue
                S[m] = v if kind == "A" else {c: v.get(c, [0, 0]) for c in CTY[n][1]}
            miss = [m for m in span("2018-01", max(S)) if m not in S]
            if miss:
                raise RuntimeError("관세청 %s 빠진 달 %s" % (n, miss[:5]))
    last = min(max(S) for S in R.values())
    x = span("2018-01", last)
    A = lambda n, f, k=1e3: [round(R[n + "A"][m][f] / k, 1) for m in x]                    # 천 달러 → mil USD
    o = {"x": x, "exp": {n: A(n, "e") for n in KCS if n != "반도체 장비" }, "imp": {n: A(n, "i") for n in ("반도체 장비", "서버", "검사 장비")},
         "eq": {"전공정 장비": A("반도체 장비", "e"), "후공정·이송 장비": A("후공정·이송 장비", "e")},
         "unit": {n: [round(R[n + "A"][m]["e"] / R[n + "A"][m]["w"] / 1e3, 1) if R[n + "A"][m]["w"] else None for m in x] for n in ("디램", "묶음 메모리", "낸드")}}   # 천 USD/kg
    for n, (f, cs) in CTY.items():
        o[n + " 나라별"] = {c: [round(R[n + "E"][m][c][f == "imp"] / 1e3, 1) for m in x] for c in cs}
        tot = o["imp" if f == "imp" else "exp"][n]
        if any(sum(v[i] for v in o[n + " 나라별"].values()) > tot[i] * 1.01 + 1 for i in range(len(x))):
            raise RuntimeError("관세청 %s: 나라 합이 전체보다 큼" % n)
    d["kcs"] = o


# ---------- 유로스타트 ----------
def nl(d, raw):
    P = {"KR": "한국", "TW": "대만", "CN": "중국", "US": "미국", "JP": "일본"}
    g = collections.defaultdict(dict)
    for y in range(2017, NOW.year + 1, 3):
        t = get("https://ec.europa.eu/eurostat/api/comext/dissemination/sdmx/2.1/data/DS-045409/M.NL.%s.848620.2.VALUE_IN_EUROS?format=SDMX-CSV&startPeriod=%d-01&endPeriod=%d-12"
                % ("+".join(P), y, min(y + 2, NOW.year)), timeout=180).decode("utf-8-sig")
        for r in csv.DictReader(io.StringIO(t)):
            if r["OBS_VALUE"]:
                g[P[r["partner"]]][r["TIME_PERIOD"]] = float(r["OBS_VALUE"]) / 1e6
    last = max(m for s in g.values() for m in s)
    x = span("2017-01", last)
    v = {n: [g[n].get(m, 0) for m in x] for n in P.values()}
    if sum(s[-1] for s in v.values()) < 100:
        raise RuntimeError("네덜란드 %s 값이 너무 작음" % last)
    d["nl"] = keep(d.get("nl"), {"x": x[2:], "v": {n: [round(sum(s[i - 2:i + 1]) / 3) for i in range(2, len(x))] for n, s in v.items()}}, "nl")   # 석 달 평균, mil EUR


JPX = "https://www.e-stat.go.jp/stat-search/files?page=1&layout=datalist&toukei=00350300&tstat=000001013141&cycle=1&tclass1=000001013180&tclass2=000001013181&cycle_facet=cycle&tclass3val=0&metadata=1&data=1"


def jpx(d, raw):
    """일본 재무성 무역통계 품목별·국가별 수출(정부통계 포털 파일, 열쇠 없음). HS 848620 만 쓴다: 디스플레이 장비(848630)와 부품(848690)은 빠진다.
    해마다 84·85류 파일 하나(6MB)에 1월부터의 달이 모두 들어 있다. 새 달이 나오면 파일 번호나 공개일이 바뀐다"""
    P = {"103": "한국", "106": "대만", "105": "중국", "304": "미국", "112": "싱가포르"}
    R = raw.setdefault("jpx", {})
    yy = {int(y): m for y, m in re.findall(r"year=(\d{4})0&(?:amp;)?month=(\d+)", get(JPX, timeout=90).decode("utf-8", "replace"))}
    if max(yy) < NOW.year - 1: raise RuntimeError("해 목록을 못 읽음 %s" % sorted(yy)[-3:])
    for y in range(2017, max(yy) + 1):
        if str(y) in R and y < max(yy) - 1: continue             # 확정된 옛 해
        t = get(JPX + "&year=%d0&month=%s" % (y, yy[y]), timeout=90).decode("utf-8", "replace")
        g = re.search(r"84-85類.*?file-download\?statInfId=(\d+)&(?:amp;)?fileKind=1", t, re.S)
        if not g: raise RuntimeError("%d년 파일 주소를 못 찾음" % y)
        day = re.findall(r"20\d\d-\d\d-\d\d", g[0])
        mark = g[1] + (" " + day[0] if day else "")
        if R.get(str(y), {}).get("id") == mark: continue
        v = collections.defaultdict(lambda: [0] * 12)
        for r in csv.DictReader(io.StringIO(get("https://www.e-stat.go.jp/stat-search/file-download?statInfId=%s&fileKind=1" % g[1], timeout=180).decode("utf-8-sig"))):
            if not r["HS"].strip("' ").startswith("848620"): continue
            if int(r["Year"]) != y: raise RuntimeError("%d년 파일에 다른 해가 들어 있음" % y)
            for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()):
                k = int(r["Value-" + m] or 0)
                v["전체"][i] += k
                if r["Country"].strip() in P: v[P[r["Country"].strip()]][i] += k
        if not v["전체"][0]: raise RuntimeError("%d년 848620 이 비어 있음" % y)
        R[str(y)] = {"id": mark, "v": v}
        print("일본 장비 수출", y, mark, round(sum(v["전체"]) / 1e6), "bil JPY", flush=True)
    x = [m for m in span("2017-01", "%d-12" % max(yy)) if R[m[:4]]["v"]["전체"][int(m[5:]) - 1]]
    if x != span(x[0], x[-1]): raise RuntimeError("가운데 빈 달이 있음")
    v = {n: [R[m[:4]]["v"].get(n, [0] * 12)[int(m[5:]) - 1] / 1e6 for m in x] for n in ["전체"] + list(P.values())}      # 천 엔 → bil JPY
    d["jpx"] = keep(d.get("jpx"), {"x": x, "v": {"전체": [round(a, 1) for a in v.pop("전체")]}}, "jpx")
    d["jpc"] = keep(d.get("jpc"), {"x": x[2:], "v": {n: [round(sum(s[i - 2:i + 1]) / 3, 1) for i in range(2, len(x))] for n, s in v.items()}}, "jpc")      # 석 달 평균


# ---------- 미국 통계청 수입 원자료 ----------
SRV, TRF = ("847150", "847180"), "850423"


class Remote(io.RawIOBase):
    """200MB 짜리 ZIP 을 통째로 받지 않고 필요한 자리만 읽는다 (뷰티사무라이와 같은 방식)"""
    STEP = 4 << 20

    def __init__(self, url):
        self.url, self.pos, self.buf, self.at = url, 0, b"", 0
        self.size = int(self.ask("bytes=0-0")[1].split("/")[1])

    def ask(self, rng):
        err = None
        for i in range(5):
            try:
                r = urllib.request.urlopen(urllib.request.Request(self.url, headers={"User-Agent": U.UA, "Range": rng}), timeout=120)
                if "html" in (r.headers.get("Content-Type") or ""):
                    raise FileNotFoundError(self.url)
                if r.status != 206:
                    raise OSError("부분 받기가 안 됨 %s" % r.status)
                return r.read(), r.headers["Content-Range"]
            except urllib.error.HTTPError as e:
                if e.code in (403, 404):
                    raise FileNotFoundError(self.url)
                err = e
            except FileNotFoundError:
                raise
            except Exception as e:
                err = e
            time.sleep(8 * (i + 1))
        raise RuntimeError("%s 실패: %s" % (self.url, err))

    readable = seekable = lambda self: True

    def seek(self, n, how=0):
        self.pos = n if how == 0 else self.pos + n if how == 1 else self.size + n
        return self.pos

    def tell(self):
        return self.pos

    def readinto(self, b):
        if self.pos >= self.size:
            return 0
        if not self.at <= self.pos < self.at + len(self.buf):
            self.buf, self.at = self.ask("bytes=%d-%d" % (self.pos, min(self.size, self.pos + self.STEP) - 1))[0], self.pos
        x = self.buf[self.pos - self.at:][:len(b)]
        b[:len(x)] = x
        self.pos += len(x)
        return len(x)


UC = {"5830": "대만", "2010": "멕시코", "5490": "태국", "5520": "베트남", "5700": "중국", "5570": "말레이시아", "5800": "한국"}


def us_month(m):
    """{"srv": {나라: 달러}, "trf": {...}} 품목 1~10, 나라 11~14, 연월 23~28, 일반수입액 179~193 자리. 품목 순서로 줄이 서 있다"""
    try:
        src = Remote("https://www.census.gov/trade/downloads/%s/Merch/im_m/IMDB%s%s.ZIP" % (m[:4], m[2:4], m[5:]))
    except FileNotFoundError:
        return m, None
    out = {"srv": collections.Counter(), "trf": collections.Counter()}
    with zipfile.ZipFile(src) as z:
        n = next(i for i in z.namelist() if i.upper().endswith("IMP_DETL.TXT"))
        with z.open(n) as f:
            for ln in f:
                h = ln[:6].decode()
                if h > TRF:
                    break
                k = "srv" if h in SRV else "trf" if h == TRF else None
                if k:
                    if ln[22:28].decode() != m.replace("-", ""):
                        raise RuntimeError("미국 %s 파일에 다른 달" % m)
                    c, v = UC.get(ln[10:14].decode(), "기타"), int(ln[178:193])
                    out[k][c] += v; out[k]["전체"] += v
    if not out["srv"]["전체"] or not out["trf"]["전체"]:
        raise RuntimeError("미국 %s: 품목이 없음" % m)
    print("미국", m, {k: round(v["전체"] / 1e6) for k, v in out.items()}, flush=True)
    return m, {k: dict(v) for k, v in out.items()}


def us(d, raw):
    R = raw.setdefault("us", {})
    want = [m for m in span("2020-01", add_m(THIS, -1)) if m not in R]
    new = [m for m in want if R and m > max(R)]
    if new:                                                 # 새 달이 나왔으면 정정된 앞 두 달도 다시
        nxt = us_month(new[0])[1]
        want = [m for m in want if m not in new]
        if nxt:
            want += new[1:] + [add_m(new[0], -k) for k in (1, 2)]
            R[new[0]] = nxt
    want.sort(reverse=True)                                 # 최근 달부터. 25분이 넘으면 멈추고 옛 달은 다음 실행이 이어서 받는다
    t0 = time.time()
    with concurrent.futures.ProcessPoolExecutor(4) as ex:
        for i in range(0, len(want), 4):
            if time.time() - t0 > 1500: break
            for m, r in ex.map(us_month, want[i:i + 4]):
                if r: R[m] = r
    a = end = max(R)
    while add_m(a, -1) in R: a = add_m(a, -1)
    x = span(a, end)
    if len(x) < 36:
        raise RuntimeError("미국 수입 이어진 달이 %d개뿐" % len(x))
    g = lambda k, c: [round(R[m][k].get(c, 0) / 1e6) for m in x]
    d["us"] = {"x": x, "srv": {c: g("srv", c) for c in ("전체", "멕시코", "대만", "태국", "베트남", "말레이시아", "중국")},
               "trf": {c: g("trf", c) for c in ("전체", "한국", "멕시코")}}


# ---------- 대만 월매출 ----------
TW = {"파운드리 티에스엠시": ["2330"], "AI 서버 조립": ["2317", "2382", "3231", "2356", "2376"], "광통신": ["4979", "3234", "6442", "3081", "3163", "3450"],
      "동박적층판": ["2383", "6213", "6274"], "서버 기판": ["2368", "3044", "5469"], "ABF 기판": ["3037", "3189", "8046"], "냉각": ["3017", "3324", "2421", "8996", "3653"],
      "전원": ["2308", "2301", "3015", "6282"], "메모리": ["2408", "2344", "2337"], "맞춤형 칩 설계": ["3661", "3443", "3035"], "검사 소켓": ["6515"], "프로브카드": ["6223", "6510"],
      "서버 관리 칩": ["5274"], "네트워크 스위치": ["2345"]}


def tw_month(m):
    codes, got = {c for v in TW.values() for c in v}, {}
    y, mo = int(m[:4]) - 1911, int(m[5:])
    for b in ("sii", "otc"):
        for k in (0, 1):
            try:
                t = get("https://mopsov.twse.com.tw/nas/t21/%s/t21sc03_%d_%d_%d.html" % (b, y, mo, k), timeout=60)
            except urllib.error.HTTPError as e:
                if e.code == 404: continue
                raise
            t = t.decode("cp950", "replace")
            for row in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S | re.I):
                c = [re.sub(r"<[^>]+>|&nbsp;|\s", "", z) for z in re.findall(r"<td[^>]*>(.*?)</td>", row, re.S | re.I)]
                if len(c) >= 10 and c[0] in codes:
                    got[c[0]] = [int(num(c[2])), int(num(c[4]))]       # 이번 달, 작년 같은 달 (천 대만달러)
            time.sleep(.7)
    return got


def tw(d, raw):
    R = raw.setdefault("tw", {})
    codes = {c for v in TW.values() for c in v}
    end = add_m(THIS, -1)
    for m in span("2018-01", end):
        if m in R and m < add_m(end, -1):
            continue
        g = tw_month(m)
        if g: R[m] = g
        if m >= add_m(end, -2) or m[5:] == "12": print("대만", m, len(g), "/", len(codes), flush=True)
    done = [m for m in sorted(R) if m <= end]
    while done and set(R[done[-1]]) < codes and done[-1] == end:      # 아직 안 낸 회사가 있으면 그 달은 아직 싣지 않는다
        print("대만", done[-1], "아직 안 낸 회사", sorted(codes - set(R[done[-1]]))); done.pop()
    x = span("2018-01", done[-1])
    gone = [m for m in x if m not in R]
    if gone:
        raise RuntimeError("대만 빠진 달 %s" % gone[:5])
    v, yy = {}, {}
    for n, cs in TW.items():
        if len(cs) == 1:                                    # 한 회사짜리는 상장한 달부터
            c = cs[0]; a = next(i for i, m in enumerate(x) if c in R[m])
            if any(c not in R[m] for m in x[a:]):
                raise RuntimeError("대만 %s: 중간에 빠진 달" % n)
            v[n] = [None] * a + [round(R[m][c][0] / 1e6, 2) for m in x[a:]]
            yy[n] = [None] * a + [round((R[m][c][0] / R[m][c][1] - 1) * 100, 1) if R[m][c][1] else None for m in x[a:]]
            continue
        full = [c for c in cs if all(c in R[m] for m in x)]
        if len(full) < max(1, len(cs) * .6):
            raise RuntimeError("대만 %s: 전 기간 있는 회사가 적음 %s" % (n, full))
        if len(full) < len(cs): print("대만", n, "처음부터 없는 회사 뺌", set(cs) - set(full))
        v[n] = [round(sum(R[m][c][0] for c in full) / 1e6, 2) for m in x]                       # 10억 대만달러
        yy[n] = [round((sum(R[m][c][0] for c in full) / max(1, sum(R[m][c][1] for c in full)) - 1) * 100, 1) for m in x]
    d["tw"] = {"x": x, "v": v, "y": yy}


# ---------- 어닝사무라이 ----------
def es(name):
    j = json.loads(get(ES + name, timeout=240))
    return j.get("stocks", j)


def shift_prev(q):
    n = qkey(q) - 5
    return "%dQ%02d" % (n % 4 + 1, n // 4)


def sec_docs(cik, want):
    """접수된 서류 목록 [(양식, 접수일, 기준일, 번호, 본문 파일, 항목)] 옛 것까지"""
    j = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % cik))
    parts = [j["filings"]["recent"]] + [json.loads(get("https://data.sec.gov/submissions/" + f["name"])) for f in j["filings"]["files"] if f["filingTo"] >= "2018-01-01"]
    return sorted({(r["form"][i], r["filingDate"][i], r["reportDate"][i], r["accessionNumber"][i], r["primaryDocument"][i], r["items"][i])
                   for r in parts for i in range(len(r["form"])) if r["form"][i] in want}, key=lambda t: t[1])


def flat(b):
    import html
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", b.decode("utf-8", "replace") if isinstance(b, bytes) else b)))


def cloud(d, raw):
    src = {"아마존": {}, "구글": {}}
    for f in ("segments_sec.json", "segments_edgar.json", "segments.json", "segments_pr.json", "segments_aipr.json"):
        j = es(f)
        for n, t, names in (("아마존", "AMZN", ("Amazon Web Services", "AWS")), ("구글", "GOOGL", ("Google Cloud",))):
            s = j.get(t) or {}
            for k in names:
                if k in (s.get("names") or []):
                    i = s["names"].index(k) + 1
                    for p in s.get("pts") or []:
                        if p[i]: src[n].setdefault(cal(p[0]), p[i])
    # 어닝사무라이 쪽에서 이미 낸 분기가 빠질 때가 있다(12/30 구글 4Q25·1Q26). 한 번 받은 분기는 이 사이트에 있던 값으로 채운다
    for n, v in ((d.get("cloud") or {}).get("v") or {}).items():
        for q, z in zip(d["cloud"]["x"], v):
            if z is not None and n in src: src[n].setdefault(q, z * 1e6)
    t = table(src)
    A = raw.setdefault("azure", {})
    from live import filing
    for form, day, rep, acc, doc, items in sec_docs(789019, ("8-K",)):
        if "2.02" not in items or day < "2018-01-01":
            continue
        q = cal((datetime.date.fromisoformat(day).replace(day=1) - datetime.timedelta(days=1)).isoformat())
        if q in A:
            continue
        x = flat(filing(789019, acc))
        g = re.search(r"Azure(?: and other cloud services)?(?:,? | revenue )[^.%]{0,60}?(?:growth of|grew|increased|up) (\d+)%", x)
        if g: A[q] = int(g[1])
        print("애저", q, day, g and g[0][:90], flush=True)
        time.sleep(.2)
    yoy = {n: {q: None if not v or not s[i - 4] else (v / s[i - 4] - 1) * 100 for i, (q, v) in enumerate(zip(t["x"], s)) if i >= 4} for n, s in t["v"].items()}
    t["y"] = {"아마존": [yoy["아마존"].get(q) for q in t["x"]], "구글": [yoy["구글"].get(q) for q in t["x"]], "마이크로소프트 애저": [A.get(q) for q in t["x"]]}
    t["y"] = {n: [None if z is None else round(z, 1) for z in v] for n, v in t["y"].items()}
    d["cloud"] = keep(d.get("cloud"), t, "cloud")


# ---------- 미국 증권거래위원회 ----------
def concept(cik, tag):
    try:
        return json.loads(get("https://data.sec.gov/api/xbrl/companyconcept/CIK%010d/us-gaap/%s.json" % (cik, tag)))["units"].get("USD", [])
    except urllib.error.HTTPError:
        return []
    finally:
        time.sleep(.15)


def inst(cik, tag):
    """그 날짜 기준 잔액 → {분기: 값}. 나중에 낸 서류가 앞선다"""
    o = {}
    for f in sorted(concept(cik, tag), key=lambda f: f["filed"]):
        if f["end"] >= "2018-02-01":
            o[cal(f["end"])] = f["val"]
    return o


def rpo(d, raw):
    T = "RevenueRemainingPerformanceObligation"
    big = {n: inst(c, T) for n, c in (("마이크로소프트", 789019), ("오라클", 1341439), ("구글", 1652044), ("코어위브", 1769628))}
    A = raw.setdefault("aws", {})
    for form, day, rep, acc, doc, _ in sec_docs(1018724, ("10-Q", "10-K")):
        if rep < "2018-03-01" or cal(rep) in A:
            continue
        x = flat(get("https://www.sec.gov/Archives/edgar/data/1018724/%s/%s" % (acc.replace("-", ""), doc)))
        g = re.search(r"commitments not yet recognized[^$]{0,60}\$ ?([\d.,]+) (billion|trillion)", x)
        if g: A[cal(rep)] = round(float(g[1].replace(",", "")) * (1e9 if g[2] == "billion" else 1e12))
        else: print("::warning::아마존 수주잔고 문장을 못 찾음", rep, [x[max(0, m.start() - 200):m.start() + 300] for m in re.finditer("not yet recogni|performance obligations", x)][:3])
        print("아마존 수주잔고", rep, g and g[0][-60:], flush=True)
        time.sleep(.2)
    big["아마존"] = A
    o = {n: big[n] for n in ("아마존", "마이크로소프트", "오라클", "구글", "코어위브")}
    d["rpo"] = keep(d.get("rpo"), table(o, 1e9, nd=1), "rpo")
    m = {n: inst(c, T) for n, c in (("브로드컴", 1730168), ("마이크론", 723125), ("샌디스크", 2023554))}
    m["마이크론"] = {q: v for q, v in m["마이크론"].items() if qkey(q) >= qkey("1Q25")}        # 2020년 값은 다른 계약
    d["rpom"] = keep(d.get("rpom"), table(m, 1e9, "1Q23", 1), "rpom")
    p = {n: inst(c, T) for n, c in (("GE버노바", 1996810), ("콴타서비스", 1050915), ("플루언스", 1868941), ("파월", 80420))}
    d["rpop"] = keep(d.get("rpop"), table(p, 1e9, nd=1), "rpop")
    # 소프트웨어 회사의 전체 수주잔고. 12개월 안에 매출로 잡힐 몫(cRPO)만 따로 적은 값은 차원이 붙어 있어 여기 안 섞인다
    w = {n: {q: v for q, v in inst(c, T).items() if qkey(q) >= qkey("1Q18")} for n, c in (("세일즈포스", 1108524), ("서비스나우", 1373715), ("어도비", 796343), ("스노우플레이크", 1640147), ("팔란티어", 1321655), ("데이터독", 1561550), ("클라우드플레어", 1477333))}
    w["데이터독"] = {q: v for q, v in w["데이터독"].items() if qkey(q) >= qkey("4Q21")}      # 그 앞은 분기마다 이름표가 달려 있지 않다
    w["세일즈포스"].pop("1Q18", None)      # 회사가 200억 달러를 2천만 달러로 잘못 신고했다
    if any(v < 1e8 for a in w.values() for v in a.values()): raise RuntimeError("소프트웨어 수주잔고: 자릿수가 이상한 값")
    d["rpos"] = keep(d.get("rpos"), table(w, 1e6), "rpos")
    # 반도체 설계 소프트웨어(EDA). 두 회사 모두 backlog 라고 부르는 숫자가 곧 RPO 다(보고서 문장으로 확인)
    e = {n: {q: v for q, v in inst(c, T).items() if qkey(q) >= qkey("1Q18")} for n, c in (("케이던스", 813672), ("시놉시스", 883241))}
    if any(not 2e9 < v < 1e11 for a in e.values() for v in a.values()): raise RuntimeError("EDA 수주잔고: 자릿수가 이상한 값")
    d["rpoe"] = keep(d.get("rpoe"), table(e, 1e9, nd=1), "rpoe")


# 현금흐름표의 감가상각비 줄. 마이크로소프트는 분기 값이 4Q24부터만 있다
DEP = {"아마존": ["DepreciationDepletionAndAmortization"], "마이크로소프트": ["Depreciation"],
       "구글": ["Depreciation", "DepreciationAndImpairmentOnDispositionOfPropertyAndEquipment", "DepreciationDepletionAndAmortization"],
       "메타": ["DepreciationDepletionAndAmortization"], "오라클": ["Depreciation"]}
COGS = ["CostOfGoodsAndServicesSold", "CostOfRevenue", "CostOfGoodsSold"]
INV = {"마이크론": 723125, "샌디스크": 2023554, "엔비디아": 1045810, "AMD": 2488, "인텔": 50863, "브로드컴": 1730168, "퀄컴": 804328}


def cash(d, raw):
    cfo = {n: U.quarters(c, ["NetCashProvidedByUsedInOperatingActivities"]) for n, (c, _) in U.CAPEX.items()}
    cap = {n: U.quarters(c, t) for n, (c, t) in U.CAPEX.items()}
    dep = {n: U.quarters(U.CAPEX[n][0], t) for n, t in DEP.items()}
    cut = lambda s: {q: v for q, v in s.items() if qkey(q) >= qkey("1Q18")}
    # 한 분기는 들쭉날쭉해서 최근 네 분기 합으로 비교한다
    ttm = lambda s, q: None if any(k not in s for k in back(q)) else sum(s[k] for k in back(q))
    def back(q):
        n = qkey(q) - 1
        return ["%dQ%02d" % ((n - i) % 4 + 1, (n - i) // 4) for i in range(4)]
    ratio = {n: {q: ttm(cap[n], q) / ttm(cfo[n], q) * 100 for q in cap[n] if qkey(q) >= qkey("1Q18") and ttm(cap[n], q) and ttm(cfo[n], q)} for n in cap}
    both = [q for q in cap["아마존"] if all(ttm(s[n], q) for s in (cap, cfo) for n in cap) and qkey(q) >= qkey("1Q18")]
    ratio["5사 합계"] = {q: sum(ttm(cap[n], q) for n in cap) / sum(ttm(cfo[n], q) for n in cap) * 100 for q in both}
    d["capcfo"] = keep(d.get("capcfo"), table(ratio, 1, nd=1), "capcfo")
    d["dep"] = keep(d.get("dep"), table({n: cut(s) for n, s in dep.items()}), "dep")
    days = {}
    for n, c in INV.items():
        i, g = inst(c, "InventoryNet"), U.quarters(c, COGS)
        days[n] = {q: v / g[q] * 91 for q, v in i.items() if g.get(q) and qkey(q) >= qkey("1Q18")}
    d["invd"] = keep(d.get("invd"), table(days, 1), "invd")


PEER = {"opt": {"코히런트": "COHR", "루멘텀": "LITE", "시에나": "CIEN", "패브리넷": "FN", "크레도": "CRDO", "아리스타": "ANET"},
        "sto": {"샌디스크": "SNDK", "웨스턴디지털": "WDC", "시게이트": "STX"},
        "soft": {"팔란티어": "PLTR", "스노우플레이크": "SNOW", "데이터독": "DDOG", "서비스나우": "NOW", "세일즈포스": "CRM", "어도비": "ADBE", "클라우드플레어": "NET"},
        "pow": {"버티브": "VRT", "이튼": "ETN", "GE버노바": "GEV", "콴타서비스": "PWR"},
        "sek": {"클라우드플레어": "NET", "루브릭": "RBRK", "세일포인트": "SAIL", "테너블": "TENB", "넷스코프": "NTSK", "래피드7": "RPD", "바로니스": "VRNS", "퀄리스": "QLYS"}}


def peers(d, raw):
    j = es("financials.json")
    for k, co in PEER.items():
        s = {}
        for n, t in co.items():
            s[n] = {}
            for p in j[t]["points"]:
                if p.get("rev") and p.get("mid"):
                    y, m = int(p["mid"][:4]), int(p["mid"][5:7])
                    # 웨스턴디지털은 낸드(샌디스크)를 떼어 낸 뒤 고쳐 낸 숫자가 있는 3Q23부터만 쓴다
                    if y >= 2018 and not (n == "웨스턴디지털" and p["mid"] < "2023-07"): s[n]["%dQ%02d" % ((m + 2) // 3, y % 100)] = p["rev"]
        d[k] = keep(d.get(k), table(s), k)


# ---------- 보안 회사 ----------
SCO = {"팔로알토": ("PANW", 1327567), "포티넷": ("FTNT", 1262039), "크라우드스트라이크": ("CRWD", 1535527), "지스케일러": ("ZS", 1713683), "옥타": ("OKTA", 1660134), "센티넬원": ("S", 1583708)}


def csco(d, raw):
    o = d.get("csco")                                                            # 어닝사무라이가 한 파일을 비워 둔 동안에도 이미 발표된 분기는 남긴다. 새 분기가 안 들어오면 LAG 가 알린다
    s = {q: v * 1e6 for q, v in zip(o["x"], o["v"]["시스코 보안"]) if v is not None} if o else {}
    for f in ("segments.json", "segments_sec.json", "segments_edgar.json"):      # 뒤에 읽은 정기보고서가 앞선다
        t = es(f).get("CSCO") or {}
        if "names" not in t: continue                                            # 새 양식으로 다시 받기 전에는 빈 칸으로 온다
        i = t["names"].index("Security") + 1
        s.update({cal(p[0]): p[i] for p in t["pts"] if p[i] and p[0] >= "2018-02-01"})
    d["csco"] = keep(d.get("csco"), table({"시스코 보안": s}), "csco")


def both_q(cik, tags):
    """분기는 이 이름, 연간은 저 이름으로 공시하는 회사: 두 이름을 한데 모아 누계 차이로 분기를 낸다"""
    per = {}
    for t in tags:
        for f in sorted(concept(cik, t), key=lambda f: f["filed"]):
            if "start" in f: per.setdefault(f["start"], {})[f["end"]] = f["val"]
    D, o = datetime.date.fromisoformat, {}
    for s, e in per.items():
        ends = sorted(e)
        for i, x in enumerate(ends):
            n = (D(x) - D(s)).days
            if n <= 100: o[cal(x)] = e[x]
            else:
                p = [y for y in ends[:i] if 80 <= (D(x) - D(y)).days <= 100]
                if p: o.setdefault(cal(x), e[x] - e[p[0]])
    return o


def fcf(d, raw):
    """최근 네 분기 합으로: 영업으로 번 현금에서 설비 산 돈을 뺀 것, 직원에게 준 주식 ÷ 매출"""
    j = es("financials.json")
    def back(q):
        n = qkey(q) - 1
        return ["%dQ%02d" % ((n - i) % 4 + 1, (n - i) // 4) for i in range(4)]
    ttm = lambda s, q: None if any(s.get(k) is None for k in back(q)) else sum(s[k] for k in back(q))
    f, b = {}, {}
    for n, (t, c) in SCO.items():
        rev = {"%dQ%02d" % ((int(p["mid"][5:7]) + 2) // 3, int(p["mid"][2:4])): p["rev"] for p in j[t]["points"] if p.get("rev") and p.get("mid")}
        cfo = U.quarters(c, ["NetCashProvidedByUsedInOperatingActivities"])
        cap = both_q(c, ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"])
        sb = U.quarters(c, ["ShareBasedCompensation"])
        qs = [q for q in rev if qkey(q) >= qkey("1Q18") and ttm(rev, q)]
        f[n] = {q: (ttm(cfo, q) - ttm(cap, q)) / ttm(rev, q) * 100 for q in qs if ttm(cfo, q) is not None and ttm(cap, q) is not None}
        b[n] = {q: ttm(sb, q) / ttm(rev, q) * 100 for q in qs if ttm(sb, q) is not None}
    d["fcf"], d["sbc"] = keep(d.get("fcf"), table(f, 1, nd=1), "fcf"), keep(d.get("sbc"), table(b, 1, nd=1), "sbc")


def cust(d, raw):
    """1년에 10만 달러 넘게 내는 고객 수. 실적 보도자료 문장에서 읽는다. 두 회사 모두 회계 분기가 1·4·7·10월 말에 끝난다"""
    from live import filing
    A = raw.setdefault("cust", {})
    for n, c, pat in (("루브릭", 1943896, r"had ([\d,]+) customers with Subscription ARR of \$100,000 or more"),
                      ("센티넬원", 1583708, r"[Cc]ustomers with ARR (?:of |over )\$100,000(?: or more)? (?:grew|increased)[^.]{0,40}? to ([\d,]+)")):
        o = A.setdefault(n, {})
        for _, day, rep, acc, doc, items in sec_docs(c, ("8-K",)):
            t = datetime.date.fromisoformat(day)
            e = max(x for y in (t.year - 1, t.year) for x in (datetime.date(y, 1, 31), datetime.date(y, 4, 30), datetime.date(y, 7, 31), datetime.date(y, 10, 31)) if x < t)
            q = cal(e.isoformat())
            if "2.02" not in items or q in o: continue
            g = re.search(pat, flat(filing(c, acc)))
            if g: o[q] = int(g[1].replace(",", ""))
            print("큰 고객", n, day, q, g and g[0][-90:], flush=True)
            time.sleep(.25)
    d["cust"] = keep(d.get("cust"), table(A, 1, "1Q23"), "cust")


_P = r"(\d{2,3}(?:\.\d)?) ?%"
_T = r"(?: \( ?\d ?\))? ?" + _P + r"(?: 1\.\d\d)?(?: " + _P + r")?(?: " + _P + r")?(?! ?%)"       # 표: 이번, 1년 전, 2년 전
NRR = {"보안": {"클라우드플레어": (1477333, [r"net retention rates (?:for the three months ended [^.]{10,90}? )?were " + _P + r"(?:, " + _P + r")?,? and " + _P, r"net retention rates for the three months ended [^.]{10,90}? were (\d+)% for each"]),
                 "넷스코프": (2063196, [r"Dollar-based net retention rate" + _T]),
                 "세일포인트": (2030781, [r"Dollar-based net retention rate" + _T, r"net retention rate has (?:increased|decreased|remained[a-z ]*)[^.%]{0,20}?" + _P + r" as of [^%]{5,45}?from " + _P, r"net retention rate has remained[a-z ]*? at " + _P + r" as of both",
                                      r"net retention rate from \d+% as of [A-Z][a-z]+ \d+, 20\d\d to " + _P]),
                 "옥타": (1660134, [r"Dollar-[Bb]ased [Nn]et [Rr]etention [Rr]ate for the trailing 12 months ended" + _T]),
                 "테너블": (1660280, [r"Dollar-based net expansion rate" + _T]),
                 "퀄리스": (1107843, [r"net dollar expansion rates? (?:were|was) " + _P + r"(?: and " + _P + r")?"])},
       "소프트웨어": {"스노우플레이크": (1640147, [r"Net revenue retention rate(?: \( ?\d ?\))? ?" + _P]),
                    "깃랩": (1653482, [r"Net Retention R ?ate w ?as " + _P + r"(?: and " + _P + r")?"]),
                    "다이나트레이스": (1773383, [r"Dollar-based net retention rate" + _T])}}


def nrr(d, raw):
    """순매출유지율(NRR): 1년 전부터 있던 고객이 지금 쓰는 돈 ÷ 그때 쓰던 돈. 분기·연간 보고서의 표와 문장에서 읽는다.
    1년 전 값도 같이 적히므로 가장 나중 보고서의 숫자를 쓴다. '120% 이상'처럼 뭉뚱그린 값은 쓰지 않는다"""
    from live import filing
    A, out = raw.setdefault("nrr", {}), {}
    for g, cs in NRR.items():
        S = {}
        for n, (c, pats) in cs.items():
            o = A.setdefault(n, {})
            for form, day, rep, acc, doc, _ in sec_docs(c, ("10-Q", "10-K")):
                if acc in o or day < "2018-10-01": continue
                t = flat(filing(c, acc)); m = next((m for p in pats for m in [re.search(p, t)] if m), None)
                v = [float(z) for z in m.groups() if z] if m else []
                if any(not 80 <= z <= 200 for z in v): raise RuntimeError("%s %s NRR 값이 이상함 %s" % (n, day, m[0]))
                if n == "클라우드플레어" and "for each" in t[m.end() - 9:m.end() + 9] if m else False: v = v * 3      # "세 해 모두 119%"
                if not v and day > (NOW - datetime.timedelta(days=200)).strftime("%Y-%m-%d"): raise RuntimeError("%s %s 공시에서 NRR 을 못 읽음 (문장이 바뀌었거나 공개를 멈춤)" % (n, day))
                o[acc] = [rep, v]
                print("NRR", n, form, day, cal(rep), v, "| " + m[0][-110:] if m else "못 읽음", flush=True)
                time.sleep(.15)
            q = {}
            for rep, v in sorted(o.values()):
                for i, z in enumerate(v[:1] if n == "깃랩" else v): q["%s%02d" % (cal(rep)[:2], int(cal(rep)[2:]) - i)] = z   # 깃랩은 24년 7월 공시의 1년 전 값(129)이 그때 공시(124)와 달라 그때 값을 쓴다
            if n == "클라우드플레어": q.pop("3Q18", None)       # 20년에 계산법이 바뀌었고 이 분기는 새 기준 값이 없다
            ks = sorted(q, key=qkey, reverse=True)
            S[n] = {k: q[k] for i, k in enumerate(ks) if qkey(ks[0]) - qkey(k) == i}      # 빈 분기가 나오면 그 앞은 쓰지 않는다
        out[g] = table(S, 1, "3Q18")
    d["nrr"], d["nrrs"] = keep(d.get("nrr"), out["보안"], "nrr"), keep(d.get("nrrs"), out["소프트웨어"], "nrrs")


def book(d, raw):
    """IT서비스 회사 신규 수주. 실적 보도자료(8-K 2.02) 문장에서 읽는다.
    액센츄어는 분기 금액(전체·컨설팅·매니지드 서비스), 코그니전트는 최근 네 분기 합계만 밝힌다. 그래서 둘을 견줄 때는 액센츄어도 네 분기를 더한다"""
    from live import filing
    A, N = raw.setdefault("book", {}), r"\$ ?([\d.]+) billion"
    pick = lambda t, ps: next((float(m[1]) for p in ps for m in [re.search(p, t)] if m), None)
    for n, c, since in (("액센츄어", 1467373, "2016-12-01"), ("코그니전트", 1058290, "2022-01-20")):
        o = A.setdefault(n, {})
        for form, day, rep, acc, doc, items in sec_docs(c, ("8-K",)):
            if "2.02" not in items or day < since or acc in o: continue
            y, m = int(day[:4]), int(day[5:7])
            # 액센츄어 분기는 2·5·8·11월에 끝난다(9~11월 = 4Q). 코그니전트는 달력 분기
            while True:
                m -= 1
                if not m: y, m = y - 1, 12
                if (m % 3 == 2) if n == "액센츄어" else (m % 3 == 0): break
            q, t = "%dQ%02d" % ((m + 2) // 3, y % 100), flat(filing(c, acc))
            if n == "액센츄어":
                each = pick(t, [r"consulting and outsourcing, at " + N + " each"])
                v = [pick(t, [r"New bookings for the (?:[a-z]+ )?quarter(?: of fiscal \d{4})? were (?:a record )?" + N, r"[Nn]ew bookings (?:are|were|of) (?:a record )?" + N]),
                     pick(t, [r"onsulting new bookings were (?:a record )?" + N, r"onsulting bookings of (?:a record )?" + N]) or each,
                     pick(t, [r"(?:utsourcing|anaged [Ss]ervices) new bookings were (?:a record )?" + N, r"(?:utsourcing|anaged services) bookings of (?:a record )?" + N]) or each]
                if None in v or abs(v[0] - v[1] - v[2]) > .16: raise RuntimeError("액센츄어 %s 신규 수주를 못 읽음 %s" % (day, v))
            else:
                v = [pick(t, [r"railing.(?:12|twelve).month bookings (?:of|were) " + N, r"ull-year,? bookings (?:of|grew \d+% to) " + N])]
                if None in v:
                    if "Results of Operations" in t and "bookings" in t: print("::warning::코그니전트", day, "최근 네 분기 수주를 못 읽음")
                    continue                                            # 잠정치만 알리는 공시도 같은 항목으로 온다. 분기가 통째로 비면 아래에서 멈춘다
            if any(not 1 < z < 100 for z in v): raise RuntimeError("%s %s 신규 수주가 이상함 %s" % (n, day, v))
            o[acc] = [q, v]
            print("신규 수주", n, day, q, v, flush=True)
            time.sleep(.15)
    a = dict(A["액센츄어"].values()); c = {q: v[0] for q, v in A["코그니전트"].values()}
    inv = lambda k: "%dQ%02d" % ((k - 1) % 4 + 1, (k - 1) // 4)
    for n, s in (("액센츄어", a), ("코그니전트", c)):
        gap = [inv(k) for k in range(min(map(qkey, s)), max(map(qkey, s)) + 1) if inv(k) not in s]
        if gap: raise RuntimeError("%s 신규 수주에 빈 분기 %s" % (n, gap))
    late = lambda s: (NOW.year % 100 * 4 + (NOW.month + 2) // 3) - max(map(qkey, s))
    if late(c) > 2: raise RuntimeError("코그니전트 새 분기 수주가 안 들어옴")
    d["book"] = keep(d.get("book"), table({k: {q: v[i] for q, v in a.items() if qkey(q) >= qkey("1Q18")} for i, k in enumerate(("전체", "컨설팅", "매니지드 서비스"))}, 1e-3), "book")
    ttm = {q: sum(a[inv(qkey(q) - i)][0] for i in range(4)) for q in a if qkey(q) >= qkey("1Q18") and all(inv(qkey(q) - i) in a for i in range(4))}
    d["bookt"] = keep(d.get("bookt"), table({"액센츄어": ttm, "코그니전트": c}, 1e-3), "bookt")


# TSMC 분기 연결 보고서(6-K)의 용도별·공정별 매출 표. 단위는 천 대만달러
TSM_USE = [("HPC", "High Performance Computing"), ("스마트폰", "Smartphone"), ("IoT", "Internet of Things"), ("자동차", "Automotive"), ("가전", "Digital Consumer Electronics"), ("기타", "Others")]
TSM_NODE = [("2나노", ["2"]), ("3나노", ["3"]), ("5나노", ["5"]), ("7나노", ["7"]), ("10~20나노", ["10", "16", "20"]), ("28나노 이상", ["28", "40/45", "65", "90"])]


def tsm_table(t):
    """보고서 글 → (분기 1~3 또는 0(연간), 해, {줄: [값들]}). 석 달 값 둘, 누계 둘 순서다"""
    m = re.search(r"(?:Three Months Ended (March|June|September) 3[01]|Years? Ended December 31)[^$]{0,60}? Platform ((?:20\d\d ){2,4})(.*?) Resolution ((?:20\d\d ){2,4})(.*?)Wafer revenue(.{0,160})", t)
    if not m: return None
    n = len(m[2].split())
    if len(m[4].split()) != n: raise RuntimeError("TSMC 용도별·공정별 표의 칸 수가 다름")
    cell = r"\s*" + r"\s*".join([r"\$?\s*([\d,]+|-|—|–)"] * n)
    f = lambda g: [0 if z in "-—–" else int(z.replace(",", "")) for z in g]
    def row(lab, x):
        g = re.search(r"(?<![\d/.])" + lab + cell, x)
        return f(g.groups()) if g else None
    o = {}
    for k, lab in TSM_USE:
        o[k] = row(lab, m[3])
        if not o[k]: raise RuntimeError("TSMC 용도별 표에서 %s 줄을 못 읽음 (분류가 바뀜)" % k)
    tot = f(re.search(cell, m[3][re.search(r"Others" + cell, m[3]).end():]).groups())
    if [sum(v[i] for v in o.values()) for i in range(n)] != tot: raise RuntimeError("TSMC 용도별 합이 전체와 다름 %s" % tot)
    waf = f(re.match(cell, m[6]).groups())
    p = {k: [sum(z) for z in zip(*[row(a + "-nanometer", m[5]) or [0] * n for a in ls])] for k, ls in TSM_NODE}
    mic = [f(g) for g in re.findall(r"(?:micron(?: and above)?)" + cell, m[5])]
    p["28나노 이상"] = [a + sum(z[i] for z in mic) for i, a in enumerate(p["28나노 이상"])]
    if any(abs(sum(v[i] for v in p.values()) - waf[i]) > 5 for i in range(n)): raise RuntimeError("TSMC 공정별 합이 웨이퍼 매출과 다름 %s %s" % (waf, p))
    return [{"March": 1, "June": 2, "September": 3}.get(m[1], 0), int(m[2][:4]), {**o, **{"p" + k: v for k, v in p.items()}}]


def tsm(d, raw):
    """TSMC 용도별 매출과 공정별 매출 비중. 4분기는 연간에서 1~9월 누계를 뺀다. 용도별 표는 1Q19 보고서부터 있고 1년 전 값이 같이 적혀 1Q18부터 나온다"""
    from live import filing
    A = raw.setdefault("tsm", {})
    for form, day, rep, acc, doc, _ in sec_docs(1046179, ("6-K",)):
        md = day[5:]
        if acc in A or day < "2019-05-01" or not ("02-18" <= md <= "03-10" or "05-08" <= md <= "05-25" or "08-08" <= md <= "08-25" or "11-08" <= md <= "11-25"): continue
        A[acc] = tsm_table(flat(re.sub(r"begin 644[\s\S]*?\nend\n", " ", filing(1046179, acc))))
        if A[acc]: print("TSMC", day, A[acc][:2], A[acc][2]["HPC"], flush=True)
        time.sleep(.12)
    R, nine = {}, {}
    def put(q, k, v, src):
        old = R.setdefault(k, {}).get(q)
        if old and abs(v / old - 1) > .005: print("::warning::TSMC %s %s 값이 바뀜 %d → %d (%s)" % (q, k, old, v, src))
        R[k][q] = v
    for acc, z in sorted(((a, z) for a, z in A.items() if z), key=lambda t: (t[1][1], t[1][0] or 4)):
        n, y, o = z
        for k, v in o.items():
            for i in (0, 1):
                if n: put("%dQ%02d" % (n, (y - i) % 100), k, v[i], acc)
                if n == 2 and "1Q%02d" % ((y - i) % 100) not in R[k]: put("1Q%02d" % ((y - i) % 100), k, v[2 + i] - v[i], acc)   # 1Q 보고서를 못 찾은 해는 상반기에서 2Q를 뺀다
                if n == 3: nine[k, y - i, y] = v[2 + i]
                if not n and (k, y - i, y) in nine: put("4Q%02d" % ((y - i) % 100), k, v[i] - nine[k, y - i, y], acc)
    use = {k: R[k] for k, _ in TSM_USE}
    d["tsm"] = keep(d.get("tsm"), table(use, 1e6, nd=1), "tsm")
    w = {q: sum(R["p" + k][q] for k, _ in TSM_NODE) for q in R["p2나노"]}
    d["tsmn"] = keep(d.get("tsmn"), table({k: {q: v / w[q] * 100 for q, v in R["p" + k].items() if v or k in ("7나노", "10~20나노", "28나노 이상")} for k, _ in TSM_NODE}, 1, nd=1), "tsmn")
    if any(None in v for v in d["tsm"]["v"].values()): raise RuntimeError("TSMC 용도별 매출에 빈 분기가 있음")


def amat(d, raw):
    """어플라이드 반도체 장비 매출을 파운드리·로직, 디램, 낸드로 나눈 금액. 실적 보도자료의 장비 부문 매출에 회사가 밝힌 비중(정수 %)을 곱한다.
    26년 보도자료부터 200mm 장비가 장비 부문에 들어갔다. 금액은 가장 나중에 고쳐 낸 값을 쓰고, YoY 는 같은 보도자료에 나란히 적힌 두 분기끼리만 비교해 기준 변화가 섞이지 않게 한다"""
    from live import filing
    A = raw.setdefault("amat", {})
    K = {"파운드리·로직": r"(?:Foundry and logic|Foundry, logic and other|Foundry)", "디램": "DRAM", "낸드": r"Flash(?: memory)?"}
    for form, day, rep, acc, doc, items in sec_docs(6951, ("8-K",)):
        if "2.02" not in items or acc in A or day < "2018-04-01": continue
        t = flat(re.sub(r"begin 644[\s\S]*?\nend\n", " ", filing(6951, acc)))
        m = re.search(r"Semiconductor Systems Q([1-4]) FY20(\d\d) Q\1 FY20\d\d (?:FY20\d\d FY20\d\d )?\([Ii]n millions, except percentages\) (?:Net sales|Net revenue|Revenue) \$ ?([\d,]+) \$ ?([\d,]+)(.{0,330}?)(?:Operating income|Gross margin)", t)
        if not m: raise RuntimeError("어플라이드 %s 보도자료에서 장비 부문 표를 못 읽음" % day)
        o = {}
        for k, lab in list(K.items()) + [("_", "Logic and other")]:
            g = re.search(r"(?<!, )" + lab + r" (\d+) % (\d+) %", m[5]) if k == "_" else re.search(lab + r" (\d+) % (\d+) %", m[5])
            if g: o[k] = [int(g[1]), int(g[2])]
            elif k != "_": raise RuntimeError("어플라이드 %s 보도자료에서 %s 비중을 못 읽음" % (day, k))
        if "_" in o:                                     # 18년까지는 파운드리와 로직을 따로 적었다
            a, b = o["파운드리·로직"], o.pop("_")
            o["파운드리·로직"] = [a[0] + b[0], a[1] + b[1]]
        if any(not 99 <= sum(v[i] for v in o.values()) <= 101 for i in (0, 1)): raise RuntimeError("어플라이드 %s 비중 합이 100%%가 아님 %s" % (day, o))
        n, y = int(m[1]), int(m[2])
        A[acc] = [day, "%dQ%02d" % ((n - 1) or 4, y if n > 1 else y - 1), [int(m[i].replace(",", "")) for i in (3, 4)], o]
        print("어플라이드", A[acc], flush=True)
        time.sleep(.12)
    v, g = {k: {} for k in K}, {k: {} for k in K}
    for day, q, r, o in sorted(A.values()):
        b = q[:2] + "%02d" % (int(q[2:]) - 1)
        for k in K:
            x, z = r[0] * o[k][0] / 100, r[1] * o[k][1] / 100
            if qkey(b) >= qkey("1Q18"): v[k][b] = z
            v[k][q] = x
            g[k][q] = (x / z - 1) * 100
    for k in K:                                          # 보도자료가 목록에 없는 분기(1Q24)는 같은 기준인 앞뒤 값으로 계산
        for q in v[k]:
            b = q[:2] + "%02d" % (int(q[2:]) - 1)
            if q not in g[k] and b in v[k]: g[k][q] = (v[k][q] / v[k][b] - 1) * 100
    d["amat"] = keep(d.get("amat"), table(v, 1e3, nd=2), "amat")
    d["amaty"] = keep(d.get("amaty"), table({k: g[k] for k in ("파운드리·로직", "디램")}, 1), "amaty")


def gads(d, raw):
    """구글 검색 광고의 클릭 수·클릭당 단가 증감률과 검색 매출 YoY. 알파벳 분기 보고서(10-Q)의 석 달 값만 쓴다.
    클릭 수와 단가의 4분기는 연간 값만 공개돼 비워 둔다. 20년까지는 유튜브 클릭이 섞인 다른 기준이라 1Q21부터 쓴다"""
    A = raw.setdefault("gads", {})
    for form, day, rep, acc, doc, _ in sec_docs(1652044, ("10-Q", "10-K")):
        if acc in A or rep < "2020-12-31": continue
        t = flat(get("https://www.sec.gov/Archives/edgar/data/1652044/%s/%s" % (acc.replace("-", ""), doc)))
        n, y = int(rep[5:7]) // 3 if form == "10-Q" else 0, int(rep[:4])
        k = {1: 1, 0: 1}.get(n, 2)                       # 2·3분기 표는 석 달, 누계 순서로 값이 둘이다
        num = lambda s: 0 if s in "-—–" else int(s)
        pct = r"\s*(\(?)(\d+|[-—–])\)?\s*%"
        o = {}
        for name, lab in (("클릭 수", "Paid clicks change"), ("클릭당 단가", "Cost-per-click change")):
            m = re.search(lab + pct * k + r"(?!\s*\(?\d+\)?\s*%)", t)
            if not m and n: raise RuntimeError("알파벳 %s 보고서에서 %s 증감률을 못 읽음" % (rep, name))
            if n: o[name] = num(m[2]) * (-1 if m[1] else 1)
        m = re.search((r"Three Months Ended" if n else r"Year Ended December 31,") + r"[^$]{0,120}?((?:20\d\d ){2,4})Google Search & other" + r" \$ ([\d,]+)" * (2 * k), t)
        yr = [str(y - 1), str(y)] * k
        if not m or m[1].split() != yr: raise RuntimeError("알파벳 %s 보고서에서 검색 매출을 못 읽음" % rep)
        v = [int(z.replace(",", "")) for z in m.groups()[1:]]
        A[acc] = [n, y, o, v]
        print("구글 검색", rep, A[acc], flush=True)
        time.sleep(.12)
    c, p, r, nine = {}, {}, {}, {}
    for n, y, o, v in sorted(A.values(), key=lambda z: (z[1], z[0] or 4)):
        for i in (0, 1):
            q = "%dQ%02d" % (n or 4, (y - 1 + i) % 100)
            if n: r[q] = v[i]
            elif y - 1 + i in nine: r[q] = v[i] - nine[y - 1 + i]
            if n == 3: nine[y - 1 + i] = v[2 + i]
        if n and y > 2020: c["%dQ%02d" % (n, y % 100)], p["%dQ%02d" % (n, y % 100)] = o["클릭 수"], o["클릭당 단가"]
    g = {q: (v / r[b] - 1) * 100 for q, v in r.items() for b in ["%s%02d" % (q[:2], int(q[2:]) - 1)] if b in r}
    d["gads"] = keep(d.get("gads"), table({"검색 매출": g, "클릭 수": c, "클릭당 단가": p}, 1, "1Q21"), "gads")


def cloudm(d, raw):
    """AWS·구글 클라우드 영업이익률. 실적 보도자료 부문 표의 석 달 값(1년 전, 이번)만 읽고, 고쳐 낸 값이 있으면 나중 것을 쓴다.
    구글은 23년에 비용 배분을 바꾸며 22년 분기까지만 고쳐 냈다(21년 분기는 옛 기준)"""
    from live import filing
    A = raw.setdefault("cloudm", {})
    N = r" ?\$? ?(\(?) ?([\d,]+) ?\)?"
    for n, cik, start in (("아마존", 1018724, "2018-04-01"), ("구글", 1652044, "2021-02-01")):
        for form, day, rep, acc, doc, items in sec_docs(cik, ("8-K",)):
            if "2.02" not in items or acc in A or day < start: continue
            t = flat(re.sub(r"begin 644[\s\S]*?\nend\n", " ", filing(cik, acc)))
            if n == "아마존":
                m = re.search(r"AWS(?: Segment)? Net sales" + N * 2 + r".{0,40}? Operating expenses .{0,60}?Operating income(?: \(loss\))?" + N * 2, t)
                g = m and m.groups()
            else:
                if "Total revenues" not in t: A[acc] = None; continue          # 지난 분기를 고쳐 낸 표만 있는 공시(23년 4월). 고친 값은 다음 보도자료들에 다시 나온다
                r = re.search(r"Google Cloud" + N * 2 + r" .{0,60}?Other Bets .{0,160}?Total revenues", t)
                o = re.search(r"Operating income \(loss\): Google Services.{0,90}? Google Cloud" + N * 2, t)
                g = r and o and r.groups() + o.groups()
            if not g: raise RuntimeError("%s %s 보도자료에서 클라우드 부문 표를 못 읽음" % (n, day))
            v = [int(g[i + 1].replace(",", "")) * (-1 if g[i] else 1) for i in (0, 2, 4, 6)]
            if not (0 < v[0] < v[1] * 1.2 and all(-.8 < v[i + 2] / v[i] < .7 for i in (0, 1))): raise RuntimeError("%s %s 클라우드 부문 값이 이상함 %s" % (n, day, v))
            y, mo = int(day[:4]), (int(day[5:7]) - 1) // 3
            A[acc] = [n, "%dQ%02d" % (mo or 4, (y if mo else y - 1) % 100), v]
            print("클라우드 이익률", day, A[acc], flush=True)
            time.sleep(.12)
    R = {"아마존": {}, "구글": {}}
    for n, q, v in sorted(filter(None, A.values()), key=lambda z: qkey(z[1])):
        for i, k in ((0, q[:2] + "%02d" % (int(q[2:]) - 1)), (1, q)):
            if qkey(k) >= qkey("1Q18"): R[n][k] = 100 * v[i + 2] / v[i]
    d["cloudm"] = keep(d.get("cloudm"), table(R, 1, nd=1), "cloudm")


def metad(d, raw):
    """메타 광고 매출·노출 수·평균 단가 YoY. 매출은 실적 보도자료 표의 석 달 값, 노출 수와 단가는 회사가 문장으로 밝힌 증감률.
    3Q21까지는 분기 보고서(10-Q) 문장에서 읽는다. 4Q18·4Q19·4Q20 은 연간 값만 공시돼 비워 둔다"""
    from live import filing
    A = raw.setdefault("metad", {})
    w = r"(increased|decreased) by (\d+)%"
    sg = lambda a, b: int(b) * (1 if a == "increased" else -1)
    for form, day, rep, acc, doc, items in sec_docs(1326801, ("8-K", "10-Q")):
        if acc in A or day < "2018-04-01": continue
        q = cal((datetime.date.fromisoformat(day).replace(day=1) - datetime.timedelta(days=1)).isoformat())
        if form == "8-K":
            if "2.02" not in items: continue
            t = flat(re.sub(r"begin 644[\s\S]*?\nend\n", " ", filing(1326801, acc)))
            m = re.search(r"Advertising \$ ?([\d,]+) \$ ?([\d,]+)", t)
            if not m: raise RuntimeError("메타 %s 보도자료에서 광고 매출을 못 읽음" % day)
            A[acc] = {"q": q, "r": [int(z.replace(",", "")) for z in m.groups()]}
            if day > "2022-01-01":
                m = re.search(r"Ad impressions delivered across our Family of Apps " + w + r".{0,150}?average price per ad " + w, t, re.I)
                if not m: raise RuntimeError("메타 %s 보도자료에서 노출 수·단가 문장을 못 읽음" % day)
                A[acc]["i"], A[acc]["p"] = sg(m[1], m[2]), sg(m[3], m[4])
        elif day < "2022-01-01":
            t = flat(get("https://www.sec.gov/Archives/edgar/data/1326801/%s/%s" % (acc.replace("-", ""), doc)))
            i, p = re.search("number of ads delivered " + w, t), re.search("average price per ad " + w, t)
            if not i or not p: raise RuntimeError("메타 %s 분기 보고서에서 노출 수·단가 문장을 못 읽음" % day)
            A[acc] = {"q": q, "i": sg(i[1], i[2]), "p": sg(p[1], p[2])}
        else: continue
        print("메타 광고", form, day, A[acc], flush=True)
        time.sleep(.12)
    r, c, p = {}, {}, {}
    for a in sorted(A.values(), key=lambda a: qkey(a["q"])):
        q = a["q"]
        if "r" in a:
            r[q] = a["r"][0]
            if q[2:] == "18": r[q[:2] + "17"] = a["r"][1]            # 뒤로는 둘째 칸이 직전 분기인 보도자료가 있어 첫 칸만 쓴다
        if "i" in a: c[q], p[q] = a["i"], a["p"]
    g = {q: (v / r[b] - 1) * 100 for q, v in r.items() for b in [q[:2] + "%02d" % (int(q[2:]) - 1)] if b in r}
    for q in c:                                                     # 노출 × 단가 = 매출이어야 한다. 다른 기간의 숫자를 집으면 여기서 걸린다
        if q in g and abs((1 + c[q] / 100) * (1 + p[q] / 100) * 100 - 100 - g[q]) > 3: raise RuntimeError("메타 %s 노출·단가가 매출과 안 맞음 %s %s %.1f" % (q, c[q], p[q], g[q]))
    d["metad"] = keep(d.get("metad"), table({"광고 매출": g, "노출 수": c, "평균 단가": p}, 1), "metad")


def gast(d, raw):
    """GE버노바 가스터빈(GW). 수주·출하는 분기 보고서 표(4Q는 연간에서 1~9월을 뺀다), 신규 계약·수주잔고·슬롯 예약은 실적 보도자료 문장(1Q25부터).
    수주에는 예전에 맺은 슬롯 예약이 정식 주문으로 바뀐 것도 들어 있어, 새 수요는 신규 계약(슬롯 예약 포함)으로 본다"""
    from live import filing
    A = raw.setdefault("gast", {})
    for form, day, rep, acc, doc, items in sec_docs(1996810, ("10-Q", "10-K", "8-K")):
        if acc in A: continue
        if form == "8-K":
            if day < "2025-04-01" or not ("2.02" in items or "2.01" in items): continue      # 2Q25 보도자료는 2.01 로 접수됐다
            t = flat(re.sub(r"begin 644[\s\S]*?\nend\n", " ", filing(1996810, acc)))
            G = r"(?: ?GW| gigawatts)?"
            both = re.search(r"Gas Power equipment backlog and slot reservation agreements (?:grew|increased|declined|decreased|fell|remained)[^.]{0,30}? (?:to|at) (\d+) GW", t)
            m = re.search(r"backlog (?:growth|decline|decrease|increase|reduction|remaining|growing|declining)[^.]{0,30}?(?:from \d+" + G + r" to|at) (\d+) GW[^.]{0,60}? slot reservation agreements (?:from \d+" + G + r" to|(?:remaining )?at) (\d+) GW", t)
            m = m or re.search(r"(\d+) gigawatts of Gas Power equipment in backlog, with (\d+) gigawatts of slot reservation", t)      # 1Q25 만 문장이 다르다
            n = re.search(r"(?i)s ?igned (?:just over |over |nearly |approximately |about )?(\d+) gigawatts (?:\(GW\) )?of new gas equipment contracts", t)
            if not m or not (both or day < "2025-06-01") or not (n or day < "2025-06-01"):
                if "2.02" in items: raise RuntimeError("GE버노바 %s 보도자료에서 가스터빈 잔고 문장을 못 읽음" % day)
                A[acc] = None; continue
            b, s = int(m[1]), int(m[2])
            if both and abs(b + s - int(both[1])) > 1: raise RuntimeError("GE버노바 %s 잔고 합계가 안 맞음 %s %s %s" % (day, b, s, both[1]))
            y, mo = int(day[:4]), (int(day[5:7]) - 1) // 3
            A[acc] = {"q": "%dQ%02d" % (mo or 4, (y if mo else y - 1) % 100), "b": b, "s": s, "t": int(both[1]) if both else b + s, "n": n and int(n[1])}
        else:
            t = flat(get("https://www.sec.gov/Archives/edgar/data/1996810/%s/%s" % (acc.replace("-", ""), doc)))
            y, n = int(rep[:4]), int(rep[5:7]) // 3 if form == "10-Q" else 0
            yr = {0: [y, y - 1, y - 2], 1: [y, y - 1]}.get(n, [y, y - 1] * 2)
            A[acc] = {"y": y, "k": n}
            for k, lab in (("o", "Orders"), ("r", "Sales")):
                m = re.search(r"(?<!Wind )" + lab + r" in units ((?:20\d\d ){2,4})Gas Turbines .{0,220}?Gas Turbine Gigawatts ((?:[\d.]+ ){2,4})", t, re.I)
                if not m and k == "o" and rep == "2024-03-31": continue                       # 첫 보고서에는 출하만 있다
                if not m or [int(z) for z in m[1].split()] != yr or len(m[2].split()) != len(yr): raise RuntimeError("GE버노바 %s 보고서에서 가스터빈 GW를 못 읽음" % rep)
                A[acc][k] = [float(z) for z in m[2].split()]
        print("가스터빈", form, day, A[acc], flush=True)
        time.sleep(.12)
    B, O = {"수주잔고": {}, "슬롯 예약": {}, "합계": {}}, {"신규 계약": {}, "수주": {}, "출하": {}}
    for a in sorted(filter(None, A.values()), key=lambda a: qkey(a["q"]) if "q" in a else a["y"] % 100 * 4 + (a["k"] or 4) - 1):
        if "q" in a:
            B["수주잔고"][a["q"]], B["슬롯 예약"][a["q"]], B["합계"][a["q"]] = a["b"], a["s"], a["t"]
            if a["n"]: O["신규 계약"][a["q"]] = a["n"]
    for k, n in (("o", "수주"), ("r", "출하")):
        X, N = O[n], {}
        for a in sorted((a for a in A.values() if a and k in a), key=lambda a: (a["y"], a["k"] or 4)):
            for i in range(len(a[k]) if not a["k"] else 2):
                yy = a["y"] - i
                if a["k"]:
                    X["%dQ%02d" % (a["k"], yy % 100)] = a[k][i]
                    if a["k"] == 2: X.setdefault("1Q%02d" % (yy % 100), a[k][2 + i] - a[k][i])
                    if a["k"] == 3: N[yy] = a[k][2 + i]
                elif yy in N: X["4Q%02d" % (yy % 100)] = a[k][i] - N[yy]
        if any(v <= 0 for v in X.values()): raise RuntimeError("GE버노바 가스터빈 %s 값이 이상함 %s" % (n, X))
    d["gasb"] = keep(d.get("gasb"), table(B, 1, "1Q25"), "gasb")
    d["gaso"] = keep(d.get("gaso"), table(O, 1, "1Q23", nd=1), "gaso")


def mpsv(d, raw):
    """모놀리식파워 용도별 매출(mil USD). 실적 보도자료의 End Market 표. 1Q22에 데이터센터(Enterprise Data)를 따로 떼면서 21년 분기도 고쳐 냈다"""
    from live import filing
    A = raw.setdefault("mpsv", {})
    N = {"데이터센터": "Enterprise Data", "PC·스토리지": "Storage (?:and|&) Computing", "자동차": "Automotive", "통신": "Communications", "산업": "Industrial", "소비자 가전": "Consumer", "합계": "Total"}
    for form, day, rep, acc, doc, items in sec_docs(1280452, ("8-K",)):
        if "2.02" not in items or acc in A or day < "2022-04-01": continue
        t = flat(re.sub(r"begin 644[\s\S]*?\nend\n", " ", filing(1280452, acc)))
        y, mo = int(day[:4]), (int(day[5:7]) - 1) // 3
        n, y = mo or 4, y if mo else y - 1
        s = r" ?\$? ?([\d,.]+)"
        m = re.search(r"revenue by end market(?: for the periods indicated)? \(in thousands\): Three Months Ended \w+ \d+ ?, .{0,60}?End Market (20\d\d) (20\d\d) (.{0,900}?Total" + s * 2 + ")", t)
        if m:                                                                                   # 천 달러 표: 이번 분기, 1년 전
            ok, u, c, k = [int(m[1]), int(m[2])] == [y, y - 1], 1e3, (1, 2), 2
        else:                                                                                   # 1Q26부터 백만 달러 표: 이번 분기, 앞 분기, 1년 전
            m = re.search(r"Revenue by End Market .{0,60}?End Market \(\$M\) Q(\d)['’](\d\d) Q\d['’]\d\d Q(\d)['’](\d\d) (.{0,900}?Total" + s * 3 + ")", t)
            ok, u, c, k = m and [int(z) for z in m.groups()[:4]] == [n, y % 100, n, y % 100 - 1], 1, (1, 3), 3
        if not ok: raise RuntimeError("모놀리식파워 %s 보도자료에서 용도별 매출 표를 못 읽음" % day)
        b, v = m[3] if k == 2 else m[5], []
        for lab in N.values():
            r = re.search(r"(?<!\w)" + lab + s * k, b)
            if not r: raise RuntimeError("모놀리식파워 %s 표에 %s 가 없음" % (day, lab))
            v.append([float(r[i].replace(",", "")) / u for i in c])
        for i in (0, 1):
            if abs(sum(z[i] for z in v[:-1]) - v[-1][i]) > .5: raise RuntimeError("모놀리식파워 %s 용도별 합이 합계와 안 맞음 %s" % (day, v))
        A[acc] = {"q": "%dQ%02d" % (n, y % 100), "v": {a: [round(x, 3) for x in z] for a, z in zip(N, v)}}
        print("모놀리식파워", day, A[acc], flush=True)
        time.sleep(.12)
    X = {a: {} for a in N if a != "합계"}
    for a in sorted(A.values(), key=lambda a: qkey(a["q"])):
        q = a["q"]; b = q[:2] + "%02d" % (int(q[2:]) - 1)
        for k in X:
            X[k][q], z = a["v"][k]
            if b not in X[k] or abs(X[k][b] / z - 1) > .03: X[k][b] = z                       # 분류를 바꿔 고쳐 냈으면 새 값을 쓴다
    d["mpsv"] = keep(d.get("mpsv"), table(X, 1, "1Q21", nd=3), "mpsv")


def fabc(d, raw):
    """반도체 제조사 설비투자(현금흐름표의 유형자산 취득, bil USD). 다섯 회사 모두 현금이 나간 때 기준이고 정부 보조금을 빼기 전이다.
    TSMC 는 실적 발표 자료(6-K)의 분기 현금흐름, 거기에 숫자가 그림으로만 있는 3Q19~4Q21 은 재무제표 누계의 차. 삼성전자는 IR 발표 자료 PDF 의 분기 현금흐름(반도체 말고 회사 전체).
    SK하이닉스는 전자공시 보고서의 연결 현금흐름표 누계의 차.
    대만 달러와 원화는 그 분기 평균 환율로 바꾸고, YoY 는 회사가 쓰는 돈으로 센다"""
    from live import filing
    A = raw.setdefault("fabc", {})
    ts, tc, ss, hx = (A.setdefault(k, {}) for k in ("ts", "tc", "ss", "hx"))
    num = lambda z: float(z.replace(",", ""))
    text = lambda c, a: flat(re.sub(r"begin 644[\s\S]*?\nend\n", " ", filing(c, a)))
    shift = lambda q, n: "%dQ%02d" % ((qkey(q) - 1 - n) % 4 + 1, (qkey(q) - 1 - n) // 4)
    # TSMC
    for form, day, rep, acc, doc, _ in sec_docs(1046179, ("6-K",)):
        md, y = day[5:], int(day[:4])
        if re.match(r"(01|04|07|10)-(0[89]|1\d|2[0-3])", md) and day > "2018-04" and acc not in ts:
            t = text(1046179, acc)
            m = re.search(r"Capital expenditures ?\(([\d.,]+)\) ?\(([\d.,]+)\) ?\(([\d.,]+)\)", t)
            n = (int(day[5:7]) - 1) // 3
            ts[acc] = m and ["%dQ%02d" % (n or 4, (y if n else y - 1) % 100)] + [num(z) for z in m.groups()]
        elif "2019-05-01" < day < "2023-03-15" and ("02-10" <= md <= "03-15" or "05-08" <= md <= "05-25" or "08-08" <= md <= "08-25" or "11-08" <= md <= "11-25") and acc not in tc:
            t = text(1046179, acc)
            m = re.search(r"Acquisitions of:.{0,400}?Property, plant and equipment \( ?([\d,]+) ?\) \( ?([\d,]+) ?\)", t) if len(t) > 1e5 else None
            n = (int(day[5:7]) - 2) // 3
            tc[acc] = m and [n or 4, y if n else y - 1, num(m[1]) / 1e6, num(m[2]) / 1e6]
        else: continue
        time.sleep(.12)
    T, C = {}, {}
    for n, y, a, b in sorted(filter(None, tc.values()), key=lambda z: (z[1], z[0])): C[y, n], C[y - 1, n] = a, b
    for (y, n), v in C.items():
        if n == 1 or (y, n - 1) in C: T["%dQ%02d" % (n, y % 100)] = v - (C[y, n - 1] if n > 1 else 0)
    def put(S, who, q, v):
        if q in S and abs(v / S[q] - 1) > .02: print("::warning::%s 설비투자 %s 값이 바뀜 %s → %s" % (who, q, S[q], v))
        S[q] = v
    for q, a, b, c in sorted(filter(None, ts.values()), key=lambda z: qkey(z[0])):
        for k, v in ((shift(q, 4), c), (shift(q, 1), b), (q, a)): put(T, "TSMC", k, v)
    # 삼성전자
    q, S = "1Q18", {}
    while True:
        y, n = 2000 + int(q[2:]), int(q[0])
        end = datetime.date(y + n // 4, n * 3 % 12 + 1, 1)
        late = (datetime.date.today() - end).days
        if late < 20: break
        if q not in ss:
            import pypdf
            try: b = get("https://images.samsung.com/is/content/samsung/assets/global/ir/docs/%d_%dQ_conference_eng.pdf" % (y, n), timeout=60, tries=2)
            except Exception:
                if late > 45: raise
                break
            t = re.sub(r"\s+", " ", " ".join(p.extract_text() for p in pypdf.PdfReader(io.BytesIO(b)).pages))
            m = re.search(r"(.{160})Cash flows from operating activities.{0,420}?Pur\w+ of PP&E " + r" ".join([r"[△(] ?([\d.]+)\)?"] * 3), t)
            if not m:
                if q != "4Q23": raise RuntimeError("삼성전자 %s 발표 자료에서 현금흐름 표를 못 읽음" % q)      # 이 분기만 표 모양이 다르다. 다음 분기 자료에 앞 분기 값이 있다
                ss[q] = None
            else:
                h = [(a or b_) + "Q" + (c or e) if (a or b_) else "FY" + (f or g[2:]) for a, c, b_, e, f, g in re.findall(r"(\d)Q ?['’‘]?(\d\d)\b|Q(\d) ?['’‘]?(\d\d)\b|FY ?['’‘]?(\d\d)\b|(?<![\d.])(20\d\d)(?![\d.])", m[1])][-3:]
                if q not in h or len(set(h)) != 3: raise RuntimeError("삼성전자 %s 현금흐름 표의 머리글이 이상함 %s" % (q, h))
                ss[q] = dict(zip(h, [float(z) for z in m.groups()[1:]]))
            time.sleep(.5)
        q = shift(q, -1)
    for k in ss:
        for a, v in (ss[k] or {}).items():
            if a[:2] != "FY": put(S, "삼성전자", a, v)
    for k in ss:                                                                                  # 네 분기를 더하면 회사가 밝힌 연간과 같아야 한다
        for a, v in (ss[k] or {}).items():
            f = [S.get("%dQ%s" % (i, a[2:])) for i in (1, 2, 3, 4)]
            if a[:2] == "FY" and all(f) and abs(sum(f) / v - 1) > .01: raise RuntimeError("삼성전자 %s 연간 설비투자가 안 맞음 %s %s" % (a, f, v))
    # SK하이닉스: 전자공시의 분기·반기·사업보고서 목록에서 새 보고서를 찾아 연결 현금흐름표를 읽는다
    def web(u, q=None):
        for i in range(15):                                                                       # 자주 끊긴다
            try: return urllib.request.urlopen(urllib.request.Request("https://dart.fss.or.kr/" + u, q and urllib.parse.urlencode(q).encode(), {"User-Agent": U.UA, "Referer": "https://dart.fss.or.kr/dsab007/main.do"}), timeout=10).read().decode("utf-8", "replace")
            except OSError:
                if i == 14: raise
                time.sleep(1.5)
    B = [("20180401", "20220401"), ("20220401", datetime.date.today().strftime("%Y%m%d"))]
    for a, b in B if len(hx) < 30 else B[1:]:
        s = web("dsab007/detailSearch.ax", [("currentPage", 1), ("maxResults", 100), ("maxLinks", 10), ("sort", "date"), ("series", "desc"), ("textCrpCik", "00164779"), ("textCrpNm", "SK하이닉스"),
                                            ("startDate", a), ("endDate", b), ("finalReport", "recent"), ("publicType", "A001"), ("publicType", "A002"), ("publicType", "A003")])
        L = [(r, re.search(r"보고서\s*\((20\d\d)\.(03|06|09|12)\)", re.sub(r"<[^>]+>", " ", n))) for r, n in re.findall(r'rcpNo=(\d{14})"[^>]*>(.*?)</a>', s, re.S)]
        if not L: raise RuntimeError("전자공시에서 SK하이닉스 보고서 목록을 못 받음")
        for r, m in L:
            if r in hx or not m or m[1] < "2018": continue
            s = web("dsaf001/main.do?rcpNo=" + r)
            N = re.findall(r"node\d\['text'\] = \"(.*?)\";.*?node\d\['dcmNo'\] = \"(\d+)\";.*?node\d\['eleId'\] = \"(\d+)\";.*?node\d\['offset'\] = \"(\d+)\";.*?node\d\['length'\] = \"(\d+)\";.*?node\d\['dtd'\] = \"(.*?)\";", s, re.S)
            z = next((z for z in N if re.sub(r"\s", "", z[0]).endswith("연결재무제표")), None)
            x = flat(web("report/viewer.do?rcpNo=%s&dcmNo=%s&eleId=%s&offset=%s&length=%s&dtd=%s" % (r, *z[1:]))) if z else ""
            v = re.search(r"연결 ?현금 ?흐름표.*?단위 ?: ?백만 ?원.*?유형자산의 ?취득 \(([\d,]+)\) \(([\d,]+)\)", x)
            if not v: raise RuntimeError("SK하이닉스 %s.%s 보고서에서 유형자산 취득을 못 읽음" % (m[1], m[2]))
            hx[r] = [int(m[2]) // 3, int(m[1]), num(v[1]) / 1e3, num(v[2]) / 1e3]
            print("SK하이닉스", hx[r], flush=True)
            time.sleep(1)
    C, H = {}, {}
    for n, y, a, b in sorted(hx.values(), key=lambda z: (z[1], z[0])):
        if (y - 1, n) in C and abs(C[y - 1, n] / b - 1) > .05: raise RuntimeError("SK하이닉스 %dQ%d 1년 전 누계가 안 맞음 %s %s" % (n, y, C[y - 1, n], b))
        C[y, n], C[y - 1, n] = a, b
    for (y, n), v in C.items():
        if n == 1 or (y, n - 1) in C: H["%dQ%02d" % (n, y % 100)] = v - (C[y, n - 1] if n > 1 else 0)
    # 환율
    def fx(i):
        r, o = [ln.split(",") for ln in get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=%s&cosd=2017-01-01" % i).decode().splitlines()[1:]], {}
        for a, b in r:
            if b not in ("", "."): o.setdefault("%dQ%s" % ((int(a[5:7]) + 2) // 3, a[2:4]), []).append(float(b))
        return {q: sum(v) / len(v) for q, v in o.items()}
    tw, kr = fx("DEXTAUS"), fx("DEXKOUS")
    usd = lambda c: {q: v / 1e9 for q, v in U.quarters(c, ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"]).items()}
    L = {"삼성전자": (S, {q: v / 1e3 for q, v in kr.items()}), "TSMC": (T, tw), "SK하이닉스": (H, kr), "마이크론": (usd(723125), None), "인텔": (usd(50863), None)}
    cut = lambda s: {q: v for q, v in s.items() if qkey(q) >= qkey("1Q18")}
    V = {n: cut({q: v / (r[q] if r else 1) for q, v in s.items() if not r or q in r}) for n, (s, r) in L.items()}
    for n, s in V.items():
        k = sorted(s, key=qkey)
        if len(k) != qkey(k[-1]) - qkey("1Q18") + 1: raise RuntimeError("%s 설비투자에 빈 분기가 있음 %s" % (n, k))
        if min(s.values()) < .3: raise RuntimeError("%s 설비투자 값이 이상함 %s" % (n, s))
    d["fabc"] = keep(d.get("fabc"), table(V, 1, nd=2), "fabc")
    Y = {n: {q: (s[q] / s[shift(q, 4)] - 1) * 100 for q in V[n] if qkey(q) >= qkey("1Q19")} for n, (s, r) in L.items()}
    d["fabcy"] = keep(d.get("fabcy"), table(Y, 1, nd=1), "fabcy")


def pltr(d, raw):
    """팔란티어 부문별 매출과 신규 계약액(TCV, mil USD). 정부·민간·미국 매출은 분기 보고서, 미국 민간 매출과 계약액은 실적 보도자료에서 읽는다.
    미국 민간 매출은 4Q22부터 금액을 밝혀, 그 앞은 회사가 밝힌 YoY 로 되짚는다(네 분기 합을 회사가 밝힌 연간과 맞춰 본다). 미국 정부 = 미국 전체 - 미국 민간, 해외 = 전체 - 미국"""
    from live import filing
    A = raw.setdefault("pltr", {})
    C, n1 = 1321655, r" ?\$? ?([\d,]+)"
    mil = lambda v, u: float(v.replace(",", "")) * (1e3 if u.lower() == "billion" else 1)
    ago = lambda q: q[:2] + "%02d" % (int(q[2:]) - 1)
    for form, day, rep, acc, doc, items in sec_docs(C, ("10-Q", "10-K", "8-K")):
        if acc in A or day < "2021-01-01" or (form == "8-K" and "2.02" not in items): continue
        if form == "8-K":
            t = flat(re.sub(r"begin 644[\s\S]*?\nend\n", " ", filing(C, acc)))
            y, mo = int(day[:4]), (int(day[5:7]) - 1) // 3
            a = {"q": "%dQ%02d" % (mo or 4, (y if mo else y - 1) % 100)}
            L = re.findall(r"U\.?S\.? commercial revenue grew (\d+)% (?:year-over-year|y/y)(?: and \d+% quarter-over-quarter)?(?: to \$([\d.,]+) (million|billion))?", t)
            m = next((z for z in L if z[1]), L[0] if L else None)
            if m:
                a["u"] = [mil(m[1], m[2]) if m[1] else None, int(m[0])]
                if not mo and len(L) > 1 and [z for z in L if z[1]][1:]: a["y"] = mil(*[z for z in L if z[1]][1][1:])        # 4분기 보도자료에는 한 해 금액도 있다
            elif day > "2021-04": raise RuntimeError("팔란티어 %s 보도자료에서 미국 민간 매출을 못 읽음" % day)
            m = re.search(r"U\.?S\.? government revenue grew (\d+)% (?:year-over-year|y/y)", t)
            if m: a["v"] = [None, int(m[1])]
            T, g = r"(?:total contract value \(“TCV”\)|TCV)", r"(?:, (up|down) (\d+)% year-over-year)?"
            for k, w in (("c", r"U\.?S\.? commercial "), ("t", r"(?<!commercial )")):
                m = re.search(r"\$([\d.,]+) (million|billion) of " + w + T + g, t) or re.search(w + T + r" of \$([\d.,]+) (million|billion)" + g, t)
                if m: a[k] = [mil(m[1], m[2]), m[3] and int(m[4]) * (1 if m[3] == "up" else -1)]
                elif day > ("2025-01" if k == "c" else "2025-07"): raise RuntimeError("팔란티어 %s 보도자료에서 신규 계약액을 못 읽음" % day)
        else:
            t = flat(get("https://www.sec.gov/Archives/edgar/data/%d/%s/%s" % (C, acc.replace("-", ""), doc)))
            m = re.search(r"Government" + n1 * 2 + r"[^A-Za-z]{0,90}Commercial" + n1 * 2 + r"[^A-Za-z]{0,90}Total revenue" + n1 * 2, t)
            u = re.search(r"United States" + n1 + r" \d+ ?%" + n1 + r" \d+ ?%", t)
            if not m or not u: raise RuntimeError("팔란티어 %s 보고서에서 부문별 매출을 못 읽음" % rep)
            v = [int(z.replace(",", "")) / 1e3 for z in m.groups() + u.groups()]
            if any(abs(v[i] + v[2 + i] - v[4 + i]) > .01 or v[6 + i] >= v[4 + i] for i in (0, 1)): raise RuntimeError("팔란티어 %s 정부와 민간의 합이 전체와 다름 %s" % (rep, v))
            a = {"r": [int(rep[:4]), int(rep[5:7]) // 3 if form == "10-Q" else 0], "g": v[:2], "m": v[2:4], "s": v[6:]}
        A[acc] = a
        print("팔란티어", form, day, a, flush=True)
        time.sleep(.12)
    R, Y = {k: {} for k in "gms"}, {}
    for a in sorted((a for a in A.values() if "r" in a), key=lambda a: (a["r"][0], a["r"][1] or 4)):
        y, n = a["r"]
        for i in (1, 0):
            for k in R:
                if n: R[k]["%dQ%02d" % (n, (y - i) % 100)] = a[k][i]
                elif all("%dQ%02d" % (j, (y - i) % 100) in R[k] for j in (1, 2, 3)): R[k]["4Q%02d" % ((y - i) % 100)] = a[k][i] - sum(R[k]["%dQ%02d" % (j, (y - i) % 100)] for j in (1, 2, 3))
    P = sorted((a for a in A.values() if "q" in a), key=lambda a: -qkey(a["q"]))
    def back(k):                                                                                  # 밝힌 금액을 먼저 넣고, 없는 분기는 1년 뒤 보도자료의 YoY 로 되짚는다
        s = {a["q"]: a[k][0] for a in P if a.get(k) and a[k][0]}
        for a in P:
            if a.get(k) and a[k][1] is not None and a["q"] in s: s.setdefault(ago(a["q"]), s[a["q"]] / (1 + a[k][1] / 100))
        return s
    U_ = back("u")
    for a in P:
        f = [U_.get("%dQ%s" % (j, a["q"][2:])) for j in (1, 2, 3, 4)]
        if "y" in a and all(f) and abs(sum(f) / a["y"] - 1) > .015: raise RuntimeError("팔란티어 %s 미국 민간 매출의 네 분기 합이 연간과 다름 %s %s" % (a["q"], f, a["y"]))
    S = {k: {} for k in ("미국 민간", "미국 정부", "해외 민간", "해외 정부")}
    for q in R["g"]:
        if q in U_ and qkey(q) >= qkey("1Q20"):
            u = U_[q]; S["미국 민간"][q], S["미국 정부"][q], S["해외 민간"][q], S["해외 정부"][q] = u, R["s"][q] - u, R["m"][q] - u, R["g"][q] - R["s"][q] + u
    if any(v <= 0 for s in S.values() for v in s.values()): raise RuntimeError("팔란티어 부문별 매출이 이상함 %s" % S)
    d["pltr"] = keep(d.get("pltr"), table(S, 1, "1Q20", nd=1), "pltr")
    if any(None in v for v in d["pltr"]["v"].values()): raise RuntimeError("팔란티어 부문별 매출에 빈 분기가 있음")
    T = {"전체": back("t"), "미국 민간": back("c")}
    d["pltc"] = keep(d.get("pltc"), table(T, 1, "4Q23"), "pltc")
    # YoY 는 회사가 밝힌 값이 있으면 그것을 쓴다(금액이 백만 달러로 반올림돼 다시 세면 1%p 어긋난다)
    said = lambda k: {a["q"]: a[k][1] for a in P if a.get(k) and a[k][1] is not None}
    grow = lambda s: {q: (v / s[ago(q)] - 1) * 100 for q, v in s.items() if ago(q) in s}
    d["pltry"] = keep(d.get("pltry"), table({n: {**grow(s), **{q: v for q, v in said({"미국 민간": "u", "미국 정부": "v"}.get(n, "-")).items() if q in s and ago(q) in s}} for n, s in S.items()}, 1, "1Q20"), "pltry")
    d["pltcy"] = keep(d.get("pltcy"), table({n: {**grow(s), **said("tc"[n != "전체"])} for n, s in T.items()}, 1, "4Q23"), "pltcy")


def fbil(d, raw):
    """포티넷 청구액(매출 + 이연수익 증가분)과 매출, 다음 분기 청구액 가이던스. 실적 보도자료의 청구액 계산표에서 읽는다"""
    from live import filing
    A = raw.setdefault("fbil", {})
    for form, day, rep, acc, doc, items in sec_docs(1262039, ("8-K",)):
        if "2.02" not in items or acc in A or day < "2018-04-01": continue
        t = flat(re.sub(r"begin 644[\s\S]*?\nend\n", " ", filing(1262039, acc)))
        c = r" ?\$ ?([\d,.]+) \$ ?([\d,.]+)"
        m = re.search(r"Total revenue" + c + r"(?: \$ ?[\d,.]+){0,2} Add: ?Change in deferred revenue.{0,420}?Total billings(?: \(Non-GAAP\))?" + c, t)
        if not m: raise RuntimeError("포티넷 %s 보도자료에서 청구액 표를 못 읽음" % day)
        v = [float(z.replace(",", "")) for z in m.groups()]
        if not all(.7 < v[i + 2] / v[i] < 2 for i in (0, 1)): raise RuntimeError("포티넷 %s 청구액 값이 이상함 %s" % (day, v))
        g = re.search(r"quarter of 20\d\d, Fortinet currently expects: .{0,260}?Billings in the range of \$([\d.,]+) (billion|million) to \$([\d.,]+) (billion|million)", t)
        y, mo = int(day[:4]), (int(day[5:7]) - 1) // 3
        A[acc] = ["%dQ%02d" % (mo or 4, (y if mo else y - 1) % 100), v, g and [float(g[i].replace(",", "")) * (1e3 if g[i + 1] == "billion" else 1) for i in (1, 3)]]
        print("포티넷 청구액", day, A[acc], flush=True)
        time.sleep(.12)
    b, r = {}, {}
    for q, v, g in sorted(A.values(), key=lambda z: qkey(z[0])):
        for i, k in ((1, q[:2] + "%02d" % (int(q[2:]) - 1)), (0, q)):
            if qkey(k) >= qkey("1Q18"): r[k], b[k] = v[i], v[i + 2]
    q, _, g = max(A.values(), key=lambda z: qkey(z[0]))
    d["fbil"] = keep(d.get("fbil"), table({"청구액": b, "매출": r}, 1), "fbil")
    n = qkey(q)
    d["fbil"]["g"] = {"%dQ%02d" % (n % 4 + 1, n // 4): round(sum(g) / 2)} if g else {}


# ---------- 공시 문장 속 약정 ----------
_M = r"\$ ?([\d.,]+) (billion|million)"
_NC = r"(?:have|had|has) not yet commenced ?,?(?: with| of| as of)\b[^$]{0,160}?" + _M + "(?: and " + _M + ")?"
LEASE = {"마이크로소프트": (789019, [_NC]), "메타": (1326801, [_NC]), "구글": (1652044, [_NC]),
         "아마존": (1018724, [r"Leases not yet commenced((?: [\d,]+| —){7})"]),
         "오라클": (1341439, [_M + r" of additional (?:operating )?lease commitments ?, (?:primarily|substantially)",
                           r"operating lease commitments[^$]{0,230}? increased to " + _M, r"increase in our operating lease commitments to " + _M]),
         "코어위브": (1769628, [r"that had not yet commenced ?\. The aggregate amount of estimated future undiscounted lease payments associated with such leases is " + _M])}
NVS = [r"supply commitments (?:from \$ ?[\d.,]+ billion last quarter )?to " + _M,
       r"outstanding inventory purchases? (?:and long-term supply (?:and capacity |commitment )?)?obligations totaling " + _M,
       r"(?<=, )these commitments were " + _M]


def said(t, pats):
    """문장에서 금액(달러). 같은 뜻의 문장이 여러 번 나오면 서로 같아야 한다"""
    out = []
    for p in pats:
        for m in re.finditer(p, t):
            g = [z for z in m.groups() if z]
            if len(g) == 1:                                     # 아마존 표: 해마다 여섯 칸과 합계
                n = [num(z.replace("—", "0")) for z in g[0].split()]
                if abs(sum(n[:-1]) - n[-1]) > 3: raise RuntimeError("칸 합이 합계와 다름 " + g[0])
                v = n[-1] * 1e6
            else:
                v = sum(num(g[i]) * (1e9 if g[i + 1] == "billion" else 1e6) for i in range(0, len(g), 2))
            out.append((v, m[0]))
    if out and max(v for v, _ in out) > min(v for v, _ in out) * 1.02: raise RuntimeError("같은 서류의 문장끼리 금액이 다름 %r" % out)
    return out[0] if out else (None, "")


def promise(A, name, cik, pats, more=None):
    """분기·연간 보고서를 하나씩 읽어 A에 쌓는다. 새 서류에서 못 읽거나 앞 분기와 크게 튀면 멈춘다"""
    for form, day, rep, acc, doc, _ in sec_docs(cik, ("10-Q", "10-K")):
        q = cal(rep)
        if rep < "2018-03-01" or q in A: continue
        t = flat(get("https://www.sec.gov/Archives/edgar/data/%d/%s/%s" % (cik, acc.replace("-", ""), doc), timeout=120))
        v, w = said(t, pats)
        if v is None and more: v, w = more(rep, day)
        print("약정", name, rep, q, v and v / 1e9, "|", w[-230:], flush=True)
        time.sleep(.2)
        if v is None and day > (NOW - datetime.timedelta(days=150)).strftime("%Y-%m-%d"): raise RuntimeError("%s %s 문장을 못 찾음" % (name, rep))
        p = next((A[k] for k in A if A[k] and qkey(k) == qkey(q) - 1), None)
        if v and p and not p / 3 < v < p * 4: raise RuntimeError("%s %s 앞 분기와 크게 다름 %s → %s" % (name, rep, p, v))
        A[q] = v and round(v)


def lease(d, raw):
    """아직 시작하지 않은 리스 약정. 재무상태표에 없고 보고서 주석 문장에만 있다"""
    R = raw.setdefault("lease", {})
    for n, (c, pats) in LEASE.items(): promise(R.setdefault(n, {}), n, c, pats)
    d["lease"] = keep(d.get("lease"), table({n: {q: v for q, v in R[n].items() if v} for n in LEASE}, 1e9, nd=1), "lease")


def nvsup(d, raw):
    """엔비디아가 부품·생산 능력에 쓰기로 약속한 돈. 클라우드 이용 계약은 뺀다(2Q25는 합친 숫자만 나와 비움)"""
    from live import filing
    def cfo(rep, day):
        for _, dy, _, acc, _, items in sec_docs(1045810, ("8-K",)):
            if "2.02" in items and rep < dy <= day:
                return said(flat(filing(1045810, acc)), [r"total supply-related commitments were " + _M])
        return None, ""
    A = raw.setdefault("nvsup", {})
    promise(A, "엔비디아", 1045810, NVS, cfo)
    d["nvsup"] = keep(d.get("nvsup"), table({"엔비디아": {q: v for q, v in A.items() if v}}, 1e9, nd=1), "nvsup")


def dlr(d, raw):
    """디지털 리얼티(데이터센터 임대 1·2위) 실적 발표문: 회사 몫 신규 임대 계약액(연 임대료)과 재계약 임대료 인상률(현금 기준)"""
    from live import filing
    A = raw.setdefault("dlr", {})
    M = r"\$ ?([\d.,]+) (million|billion)"
    B = r"[Ss]igned (?:record )?total bookings (?:during \dQ\d\d )?(?:that are )?expected to generate " + M + r" of annualized GAAP (?:rental revenue|base rent)(,? at 100% share ?; at Digital Realty ?.? ?s share ?,? (?:total )?bookings were (?:a record )?" + M + ")?(,? at 100% share)?"
    G = r"[Rr]ental rates on renewal leases signed during the (?:first|second|third|fourth) quarter of \d{4} ?,? (?:rolled )?(up|down|increased|decreased) ([\d.]+)% on a cash basis"
    amt = lambda n, u: float(n.replace(",", "")) * (1000 if u == "billion" else 1)
    bad = []
    for _, day, rep, acc, doc, items in sec_docs(1297996, ("8-K",)):
        q = cal((datetime.date.fromisoformat(day).replace(day=1) - datetime.timedelta(days=1)).isoformat())
        if "2.02" not in items or day < "2018-04-01" or q in A: continue
        t = flat(filing(1297996, acc))
        b, g = list(re.finditer(B, t)), list(re.finditer(G, t))
        time.sleep(.3)
        if not b and not g: bad.append((q, day)); continue
        if any(m[6] and not m[3] for m in b): raise RuntimeError("%s 회사 몫 금액을 못 찾음 %s" % (q, b[0][0]))
        v = {amt(m[4], m[5]) if m[3] else amt(m[1], m[2]) for m in b}
        r = {float(m[2]) * (1 if m[1] in ("up", "increased") else -1) for m in g}
        print("디지털 리얼티", q, day, v, r, "|", b and b[-1][0][-190:], "|", g and g[0][0][-60:], flush=True)
        if len(v) != 1 or len(r) != 1: raise RuntimeError("%s 숫자가 없거나 서로 다름 %s %s" % (q, v, r))
        v, r = v.pop(), r.pop()
        if not 10 < v < 5000 or abs(r) > 60: raise RuntimeError("%s 숫자가 이상함 %s %s" % (q, v, r))
        A[q] = [v, r]
    late = [z for z in bad if z[0] not in A and z[1] > (NOW - datetime.timedelta(days=150)).strftime("%Y-%m-%d")]
    if late: raise RuntimeError("문장을 못 찾음 %s" % late)
    d["dlr"] = keep(d.get("dlr"), table({"계약액": {q: v[0] for q, v in A.items()}, "인상률": {q: v[1] for q, v in A.items()}}, 1, nd=1), "dlr")


# ---------- 보안 흐름 ----------
def part_q(day):
    return "%dQ%s" % ((int(day[5:7]) + 2) // 3, day[2:4])


def nvd(q):
    out, i = [], 0
    while True:
        j = json.loads(get("https://services.nvd.nist.gov/rest/json/cves/2.0/?%s&resultsPerPage=2000&startIndex=%d" % (q, i), timeout=200, tries=6))
        out += [v["cve"] for v in j["vulnerabilities"]]; i += 2000
        time.sleep(6.5)                                       # 30초에 5번까지
        if i >= j["totalResults"]: return out


def fast(d, raw):
    """미국 사이버보안청이 악용을 확인한 취약점 가운데, 공개된 지 7일 안에(또는 공개 전에) 목록에 오른 것"""
    a, b, n = collections.Counter(), collections.Counter(), 0
    for v in nvd("hasKev"):
        k = v.get("cisaExploitAdd")
        if not k: continue
        n += 1; q = part_q(k); a[q] += 1
        if (datetime.date.fromisoformat(k) - datetime.date.fromisoformat(v["published"][:10])).days <= 7: b[q] += 1
    if n < 1800: raise RuntimeError("목록이 줄어듦: %d" % n)
    ok = lambda s: {q: s[q] for q in a if qkey(q) >= qkey("1Q23")}
    d["fast"] = keep(d.get("fast"), table({"일주일 안": ok(b), "전체": ok(a)}, 1, "1Q23"), "fast")


def aivul(d, raw):
    """설명에 AI 말이 든 취약점. 여러 말에 걸려도 한 번만 센다"""
    s = {}
    for w in ("LLM", "large language model", "prompt injection", "AI agent", "Model Context Protocol", "MCP server", "langchain"):
        for v in nvd("keywordExactMatch&noRejected&keywordSearch=" + urllib.parse.quote(w)):
            s[v["id"]] = part_q(v["published"])
    c = collections.Counter(s.values())
    if len(s) < 800: raise RuntimeError("너무 적음: %d" % len(s))
    d["aivul"] = keep(d.get("aivul"), table({"AI 제품": {q: v for q, v in c.items() if qkey(q) >= qkey("1Q24")}}, 1, "1Q24"), "aivul")


def spend(filters, late=80):
    """미국 연방 계약 금액을 달력 분기로. 국방부 계약은 90일 늦게 공개되므로, 끝난 지 80일이 넘은 분기까지만"""
    body = {"group": "month", "filters": {"time_period": [{"start_date": "2017-10-01", "end_date": NOW.strftime("%Y-%m-%d")}], **filters}}
    j = json.loads(get("https://api.usaspending.gov/api/v2/search/spending_over_time/", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, timeout=180))
    s = collections.Counter()
    for a in j["results"]:                                    # 회계연도는 10월에 시작
        y, m = int(a["time_period"]["fiscal_year"]), int(a["time_period"]["month"]) + 9
        y, m = (y - 1, m) if m <= 12 else (y, m - 12)
        s["%dQ%02d" % ((m + 2) // 3, y % 100)] += a["aggregated_amount"]
    ok = lambda q: qkey(q) >= qkey("1Q18") and datetime.date(2000 + int(q[2:]) + (q[0] == "4"), int(q[0]) % 4 * 3 + 1, 1) + datetime.timedelta(late) <= NOW.date()
    return {q: v for q, v in s.items() if ok(q)}


def govs(d, raw):
    """보안 용역(DJ01)과 보안 구독 서비스(DJ10). 20년 10월에 새로 생긴 번호라 자리 잡은 22년부터"""
    s = spend({"psc_codes": ["DJ01", "DJ10"], "award_type_codes": ["A", "B", "C", "D"]})
    d["govs"] = keep(d.get("govs"), table({"보안 계약": {q: v for q, v in s.items() if qkey(q) >= qkey("1Q22")}}, start="1Q22"), "govs")


# ---------- 대만 전력 ----------
def twe(d, raw):
    """대만 에너지서 전력 소비 월자료: 전자·전력설비 제조업. 백만 kWh → 억 kWh"""
    s = {}
    for i in (256, 236):
        t = get("https://www.moeaea.gov.tw/ECW/populace/opendata/wHandOpenData_File.ashx?set_id=%d" % i, timeout=120).decode("utf-8-sig", "replace")
        R = list(csv.reader(io.StringIO(t)))
        k = [n for n, h in enumerate(R[0]) if re.search("工業部門_電.*製造業", h)]
        if len(k) != 1 or "日期" not in R[0][0]: raise RuntimeError("칸 이름이 바뀜: %s" % R[0])
        s.update({r[0][:4] + "-" + r[0][4:6]: num(r[k[0]]) / 100 for r in R[1:] if len(r) > k[0] and r[k[0]]})
    x = span("2017-01", max(s))
    d["twe"] = keep(d.get("twe"), {"x": x, "v": {"전자업종": [None if s.get(m) is None else round(s[m], 2) for m in x]}}, "twe")


# ---------- 연준·세계은행·에너지정보청 ----------
def fred(d, raw):
    def f(i):
        r = [ln.split(",") for ln in get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=%s&cosd=2017-01-01" % i).decode().splitlines()[1:]]
        return {a[:7]: float(b) for a, b in r if b not in ("", ".")}
    for key, ids, k in (("job", {"컴퓨터 시스템 설계": "CES6054150001", "콜센터·사무 대행": "CES6056140001", "데이터센터·호스팅": "CES5051800001"}, 10),    # 만 명
                        ("ppi", {"변압기": "PCU335311335311", "배전반·개폐기": "PCU335313335313"}, 1), ("elec", {"수주잔고": "A35SUO", "신규 수주": "A35SNO"}, 1),
                        ("px", {"수입 반도체": "IR21320", "미국산 서버": "PCU3341113341115", "전자부품": "WPU1178", "소비자 컴퓨터": "CUSR0000SEEE01"}, 1),
                        ("ip", {"반도체": "IPG3344S", "컴퓨터": "IPG3341S", "반도체 공장 가동률": "CAPUTLG3344S"}, 1),
                        ("fuel", {"천연가스": "MHHNGSP", "우라늄": "PURANUSDM"}, 1)):
        s = {n: f(i) for n, i in ids.items()}
        x = span("2017-01", min(max(v) for v in s.values()))
        d[key] = keep(d.get(key), {"x": x, "v": {n: [None if v.get(m) is None else round(v[m] / k, 2 if key == "fuel" else 1) for m in x] for n, v in s.items()}}, key)
    a, b = f("A679RC1Q027SBEA"), f("B985RC1Q027SBEA")          # 정보처리장비+소프트웨어, 소프트웨어. 1년으로 부풀린 값이라 4로 나눈다
    q = lambda s: {"%dQ%s" % ((int(m[5:]) + 2) // 3, m[2:4]): v / 4 for m, v in s.items() if m >= "2018"}
    a, b = q(a), q(b)
    d["bea"] = keep(d.get("bea"), table({"서버·컴퓨터 같은 장비": {k: v - b[k] for k, v in a.items() if k in b}, "소프트웨어": b}, 1), "bea")


def rps(d, raw):
    """미국인 생성형 AI 사용 설문(Real-Time Population Survey, 석 달마다). 연구자들이 세인트루이스 연준 자료실에 올린 것을 받는다(출처 표시 조건). 개인 용도(NONWORK)는 전체보다 높게 나와 앞뒤가 안 맞아 안 쓴다"""
    s = {}
    for n, i in {"전체": "ALL", "업무": "WORK"}.items():
        r = [ln.split(",") for ln in get("https://fred.stlouisfed.org/graph/fredgraph.csv?id=RPSGENAIUSAGESHARE" + i).decode().splitlines()[1:]]
        s[n] = {"%dQ%s" % ((int(a[5:7]) + 2) // 3, a[2:4]): float(b) for a, b in r if b not in ("", ".")}
    d["rps"] = keep(d.get("rps"), table(s, 1, "3Q24", 1), "rps")


ONS = "https://www.ons.gov.uk"
BICS = {"250 +": "250명 이상", "100 - 249": "100~249명", "50 - 99": "50~99명", "10 - 49": "10~49명", "0 - 9": "0~9명", "All businesses": "전체"}


def bics(d, raw):
    """영국 기업의 AI 사용 비중. 통계청이 2주마다 내는 기업 조사 엑셀 가운데 여섯 번에 한 번(석 달마다) AI 시계열 표가 든다. 23년 9월부터 같은 기술 7가지를 묻는다.
    하나라도 쓰는 비중 = 1 - '안 씀' - '모름'(통계청 차트와 같은 계산)"""
    import openpyxl
    R = raw.setdefault("bics", {"wave": 0})
    h = get(ONS + "/economy/economicoutputandproductivity/output/datasets/businessinsightsandimpactontheukeconomy").decode("utf-8", "replace")
    L = sorted({int(w): u for u, w in re.findall(r'href="(/file\?uri=[^"]*/bicswave(\d+)/[^"]+\.xlsx)"', h)}.items(), reverse=True)
    if not L: raise RuntimeError("영국 기업 조사 파일 목록을 못 읽음")
    for w, u in L[:8]:
        if w <= R["wave"]: break
        b = openpyxl.load_workbook(io.BytesIO(get(ONS + u, timeout=180)), read_only=True, data_only=True)
        n = next((n for n in b.sheetnames if re.match(r"AI Current Us\w* TS", n)), None)
        if not n: continue
        t = [[str(c).strip() if c is not None else "" for c in r] for r in b[n].iter_rows(values_only=True)]
        i = next(i for i, r in enumerate(t) if r[0] == "Dates"); c = [x.lower() for x in t[i]]
        ns, no = c.index("not sure"), next(k for k, x in enumerate(c) if x.startswith("business does not currently use"))
        if no - 3 != 8: raise RuntimeError("영국 AI 사용: 보기가 바뀜 " + "|".join(t[i]))
        o = {k: {} for k in BICS.values()}
        for r in t[i + 1:]:
            if r[2] not in BICS or "[" in r[ns] + r[no]: continue
            m = datetime.datetime.strptime(r[0].split(" to ")[0], "%d %B %Y")
            o[BICS[r[2]]]["%dQ%02d" % ((m.month + 2) // 3, m.year % 100)] = round(100 * (1 - float(r[ns]) - float(r[no])), 1)
        q = table(o, 1, "3Q23", 1)
        if any(None in v or not all(3 < z < 100 for z in v) for v in q["v"].values()): raise RuntimeError("영국 AI 사용: 빈 칸이나 이상한 값")
        d["bics"] = keep(d.get("bics"), q, "bics")
        break
    R["wave"] = L[0][0]


WEBS = {"Shopify": "쇼피파이", "Vercel": "버셀", "Wix": "윅스", "Squarespace": "스퀘어스페이스", "Webflow": "웹플로", "Netlify": "네틀리파이", "WordPress": "워드프레스"}


def webs(d, raw):
    """서비스별 웹사이트 수. HTTP Archive 가 크롬 이용자가 찾은 사이트를 매달 열어 보고 무엇으로 만들었는지 가린다. PC 조사와 겹치므로 폰 조사만 쓴다.
    22년 8월에 조사 대상이 크게 늘어 9월부터. 한 달만 푹 꺼졌다 돌아온 값(24년 8월 쇼피파이·윅스)은 못 알아본 것이라 비운다. 지난 값은 얼려 둔다"""
    R, o = raw.setdefault("webs", {}), {}
    for q, n in {"ALL": "전체", **WEBS}.items():
        j = json.loads(get("https://cdn.httparchive.org/v1/adoption?technology=%s&geo=ALL&rank=ALL&start=2022-09-01" % q))
        o[n] = {r["date"][:7]: r["adoption"]["mobile"] for r in j if r["adoption"].get("mobile")}
    end = min(max(v) for v in o.values())
    if end < add_m(THIS, -2): raise RuntimeError("웹사이트 조사: 새 달이 안 나옴 " + end)
    x = span("2022-09", end)
    for n, v in o.items():
        f = R.setdefault(n, {})
        for m in x[:-1]: f.setdefault(m, v[m])
        f[end] = v[end]
        a, b = (f[m] / R["전체"][m] for m in x[-2:])
        if n != "전체" and not .8 < b / a < 1.25: raise RuntimeError("웹사이트 조사: %s 비중이 한 달에 %.0f%% 바뀜. 알아보는 규칙이 바뀌었는지 볼 것" % (n, 100 * (b / a - 1)))
    dip = lambda v, i: 0 < i < len(v) - 1 and v[i] < .92 * min(v[i - 1], v[i + 1])
    t = {n: [R[n][m] for m in x] for n in o}
    d["webs"] = {"x": x, "v": {n: [None if dip(v, i) else a for i, a in enumerate(v)] for n, v in t.items()}}


VGW = {"anthropic": "앤트로픽", "openai": "오픈AI", "google": "구글", "zai": "지푸", "moonshotai": "문샷", "deepseek": "딥시크", "spacexai": "xAI"}


def aispend(d, raw):
    """버셀 AI 게이트웨이를 거친 AI 사용액의 회사별 비중. 금액 없이 하루 비중만 공개해 날마다의 비중을 달별로 평균한다. 맨 끝 날은 덜 모였을 수 있어 뺀다"""
    R, day = raw.setdefault("spend", {}), {}
    j = json.loads(get("https://vercel.com/api/ai/leaderboard-export?dataset=labs&modality=all&from=2025-10-01", timeout=180))
    if j["license"] != "CC-BY-4.0": raise RuntimeError("AI 사용액 비중: 이용 조건이 바뀜 " + j["license"])
    for r in j["rows"]:
        if r["metric"] == "spend" and r["modality"] == "all": day.setdefault(r["date"], {})[r["name"]] = r["share_percent"]
    del day[max(day)]
    end, by = max(day), collections.defaultdict(list)
    if end < (NOW - datetime.timedelta(days=5)).strftime("%Y-%m-%d"): raise RuntimeError("AI 사용액 비중: 새 날짜가 안 나옴 " + end)
    for k, v in sorted(day.items()):
        if abs(sum(v.values()) - 100) > 1: raise RuntimeError("AI 사용액 비중 %s: 더해서 100%%가 안 됨" % k)
        by[k[:7]].append(v)
    for m, a in by.items():
        if m == end[:7] and int(end[8:]) < 7: continue               # 새 달은 이레가 모인 뒤부터
        full = calendar.monthrange(int(m[:4]), int(m[5:]))[1] if m < end[:7] else int(end[8:])
        if len(a) != full:
            if m in R: continue
            raise RuntimeError("AI 사용액 비중 %s: 하루가 빠짐 %d/%d" % (m, len(a), full))
        R[m] = {n: round(sum(v.get(k, 0) for v in a) / full, 2) for k, n in VGW.items()}
        big = {k: round(z) for k in {k for v in a for k in v} - set(VGW) for z in [sum(v.get(k, 0) for v in a) / full] if z >= 5}
        if big: raise RuntimeError("AI 사용액 비중 %s: 차트에 없는 회사가 커짐 %s" % (m, big))
    x = sorted(R)
    if any(min(R[m][n] for n in ("앤트로픽", "오픈AI", "구글")) <= 0 for m in x): raise RuntimeError("AI 사용액 비중: 회사 이름이 바뀜")
    d["spend"] = {"x": x, "v": {n: [R[m][n] for m in x] for n in VGW.values()}, "end": end}


def startup(d, raw):
    """미국 인구조사국 창업 신청(BFS) 중 정보업(NAICS 51). 달마다, 계절조정. 지난 값도 매달 조금씩 고쳐지고 2022년 업종 분류로 옛 값까지 맞춰져 있어 통째로 다시 받는다"""
    R = list(csv.DictReader(io.StringIO(get("https://www.census.gov/econ/bfs/csv/bfs_monthly.csv", timeout=120).decode("utf-8-sig"))))
    MON = "jan feb mar apr may jun jul aug sep oct nov dec".split()
    def ser(sec, name):
        v = {"%s-%02d" % (r["year"], i + 1): int(float(r[m])) for r in R if (r["sa"], r["naics_sector"], r["series"], r["geo"]) == ("A", sec, name, "US") for i, m in enumerate(MON) if re.fullmatch(r"[\d.]+", r[m] or "")}
        if not v: raise RuntimeError("창업 신청: %s %s 줄이 없음" % (sec, name))
        return v
    o = {"전체": ser("NAICS51", "BA_BA"), "채용 계획": ser("NAICS51", "BA_WBA"), "모든 업종": ser("TOTAL", "BA_BA")}
    x = span("2018-01", max(o["전체"]))
    if any(m not in v for v in o.values() for m in x): raise RuntimeError("창업 신청: 빠진 달이 있음")
    if not all(3000 < o["전체"][m] < 60000 and o["채용 계획"][m] < o["전체"][m] < o["모든 업종"][m] / 5 for m in x): raise RuntimeError("창업 신청: 값이 이상함")
    d["startup"] = {"x": x, "v": {n: [v[m] for m in x] for n, v in o.items()}}


# 중국 국가에너지국 전기 사용량 발표 글. 목록에는 최근 글만 있어 옛 글은 주소를 적어 둔다(26년 5월분은 서북감독국에 실린 같은 글)
NEA = """20250418/b713f0ff6b314575923add3154070fe8 20250520/e4c6d98405d9470d8d16dffe02307500 20250620/3c653e5be5f64d42bfa075868e7804cd 20250721/17447e95efba4071b14cb053e5bd7856
20250822/3c620cf8bbe041efac6f79eb847437e7 20250923/0ba16226b15041c798deaf8e9fa253f9 20251023/7c306606d6cf403c9e976cfd655e4733 20251121/6f2314de203b4d0b944a4ef3e644aba7 20251224/0892ea6c029f43599745d0d3a5b9efaa
20260317/9d1ddd561f854bf096f88edc1bbf9a1d 20260420/a86eed5481c74c7ca25b969779db2e1d 20260519/fdecbf091d654d53a9db438cdc356a5c 20260715/ca1da417932c4fbfa26c0006f272d691
20260828/5c44a0b92d9c434e949c59cb9a64b7d0 20260920/bd277235282140f4b43e9e0f5f0af3d9 20261023/b1ac9a8faea04deebf4c43a7dcfeef61 20261123/c7b24ed8e9f84139bfdb5dc4a37325e2 20261219/e8a65c880f0d4788b346a5f23eb93fe9
https://xbj.nea.gov.cn/dtyw/hyxx/202606/t20260629_303776.html""".split()


def nea(url):
    """발표 글 하나 → (달, {전체·데이터 서비스업의 월·누계 (억 kWh, YoY)}). 한 글에 한 달 값과 1월부터의 누계가 같이 있어 작은 쪽이 한 달 값이다"""
    t = get(url).decode("utf-8", "replace")
    t = re.sub(r"\s|&\w+;", "", re.sub(r"<[^>]+>", "", re.sub(r"(?s)<(script|style).*?</\1>", "", t)))
    day = re.search(r"/(20\d\d)(\d\d)(\d\d)/|/t(20\d\d)(\d\d)(\d\d)_", url)
    y, m = [g for g in day.groups() if g][:2]
    sign = lambda w, v: -float(v) if w == "下降" else float(v)
    allp = [(float(a), sign(w, b)) for a, w, b in re.findall(r"(?:全社会用电量|电力消费)[^。]{0,20}?([\d.]+)亿千瓦时[，、]同比(增长|下降)([\d.]+)%", t)]
    dc = [(float(a), float(b)) for a, b in re.findall(r"充换电服务业、互联网数据服务业?用电量[^。]{0,6}?分别为[\d.]+亿(?:千瓦时)?、([\d.]+)亿千瓦时，增速分别达到?[\d.]+%、([\d.]+)%", t)]
    dc += [(float(a), float(b)) for a, b in re.findall(r"互联网数据服务业?用电量([\d.]+)亿千瓦时、同比增长([\d.]+)%", t)]
    only = re.search(r"充换电服务业、互联网数据服务业?用电量增速分别达到?[\d.]+%、([\d.]+)%", t)
    return U.add_m(y + "-" + m, -1), sorted(set(allp)), sorted(set(dc)), float(only[1]) if only and not dc else None


def cnpower(d, raw):
    """중국 인터넷 데이터 서비스업(데이터 처리·저장·클라우드) 전기 사용량. 국가에너지국이 매달 20일 앞뒤에 내는 글을 읽는다. 26년 3월부터 양이 나오고, 25년은 26년 값과 YoY 로 거꾸로 계산한다.
    1~2월은 묶어서 YoY 만 나와 2월 칸에 놓고 양은 비운다. 12월은 연간 발표에 누계만 있으면 11월까지의 누계를 뺀다"""
    R, site = raw.setdefault("cnpower", {}), "https://www.nea.gov.cn/"
    urls = [u if u.startswith("http") else site + u + "/c.html" for u in NEA] if not R else []
    seen = 0
    for ds in ("xwfb/ds_c583b2bf6d3b4ae6a67bc08d61f5ad96.json", "xwzx/ds_8f41612499e841a1ad842dbe19f9149f.json"):
        for a in json.loads(get(site + ds))["datasource"]:
            seen += 1
            if re.search("全社会用电量", a["showTitle"]) and U.add_m(a["publishTime"][:7], -1) not in R: urls.append(site + a["publishUrl"].replace("../", ""))
    if not seen: raise RuntimeError("중국 전기: 발표 목록이 비었음")
    for u in dict.fromkeys(urls):
        m, a, dc, only = nea(u)
        if m in R: continue
        jan, prev = m[5:] == "02", R.get(U.add_m(m, -1), {})
        if not a or not (15000 if jan else 6500) < a[0][0] < (22000 if jan else 14000):
            if m[5:] != "12" or not dc: print("중국 전기: 건너뜀", u, a); continue
            a = [(None, None)]
        if list(a[0]) == list(prev.get("all") or []): continue                 # 지난달 발표를 다시 실은 글
        r = {"all": a[0], "u": u}
        if len(dc) == 2: r["dc"], r["cum"] = dc
        elif len(dc) == 1 and dc[0][0] < 250 and not jan: r["dc"] = dc[0]
        elif len(dc) == 1: r["cum"] = dc[0]
        if only: r["dc"] = (None, only)
        if "cum" in r and "cum" in prev:
            v = r["cum"][0] - prev["cum"][0]
            if "dc" not in r: r["dc"] = (v, None)
            elif abs(v - r["dc"][0]) > 3: raise RuntimeError("중국 전기: 누계와 한 달 값이 안 맞음 %s" % u)
        if m >= "2026-02" and m[5:] != "12" and "dc" not in r: raise RuntimeError("중국 전기: 데이터 서비스업 값이 없음 " + u)
        R[m] = r
    due = add_m(THIS, -1)
    if NOW.day >= 28 and due[5:] not in ("12", "01") and due not in R: raise RuntimeError("중국 전기: %s 발표 글을 못 찾음" % due)
    use, yo = {}, {}
    for m, r in R.items():
        v, g = r.get("dc") or (None, None)
        if g is not None:
            if not -30 < g < 150: raise RuntimeError("중국 전기: YoY 가 이상함 %s" % m)
            yo[m] = g
        if v is not None:
            if not 50 < v < 600: raise RuntimeError("중국 전기: 사용량이 이상함 %s" % m)
            use[m] = v
            if m[:4] == "2026" and g is not None: use[add_m(m, -12)] = round(v / (1 + g / 100), 1)
    x = span("2025-03", max(max(use), max(yo)))
    d["cnpower"] = {"x": x, "v": {"사용량": [use.get(m) for m in x]}, "g": {"데이터 서비스업": [yo.get(m) for m in x], "중국 전체": [(R.get(m, {}).get("all") or [None, None])[1] for m in x]}}


def repos(d, raw):
    """깃허브에 달마다 새로 생긴 공개 저장소(포크 제외). 검색이 돌려주는 건수라 지금 남아 있는 것만 센다. 최근 14달은 매일, 그 전은 달이 바뀔 때마다 다시 세어 전 기간의 센 때를 맞춘다.
    검색의 size:0(빈 저장소)은 26년 7월 말부터 코드가 든 저장소에도 붙어 있어 쓰면 안 된다"""
    H = {"Accept": "application/vnd.github+json", **({"Authorization": "Bearer " + os.environ["GH_TOKEN"]} if os.environ.get("GH_TOKEN") else {})}
    R = raw.setdefault("repos", {})
    end = (NOW - datetime.timedelta(hours=33)).date()                                        # 깃허브는 세계 표준시. 다 끝난 날까지만
    x = span("2018-01", end.strftime("%Y-%m"))
    for m in x:
        y, k = int(m[:4]), int(m[5:])
        to = min(end, datetime.date(y, k, calendar.monthrange(y, k)[1])).isoformat()
        if R.get(m, {}).get("to") == to and (m not in x[-14:] and R[m]["at"][:7] == THIS): continue
        q = urllib.parse.urlencode({"per_page": 1, "q": "created:%s-01..%s" % (m, to)})
        for i in range(6):
            time.sleep(2.2 if len(H) > 1 else 6.5)
            try: j = json.loads(get("https://api.github.com/search/repositories?" + q, None, H, timeout=60, tries=1))
            except RuntimeError:                                                             # 1분 30번을 넘기면 잠깐 막힘
                if i == 5: raise
                time.sleep(60); continue
            if not j["incomplete_results"]: break
        else: raise RuntimeError("깃허브 새 저장소 %s: 다 못 셈" % m)
        R[m] = {"to": to, "n": j["total_count"], "at": NOW.strftime("%Y-%m-%d")}
    if end.day < 5: x.pop()                                                                  # 달이 막 바뀌면 며칠 모일 때까지 기다린다
    v = [round(R[m]["n"] / int(R[m]["to"][8:])) for m in x]
    if not all(20000 < a < 3000000 for a in v) or any(b < a / 2 for a, b in zip(v, v[1:])): raise RuntimeError("깃허브 새 저장소: 값이 이상함 %s" % v[-14:])
    d["repos"] = {"x": x, "v": {"새 저장소": v}, "to": R[x[-1]]["to"]}


LDA = "https://lda.gov/api/v1/filings/"
LDAQ = 'AI OR "artificial intelligence" OR "data center" OR "data centers" OR datacenter OR datacenters'
LDAW = {"데이터센터": r"(?i:data[\s-]*cent(?:er|re)s?)\b", "AI": r"\bA\.?I\b(?!/AN)|(?i:artificial\s+intelligence)"}      # AI/AN 은 미국 원주민


def lda_page(q, n):
    """미국 상원 로비 공개 자료 한 쪽(25줄). 열쇠 없이는 1분에 15번까지라 천천히 받는다"""
    u = LDA + "?" + urllib.parse.urlencode({"filing_year": "20" + q[2:], "filing_type": "Q" + q[0], "filing_specific_lobbying_issues": LDAQ, "ordering": "-dt_posted", "page_size": 25, "page": n})
    for i in range(4):
        time.sleep(4.2)
        try: return json.loads(get(u, timeout=60, tries=1))
        except Exception as e:
            if i == 3 or getattr(e, "code", 0) in (400, 401, 403, 404): raise
            time.sleep(60)


def lobby(d, raw):
    """로비 분기 보고서 원본(Q1~Q4) 가운데 구체적 로비 내용에 데이터센터·AI를 적은 건수. 고친 신고(1A 등)와 종료 신고는 안 센다.
    검색 결과는 한 신고가 맞는 항목 수만큼 되풀이돼 나와(count 를 그대로 쓰면 부풀려짐) 신고 번호로 한 번만 센다. 최근 네 분기는 늦게 낸 신고가 있으면 더 받는다"""
    R = raw.setdefault("lobby", {})
    t = NOW - datetime.timedelta(days=23)                                                   # 신고 기한은 분기가 끝난 다음 달 20일
    y, k = (t.year, (t.month - 1) // 3) if t.month > 3 else (t.year - 1, 4)
    Q = ["%dQ%02d" % (b, a - 2000) for a in range(2018, y + 1) for b in range(1, 5) if (a, b) <= (y, k)]
    for q in Q:
        o = R.get(q)
        if o and q not in Q[-4:]: o.pop("ids", None); continue
        p = lda_page(q, 1)
        if o and o["rows"] == p["count"] and "ids" in o: continue
        ids = dict(o["ids"]) if o and "ids" in o and p["count"] > o["rows"] else {}
        full, got, n = not ids, 0, 1
        while True:
            new = 0
            for r in p["results"]:
                got += 1
                if r["filing_type"] != "Q" + q[0] or str(r["filing_year"]) != "20" + q[2:]: raise RuntimeError("로비 신고 %s: 다른 신고가 섞임" % q)
                if r["filing_uuid"][:13] in ids: continue
                s = " ".join(a["description"] or "" for a in r["lobbying_activities"])
                ids[r["filing_uuid"][:13]] = "".join(str(int(bool(re.search(w, s)))) for w in LDAW.values()); new += 1
            if not p["next"] or (not full and not new): break
            n += 1; p = lda_page(q, n)
        if full and abs(got - p["count"]) > 2: raise RuntimeError("로비 신고 %s: %d줄 가운데 %d줄만 받음" % (q, p["count"], got))
        R[q] = {"rows": p["count"], "n": [sum(v[i] == "1" for v in ids.values()) for i in range(len(LDAW))], "ids": ids}
        print("로비", q, p["count"], len(ids), R[q]["n"], flush=True)
    if any(q not in R or min(R[q]["n"]) < 1 for q in Q) or R[Q[-1]]["n"][1] < 300: raise RuntimeError("로비 신고: 값이 이상함 %s" % R[Q[-1]]["n"])
    d["lobby"] = {"x": Q, "v": {n: [R[q]["n"][i] for q in Q] for i, n in enumerate(LDAW)}, "at": NOW.strftime("%Y-%m-%d")}


FED = "https://www.federalreserve.gov/monetarypolicy/"
FEDD = ["Boston", "New York", "Philadelphia", "Cleveland", "Richmond", "Atlanta", "Chicago", "St. Louis", "Minneapolis", "Kansas City", "Dallas", "San Francisco"]
FEDW = {"데이터센터": r"(?i:data[\s-]*cent(?:er|re)s?)\b", "AI": r"\bA\.?I\b|\b(?i:artificial[\s-]+intelligence)\b"}


def beige(d, raw):
    """베이지북 지역별 본문에 데이터센터·AI라는 말이 한 번이라도 나오는 지역을 센다. 전국 요약은 안 센다. 24년부터는 지역마다 한 쪽, 그 전은 한 쪽에 다 있다. 읽은 회차는 다시 안 읽는다"""
    R = raw.setdefault("beige", {})
    text = lambda h: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h)))
    y, p = NOW.year, re.compile(r'beigebook(20\d{4,6})(?:-summary)?\.htm"(?:(?!</tr>|beigebook20\d{4}).){0,300}?beigebook_(20\d{6})\.pdf', re.S | re.I)
    for u in ["beigebook%d.htm" % k for k in range(2018, y) if sum(z[:4] == str(k) for z in R) < 8] + ["publications/beige-book-default.htm"]:
        for m, day in p.findall(get(FED + u).decode("utf-8", "replace")):
            k = day[:4] + "-" + day[4:6]                         # 주소의 달이 실제 발표한 달보다 이른 때가 있어 발표일로 적는다
            if k in R or k < "2018-01": continue
            if k >= "2024-01":
                t = {}
                for b in FEDD:
                    h = get(FED + "beigebook%s-%s.htm" % (m, b.lower().replace(". ", "-").replace(" ", "-"))).decode("utf-8", "replace")
                    t[b] = text(h[h.index('id="article"'):])
            else:
                c = re.split(r"<h4>\s*(?:Federal Reserve Bank of\s+)*", get(FED + "beigebook%s.htm" % m).decode("utf-8", "replace"))[1:]
                t = {b: next((text(z) for z in c if z.startswith(b)), "") for b in FEDD}
            short = [b for b, z in t.items() if len(z) < 3000]
            if short: raise RuntimeError("베이지북 %s: 본문을 못 읽은 지역 %s" % (k, short))
            R[k] = {n: [b for b in FEDD if re.search(w, t[b])] for n, w in FEDW.items()}
    x = sorted(R)
    n = collections.Counter(k[:4] for k in x)
    if any(n[str(k)] != 8 for k in range(2018, y)) or x[-1] < add_m(THIS, -2): raise RuntimeError("베이지북 회차가 빠짐 %s %s" % (dict(n), x[-1]))
    d["beige"] = {"x": x, "v": {n: [len(R[m][n]) for m in x] for n in FEDW}}


MLP = "https://raw.githubusercontent.com/mlcommons/inference_results_%s/main/"
# 2H24(v4.1)는 요약 파일이 없어 원본 기록에서 읽는다. 결과 38개를 다 견줘 4장 이상 시판 시스템 가운데 가장 빠른 것을 골라 둠(회사, 시스템, 결과 번호)
MLP41 = {"엔비디아": ("NVIDIA", "H200-SXM-141GB-CTSx8_TRT", "4.1-0046"), "AMD": ("AMD", "8xMI300X_2xEPYC-9374F", "4.1-0002")}
MLPN = {"NVIDIA": "엔비디아", "Oracle": "오라클", "ORACLE": "오라클", "Dell": "델", "Cisco": "시스코", "Supermicro": "슈퍼마이크로", "Google": "구글", "Azure": "마이크로소프트", "Lenovo": "레노버", "Nebius": "네비우스", "CoreWeave": "코어위브", "GigaComputing": "기가컴퓨팅"}


def mlp_chip(s):
    """제품 이름에서 칩 이름만. 두 가지 칩을 섞은 시스템은 None"""
    s = str(s or "")
    if "+" in s or " and " in s.lower() or "virtual" in s.lower(): return None
    a = re.search(r"\bMI\d{3}[A-Z]?\b", s)
    if a: return "AMD", a[0]
    if re.search(r"\bVR\d{3}|Vera Rubin", s): return "엔비디아", "베라 루빈"
    if re.search("nvidia", s, re.I):
        a = re.search(r"\b(G?[A-Z]\d{3})\b", s.replace("-", " "))
        return ("엔비디아", a[1]) if a else None


def mlp_round(v):
    """한 회차의 회사별 가장 빠른 칩 1장당 속도. 새 회차라 저장소가 없으면 None"""
    base, rows = MLP % v, None
    try: get(base + "README.md", tries=2)
    except urllib.error.HTTPError as e:
        if e.code == 404: return None
        raise
    for f in ("summary_results.json", "summary.json"):
        try: rows = json.loads(get(base + f, timeout=180, tries=2)); break
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
    if rows is None: raise RuntimeError("AI 칩 추론 속도 %s: 요약 파일 이름이 바뀜" % v)
    best, seen = {}, 0
    for r in rows if isinstance(rows, list) else rows.values():
        g = lambda *k: next((r[n] for n in k if r.get(n) not in (None, "")), None)
        if (g("Category", "Division"), g("Model"), g("Scenario")) != ("closed", "llama2-70b-99.9", "Offline") or "datacenter" not in str(g("Suite", "SystemType")) or g("Availability") != "available": continue
        if g("Performance_Units", "Units") != "Tokens/s": raise RuntimeError("AI 칩 추론 속도 %s: 단위가 바뀜 %s" % (v, g("Performance_Units", "Units")))
        seen += 1
        c = mlp_chip(g("Accelerator", "accelerator_model_name"))
        n = int(float(g("Total Accelerators", "total_accelerators") or float(g("a#", "accelerators_per_node") or 0) * float(g("Nodes", "number_of_nodes") or 0)))
        if not c or n < 4: continue
        t = float(g("Performance_Result", "Result")) / n
        if t > best.get(c[0], [0])[0]: best[c[0]] = [round(t), c[1], g("Submitter", "Organization"), n, g("ID"), g("Platform")]
    if seen < 5 or set(best) != {"엔비디아", "AMD"}: raise RuntimeError("AI 칩 추론 속도 %s: 이 모델로 낸 결과가 없거나 모자람(%d건, %s)" % (v, seen, "·".join(best)))
    if not all(b[4] for b in best.values()):      # 26년 하반기부터 결과 번호는 엑셀에만 있다
        import openpyxl
        ws = openpyxl.load_workbook(io.BytesIO(get(base + "summary.xlsx", timeout=120)), read_only=True, data_only=True)
        ids = {str(r[1]): r[0] for s in ws.worksheets for r in s.iter_rows(values_only=True) if r and re.fullmatch(r"\d+\.\d+-\d+", str(r[0]))}
        for b in best.values(): b[4] = ids["datacenter/closed/%s/%s" % (b[2], b[5])]
    return {c: b[:5] for c, b in best.items()}


def mlp(d, raw):
    """AI 칩 1장당 추론 속도: MLCommons 의 MLPerf Inference 시험 제출 결과. 데이터센터·closed 부문·시판 제품·라마2 70B(정확도 99.9%)·Offline 만 견주고, 시스템 결과를 칩 수로 나눈다(자체 계산).
    MLCommons 사용 규칙: 공식 값이 아니라고 밝히고, 제출 회사·시스템·칩 수·결과 번호·상표 문구를 같이 적는다. 제출자가 아니면 발표 두 주 뒤부터 실을 수 있어, 새 회차는 처음 본 날부터 14일을 기다린다"""
    R = raw.setdefault("mlp", {}); today = NOW.strftime("%Y-%m-%d")
    if "v4.1" not in R:
        o = {}
        for c, (co, sy, i) in MLP41.items():
            b = MLP % "v4.1" + "closed/%s/" % co
            s = get(b + "results/%s/llama2-70b-99.9/Offline/performance/run_1/mlperf_log_summary.txt" % sy).decode(); j = json.loads(get(b + "systems/%s.json" % sy))
            n = int(j["accelerators_per_node"]) * int(j["number_of_nodes"])
            if "Result is : VALID" not in s or j["status"] != "available": raise RuntimeError("AI 칩 추론 속도 v4.1: 기록이 바뀜 " + sy)
            o[c] = [round(float(re.search(r"Tokens per second: ([\d.]+)", s)[1]) / n), mlp_chip(j["accelerator_model_name"])[1], co, n, i]
        R["v4.1"] = {"seen": "2024-08-28", "r": o}
    v = max(R, key=lambda k: tuple(map(int, k[1:].split("."))))
    if v != "v4.1": R[v]["r"] = mlp_round(v) or R[v]["r"]      # 나중에 고친 결과가 있으면 따라간다
    while True:
        a, b = map(int, v[1:].split("."))
        v = "v%d.%d" % ((a, 1) if b == 0 else (a + 1, 0)); r = mlp_round(v)
        if not r: break
        R[v] = {"seen": "2026-09-16" if (a, b) < (6, 1) else today, "r": r}
    lim = (NOW - datetime.timedelta(days=14)).strftime("%Y-%m-%d")
    ks = sorted((k for k in R if R[k]["seen"] <= lim), key=lambda k: tuple(map(int, k[1:].split("."))))
    hy = lambda k: "%dH%d" % (int(k[-1]) + 1, 20 + int(k[1:].split(".")[0]))
    col = lambda i: {c: [R[k]["r"][c][i] for k in ks] for c in MLP41}
    d["mlp"] = {**keep(d.get("mlp"), {"x": [hy(k) for k in ks], "v": col(0)}, "mlp"), "c": col(1), "day": today,
                "r": [[hy(k), k] + [[c, R[k]["r"][c][1], R[k]["r"][c][3], MLPN.get(R[k]["r"][c][2], R[k]["r"][c][2]), R[k]["r"][c][4]] for c in MLP41] for k in ks]}


MLT = "https://results.mlcommons.org/training"
# 회차가 처음 실린 날. 여기 없는 새 회차는 우리가 처음 본 날로 적는다
MLTD = {"v4.0": "2024-06-12", "v4.1": "2024-11-13", "v5.0": "2025-06-04", "v5.1": "2025-11-12", "v6.0": "2026-06-16", "v6.1": "2026-11-16"}
MLTN = {**MLPN, "Quanta_Cloud_Technology": "콴타", "QCT": "콴타", "Crusoe": "크루소", "HPE": "HPE", "Lambda": "람다"}


def mlt(d, raw):
    """AI 칩 8개의 학습 시간: MLCommons 의 MLPerf Training 공식 결과표. 페이지 안에 담긴 자료(점수·결과 번호·시판 여부)를 그대로 읽는다.
    closed 부문·라마2 70B LoRA·칩 8개·시판(온프레미스나 클라우드, preview 와 연구용은 뺌)만 두고 회사별로 가장 빠른 기록을 고른다. 이 시험은 4.0부터 모델·자료·목표가 같아 회차끼리 견줘도 된다(MLCommons 호환표).
    공식 점수를 옮긴 것이라 자체 계산이 아니다. 사용 규칙(제출 회사·결과 번호·받은 날·상표 문구, 새 회차는 14일 뒤)은 mlp 와 같다"""
    t = get(MLT, timeout=90).decode(); R = raw.setdefault("mlt", {}); today = NOW.strftime("%Y-%m-%d"); new, seen = {}, {}
    for z in t.split('{id:"')[1:]:
        z = z[:4000]; g = lambda k: (lambda a: json.loads(a[1]) if a else None)(re.search(r'[,{]%s:("(?:[^"\\]|\\.)*"|\d*\.?\d+)' % k, z))
        if g("benchmark") != "llama2_70b_lora" or g("division") != "closed" or g("accelerators") != 8: continue
        v, a, f, m = g("round"), str(g("availability")).lower(), str(g("acceleratorFamily")), g("minutes")
        seen[v] = seen.get(v, 0) + 1
        if not re.match(r"available|on-?prem|cloud", a) or not m or not .1 < m < 200: continue
        c = "AMD" if f.startswith("AMD ") else "엔비디아" if f.startswith("NVIDIA ") else None
        if c and m < new.setdefault(v, {}).get(c, [1e9])[0]: new[v][c] = [round(m, 3), f.split(" ", 1)[1].replace("Rubin", "루빈"), g("submitter"), g("publicId"), "클라우드" if "cloud" in a else "온프레미스"]
    bad = [v for v in set(MLTD) | set(R) if seen.get(v, 0) < 5 or "엔비디아" not in new.get(v, {})]
    if bad: raise RuntimeError("AI 칩 학습 시간: 결과표에서 못 읽은 회차 " + " ".join(sorted(bad)))
    for v, b in new.items():
        if "엔비디아" in b and all(re.fullmatch(r"\d+\.\d+-\d+", str(q[3])) for q in b.values()): R[v] = {"seen": R.get(v, {}).get("seen") or MLTD.get(v, today), "r": b}
    lim = (NOW - datetime.timedelta(days=14)).strftime("%Y-%m-%d")
    ks = sorted((k for k in R if R[k]["seen"] <= lim), key=lambda k: tuple(map(int, k[1:].split("."))))
    hy = lambda k: "%dH%d" % (int(k[-1]) + 1, 20 + int(k[1:].split(".")[0])); C = ("엔비디아", "AMD")
    col = lambda i: {c: [(R[k]["r"].get(c) or [None] * 5)[i] for k in ks] for c in C}
    d["mlt"] = {**keep(d.get("mlt"), {"x": [hy(k) for k in ks], "v": col(0)}, "mlt"), "c": col(1), "day": today,
                "r": [[hy(k), k] + [[c, q[1], MLTN.get(q[2], q[2]), q[3], q[4]] for c in C for q in [R[k]["r"].get(c)] if q] for k in ks]}


def copper(d, raw):
    import openpyxl
    t = get("https://www.worldbank.org/en/research/commodity-markets").decode("utf-8", "replace")
    u = re.search(r'https://thedocs\.worldbank\.org/[^"]+CMO-Historical-Data-Monthly\.xlsx', t)[0]
    r = [list(a) for a in openpyxl.load_workbook(io.BytesIO(get(u, timeout=180)), data_only=True, read_only=True)["Monthly Prices"].iter_rows(values_only=True)]
    h = next(a for a in r if any(str(c).strip() == "Copper" for c in a))
    i = [str(c).strip() for c in h].index("Copper")
    v = {a[0][:4] + "-" + a[0][5:]: float(a[i]) for a in r if re.fullmatch(r"\d{4}M\d\d", str(a[0] or "")) and isinstance(a[i], (int, float))}
    x = span("2017-01", max(v))
    d["copper"] = keep(d.get("copper"), {"x": x, "v": {"구리": [round(v[m]) for m in x]}}, "copper")


MN = "january february march april may june july august september october november december".split()
FUEL = (("가스", r"Natural Gas"), ("태양광", r"Solar"), ("배터리", r"Batter"), ("풍력", r"Wind"), ("원자력", r"Nuclear"))


def plant_month(m):
    import openpyxl
    f = "%s_generator%s.xlsx" % (MN[int(m[5:]) - 1], m[:4])
    for p in ("xls/", "archive/xls/"):
        try:
            b = get("https://www.eia.gov/electricity/data/eia860m/" + p + f, timeout=240, tries=3)
        except (urllib.error.HTTPError, RuntimeError):
            continue
        if b[:2] == b"PK":
            break
    else:
        return m, None
    ws = openpyxl.load_workbook(io.BytesIO(b), read_only=True, data_only=True)["Planned"]
    it, col, out, n = ws.iter_rows(values_only=True), None, collections.Counter(), 0
    title = str(next(it)[0])
    if MN[int(m[5:]) - 1] not in title.lower() or m[:4] not in title:
        raise RuntimeError("발전소 %s: 파일 제목이 다름 %s" % (m, title))
    for r in it:
        if col is None:
            h = [re.sub(r"\s+", " ", str(c or "")).strip() for c in r]
            if "Technology" in h: col = h.index("Technology"), h.index("Nameplate Capacity (MW)")
            continue
        t, mw = r[col[0]], r[col[1]]
        if t and isinstance(mw, (int, float)):
            n += 1; out["전체"] += mw
            for k, pat in FUEL:
                if re.search(pat, t): out[k] += mw; break
    if n < 300:
        raise RuntimeError("발전소 %s: 줄이 %d개뿐" % (m, n))
    print("발전소", m, n, {k: round(v / 1e3) for k, v in out.items()}, flush=True)
    return m, dict(out)


def plant(d, raw):
    R = raw.setdefault("plant", {})
    want = [m for m in span("2019-01", add_m(THIS, -1)) if m not in R]
    with concurrent.futures.ProcessPoolExecutor(3) as ex:
        for m, r in ex.map(plant_month, want):
            if r: R[m] = r
    x = span("2019-01", max(R))
    if any(m not in R for m in x):
        raise RuntimeError("발전소 빠진 달 %s" % [m for m in x if m not in R])
    d["plant"] = {"x": x, "v": {k: [round(R[m].get(k, 0) / 1e3, 1) for m in x] for k, _ in FUEL}}


# 제때 나오면 이만큼 전 달·분기까지는 있어야 한다 (달 수). 넘기면 실패로 남겨 메일이 가게 한다
# ---------- 감원·보안 업데이트·정부 계약·빚·전기요금 ----------
AI = r"(?:Artificial Intelligence(?: ?\(AI\))?|AI)"
N = r"([\d,]{2,})"


def report(t):
    """챌린저 월간 보고서 글에서 {t: 그 달 감원 계획, m: 그중 AI, y: 올해 AI 누계, s: 23년 5월 뒤 AI 누계}. 없는 것은 None"""
    def f(*ps):
        for p in ps:
            g = re.search(p, t, re.I)
            if g: return int(g[1].replace(",", ""))
    return {"t": f(r"announced %s (?:job )?cuts in" % N),
            "m": f(AI + r" (?:was|led|fell|rose|ranked|remained)[^.]{0,90}?(?:cited for|, with|with|to) %s (?:announced|(?:job )?cuts (?:in|last month))" % N,
                   r"tracked (?:another )?%s job cuts (?:in \w+ )?due to artificial" % N, r"Last month, %s cuts were due to AI" % N,
                   r"%s of which occurred in December" % N, AI + r"\)? was the second-most cited factor, leading to %s" % N,
                   r"said %s people were laid off in May due to AI" % N),
            "y": f(r"year-to-date with %s cuts, or roughly" % N, r"(?:So far this year|For the year|So far in 20\d\d), " + AI + r"[^.]{0,40}? (?:for|in) %s" % N, r"So far this year, " + AI + r" is responsible for %s" % N,
                   AI + r" has been cited (?:for|in) %s job cut\w*(?: announcements)? (?:so far in|this year)" % N, r"So far this year, %s cuts are due to AI" % N,
                   r"last month, all of which occurred in Technology, for a total of %s" % N, r"Another %s were explicitly attributed to Artificial" % N,
                   r"Of these, %s were explicitly attributed" % N, r"as the reason for %s job cuts so far this year" % N,
                   r"cited Artificial Intelligence for %s cuts (?:so far )?in 20" % N,
                   r"So far this year, the firm has tracked %s" % N),
            "s": f(r"Since (?:2023, when|May of 2023, companies have cited|this reason was first tracked|then, companies cut)[^.]{0,110}? %s (?:job )?cut" % N)}


def layoff(d, raw):
    R, page = raw.setdefault("layoff", {}), 1
    while True:
        q = {"per_page": 50, "page": page, "_fields": "date,content", "search": "job cuts", "after": "2023-05-15T00:00:00"}
        ps = json.loads(get("https://www.challengergray.com/wp-json/wp/v2/posts?" + urllib.parse.urlencode(q)))
        for p in ps:
            t = re.sub(r"\s+", " ", U.html.unescape(re.sub(r"<[^>]+>", " ", p["content"]["rendered"])))
            h = re.search(r"announced [\d,]+ (?:job )?cuts in (%s)\b" % "|".join(MN), t, re.I)
            if not h: continue
            k = MN.index(h[1].lower()) + 1
            m = "%04d-%02d" % (int(p["date"][:4]) - (k > int(p["date"][5:7])), k)
            if add_m(m, 2) >= p["date"][:7] and m not in R: R[m] = report(t)
        if len(ps) < 50 or len(R) > 30 and page == 1 and max(R) >= add_m(THIS, -2) and raw.get("layoff_full"): break
        page += 1
    raw["layoff_full"] = 1
    x = span("2023-05", max(R))
    if any(m not in R or not R[m]["t"] for m in x):
        raise RuntimeError("챌린저 빠진 달 %s" % [m for m in x if m not in R or not R[m]["t"]])
    # 누계 C 와 그 달 M 을 맞물려 채운다. 글에 달 숫자가 없으면 누계 차이로, 누계가 그대로면 0 으로
    M, C = {m: R[m]["m"] for m in x}, {add_m(x[0], -1): 0}
    base = lambda m: add_m("%s-01" % m[:4], -1) if m[:4] != "2023" else add_m(x[0], -1)
    for m in x:                                               # 연말 보고서의 두 누계로 지난해 말 누계를 되짚는다
        if m[5:] == "12" and R[m]["y"] and R[m]["s"]: C[base(m)] = R[m]["s"] - R[m]["y"]
    for m in x:
        prev = C.get(add_m(m, -1))
        c = C[base(m)] + R[m]["y"] if R[m]["y"] and C.get(base(m)) is not None else C.get(m)
        if M[m] is not None and prev is not None:
            if c is not None and abs(prev + M[m] - c) > 2: raise RuntimeError("챌린저 %s: 달 숫자 %s 와 누계 %s 가 안 맞음" % (m, M[m], c - prev))
            c = prev + M[m]
        elif c is None: c = R[m]["s"]
        if c is None: continue
        C[m] = c
        gap = []
        k = add_m(m, -1)
        while k not in C: gap.append(k); k = add_m(k, -1)      # gap 은 최근 달부터
        if M[m] is None and not gap: M[m] = c - C[k]
        if gap:
            left = c - C[k] - (M[m] or 0)
            if left < 0: raise RuntimeError("챌린저 %s 누계가 줄어듦" % m)
            if M[m] is None and left: continue
            M[m] = M[m] or 0
            if left == 0 or len(gap) == 1:
                for g in gap: M[g] = left
                for g in reversed(gap): C[g] = C[add_m(g, -1)] + M[g]
            else: print("챌린저 나눌 수 없는 달", gap, left)
    if M[x[-1]] is None: raise RuntimeError("챌린저 %s: AI 숫자를 못 읽음" % x[-1])
    d["layoff"] = keep(d.get("layoff"), {"x": x, "v": {"AI": [M[m] for m in x], "전체": [R[m]["t"] for m in x]}}, "layoff")


SEVCO = {"마이크로소프트": "Microsoft", "구글": "Google", "오라클": "Oracle", "IBM": "IBM", "모질라": "Mozilla", "레드햇": "Red Hat", "어도비": "Adobe", "시스코": "Cisco", "애플": "Apple"}


def sevco(d, raw):
    """회사별 심각한 취약점: 에포크 AI(CC BY 4.0)가 CVE 공식 기록(cvelistV5)을 번호를 준 회사별로 나눈 표. 7점(CVSS) 이상만.
    24년 전에는 구글·애플 등에 점수가 없는 것이 절반이라 24년부터. 리눅스는 지금도 셋 중 둘이 점수가 없어 뺀다"""
    C, back = collections.Counter(), {b: a for a, b in SEVCO.items()}
    for r in csv.DictReader(io.StringIO(get("https://epoch.ai/data/cve/cve_monthly_by_cna.csv").decode("utf-8-sig"))):
        if r["cna"] in back: C[back[r["cna"]], r["month"], {"CRITICAL": "S", "HIGH": "S", "UNKNOWN": "U"}.get(r["severity"], "O")] += int(r["count"])
    x = span("2024-01", min(max(k[1] for k in C), add_m(THIS, -1)))      # 다 끝난 달까지만
    for n in SEVCO:
        m = x[-6:]
        a, u = sum(C[n, k, q] for k in m for q in "SOU"), sum(C[n, k, "U"] for k in m)
        if a < 20 or u > a * .1: raise RuntimeError("심각한 취약점 %s: 최근 여섯 달 %d건 중 점수 없음 %d건" % (n, a, u))
    d["sevco"] = keep(d.get("sevco"), {"x": x, "v": {n: [C[n, k, "S"] for k in x] for n in SEVCO}}, "sevco")
    for o in (d, raw, raw.get("_ok", {})): o.pop("ms", None)      # 회사별 차트로 바꾸면서 뺀 옛 자료


def gov(d, raw):
    s = spend({"recipient_search_text": ["PALANTIR"], "award_type_codes": ["A", "B", "C", "D", "IDV_A", "IDV_B", "IDV_B_A", "IDV_B_B", "IDV_B_C", "IDV_C", "IDV_D", "IDV_E"]})
    d["gov"] = keep(d.get("gov"), table({"팔란티어": s}), "gov")


def debt(d, raw):
    T = {"오라클": ["LongTermNotesAndLoans"], "구글": ["LongTermDebtAndCapitalLeaseObligations", "LongTermDebtNoncurrent"]}      # 구글은 분기마다 이름표가 다르다
    s = {n: {} for n in U.CAPEX}
    for n, (c, _) in U.CAPEX.items():
        for t in T.get(n, ["LongTermDebtNoncurrent"]):
            s[n].update({q: v for q, v in inst(c, t).items() if qkey(q) >= qkey("1Q18")})
    s["메타"] = {**{q: 0 for q in s["아마존"] if qkey(q) < qkey("3Q22")}, **s["메타"]}      # 22년 8월에 처음 회사채를 냈다. 그 전에는 빈칸이 아니라 0
    s["5사 합계"] = {q: sum(v[q] for v in s.values()) for q in s["아마존"] if all(q in v for v in s.values())}
    # 뒤의 두 곳은 합계에 넣지 않는다. 코어위브는 2Q26부터 상환 책임이 있는 빚과 없는 빚으로 나눠 적으면서 이름표가 사라져 재무상태표 글자에서 읽는다
    A = raw.setdefault("crwvdebt", {q: v for q, v in inst(1769628, "LongTermDebtNoncurrent").items()})
    for form, day, rep, acc, doc, _ in sec_docs(1769628, ("10-Q", "10-K")):
        if cal(rep) in A: continue
        t = flat(get("https://www.sec.gov/Archives/edgar/data/1769628/%s/%s" % (acc.replace("-", ""), doc), timeout=120))
        g = [re.search(p + r", non-current(?: \(a\))?(?: \$)? ([\d,]+)", t) for p in (r"(?<!Non-)Recourse debt", "Non-recourse debt")]
        if not all(g): raise RuntimeError("코어위브 %s 차입금을 못 찾음" % rep)
        v, p = sum(num(m[1]) for m in g) * 1e6, max(A, key=qkey)
        if not A[p] / 3 < v < A[p] * 4: raise RuntimeError("코어위브 %s 차입금이 앞 분기와 크게 다름 %s" % (rep, v))
        A[cal(rep)] = round(v); time.sleep(.2)
    s["코어위브"] = A
    # 스페이스X 는 26년 6월 상장. 앞의 두 분기는 투자설명서에 적힌 값이고 나머지는 공시에서 저절로 받는다. 금융리스 약 1 bil USD 가 들어 있다
    s["스페이스X"] = {"4Q24": 13.421e9, "1Q26": 28.727e9, **inst(1181412, "LongTermDebtAndCapitalLeaseObligations")}
    d["debt"] = keep(d.get("debt"), table(s, 1e9, nd=1), "debt")


ST = {"VA": "버지니아", "OH": "오하이오", "AZ": "애리조나", "TX": "텍사스", "IN": "인디애나", "NE": "네브래스카"}


PJM = {"DOM": "버지니아", "AEP": "오하이오·인디애나", "CE": "시카고"}      # 도미니언 / 아메리칸 일렉트릭 파워 / 컴에드 구역. 나머지는 합쳐서 '다른 지역'


def night(d, raw):
    """미국 동부 전력망(PJM)의 구역별 새벽 2~5시 수요. 냉난방과 낮 활동을 덜 타는 시간이라 24시간 도는 데이터센터가 잘 보인다.
    그래도 겨울·여름은 튀므로 끝난 365일 평균만 그린다. 구역 전체가 쓴 전기이지 데이터센터만 잰 값이 아니다.
    2018년 7~9월은 원자료가 비어 10월부터 쓴다"""
    R = {k: list(v) for k, v in raw.get("night", {}).items()}
    todo = [(y, h) for y in range(2018, NOW.year + 1) for h in (1, 2) if (2018, 2) <= (y, h) <= (NOW.year, (NOW.month + 5) // 6)]
    if R: todo = todo[-2:]                                      # 지난 반년 치도 고쳐질 수 있어 두 개를 다시 받는다
    for y, h in todo:
        try:
            b = get("https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_SUBREGION_%d_%s.csv" % (y, ("Jan_Jun", "Jul_Dec")[h - 1]), timeout=240)
        except urllib.error.HTTPError as e:
            if e.code == 404 and (y, h) == todo[-1] and NOW.day < 8: continue          # 반년이 막 시작돼 아직 파일이 없음
            raise
        if b"Balancing Authority" not in b[:2000] and (y, h) == todo[-1] and NOW.day < 8: continue      # 없는 파일 대신 안내 화면을 줄 때도 있다(27/1/1)
        c = collections.defaultdict(lambda: collections.defaultdict(list))
        for q in csv.DictReader(io.StringIO(b.decode("utf-8-sig"))):
            if q["Balancing Authority"] == "PJM" and q["Hour Number"] in ("3", "4", "5") and q["Demand (MW)"]:      # 그 시각에 끝난 한 시간 = 2~5시
                c[q["Sub-Region"]][q["Data Date"]].append(num(q["Demand (MW)"]))
        if len(c) != 20: raise RuntimeError("전력 구역 수가 바뀜: %s" % sorted(c))
        mid = {z: statistics.median(x for v in s.values() for x in v) for z, s in c.items()}
        for k in c["DOM"]:
            v = {z: c[z].get(k, []) for z in c}
            if any(len(a) != 3 or z != "RECO" and not all(.3 * mid[z] < x < 3.5 * mid[z] for x in a) for z, a in v.items()): continue
            g = {z: sum(a) / 3 for z, a in v.items()}
            i = "%s-%s-%s" % (k[6:], k[:2], k[3:5])
            if i >= "2018-10": R[i] = [round(g[z]) for z in PJM] + [round(sum(a for z, a in g.items() if z not in PJM))]
    day = datetime.date.fromisoformat; last = day(max(R))
    if (NOW.date() - last).days > 10: raise RuntimeError("새벽 전력 수요가 %s 에서 멈춤" % last)
    raw["night"] = R; S = {day(k): v for k, v in R.items()}

    def mean(end):
        w = [S[e] for e in (end - datetime.timedelta(days=i) for i in range(365)) if e in S]
        return [sum(a) / len(w) for a in zip(*w)] if len(w) >= 345 else None
    x = span("2019-09", last.strftime("%Y-%m")); ns = [*PJM.values(), "다른 지역"]; v = {n: [] for n in ns}; p = {n: [] for n in ns}
    for m in x:
        e = min(last, day(add_m(m, 1) + "-01") - datetime.timedelta(days=1)); a, b = mean(e), mean(e - datetime.timedelta(days=365))
        for i, n in enumerate(ns):
            v[n].append(a and round(a[i] / 1000, 2)); p[n].append(round((a[i] / b[i] - 1) * 100, 1) if a and b else None)
    d["night"] = keep(d.get("night"), {"x": x, "v": v, "p": p, "to": last.isoformat()}, "night")


def elecp(d, raw):
    import openpyxl
    w = openpyxl.load_workbook(io.BytesIO(get("https://www.eia.gov/electricity/data/eia861m/xls/sales_revenue.xlsx", timeout=180)), read_only=True, data_only=True)["Monthly-States"]
    a, b = collections.defaultdict(lambda: [0, 0]), collections.Counter()
    for i, r in enumerate(w.iter_rows(values_only=True)):
        if i == 0 and (r[4], r[8]) != ("RESIDENTIAL", "COMMERCIAL"): raise RuntimeError("전기요금 표 모양이 바뀜")
        if not isinstance(r[0], (int, float)) or r[0] < 2017: continue
        m = "%d-%02d" % (r[0], r[1])
        for n in (ST.get(r[2]), "미국 전체"):
            if n and isinstance(r[9], (int, float)): b[n, m] += r[9]
        for n, k in (("가정용", 4), ("상업용", 8)):
            for st in ("미국", "버지니아") if r[2] == "VA" else ("미국",):
                if isinstance(r[k], (int, float)) and isinstance(r[k + 1], (int, float)):
                    a[st + " " + n, m][0] += r[k]; a[st + " " + n, m][1] += r[k + 1]
    x = span("2017-01", max(m for _, m in a))
    d["state"] = keep(d.get("state"), {"x": x, "v": {n: [round(b[n, m] / 1e6, 2) for m in x] for n in ("미국 전체", *ST.values())}}, "state")          # MWh → TWh
    d["elecp"] = keep(d.get("elecp"), {"x": x, "v": {n: [round(a[n, m][0] * 1000 / a[n, m][1], 1) for m in x] for n in ("미국 가정용", "미국 상업용", "버지니아 가정용", "버지니아 상업용")}}, "elecp")


# ---------- 대만 재정부·에포크 AI·허깅페이스 ----------
def twx(d, raw):
    """대만 세관 수출. 세로는 달(민국 기년), 가로는 품목"""
    r = list(csv.reader(io.StringIO(get("https://web02.mof.gov.tw/njswww/webMain.aspx?sys=220&ym=9000&kind=21&type=4&funid=i8121&cycle=41&outmode=12"
        "&compmode=00&outkind=1&fld0=1&codlst0=1101111010100011110111100111110110100&utf=1", timeout=90).decode("utf-8-sig"))))
    c = {n: next(i for i, h in enumerate(r[0]) if h.endswith(k) and "百萬美元" in h) for n, k in (("서버·통신장비", "資通與視聽產品"), ("반도체·전자부품", "電子零組件"), ("전체", "總計"))}
    s = {}
    for a in r[1:]:
        g = re.fullmatch(r"(\d+)年 ?(\d+)月", (a or [""])[0].strip())
        if g and int(g[1]) >= 107: s["%d-%02d" % (int(g[1]) + 1911, int(g[2]))] = {n: num(a[i]) for n, i in c.items()}
    x = span("2018-01", max(s))
    d["twx"] = keep(d.get("twx"), {"x": x, "v": {n: [round(s[m][n]) for m in x] for n in c}}, "twx")


def twm(d, raw):
    """대만 세관 수입, HS 848620(반도체 전공정 장비). 한국 수입과 같은 품목 번호라 바로 견줄 수 있다. 부품·테스트 장비까지 든 재정부 '半導體設備'(두 배쯤)와는 다르다.
    고르는 칸이 번호순 자리라(5155) 품목 표가 바뀌면 자리가 밀린다. 머리글이 848620 이 아니면 조회 화면에서 자리를 다시 찾는다"""
    W = "https://web02.mof.gov.tw/njswww/webMain.aspx?"
    def ask(i):
        return list(csv.reader(io.StringIO(get(W + "sys=220&ym=10000&kind=21&type=4&funid=i8142&cycle=41&outmode=12&compmode=00&outkind=1&fld0=1&cod01=1&cod1%d=1&utf=1" % i, timeout=90).decode("utf-8-sig"))))
    ok = lambda r: len(r) > 1 and len(r[0]) == 2 and r[0][1].replace(" ", "").endswith("(千美元)/進口/848620")
    r = ask(5155)
    if not ok(r):
        c = re.findall(r"name=codchk1 type=checkbox value='320151001:(\d+)'", get(W + "sys=210&kind=21&type=1&funid=i8142&rdm=x", timeout=120).decode("utf-8", "replace"))
        r = ask(next(i for i, a in enumerate(c) if a.endswith("848620")))
        if not ok(r): raise RuntimeError("848620 수입 칸을 못 찾음: %s" % r[0])
    s = {}
    for a in r[1:]:
        g = re.fullmatch(r"(\d+)年 ?(\d+)月", (a or [""])[0].strip())
        if g: s["%d-%02d" % (int(g[1]) + 1911, int(g[2]))] = num(a[1])
    x = span("2018-01", max(s))
    d["twm"] = keep(d.get("twm"), {"x": x, "v": {"반도체 장비": [round(s[m] / 1e3, 1) for m in x]}}, "twm")      # 천 달러 → mil USD


def two(d, raw):
    """대만 경제부 수출수주(정부 열린 자료 16361·16362). 이미 mil USD 라 환율 계산이 없다"""
    s = {}
    for n, f in (("서버·통신장비", "資訊通訊產品"), ("반도체·전자부품", "電子產品")):
        t = get("https://service.moea.gov.tw/EE520/opendata/" + urllib.parse.quote("經濟部統計處_外銷訂單_%s.csv" % f), timeout=90).decode("utf-8-sig")
        R = list(csv.reader(io.StringIO(t)))
        if any(r[4] != "百萬美元" or "美元" not in r[0] for r in R[1:] if len(r) > 4): raise RuntimeError("단위가 바뀜: %s" % R[1])
        s[n] = {"%d-%s" % (int(r[2][:3]) + 1911, r[2][3:5]): num(r[3]) for r in R[1:] if len(r) > 4 and len(r[2]) == 5}
    x = span("2017-01", min(max(v) for v in s.values()))
    d["two"] = keep(d.get("two"), {"x": x, "v": {n: [None if v.get(m) is None else round(v[m]) for m in x] for n, v in s.items()}}, "two")


EP = "https://epoch.ai/data/"


def epoch(d, raw):
    rd = lambda b: list(csv.DictReader(io.StringIO(b.decode("utf-8"))))
    a = {r["date"][:7]: float(r["value"]) for r in rd(get(EP + "ai-impacts/series/cps-swe-employment-all-ages.csv"))}
    x = span("2020-01", max(a))
    d["swe"] = keep(d.get("swe"), {"x": x, "v": {"개발자": [None if m not in a else round(a[m] / 1e4) for m in x]}}, "swe")                       # 만 명
    a = {"%dQ%s" % ((int(r["date"][5:7]) + 2) // 3, r["date"][2:4]): int(r["value"]) for r in rd(get(EP + "ai-impacts/series/uk-data-breach-reports-cyber-attacks-quarterly.csv"))}
    d["uk"] = keep(d.get("uk"), table({"신고": a}, 1, "1Q19"), "uk")
    N = {("arxiv", "math"): "수학", ("arxiv", "physics"): "물리", ("arxiv", "stat"): "통계", ("biorxiv", "biology"): "생물"}
    s = collections.defaultdict(dict)
    for r in rd(get(EP + "ai_research_use_monthly.csv")):
        k = N.get((r["source"], r["field"]))
        if k and not r["subfield"] and int(r["examined"]) >= 200: s[k][r["period"]] = 100 * int(r["acknowledged"]) / int(r["examined"])
    x = span("2023-01", min(max(v) for v in s.values()))
    d["paper"] = keep(d.get("paper"), {"x": x, "v": {n: [None if m not in s[n] else round(s[n][m], 1) for m in x] for n in N.values()}}, "paper")
    s = collections.defaultdict(dict)                            # 그중 연구 내용 자체에 AI 를 썼다고 밝힌 논문
    for r in rd(get(EP + "ai_research_use_cases_monthly.csv")):
        k = N.get((r["source"], r["field"]))
        if k and not r["subfield"] and r["use_case"] == "research" and int(r["examined"]) >= 200: s[k][r["period"]] = 100 * int(r["acknowledged"]) / int(r["examined"])
    x = span("2023-01", min(max(v) for v in s.values()))
    d["paper2"] = keep(d.get("paper2"), {"x": x, "v": {n: [None if m not in s[n] else round(s[n][m], 1) for m in x] for n in N.values()}}, "paper2")
    z = zipfile.ZipFile(io.BytesIO(get(EP + "frontier_lab_hiring.zip", timeout=180)))
    c = {"Go-to-market": "영업·고객 지원", "Corporate": "경영 지원", "Product": "제품 개발", "Research": "연구", "Compute": "데이터센터·컴퓨팅"}
    H = collections.defaultdict(collections.Counter)
    for r in rd(z.read("frontier_lab_hiring_open_roles_by_category.csv")):
        n = int(r["open_postings"])
        H[r["date"]][{"OpenAI": "오픈AI", "Anthropic": "앤트로픽"}[r["lab"]]] += n
        if r["category"] in c: H[r["date"]][c[r["category"]]] += n
    wk = {}                                                      # 한 주에 하나: 그 주 마지막 날
    for t in sorted(H): wk[datetime.date.fromisoformat(t).isocalendar()[:2]] = t
    x = [t for t in wk.values() if len(H[t]) >= 7]
    d["hire"] = {"x": x, "v": {n: [H[t][n] for t in x] for n in ("오픈AI", "앤트로픽", *c.values())}}


ECO = {"오픈AI": "OpenAI", "앤트로픽": "Anthropic", "구글": "Google", "메타": "Meta AI", "xAI": "xAI", "딥시크": "DeepSeek", "알리바바": "Alibaba", "문샷": "Moonshot"}


def eci(d, raw):
    """에포크 종합 점수(ECI). 새 벤치마크가 들어올 때마다 지난 모델 점수도 다시 계산되므로 옛 값과 잇지 않고 매번 전부 새로 만든다"""
    R = [(r["date"][:10], float(r["eci"]), r["Organization"].split(",")[0], r["Country (of organization)"], r["Model"])
         for r in csv.DictReader(io.StringIO(get(EP + "eci_scores.csv").decode("utf-8-sig"))) if r["date"] and r["eci"]]
    last = max(r[0] for r in R)
    if len(R) < 250: raise RuntimeError("모델이 %d개뿐" % len(R))
    if last < (NOW - datetime.timedelta(days=75)).strftime("%Y-%m-%d"): raise RuntimeError("새 모델이 오래 안 들어옴: %s" % last)
    x = span("2023-02", last[:7])
    def top(ok):
        out, m = [], None
        for t in x:
            v = [r[1] for r in R if r[0][:7] == t and ok(r)] + ([m] if m is not None else [])
            m = max(v) if v else None
            out.append(None if m is None else round(m))
        if m is None: raise RuntimeError("맞는 모델이 없음. 회사나 나라 이름이 바뀐 듯")
        return out
    d["eci"] = {"x": x, "v": {"미국": top(lambda r: r[3] == "United States of America"), "중국": top(lambda r: r[3] == "China")}}
    d["ecic"] = {"x": x, "v": {n: top(lambda r, o=o: r[2].startswith(o)) for n, o in ECO.items()}}


FAM = {"큐원": "qwen|qwq", "라마": "llama", "젬마": "gemma", "미스트랄": "mistral|mixtral|ministral|magistral|devstral", "딥시크": "deepseek", "오픈AI": "gpt-oss"}


def hub(d, raw):
    """허깅페이스 모델 목록(apache-2.0): 그 달에 새로 올라온 파생 모델을, 올린 사람 수로 센다. 한 사람이 수만 개씩 올리는 달이 있어 모델 수는 못 쓴다"""
    import duckdb
    c = duckdb.connect()
    c.execute("install httpfs; load httpfs; set enable_progress_bar=false")
    q = c.execute("""with t as (select strftime(createdAt,'%Y-%m') m, author a, lower(baseModels.models[1].id) b
        from read_parquet('https://huggingface.co/datasets/cfahlgren1/hub-stats/resolve/main/models.parquet') where baseModels is not null and createdAt >= '2023-07-01')
        select m, count(distinct a), """ + ", ".join("count(distinct case when regexp_matches(b, '%s') then a end)" % r for r in FAM.values()) + " from t group by 1 order by 1").fetchall()
    s = {r[0]: r[1:] for r in q}
    x = span("2023-07", add_m(THIS, -1))
    if any(s[m][0] < 300 for m in x): raise RuntimeError("허깅페이스 올린 사람이 너무 적음 %s" % s)
    d["hub"] = keep(d.get("hub"), {"x": x, "v": {n: [s[m][i] for m in x] for i, n in enumerate(["전체", *FAM])}}, "hub")


def rli(d, raw):
    """프리랜서 일감 240개 중 AI 가 돈 받을 만하게 끝낸 비율(Remote Labor Index). 에포크 AI 묶음의 모델별 점수로 회사별 그때까지 최고값"""
    z = zipfile.ZipFile(io.BytesIO(get(EP + "benchmark_data.zip", timeout=120)))
    R = [(r["Release date"][:7], 100 * float(r["Score"]), r["Organization"]) for r in csv.DictReader(io.StringIO(z.read("rli_external.csv").decode("utf-8")))]
    if len(R) < 22: raise RuntimeError("모델이 %d개뿐" % len(R))
    x, v = span("2025-06", max(r[0] for r in R)), {}
    for n, o in {"앤트로픽": "Anthropic", "오픈AI": "OpenAI", "구글": "Google"}.items():
        a = {m: max(r[1] for r in R if r[0] == m and r[2].startswith(o)) for m in {r[0] for r in R if r[2].startswith(o)}}
        if not a: raise RuntimeError("%s 모델이 없음" % n)
        v[n] = [round(max(a[k] for k in a if k <= m), 1) if min(a) <= m else None for m in x]
    d["rli"] = keep(d.get("rli"), {"x": x, "v": v}, "rli")


SOC = {"Computer and Mathematical": "컴퓨터·수학", "Educational Instruction and Library": "교육", "Arts, Design, Entertainment, Sports, and Media": "예술·디자인·미디어",
       "Office and Administrative Support": "사무·행정", "Sales and Related": "영업·판매", "Business and Financial Operations": "금융·경영 지원", "Management": "관리직"}


def aei(d, raw):
    """클로드에 맡기는 일(앤트로픽 경제 지수, CC BY). 파일이 2GB라 새 판이 나왔을 때만 줄 단위로 훑는다"""
    H = "https://huggingface.co/"
    j = json.loads(get(H + "api/datasets/Anthropic/EconomicIndex"))
    F = [f["rfilename"] for f in j["siblings"]]
    ver = max({f.split("/")[0] for f in F if re.fullmatch(r"v[\d.]+/claude_ai\.csv", f)}, key=lambda s: [int(a) for a in s[1:].split(".")])
    if raw.get("aei", {}).get("sha") != j["sha"]:
        S = collections.defaultdict(dict)
        for f, n in (("claude_ai", "클로드 채팅"), ("claude_code", "클로드 코드")):
            r = urllib.request.urlopen(urllib.request.Request(H + "datasets/Anthropic/EconomicIndex/resolve/main/%s/%s.csv" % (ver, f), headers={"User-Agent": "tech-samurai"}), timeout=120)
            t = io.TextIOWrapper(io.BufferedReader(r, 1 << 20), encoding="utf-8", newline="")
            if t.readline().strip() != "date_start,date_end,geo_id,geo_level,category_name,hierarchy_level,metric_id,value,node_name,node_external_id": raise RuntimeError("파일 모양이 바뀜")
            for l in t:
                if ",GLOBAL,global,overall," in l:
                    c = l.split(",")
                    if c[6] == "human_only_time_mean": S[c[6] + "|" + n][c[0][:7]] = float(c[7])
                elif f == "claude_ai" and ",GLOBAL,global,soc_occupation,1,pct," in l:
                    c = next(csv.reader([l]))
                    if c[8] in SOC: S["soc|" + SOC[c[8]]][c[0][:7]] = float(c[7])
        if len(S) != 2 + len(SOC): raise RuntimeError("항목이 빠짐 %s" % sorted(S))
        raw["aei"] = {"sha": j["sha"], "v": S}
    S = raw["aei"]["v"]
    def put(k, src, a, nd):
        x = span(a, max(m for v in src.values() for m in v))
        d[k] = keep(d.get(k), {"x": x, "v": {n: [None if m not in v else round(v[m], nd) for m in x] for n, v in src.items()}}, k)
    put("aeih", {n: S["human_only_time_mean|" + n] for n in ("클로드 채팅", "클로드 코드")}, "2024-04", 1)
    put("aeis", {n: S["soc|" + n] for n in SOC.values()}, "2024-04", 1)


HOST = {"dev.workers", "dev.pages", "app.vercel", "site.chatgpt", "app.railway", "app.netlify", "life.lhr", "com.trycloudflare", "dev.fly", "io.sslip", "com.onrender", "com.googleapis", "org.duckdns",
        "live.alpic", "app.web", "com.herokuapp", "com.azurewebsites", "app.run", "io.github", "com.github", "app.ngrok", "dev.ngrok", "io.gitlab", "space.hf", "app.replit", "dev.deno", "com.amazonaws"}


def mcp(d, raw):
    """공식 MCP 레지스트리(CC0): 자기 도메인을 인증하고 MCP 서버를 올린 사이트를, 처음 올린 달로 센다. 전체 목록이 40만 줄이라 달이 바뀐 뒤 한 번만 받는다"""
    end = add_m(THIS, -1)
    if d.get("mcp") and d["mcp"]["x"][-1] == end: return
    first, cur, n, t = {}, None, 0, time.time()
    while True:
        j = json.loads(get("https://registry.modelcontextprotocol.io/v0.1/servers?limit=100" + ("&cursor=" + urllib.parse.quote(cur) if cur else ""), tries=5))
        for r in j["servers"]:
            p = r["server"]["name"].split("/")[0].lower().split("."); n += 1
            if len(p) < 2 or ".".join(p[:2]) in HOST: continue
            k = ".".join(p[:3 if len(p[0]) == 2 and p[1] in ("co", "com", "org", "net", "ac", "gov", "edu", "go", "or", "ne", "gob") else 2])
            m = r["_meta"]["io.modelcontextprotocol.registry/official"]["publishedAt"][:7]
            if m < first.get(k, "9"): first[k] = m
        cur = j["metadata"].get("nextCursor")
        if not cur: break
        if time.time() - t > 3000: raise RuntimeError("레지스트리가 너무 느림 %d" % n)
    if n < 390000: raise RuntimeError("목록이 %d줄뿐" % n)
    c = collections.Counter(first.values())
    x = span("2025-10", end)                                     # 25년 9월은 문 연 달
    d["mcp"] = keep(d.get("mcp"), {"x": x, "v": {"사이트": [c[m] for m in x]}}, "mcp")


def tarred(repo, branch, pat):
    """저장소를 통째로 받으면서 이름이 맞는 JSON 만 읽는다"""
    r = urllib.request.urlopen(urllib.request.Request("https://codeload.github.com/%s/tar.gz/refs/heads/%s" % (repo, branch), headers={"User-Agent": "tech-samurai"}), timeout=120)
    with tarfile.open(fileobj=r, mode="r|gz") as t:
        for m in t:
            g = re.search(pat, m.name)
            if g and m.isfile():
                try: yield g.group(1), json.load(t.extractfile(m))
                except ValueError: pass


def expl(d, raw):
    """공격 코드. 미국 사이버보안청이 취약점마다 붙이는 표(vulnrichment, CC0)의 Exploitation·Automatable 과, 깃허브에 올라온 공격 코드 목록(PoC-in-GitHub, CC0)을 취약점이 공개된 달로 센다"""
    end = add_m(THIS, -1 if NOW.day >= 8 else -2)                # 마지막 날 공개된 것도 일주일이 지난 달까지
    x, pub = span("2024-01", end), {}
    E, A, F = collections.Counter(), collections.Counter(), collections.Counter()
    for i, j in tarred("cisagov/vulnrichment", "develop", r"/(CVE-\d+-\d+)\.json$"):
        p = (j.get("cveMetadata", {}).get("datePublished") or "")[:10]
        if p < "2024": continue
        pub[i] = p; o = {}
        for c in j["containers"].get("adp", []):
            for q in c.get("metrics", []):
                if (q.get("other") or {}).get("type") == "ssvc":
                    for w in q["other"]["content"]["options"]: o.update(w)
        if o.get("Exploitation", "").lower() in ("poc", "active"):
            E[p[:7]] += 1; A[p[:7]] += o.get("Automatable", "").lower() == "yes"
    if len(pub) < 150000: raise RuntimeError("취약점이 %d개뿐" % len(pub))
    R, own, first = [], collections.Counter(), {}
    for i, j in tarred("nomi-sec/PoC-in-GitHub", "master", r"/(CVE-\d+-\d+)\.json$"):
        for r in j:
            t = r["created_at"][:10]; R.append((i, t, r["owner"]["login"])); own[t[:7], r["owner"]["login"]] += 1
    for i, t, o in R:                                            # 한 달에 30개 이상 쏟아 내는 계정은 빈 저장소가 많아 뺀다
        if own[t[:7], o] < 30: first[i] = min(t, first.get(i, "9"))
    D = datetime.date.fromisoformat
    for i, t in first.items():
        if i in pub and (D(t) - D(pub[i])).days <= 7: F[pub[i][:7]] += 1
    d["expl"] = keep(d.get("expl"), {"x": x, "v": {"공격 코드 공개": [E[m] for m in x], "자동 공격 가능": [A[m] for m in x], "일주일 안": [F[m] for m in x]}}, "expl")


# ---------- 공시 원자료(XBRL)에서 사업부·나라별 매출 ----------
# 이름: (회사 번호, {항목: 항목 이름표 정규식}). 이름표는 차원 값들을 소문자로 | 로 이은 것(순서는 가나다). "" 은 회사 전체
XB = {
    "엔비디아": (1045810, {"dc": "datacenter"}),
    "AMD": (2488, {"dc": "datacenter"}), "인텔": (50863, {"dc": "datacenterandai"}), "마벨": (1835632, {"dc": "datacenter"}), "샌디스크": (2023554, {"dc": "datacenter"}),
    "마이크론": (723125, {"dram": "dramproducts", "nand": "nandproducts", "cmbu": "cmbu", "cdbu": "cdbu"}),
    "델": (1571996, {"ai": r"aioptimizedserversandnetworking\|infrastructuresolutionsgroup", "std": r"infrastructuresolutionsgroup\|traditionalserversandnetworking",
                    "all": r"infrastructuresolutionsgroup\|serversandnetworking"}),
    "어플라이드": (6951, {"all": "", "cn": "cn"}), "램리서치": (707549, {"all": "", "cn": "cn"}), "KLA": (319201, {"all": "", "cn": "cn"}),
    "코닝 광통신": (24741, {"net": "telecommunicationproducts|opticalcommunications(products)?"}), "암페놀 통신": (820313, {"net": "communicationssolutions"}),
    "캐터필러": (18230, {"pg": r"energyandtransportation\|powergeneration|powerenergy\|powergeneration"}),
    "커민스": (26172, {"a": r"psbupowergeneration|powersystems\|psbupowergeneration", "b": r"dbupowergeneration(domain)?|dbupowergeneration(domain)?\|distribution"}),
    "GE버노바": (1996810, {"pg": r"gaspower\|power"}), "오라클": (1341439, {"oci": "cloudinfrastructure"})}
TAGS = {"Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "SalesRevenueNet"}


def xfacts(cik, acc):
    """분기·누적·연간 매출 줄만: [(시작, 끝, 이름표, 값)]"""
    import xml.etree.ElementTree as E
    B = "https://www.sec.gov/Archives/edgar/data/%d/%s/" % (cik, acc.replace("-", ""))
    n = [a["name"] for a in json.loads(get(B + "index.json"))["directory"]["item"]]
    f = [a for a in n if a.endswith("_htm.xml")] or [a for a in n if re.search(r"-\d{8}\.xml$", a)]
    if not f: return []
    X, D, C, out = "{http://www.xbrl.org/2003/instance}", "{http://xbrl.org/2006/xbrldi}", {}, {}
    t = E.fromstring(get(B + f[0], timeout=120))
    for k in t.iter(X + "context"):
        p = k.find(X + "period")
        a, b = p.findtext(X + "startDate"), p.findtext(X + "endDate")
        dim = [e for e in k.iter(D + "explicitMember")]
        m = sorted(re.sub("member$|segment(member)?$", "", (e.text or "").split(":")[-1].strip().lower()) for e in dim)
        m = [e for e in m if e not in ("operatingsegments", "operatingsegmentsexcludingintersegmentelimination", "operating")]
        if a and len(m) < 3 and (m or not dim): C[k.get("id")] = (a.strip(), b.strip(), "|".join(m))
    for e in t:
        c = C.get(e.get("contextRef"))
        if c and e.tag.split("}")[1] in TAGS and (e.text or "").strip(): out.setdefault(c, float(e.text))
    return [(*c, v) for c, v in out.items()]


def xseg(cik, want, R):
    """{항목: {분기: 값}}. 4분기는 연간에서 앞 세 분기를 빼서 낸다. 나중에 낸 서류의 숫자가 앞선다"""
    docs = [t for t in sec_docs(cik, ("10-Q", "10-K")) if t[3] not in R]
    def one(t):
        o = []
        for a, b, m, v in xfacts(cik, t[3]):
            k = next((k for k, r in want.items() if re.fullmatch(r, m)), None)
            if k is not None: o.append([k, a, b, v])
        return t, o
    with concurrent.futures.ThreadPoolExecutor(3) as ex:
        for t, o in ex.map(one, docs): R[t[3]] = [t[1], o]
    P = collections.defaultdict(list)
    for day, o in sorted(R.values()):
        for k, a, b, v in o: P[k, a, b].append((day, v))
    out = collections.defaultdict(dict)
    n = lambda a, b: (datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a)).days
    for (k, a, b), v in P.items():
        if 80 < n(a, b) < 100: out[k][cal(b)] = v[-1][1]
    for (k, a, b), v in P.items():
        if 350 < n(a, b) < 380 and cal(b) not in out[k]:
            # 부문을 다시 나누면 연간과 분기의 기준이 어긋난다: 이듬해 연간 보고서까지만 쓰고, 분기도 그날까지 나온 숫자로 뺀다
            v = [e for e in v if n(b, e[0]) < 500]
            if not v: continue
            day, y = v[-1]
            q = [[e for e in w if e[0] <= day][-1:] or w[:1] for (k2, a2, b2), w in P.items() if k2 == k and 80 < n(a2, b2) < 100 and a2 >= a and b2 < b]
            if len(q) == 3 and all(q): out[k][cal(b)] = y - sum(e[0][1] for e in q)
    return {k: {q: e for q, e in v.items() if qkey(q) >= qkey("1Q18")} for k, v in out.items()}


# 데이터센터 매출의 옛 분기. XBRL 에 없거나 이름표가 틀린 분기를 회사가 같은 기준으로 낸 표에서 읽는다(한 번 받으면 raw 에 남는다)
# (회사, CIK, 양식, 제출일, 줄 이름, 줄에 적힌 순서대로의 분기). "2Q22+1Q22" 는 반기 합계 칸이라 앞 분기를 빼서 쓴다
DCOLD = [("AMD", 2488, "8-K", "2022-08-02", r"Data Center Net revenue", ["2Q22", "2Q21", "2Q22+1Q22", "2Q21+1Q21"]),
         ("AMD", 2488, "8-K", "2022-11-01", r"Data Center Net revenue", ["3Q22", "3Q21"]),
         ("AMD", 2488, "8-K", "2023-01-31", r"Data Center Net revenue", ["4Q22", "4Q21"]),
         ("AMD", 2488, "8-K", "2023-08-01", r"Data Center Net revenue", ["2Q23", "1Q23"]),
         ("AMD", 2488, "8-K", "2024-01-30", r"Data Center Net revenue", ["4Q23", "3Q23"]),
         ("AMD", 2488, "8-K", "2024-04-30", r"Data Center Net revenue", ["1Q24", "4Q23"]),
         ("마벨", 1835632, "8-K", "2021-08-26", r"August 3, 2019 Data Center", ["2Q21", "1Q21", "4Q20", "3Q20", "2Q20", "1Q20", "4Q19", "3Q19", "2Q19"]),
         ("마이크론", 723125, "8-K", "2025-09-23", r"Cloud Memory Business Unit Revenue|Core Data Center Business Unit Revenue", ["3Q25", "2Q25", "3Q24"]),
         ("샌디스크", 2023554, "10-12B", "2024-11-25", r"Three months ended September 27, 2024 September 29, 2023 \(in millions\) Revenue by end market Cloud", ["3Q24", "3Q23"]),
         ("샌디스크", 2023554, "10-Q", "2025-03-07", r"Revenue by end market Cloud", ["4Q24", "4Q23"]),
         ("샌디스크", 2023554, "10-Q", "2025-05-12", r"Revenue by end market: Cloud", ["1Q25", "1Q24"]),
         ("샌디스크", 2023554, "8-K", "2025-08-14", r"Revenue \(\$M\) Q4 2025 Q3 2025 Q/Q Q4 2024 Y/Y 2025 2024 Y/Y Cloud", ["2Q25", "1Q25", "2Q24"])]


def dcold(raw):
    from live import filing
    A = raw.setdefault("dcold", {})
    for n, cik, form, day, pat, qs in DCOLD:
        k = "%s %s" % (n, day)
        if k in A: continue
        t, got = flat(filing(cik, next(z[3] for z in sec_docs(cik, (form,)) if z[1] == day))), {}
        for one in pat.split("|"):
            m = re.search(one + r"((?: \$ ?[\d,]+| (?:up|down) \d+ ?%)+)", t)
            v = [float(z.replace(",", "")) for z in re.findall(r"\$ ?([\d,]+)", m[1])][:len(qs)] if m else []
            if len(v) != len(qs): raise RuntimeError("%s 옛 데이터센터 매출 줄을 못 찾음 %s" % (k, v))
            for q, x in zip(qs, v): got[q] = got.get(q, 0) + x * 1e6
        for q in [q for q in got if "+" in q]:
            a, b = q.split("+"); got[b] = got.pop(q) - got[a]
        print("옛 데이터센터 매출", k, got, flush=True)
        A[k] = got
    out = {}
    for n, *_, day, _, _ in DCOLD:
        for q, x in A["%s %s" % (n, day)].items():
            if out.setdefault(n, {}).setdefault(q, x) != x: raise RuntimeError("%s %s 숫자가 서로 다름" % (n, q))
    return out


def avgo(raw):
    """브로드컴 AI 반도체 매출(맞춤형 AI 칩 + AI용 네트워크 칩). 공시 표에는 없고 실적 보도자료 첫머리 문장에만 있다.
    금액 없이 증가율만 적은 분기는 이듬해 금액과 증가율로 거꾸로 계산하고 e 에 적어 화면에서 ≈ 를 붙인다. → ({분기: 달러}, [계산한 분기], {분기: 회사가 밝힌 YoY})"""
    from live import filing
    from guide import reported
    A = raw.setdefault("avgo", {})
    for _, day, _, acc, _, it in sec_docs(1730168, ("8-K",)):
        if day < "2024-06-01" or "2.02" not in it or acc in A: continue
        t = flat(filing(1730168, acc))
        q = reported(t, day)
        if not q: A[acc] = None; continue
        v = g = None
        for s in re.split(r"\.(?!\d)", t[:9000]):
            m = re.search(r"AI (?:semiconductor )?revenue|[Rr]evenue from (?:our )?AI", s)
            if not m or "expect" in s: continue
            f = re.search(r"\bQ([1-4])\b", s[:m.end()])
            if not f and "during the quarter" not in s: continue
            if f and int(f[1]) != int(q[0]) % 4 + 1: raise RuntimeError("브로드컴 %s: 다른 분기 문장 %s" % (q, s[-200:]))
            z = re.split(r",? and infrastructure", s[m.start():])[0]
            a, b = re.search(r"\$([\d.]+) billion", z), re.search(r"(\d+)(?:%| percent) year[- ]o[vn]e?r?[- ]year", z)
            if a or b: v, g = a and round(float(a[1]) * 1e9), b and int(b[1]); break
        # 25년부터는 매 분기 적었다. 24년 9월·12월 발표에는 그 분기 숫자가 없다
        if v is None and g is None and day > "2025": raise RuntimeError("브로드컴 %s %s: AI 매출 문장을 못 찾음" % (q, day))
        A[acc] = [q, v, g]
        print("브로드컴 AI", day, A[acc], flush=True)
    R = {z[0]: z[1:] for z in A.values() if z}
    V, G, E = {q: v for q, (v, _) in R.items() if v}, {q: g for q, (_, g) in R.items() if g}, {}
    for q in sorted(G, key=qkey, reverse=True):
        p, now = "%s%02d" % (q[:2], int(q[2:]) - 1), V.get(q) or E.get(q)
        if not now: raise RuntimeError("브로드컴 %s: 증가율만 있고 금액을 모름" % q)
        b = now / (1 + G[q] / 100)
        if p in V:
            if abs(V[p] / b - 1) > .05: raise RuntimeError("브로드컴 %s: 금액과 증가율이 안 맞음 %s %s %s" % (q, now, V[p], G[q]))
        else: E[p] = round(b)
    return {**E, **V}, sorted(E, key=qkey), G


def seg(d, raw):
    A, C = raw.setdefault("xb", {}), {}
    for n, (cik, want) in XB.items():
        w = json.dumps(want, sort_keys=True)
        if A.get(n, {}).get("w") != w: A[n] = {"w": w, "r": {}}
        C[n] = xseg(cik, want, A[n]["r"])
        print("사업부", n, {k: (min(v, key=qkey), max(v, key=qkey), len(v)) for k, v in C[n].items()}, flush=True)
        if set(want) - set(C[n]): raise RuntimeError("%s 공시에서 %s 줄을 못 찾음" % (n, set(want) - set(C[n])))
    add = lambda *v: {q: sum(a[q] for a in v) for q in v[0] if all(q in a for a in v)}
    dc = {n: C[n]["dc"] for n in ("엔비디아", "AMD", "인텔", "마벨", "샌디스크")}
    # AMD 는 23년 공시의 이름표가 뒤바뀌어(데이터센터 자리에 게임 매출) 24년부터만 쓰고, 그 앞은 보도자료 표(dcold)에서 읽는다
    # 인텔은 25년에 네트워크 부문 대부분을 데이터센터에 합쳤고 24년까지만 고쳐 냈다. 23년(2.9~3.5)은 합치기 전 숫자라 잇지 않는다
    for k, a in (("AMD", "1Q24"), ("인텔", "1Q24")): dc[k] = {q: v for q, v in dc[k].items() if qkey(q) >= qkey(a)}
    dc["마이크론"] = add(C["마이크론"]["cmbu"], C["마이크론"]["cdbu"])
    for n, v in dcold(raw).items():
        diff = {q: (v[q], dc[n][q]) for q in v if q in dc[n] and abs(v[q] - dc[n][q]) > 1.1e6}
        if diff: raise RuntimeError("%s 데이터센터 옛 숫자가 지금 공시와 다름 %s" % (n, diff))
        dc[n] = {**v, **dc[n]}
    dc["브로드컴"], est, yy = avgo(raw)
    dl = {"AI 서버": C["델"]["ai"], "일반 서버": C["델"]["std"], "전체": {**C["델"]["all"], **add(C["델"]["ai"], C["델"]["std"])}}
    for k, t in (("dc", table(dc)), ("mu", table({n: {q: v for q, v in C["마이크론"][k].items() if qkey(q) >= qkey("4Q18")} for n, k in (("디램", "dram"), ("낸드", "nand"))})), ("dell", table(dl)),
                 ("cnsh", table({n: {q: 100 * v / C[n]["all"][q] for q, v in C[n]["cn"].items() if C[n]["all"].get(q)} for n in ("어플라이드", "램리서치", "KLA")}, 1)),
                 ("net", table({n: C[n]["net"] for n in ("코닝 광통신", "암페놀 통신")})),
                 ("gen", table({"캐터필러": C["캐터필러"]["pg"], "커민스": add(C["커민스"]["a"], C["커민스"]["b"]), "GE버노바": C["GE버노바"]["pg"]})),
                 ("oci", table({"오라클": C["오라클"]["oci"]}))):
        if any(v is not None and v < 0 for a in t["v"].values() for v in a): raise RuntimeError("%s: 음수" % k)
        d[k] = keep(d.get(k), t, k)
    d["dc"].update(e={"브로드컴": est}, y={"브로드컴": yy})


def util(d, raw):
    """파운드리 공장 가동률(%). UMC 는 실적 보도자료(6-K), SMIC·화홍반도체는 홍콩거래소 분기 실적 공시.
    각 분기 값은 그 분기 보고서에 처음 적힌 값을 쓴다. UMC 가 "100%+"로만 적은 분기는 100 으로 두고 over 에 따로 적어 화면에서 "100%+"로 보인다"""
    from live import filing
    A = raw.setdefault("util", {})
    for form, day, rep, acc, doc, _ in sec_docs(1033767, ("6-K",)):
        n, dd = int(day[5:7]), int(day[8:])
        if acc in A or day < "2018-04-15" or not (n % 3 == 1 and dd >= 14 or n % 3 == 2 and dd <= 10): continue
        t = flat(re.sub(r"begin 644[\s\S]*?\nend\n", " ", filing(1033767, acc)))
        m = re.search(r"Overview.{0,400}?capacity utilization rate: (\d{2,3})%(\+)?" if day > "2019-10-01" else r"(?:overall utilization rate of|utilization reached|Utilization rate (?:reached|was|increased to)) (\d{2,3})%(\+)?", t, re.I)
        if not m and re.search(r"Quarter 20\d\d Overview", t): raise RuntimeError("UMC %s 실적 보도자료에서 가동률을 못 읽음" % day)
        k = (n - 1) // 3
        A[acc] = m and ["UMC", "%dQ%02d" % (k or 4, (int(day[:4]) - (not k)) % 100), int(m[1]), bool(m[2])]
        if m: print(day, A[acc], t[max(0, m.start() - 20):m.end() + 10], flush=True)
        time.sleep(.12)
    hk = lambda u, q=None: get("https://www1.hkexnews.hk" + u + ("?" + urllib.parse.urlencode(q) if q else ""),
                               headers={"X-Requested-With": "XMLHttpRequest", "Referer": "https://www1.hkexnews.hk/search/titlesearch.xhtml?lang=en"})
    N = {"FIRST": 1, "SECOND": 2, "THIRD": 3, "FOURTH": 4, "MARCH": 1, "JUNE": 2, "SEPTEMBER": 3, "DECEMBER": 4}
    seen = []
    for name, sid, title, pat in (
            ("SMIC", 7249, r"RESULTS FOR THE THREE MONTHS ENDED (MARCH|JUNE|SEPTEMBER|DECEMBER) \d+, (20\d\d)", r"Utilization rate ?(?:\(\d\))? ([\d.]+) ?% (?:- )?([\d.]+) ?% (?:- )?([\d.]+) ?%"),
            ("화홍반도체", 112822, r"REPORTS (20\d\d) (FIRST|SECOND|THIRD|FOURTH) QUARTER RESULTS", r"Capacity\d*andCapacityUtilization.{0,700}?(?:Overallcapacity|Capacity)utilization(\d{2,3}\.\d)%(\d{2,3}\.\d)%(\d{2,3}\.\d)%")):
        r = json.loads(json.loads(hk("/search/titleSearchServlet.do", {"sortDir": 0, "sortByOptions": "DateTime", "category": 0, "market": "SEHK", "stockId": sid, "documentType": -1, "fromDate": "20180415", "toDate": datetime.date.today().strftime("%Y%m%d"),
                                                                            "title": "", "searchType": 1, "t1code": -2, "t2Gcode": -2, "t2code": -2, "rowRange": 3000, "lang": "EN"}))["result"])
        L = [(m, z["FILE_LINK"]) for z in r for m in [re.search(title, re.sub(r"\s+", " ", z["TITLE"]).upper())] if m]
        if not L: raise RuntimeError("홍콩거래소에서 %s 분기 실적 공시를 못 찾음" % name)
        for m, f in L:
            if f in A: continue
            import pypdf
            a, b = m.groups(); y, n = (int(a), N[b]) if a.isdigit() else (int(b), N[a])
            t = re.sub(r"\s+", " ", " ".join(p.extract_text() for p in pypdf.PdfReader(io.BytesIO(hk(f))).pages))
            g = re.search(pat, t if name == "SMIC" else t.replace(" ", ""))      # 화홍 PDF 는 낱말과 숫자 사이가 멋대로 벌어진다
            if not g: raise RuntimeError("%s %dQ%d 공시에서 가동률을 못 읽음 %s" % (name, n, y, [t[max(0, z.start() - 150):z.end() + 150] for z in re.finditer("tilization", t)][:6]))
            v = [float(z) for z in g.groups()]
            A[f] = [name, "%dQ%02d" % (n, y % 100)] + (v if name == "SMIC" else [v[0], v[2], v[1]])      # 이번, 앞 분기, 1년 전
            print(A[f], flush=True)
            time.sleep(1)
    S = {"UMC": {}, "SMIC": {}, "화홍반도체": {}}
    over = []
    prev = lambda q, k: "%dQ%02d" % ((qkey(q) - 1 - k) % 4 + 1, (qkey(q) - 1 - k) // 4)
    for z in filter(None, A.values()):
        if z[1] in S[z[0]] and S[z[0]][z[1]] != z[2]: raise RuntimeError("가동률이 두 가지로 읽힘 %s" % z)
        S[z[0]][z[1]] = z[2]
        if z[0] == "UMC" and z[3]: over.append(z[1])
    for z in filter(None, A.values()):
        if z[0] != "UMC":
            for k, v in ((1, z[3]), (4, z[4])):
                o = S[z[0]].get(prev(z[1], k))
                if o is None: S[z[0]][prev(z[1], k)] = v
                elif abs(o - v) > .15: print("::notice::%s %s 가동률을 나중에 고침 %s → %s (%s 공시)" % (z[0], prev(z[1], k), o, v, z[1]))
    S = {n: {q: v for q, v in s.items() if qkey(q) >= qkey("1Q18")} for n, s in S.items()}
    for n, s in S.items():
        k = sorted(s, key=qkey)
        if len(k) != qkey(k[-1]) - qkey("1Q18") + 1: raise RuntimeError("%s 가동률에 빈 분기가 있음 %s" % (n, k))
        if not all(40 < v < 130 for v in s.values()): raise RuntimeError("%s 가동률이 이상함 %s" % (n, s))
    d["util"] = {**keep(d.get("util"), table(S, 1, nd=1), "util"), "over": sorted(over, key=qkey)}


def adv_split(t):
    """발표 자료의 '분기 매출' 쪽 글 → [(SoC용 줄, 메모리용 줄)] 후보들. 그림 속 숫자라 줄 이름이 떨어져 있어,
    나란한 두(또는 기타까지 세) 줄의 합이 다른 한 줄(테스트 장비 전체)과 모든 분기에서 맞는 것을 찾는다. 다른 부문도 걸리므로 고르는 일은 tst 가 한다"""
    v, out = [float(z.replace(",", "")) for z in re.findall(r"\d{1,3}(?:,\d{3})*\.\d", t)], []
    for n in range(9, 4, -1):
        W = [v[i:i + n] for i in range(len(v) - n + 1)]
        for i in range(len(W) - n):
            for k in (2, 3):
                if i + (k - 1) * n >= len(W): continue
                L = [W[i + j * n] for j in range(k)]
                T = [sum(z) for z in zip(*L)]
                if any(all(abs(x - y) < .16 for x, y in zip(T, w)) for j, w in enumerate(W) if j < i or j >= i + k * n): out.append((L[0], L[1]))
        if out: break
    return out


def tst(d, raw):
    """테스트 장비 매출. 어드반테스트(bil JPY)는 분기 발표 자료 PDF 의 그림 숫자(자료마다 최근 5~9개 분기가 들어 있어 서로 맞춰 본다), 테라다인(mil USD)은 XBRL 의 제품별 매출"""
    A = raw.setdefault("tst", {"adv": {}, "ter": {}})
    prev = lambda q, k: "%dQ%02d" % ((qkey(q) - 1 - k) % 4 + 1, (qkey(q) - 1 - k) // 4)
    B = "https://www.advantest.com"
    L = sorted({(m[1], u) for u in re.findall(r'href="([^"]+\.pdf)', get(B + "/en/investors/ir-library/result/").decode("utf-8", "replace")) for m in [re.search(r"BIZ_(\d{6})_slide", u)] if m and m[1] > "200401"})
    if len(L) < 20: raise RuntimeError("어드반테스트 발표 자료 목록이 줄어듦 %d" % len(L))
    for day, u in L:
        if u in A["adv"]: continue
        import pypdf
        P = [re.sub(r"\s+", " ", p.extract_text()) for p in pypdf.PdfReader(io.BytesIO(get(B + urllib.parse.quote(u)))).pages]
        C = [c for t in P if re.search(r"Quarterly Sales\b(?! by Region)", t) and "SoC" in t for c in adv_split(t)]
        q = "%dQ%02d" % ((int(day[2:4]) - 1) // 3 or 4, int(day[:2]) - (int(day[2:4]) < 4))
        # 앞 자료에서 읽은 분기들과 겹치는 값이 같은 후보만 진짜다. 맨 처음 자료는 SoC용이 가장 큰 후보
        K = {(k, a): v for z in A["adv"].values() for k in (0, 1) for a, v in zip((prev(z[0], i) for i in range(9)), reversed(z[k + 1]))}
        def same(c):
            o = [abs(K[k, prev(q, i)] - x) < .16 for k in (0, 1) for i, x in enumerate(reversed(c[k])) if (k, prev(q, i)) in K]
            return len(o) >= 8 and all(o)
        G = [c for c in C if same(c)] if K else sorted(C, key=lambda c: -sum(c[0]))[:1]
        if not G: raise RuntimeError("어드반테스트 %s 발표 자료에서 SoC·메모리 매출을 못 읽음 %s" % (day, C[:3]))
        A["adv"][u] = [q, *G[0]]
        print("어드반테스트", A["adv"][u], flush=True)
        time.sleep(.5)
    S = {"SoC용": {}, "메모리용": {}}
    for q, *g in A["adv"].values():
        for k, v in zip(S, g): S[k].update({prev(q, i): x for i, x in enumerate(reversed(v))})
    x = xseg(97210, {"SoC용": r"semiconductortest\|(?:soc|system-?on-?a-?chip.*)", "메모리용": r"memory\|semiconductortest"}, A["ter"])
    print("테라다인", {k: {q: round(v[q] / 1e6) for q in sorted(v, key=qkey)} for k, v in x.items()})
    for n, s in (("어드반테스트", S), ("테라다인", x)):
        for k in S:
            s[k] = {q: v for q, v in s.get(k, {}).items() if qkey(q) >= qkey("1Q18")}
            z = sorted(s[k], key=qkey)
            if not z or len(z) != qkey(z[-1]) - qkey("1Q18") + 1: raise RuntimeError("%s %s 매출에 빈 분기가 있음 %s" % (n, k, z))
            if min(s[k].values()) <= 0: raise RuntimeError("%s %s 매출이 이상함" % (n, k))
    d["adv"] = keep(d.get("adv"), table(S, 1, nd=1), "adv")
    d["tery"] = keep(d.get("tery"), table(x, 1e6, nd=1), "tery")


def hdd(d, raw):
    """시게이트 하드디스크 출하 용량. 분기 보고서 표의 세 숫자(이번·앞·1년 전 분기)를 서로 맞춰 본다. 6월에 끝나는 분기는 연간 합계에서 앞 세 분기를 뺀다"""
    A = raw.setdefault("hdd", {})
    prev = lambda q, n: "%dQ%02d" % ((qkey(q) - 1 - n) % 4 + 1, (qkey(q) - 1 - n) // 4)
    for form, day, rep, acc, doc, _ in sec_docs(1137789, ("10-Q", "10-K")):
        if day < "2018-01-20" or acc in A: continue
        t = flat(get("https://www.sec.gov/Archives/edgar/data/1137789/%s/%s" % (acc.replace("-", ""), doc)))
        m = re.search(r"we shipp ?ed (\d+) exabytes", t)
        g = re.search(r"Exabytes Shipped(?: by Market)? ((?:[\d.]+ )+)", t) or re.search(r"Exabytes Shipped(?: by Market)? \D[^$%]{0,160}? Total ((?:[\d.]+ )+)", t)
        v = [int(float(z) + .5) for z in g[1].split()] if g else []
        if not m or len(v) < (3 if form == "10-Q" else 2) or v[0] != int(m[1]): raise RuntimeError("시게이트 %s %s: 출하 용량을 못 읽음 %s %s" % (form, day, m and m[0], v))
        A[acc] = [form, cal(rep), *v[:3]]
        print("시게이트", day, A[acc], flush=True)
        time.sleep(.2)
    R = {}
    for form, q, *v in A.values():
        if form == "10-K": continue
        for a, z in zip((q, prev(q, 1), prev(q, 4)), v):
            if abs(R.setdefault(a, z) - z) > 1: raise RuntimeError("시게이트 %s: 서류마다 출하 용량이 다름 %d·%d" % (a, R[a], z))
    for form, q, *v in A.values():
        if form == "10-Q": continue
        s = [R.get(prev(q, i)) for i in (1, 2, 3)]
        if None in s: continue
        z = v[0] - sum(s)
        if abs(R.setdefault(q, z) - z) > 2: raise RuntimeError("시게이트 %s: 연간 합계와 안 맞음 %d·%d" % (q, R[q], z))
    n = {q: z for q, z in R.items() if qkey(q) >= qkey("1Q18")}
    h = table({"시게이트": n}, 1)
    if None in h["v"]["시게이트"]: raise RuntimeError("시게이트: 빈 분기 %s" % h)
    d["hdd"] = keep(d.get("hdd"), h, "hdd")


DELL_IR = "https://investors.delltechnologies.com/financial-information/quarterly-results"
AMT = r"\$ ?(\d+(?:\.\d+)?) ?(billion|million|B|M)\b"
mil = lambda m: round(float(m[1]) * (1000 if m[2][0] in "bB" else 1))
# 델 문장들. N 은 금액이고, 앞 묶음에서 찾으면 뒤 묶음은 안 본다. 'more than'·'about' 이 붙은 누계나 전망은 걸리지 않게 바로 이어진 금액만 읽는다
DELL_SAY = {
    "b": [[r"(?:exiting|ending|exit)\b[^.$]{0,40}?backlog[^.$]{0,30}?N", r"backlog[^.$]{0,40}?N[^.$]{0,4}? exiting", r"N AI backlog exiting", r"[Bb]acklog (?:remains healthy, exiting|exited) Q\d at N"],
          [r"backlog of N", r"backlog was N", r"backlog remains healthy at N", r"N in backlog"]],
    "o": [[r"[Bb]ooked (?:a record )?N (?:in|of) (?:AI )?orders"], [r"orders demand (?:was|of) N"],
          [r"server orders(?: revenue| demand)?(?: increased)?(?: up \d+% sequentially)? (?:to|of) N"]],
    "s": [[r"[Ss]hipped (?:a record |over )?N (?:of|in) AI[- ](?:optimized )?servers?\b"], [r"recognized (?:a record )?N (?:in|of) AI[- ]server revenue"],
          [r"server shipments of N"], [r"orders of [^ ]+ with N (?:in )?revenue"]]}


def dell_say(t):
    """글 하나에서 수주잔고(b)·신규 주문(o)·출하(s)를 mil USD 로. 가장 여러 번 나온 숫자를 쓴다"""
    out = {}
    for k, G in DELL_SAY.items():
        for g in G:
            c = collections.Counter(mil(m) for one in g for m in re.finditer(one.replace("N", AMT), t))
            if c: out[k] = c.most_common(1)[0][0]; break
    return out


def dello(d, raw):
    """델 AI 서버 수주잔고·신규 주문·출하. 델 투자자 자료실의 실적 발표 자료(Performance Review)와 콜 원고 PDF.
    발표 자료에도 실적 보도자료(8-K)에도 없고 콜에서만 말한 숫자는 c 에 적는다. 앞 분기 잔고 + 주문 - 출하 = 이번 잔고인지 맞춰 본다"""
    import logging, pypdf
    from live import filing
    from guide import reported
    logging.getLogger("pypdf").setLevel(logging.CRITICAL)
    A = raw.setdefault("dello", {})
    b, L = get(DELL_IR, timeout=60).decode("utf-8", "replace"), {}
    for u, x in re.findall(r'<a[^>]+href="([^"]+\.pdf)"[^>]*>(.*?)</a>', b, re.S):
        k = "tr" if "webcast_transcript" in u else "pr" if "performance_review" in u else ""
        m = re.search(r"(Q[1-4]|FY) (20\d\d)", flat(x))
        if k and m: L.setdefault("%sQ%02d" % ("4" if m[1] == "FY" else m[1][1], int(m[2]) % 100 - 1), {})[k] = u
    if len(L) < 13: raise RuntimeError("델 자료 목록이 줄어듦 %s" % sorted(L))
    R = None
    for q in sorted((q for q in L if qkey(q) >= qkey("3Q23")), key=qkey):
        if A.get(q, {}).get("tr") or "pr" not in L[q]: continue
        pdf = lambda u: re.sub(r"\s+", " ", " ".join(p.extract_text() or "" for p in pypdf.PdfReader(io.BytesIO(get(u, timeout=60))).pages))
        pr = pdf(L[q]["pr"]); tr = pdf(L[q]["tr"]) if "tr" in L[q] else ""
        if R is None: R = {reported(s, z[1]): s for z in sec_docs(1571996, ("8-K",)) if "2.02" in z[5] and z[1] > "2023-11" for s in [flat(filing(1571996, z[3]))]}
        a, c = dell_say(pr), dell_say(tr)
        v = {k: a.get(k, c.get(k)) for k in "bos"}
        # 발표 자료나 보도자료의 같은 낱말 근처에 같은 금액이 있으면 공시된 숫자다
        near = lambda k, n: any(re.search({"b": "backlog", "o": "order|booked", "s": "ship|revenue"}[k], s[max(0, m.start() - 90):m.end() + 60], re.I) and mil(m) == n
                                for s in (pr.replace("half a billion dollars", "$0.5 billion"), R.get(q, "")) for m in re.finditer(AMT, s))
        A[q] = {**v, "c": [k for k in "bos" if v[k] is not None and not near(k, v[k])], "tr": bool(tr)}
        # 분기별 주문·출하·잔고 막대그래프가 있는 자료면 그 숫자 묶음도 남긴다
        g = re.search(r"((?:\dQ\d\d )+)((?:\$[\d.]+B ?)+)\1((?:\$[\d.]+B ?)+)\1((?:\$[\d.]+B ?)+).{0,900}ORDERS ?SHIPPED ?BACKLOG", pr)
        if g: A[q]["g"] = {k: [round(float(x) * 1000) for x in re.findall(r"\$([\d.]+)B", g[i])] for k, i in (("o", 2), ("s", 3), ("b", 4))}
        print("델 AI 서버", q, A[q], flush=True)
    qs = sorted(A, key=qkey)
    show = lambda k, n: any(n in z.get("g", {}).get(k, []) for z in A.values())
    # 4Q23 신규 주문은 그때는 증가율만 밝혔고, 뒤에 낸 그래프에 금액이 있다. 잔고에서 거꾸로 구한 값이 그래프에 있을 때만 쓴다
    o = A["4Q23"]["b"] - A["3Q23"]["b"] + A["4Q23"]["s"]
    if A["4Q23"]["o"] is None and show("o", o): A["4Q23"]["o"] = o
    for i, q in enumerate(qs):
        z, y = A[q], A[qs[i - 1]] if i else None
        if any(z[k] is None for k in ("bos" if i else "bs")):
            if q == qs[-1] and not z["tr"]: continue            # 콜 원고는 며칠 뒤에 올라온다
            raise RuntimeError("델 %s: 못 읽은 숫자가 있음 %s" % (q, z))
        if i and abs(y["b"] + z["o"] - z["s"] - z["b"]) > 300 + .02 * z["b"]: raise RuntimeError("델 %s: 수주잔고가 앞 분기와 안 맞음 %s %s" % (q, y, z))
    N = (("수주잔고", "b"), ("신규 주문", "o"), ("출하", "s"))
    t = table({n: {q: A[q][k] for q in qs if A[q][k] is not None} for n, k in N}, 1)
    t["c"] = {n: [q for q in qs if k in A[q]["c"] and not show(k, A[q][k])] for n, k in N}
    d["dello"] = keep(d.get("dello"), t, "dello")


EME_IR = "https://emcorgroup.com/investor-relations/presentations"


def eme_bars(pdf):
    """실적 발표 자료의 '분야별 수주잔고' 쌓은 막대에서 데이터센터·통신 조각을 읽는다 → {분기: mil USD}.
    숫자가 막대 꼭대기(전체)에만 적혀 있어, 전체 금액에 조각 높이 비율을 곱한다. 조각은 아래에서 둘째다(범례 순서)"""
    import pypdf
    from pypdf.generic import ContentStream
    R = pypdf.PdfReader(io.BytesIO(pdf))
    for p in R.pages:
        t = re.sub(r"\s+", " ", p.extract_text() or "")
        if "By Market Sector" not in t or "By Segment" not in t: continue
        days = [d for d in re.findall(r"\b(\d{1,2}/\d{1,2}/\d{2,4})\b", t)]
        days = sorted({"20%s-%02d" % (d.split("/")[2][-2:], int(d.split("/")[0])) for d in days})
        tot = sorted({int(z.replace(",", "")) for z in re.findall(r"\$(\d{1,2},\d{3})\b", t)} - set(range(0, 99000, 500)))
        C, cur, P = collections.defaultdict(set), [], []
        F = [z.get_object() for z in (p["/Resources"].get("/XObject") or {}).values()]      # 그래프가 통째로 끼워 넣은 그림 조각일 때도 있다
        for a, o in [z for c in [p.get_contents()] + [f for f in F if f.get("/Subtype") == "/Form"] for z in ContentStream(c, R).operations]:
            o = o.decode() if isinstance(o, bytes) else o
            if o == "re":
                x, y, w, h = map(float, a); P.append((x, min(y, y + h), w, abs(h)))
            elif o == "m": cur = [tuple(map(float, a))]
            elif o == "l": cur.append(tuple(map(float, a)))
            elif o == "h" and len(cur) >= 4:
                X, Y = [z[0] for z in cur], [z[1] for z in cur]; P.append((min(X), min(Y), max(X) - min(X), max(Y) - min(Y))); cur = []
            elif o in ("f", "F", "f*", "B", "B*", "b", "b*"):
                for x, y, w, h in P:
                    if 40 < w < 75 and h > .4: C[round(x)].add((round(y, 1), round(h, 2)))
                P = []
            elif o in ("n", "S", "s"): P = []
        S = {x: sorted(c) for x, c in C.items() if len(c) == 10}       # 분야 열 개로 쌓은 막대만
        H = {x: c[-1][0] + c[-1][1] - c[0][0] for x, c in S.items()}
        cols = sorted(S)
        print("엠코 막대", days, tot, [(x, round(H[x], 1), S[x][1]) for x in cols], {x: len(c) for x, c in C.items()}, flush=True)
        if len(cols) != len(days) or len(tot) != len(days): return None
        by = dict(zip(sorted(cols, key=H.get), tot))                   # 높은 막대가 큰 금액이다
        k = [by[x] / H[x] for x in cols]
        if max(k) / min(k) > 1.012: raise RuntimeError("엠코 막대 높이와 금액이 안 맞음 %s" % k)
        return {cal(z + "-28"): round(S[x][1][1] / H[x] * by[x]) for z, x in zip(days, cols)}
    return None


def eme(d, raw):
    """엠코(전기·기계설비 공사 회사) 네트워크·통신 분야 매출(10-Q·10-K 표의 전기 + 기계설비)과 수주잔고(회사 발표 자료 그래프)"""
    import logging
    from live import filing
    logging.getLogger("pypdf").setLevel(logging.CRITICAL)
    A = raw.setdefault("eme", {})
    for f, day, rep, acc, doc, _ in sec_docs(105634, ("10-Q", "10-K")):
        if rep < "2023-03" or rep[:7] in A: continue
        t = flat(filing(105634, acc)); time.sleep(.3)
        v = [re.search(n + r" construction and facilities services: Network and communications market sector \$ ?([\d,]+) \d+ ?% \$ ?([\d,]+) \d+ ?%", t) for n in ("electrical", "mechanical")]
        if not all(v): raise RuntimeError("엠코 %s 분야별 매출 표를 못 찾음" % rep)
        A[rep[:7]] = [[int(m[i].replace(",", "")) for m in v] for i in (1, 2)]
        print("엠코", f, rep, A[rep[:7]], flush=True)
    Q, Y = {}, {}
    for r in sorted(A):
        y, m = int(r[:4]), int(r[5:])
        for i, yy in ((1, y - 1), (0, y)):
            if m == 12: Y[yy] = A[r][i]
            elif i == 0 or "%dQ%02d" % (m // 3, yy % 100) not in Q: Q["%dQ%02d" % (m // 3, yy % 100)] = A[r][i]
    for y, v in Y.items():
        z = [Q.get("%dQ%02d" % (k, y % 100)) for k in (1, 2, 3)]
        if all(z): Q["4Q%02d" % (y % 100)] = [v[i] - sum(q[i] for q in z) for i in (0, 1)]
    if any(min(v) <= 0 for v in Q.values()): raise RuntimeError("엠코 분기 매출이 이상함 %s" % Q)
    d["eme"] = keep(d.get("eme"), table({"전체": {q: sum(v) for q, v in Q.items()}, "전기 공사": {q: v[0] for q, v in Q.items()}, "기계설비 공사": {q: v[1] for q, v in Q.items()}}, 1e3), "eme")

    B = raw.setdefault("emeb", {})
    b = get(EME_IR, timeout=60).decode("utf-8", "replace")
    L = {m[1]: u for u in re.findall(r'href="([^"]+\.pdf)"', b) for m in [re.search(r"/(\dQ\d\d)_Earnings", u)] if m}
    for q in sorted(L, key=qkey):
        if q in B: continue
        v = eme_bars(get(L[q], timeout=60))
        if not v or q not in v: raise RuntimeError("엠코 %s 발표 자료에서 분야별 수주잔고 막대를 못 읽음 %s" % (q, v))
        B[q] = v
    if not B: raise RuntimeError("엠코 발표 자료가 없음")
    G = {}
    for q in sorted(B, key=qkey):
        for z, n in B[q].items():
            if z in G and abs(G[z] / n - 1) > .03: raise RuntimeError("엠코 %s 수주잔고가 자료마다 다름 %s %s" % (z, G[z], n))
            if z not in G or z == q: G[z] = n
    print("엠코 수주잔고", G, flush=True)
    d["emeb"] = keep(d.get("emeb"), table({"수주잔고": G}, 1), "emeb")


def fix(d, raw):
    """컴포트시스템즈(기계·전기설비 공사 회사) 수주잔고(실적 발표문 문장)와 테크 고객 매출(10-Q·10-K 고객 종류 표)"""
    from live import filing
    B, A = raw.setdefault("fixb", {}), raw.setdefault("fixt", {})
    n, day_ = lambda v, u: round(float(v.replace(",", "")) * (1000 if u == "billion" else 1), 1), lambda s: datetime.datetime.strptime(s, "%B %d, %Y").strftime("%Y-%m-%d")
    for f, day, rep, acc, doc, items in sec_docs(1035983, ("8-K", "10-Q", "10-K")):
        if f == "8-K":
            if "2.02" not in items or day < "2018-04" or acc in B: continue
            t = re.sub(r"[\s\u200b]+", " ", flat(filing(1035983, acc))); time.sleep(.2)
            m = re.search(r"Backlog as of (\w+ \d+, \d{4}) was \$ ?([\d.,]+) (\w+),? (?:as )?compared to \$ ?([\d.,]+) (\w+) as of (\w+ \d+, \d{4}),? and \$ ?([\d.,]+) (\w+)", t)
            if not m: raise RuntimeError("컴포트시스템즈 %s 발표문에서 수주잔고 문장을 못 찾음" % day)
            B[acc] = {cal(day_(m[1])): n(m[2], m[3]), cal(day_(m[6])): n(m[4], m[5])}
        elif rep >= "2023-03" and rep[:7] not in A:
            t = re.sub(r"[\s\u200b]+", " ", flat(filing(1035983, acc))); time.sleep(.2)
            m = re.search(r"Revenue by (?:Type of Customer|Customer Type) %s %d .{0,120}?Technology \$? ?([\d,]+) [\d.]+ ?%% \$? ?([\d,]+) [\d.]+ ?%%" % (rep[:4], int(rep[:4]) - 1), t)
            if not m: raise RuntimeError("컴포트시스템즈 %s 고객 종류 표를 못 찾음" % rep)
            A[rep[:7]] = [int(m[i].replace(",", "")) for i in (1, 2)]
    G = {}
    for v in B.values():                                        # 접수한 순서. 앞 분기 숫자는 먼저 발표한 값과 같아야 한다
        for q, z in v.items():
            if q in G and abs(G[q] / z - 1) > .02: raise RuntimeError("컴포트시스템즈 %s 수주잔고가 발표문마다 다름 %s %s" % (q, G[q], z))
            G.setdefault(q, z)
    G = {q: z for q, z in G.items() if qkey(q) >= qkey("1Q18")}
    if len(G) != max(map(qkey, G)) - qkey("1Q18") + 1: raise RuntimeError("컴포트시스템즈 수주잔고에 빠진 분기가 있음 %s" % sorted(G, key=qkey))
    Q, Y = {}, {}
    for r in sorted(A):
        y, m = int(r[:4]), int(r[5:])
        for i, yy in ((1, y - 1), (0, y)):
            q = "%dQ%02d" % (m // 3, yy % 100)
            if m == 12:
                if i == 0 or yy not in Y: Y[yy] = A[r][i]
                continue
            if i and q in Q and abs(Q[q] / A[r][i] - 1) > .03: raise RuntimeError("컴포트시스템즈 %s 테크 매출을 고쳐 냄 %s → %s" % (q, Q[q], A[r][i]))
            if i == 0 or q not in Q: Q[q] = A[r][i]
    for y, v in Y.items():
        z = [Q.get("%dQ%02d" % (k, y % 100)) for k in (1, 2, 3)]
        if all(z): Q["4Q%02d" % (y % 100)] = v - sum(z)
    if min(Q.values()) <= 0 or len(Q) != max(map(qkey, Q)) - min(map(qkey, Q)) + 1: raise RuntimeError("컴포트시스템즈 테크 매출이 이상함 %s" % Q)
    d["fixb"] = keep(d.get("fixb"), table({"수주잔고": G}, 1), "fixb")
    d["fixt"] = keep(d.get("fixt"), table({"테크 고객": Q}, 1e3), "fixt")


# 암페놀 신규 주문(백만 달러)과 주문 ÷ 매출. 1Q26 보도자료부터 적기 시작해서, 그 전은 어닝콜에서 재무책임자가 말한 금액이다. 지난 분기라 더 바뀌지 않는다.
# 1Q26~3Q26은 보도자료(소수 한 자리)와 같은 금액을 콜에서 더 자세히 말해 그 값을 쓴다. 4Q26부터는 보도자료 금액이 저절로 들어온다
APH_CALL = {"1Q18": (2017, 1.08), "2Q18": (2025, 1.02), "3Q18": (2120, 1.0), "4Q18": (2198, .99), "1Q19": (2003, 1.02), "2Q19": (2019, 1.0), "3Q19": (2091, 1.0), "4Q19": (2200, 1.02),
            "1Q20": (2150, 1.15), "2Q20": (1971, .99), "3Q20": (2275, .98), "4Q20": (2512, 1.04), "1Q21": (2734, 1.15), "2Q21": (3120, 1.18), "3Q21": (3016, 1.07), "4Q21": (3278, 1.08),
            "1Q22": (3441, 1.17), "2Q22": (3449, 1.1), "3Q22": (3151, .96), "4Q22": (2884, .89), "1Q23": (2896, .97), "2Q23": (3044, 1.0), "3Q23": (3164, .99), "4Q23": (3164, .95),
            "1Q24": (3348, 1.03), "2Q24": (4061, 1.12), "3Q24": (4412, 1.09), "4Q24": (5014, 1.16), "1Q25": (5292, 1.1), "2Q25": (5523, .98), "3Q25": (6111, .99), "4Q25": (8431, 1.31),
            "1Q26": (9435, 1.24), "2Q26": (10732, 1.23), "3Q26": (12170, 1.19)}


def aph(d, raw):
    """암페놀 신규 주문(1Q26부터 실적 보도자료, 그 전은 어닝콜)과 매출(공시 원자료). 회사가 밝힌 주문 ÷ 매출 비율과 맞춰 본다"""
    from live import filing
    A, O = raw.setdefault("aph", {}), dict(APH_CALL)
    for f, day, rep, acc, doc, items in sec_docs(820313, ("8-K",)):
        if "2.02" not in items or day < "2026-04": continue
        q = cal((datetime.date.fromisoformat(day).replace(day=1) - datetime.timedelta(days=1)).isoformat())
        if q in A: continue
        t = re.sub(r"[\s\u200b\xa0]+", " ", flat(filing(820313, acc))); time.sleep(.2)
        m = re.search(r"Orders of \$ ?([\d.,]+) (billion|million), resulting in a book-to-bill of ([\d.]+) ?(?::|to) ?1", t)
        z = re.search(r"Sales of \$ ?([\d.,]+) (billion|million)", t)
        if not m or not z: raise RuntimeError("암페놀 %s 보도자료에서 신규 주문을 못 찾음" % q)
        n = lambda a, u: round(float(a.replace(",", "")) * (1000 if u == "billion" else 1))
        A[q] = [n(m[1], m[2]), float(m[3]), n(z[1], z[2])]
        print("암페놀", q, A[q], flush=True)
    for q, v in A.items():
        if q not in O: O[q] = (v[0], v[1])
        elif abs(O[q][0] - v[0]) > 51 or O[q][1] != v[1]: raise RuntimeError("암페놀 %s 콜과 보도자료의 주문이 다름 %s %s" % (q, O[q], v))
    R, Y = {}, {}
    for z in concept(820313, "RevenueFromContractWithCustomerExcludingAssessedTax") + concept(820313, "Revenues"):
        if "start" not in z or z["end"] < "2018-03": continue
        n = (datetime.date.fromisoformat(z["end"]) - datetime.date.fromisoformat(z["start"])).days
        if 80 < n < 100: R[cal(z["end"])] = z["val"] / 1e6
        elif 350 < n < 380: Y[z["end"][2:4]] = z["val"] / 1e6
    for y, v in Y.items():
        k = [R.get("%dQ%s" % (i, y)) for i in (1, 2, 3)]
        if None not in k: R["4Q" + y] = v - sum(k)
    for q, v in A.items(): R.setdefault(q, v[2])                 # 분기 보고서가 나오기 전 며칠은 보도자료의 매출
    lo, hi = qkey("1Q18"), max(map(qkey, O))
    if len(O) != hi - lo + 1: raise RuntimeError("암페놀 빠진 분기가 있음 %s" % sorted(O, key=qkey))
    for q, (o, b) in O.items():
        if q not in R: raise RuntimeError("암페놀 %s 매출이 없음" % q)
        if abs(o / R[q] - b) > .015: raise RuntimeError("암페놀 %s 주문 ÷ 매출이 회사 숫자와 안 맞음 %s ÷ %s, %s" % (q, o, R[q], b))
    d["aph"] = keep(d.get("aph"), table({"신규 주문": {q: v[0] for q, v in O.items()}, "매출": {q: R[q] for q in O}}, 1), "aph")


def cien(d, raw):
    """시에나 수주잔고(RPO): 취소할 수 없는 주문 가운데 아직 매출로 안 잡힌 금액. 공시 원자료(XBRL)의 분기 말 금액, 새 회계 기준을 쓴 4Q18부터.
    보고서 앞쪽에 가끔 나오는 전체 수주잔고(backlog)는 취소할 수 있는 주문까지 넣은 다른 숫자라 섞지 않는다"""
    s = {cal(z["end"]): z["val"] for z in concept(936395, "RevenueRemainingPerformanceObligation") if z["end"] >= "2019-01"}
    k = sorted(map(qkey, s))
    if not k or k != list(range(qkey("4Q18"), k[-1] + 1)): raise RuntimeError("시에나 수주잔고에 빠진 분기가 있음 %s" % sorted(s, key=qkey))
    o = sorted(s, key=qkey)
    for a, b in zip(o, o[1:]):
        if not s[a] / 2.5 < s[b] < s[a] * 2.5: raise RuntimeError("시에나 수주잔고 %s 앞 분기와 크게 다름 %s → %s" % (b, s[a], s[b]))
    d["cien"] = keep(d.get("cien"), table({"수주잔고": s}), "cien")


def cls(d, raw):
    """셀레스티카 CCS 부문(네트워크·서버 장비) 매출. 1Q24부터 분기·연간 보고서에 네트워크와 서버·스토리지를 나눈 금액이 있고,
    그 전은 부문 금액만 있어 회사가 밝힌 비중(전체 매출의 %)을 곱해 어림한다. 4분기는 연간에서 앞 세 분기를 뺀다"""
    from live import filing
    cik, c = 1030894, raw.setdefault("cls", {})
    old, Q, Y, pr = c.setdefault("old", {}), c.setdefault("q", {}), c.setdefault("y", {}), c.setdefault("pr", {})
    n = lambda a: float(a.replace(",", ""))
    N, P = r"([\d,.]+)", r" ?\d+ ?%"
    for f, day, rep, acc, doc, items in sec_docs(cik, ("6-K", "8-K", "10-Q", "10-K")):
        if day < "2018-04" or f == "8-K" and "2.02" not in items or f == "6-K" and (day > "2024-02" or not re.search("prfs|pressrelease", doc)) or f == "10-Q" and rep < "2025": continue
        if f == "10-K" and rep < "2024": continue
        q = cal(rep) if f[:2] == "10" else cal((datetime.date.fromisoformat(day).replace(day=1) - datetime.timedelta(days=1)).isoformat())
        if q in {"6-K": old, "8-K": pr, "10-Q": Q}.get(f, {}) or f == "10-K" and "20" + q[2:] in Y: continue
        t = re.sub(r"[\s\u200b\xa0]+", " ", flat(filing(cik, acc))); time.sleep(.2)
        if f == "6-K":                                          # 작년, 올해 차례
            a = t.find("Revenue by segment")
            m = re.compile(r"CCS " + N + P + " " + N + P + r".{0,260}?Total \$ ?" + N + r" \$ ?" + N).search(t, max(a, 0))
            z = [re.search(k + r"(?: end market revenue as a % of total revenue)? (\d+) ?% (\d+) ?%", t) for k in ("Communications", "Enterprise")]
            if a < 0 or not m or None in z: raise RuntimeError("셀레스티카 %s 발표문에서 부문 매출을 못 찾음" % q)
            old[q] = [n(m[2]), n(m[4]), int(z[0][2]), int(z[1][2])]
            if abs(old[q][0] / old[q][1] * 100 - old[q][2] - old[q][3]) > 1.6: raise RuntimeError("셀레스티카 %s 비중의 합이 부문 매출과 안 맞음 %s" % (q, old[q]))
        elif f == "8-K":
            m = re.search(r"CCS segment revenue(?::| of) \$ ?([\d.]+) (billion|million),? (?:increased|decreased) (\d+)%", t)
            if not m: raise RuntimeError("셀레스티카 %s 보도자료에서 부문 매출을 못 찾음" % q)
            pr[q] = n(m[1]) * (1000 if m[2] == "billion" else 1)
        else:                                                   # 올해, 작년 차례
            k = 2 if f == "10-Q" else 3
            row = lambda s: r" \$ ?".join([""] + [N + P] * k) if s else " " + " ".join([N + P] * k)
            more = r"(?: \$ ?[\d,.]+" + P + r"){0,2}"          # 2·3분기 보고서의 누적 두 칸
            m = re.search(r"(?:Communications|Networking)" + row(1) + more + r" (?:Enterprise|Compute (?:&|and) Storage)" + row(0) + r"(?: [\d,.]+" + P + r"){0,2}" + row(1), t)
            y = "20" + q[2:]
            if not m or not re.search((r"Three months ended \w+ \d+ " if k == 2 else r"Year ended December 31 ") + r"(?:Nine|Six)?(?: months ended \w+ \d+ )?" + y + " " + str(int(y) - 1), t[max(0, m.start() - 260):m.start()]):
                raise RuntimeError("셀레스티카 %s %s에서 부문 표를 못 찾음" % (q, f))
            g = [n(v) for v in m.groups()]
            for i in range(2):
                v = [g[i], g[k + i], g[2 * k + i]]
                if abs(v[0] + v[1] - v[2]) > .25: raise RuntimeError("셀레스티카 %s 네트워크와 서버를 더한 값이 부문과 다름 %s" % (q, v))
                if k == 2: Q[q[:2] + "%02d" % (int(q[2:]) - i)] = v
                else: Y[str(int(y) - i)] = v
        print("셀레스티카", f, q, flush=True)
    G = {q: list(v) for q, v in Q.items()}
    for y, v in Y.items():
        k = [Q.get("%dQ%s" % (i, y[2:])) for i in (1, 2, 3)]
        if None not in k: G["4Q" + y[2:]] = [a - sum(b) for a, b in zip(v, zip(*k))]
    for q, (a, tot, x, z) in old.items():
        if q not in G: G[q] = [tot * x / 100, tot * z / 100, a]
    if "2023" in Y:                                             # 어림한 23년 네 분기의 합을 회사가 밝힌 연간 금액과 맞춰 본다
        for i in range(3):
            e = sum(G["%dQ23" % j][i] for j in (1, 2, 3, 4)) / Y["2023"][i] - 1
            print("셀레스티카 23년 어림 오차 %.1f%%" % (e * 100), flush=True)
            if abs(e) > .02: raise RuntimeError("셀레스티카 23년 어림이 연간 금액과 다름")
    for q, v in pr.items():
        if q not in G: G[q] = [None, None, v]                   # 연간 보고서가 나오기 전 한 달은 보도자료의 부문 합계만
        elif abs(G[q][2] - v) > 6: raise RuntimeError("셀레스티카 %s 보도자료와 보고서의 부문 매출이 다름 %s %s" % (q, G[q], v))
    miss = [k for k in range(qkey("1Q18"), max(map(qkey, G)) + 1) if k not in set(map(qkey, G))]
    if miss: raise RuntimeError("셀레스티카 빠진 분기가 있음 %s" % miss)
    d["cls"] = keep(d.get("cls"), table({k: {q: v[i] for q, v in G.items()} for k, i in (("전체", 2), ("네트워크 장비", 0), ("서버·스토리지", 1))}, 1), "cls")


def anet(d, raw):
    """아리스타 이연매출(단기+장기)과 구매 약정. 공시 원자료(XBRL)의 분기 말 금액"""
    G = {}
    for n, tags in (("이연매출", ("ContractWithCustomerLiability", "DeferredRevenue")), ("구매 약정", ("PurchaseCommitmentRemainingMinimumAmountCommitted",))):
        s = {}
        for tag in tags:
            for z in concept(1596532, tag):
                # 22년 초까지는 같은 이름에 작은 '기타 계약 부채'도 섞여 있어 가장 큰 것이 이연매출이다
                if z["end"] >= "2018-03-01": s[cal(z["end"])] = max(s.get(cal(z["end"]), 0), z["val"])
        miss = [k for k in range(qkey("1Q18"), max(map(qkey, s)) + 1) if k not in set(map(qkey, s))] if s else ["전부"]
        if miss: raise RuntimeError("아리스타 %s 빠진 분기가 있음 %s" % (n, miss))
        for q in s:
            p = next((s[k] for k in s if qkey(k) == qkey(q) - 1), None)
            if p and not p / 2.5 < s[q] < p * 2.5: raise RuntimeError("아리스타 %s %s 앞 분기와 크게 다름 %s → %s" % (n, q, p, s[q]))
        G[n] = s
    if max(map(qkey, G["이연매출"])) != max(map(qkey, G["구매 약정"])): raise RuntimeError("아리스타 두 숫자의 마지막 분기가 다름")
    d["anet"] = keep(d.get("anet"), table(G), "anet")


def besi(d, raw):
    """베시(BE Semiconductor) 분기 신규 수주, 백만 유로. 회사 홈페이지의 분기 발표문(글)에 적힌 금액.
    분기 금액이 글에 없는 때(1Q20·4Q20·3Q25)는 회사가 밝힌 누적 금액에서 앞 누적을 뺀다"""
    base, c = "https://www.besi.com", raw.setdefault("besi", {})
    H = {"User-Agent": "Mozilla/5.0 (compatible; tech-samurai)"}
    y0 = 2018 if len(c) < 30 else NOW.year - (NOW.month < 7)
    for y in range(y0, NOW.year + 1):
        n = 0
        for p in ("", "page/2/", "page/3/"):
            try: b = get("%s/investor-relations/press-releases/%d/%s" % (base, y, p), headers=H, timeout=40)
            except Exception as e:
                if "404" in repr(e) and (p or y == NOW.year and NOW.month == 1): break      # 그해 글이 적으면 둘째·셋째 쪽이, 1월 초엔 새해 쪽 자체가 없다
                raise
            for u in dict.fromkeys(re.findall(r'href="(/investor-relations/press-releases/[^"#]*details[^"#]*/[^"#/]+/)"', b.decode("utf-8", "replace") if isinstance(b, bytes) else b)):
                m = re.search(r"q([1-4])-?(?:20)?(\d\d)\b", u.split("/")[-2])
                if not m or "result" not in u or re.search("conference|adjust|meeting", u): continue
                n += 1
                q = "%sQ%s" % (m[1], m[2])
                if q in c or qkey(q) < qkey("1Q18"): continue
                t = get(base + u, headers=H, timeout=40)
                t = t.decode("utf-8", "replace") if isinstance(t, bytes) else t
                t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", t))))
                o = [re.split(r"Gross margin|Net income|Besi’s gross", t[m.start():m.start() + 230])[0] for m in re.finditer(r"\bOrders?\b", t)]
                o = [z for z in o if re.search(r"€ ?[\d.]+ million|\d%", z, re.I)]
                if not o: raise RuntimeError("베시 %s 발표문에서 수주를 못 읽음" % q)
                c[q] = o
                time.sleep(.5)
        if not n and y < NOW.year: raise RuntimeError("베시 %d년 분기 발표문이 하나도 없음" % y)
    one, cum = {}, {}
    for q, o in c.items():
        for z in o:
            m = re.match(r"Orders?(?: (Q\d|YTD|H1)-\d\d)?(?: of| were| was)* € ?([\d.]+) million", z, re.I)
            if not m: continue
            w = m[1] or (re.search(r"(?:vs\.|versus)[^.%]{0,60}?\b(Q\d|H1|YTD|FY)-\d\d", z, re.I) or [0, "FY"])[1]
            t = one if w[0] in "Qq" or q[0] == "1" else cum
            if abs(t.setdefault(q, float(m[2])) - float(m[2])) > .05: raise RuntimeError("베시 %s 수주가 두 가지로 읽힘 %s %s" % (q, t[q], m[2]))
    ks = range(qkey("1Q18"), max(map(qkey, c)) + 1)
    nm = {qkey("%dQ%02d" % (a, b)): "%dQ%02d" % (a, b) for b in range(17, 60) for a in (1, 2, 3, 4)}
    for turn in (1, 2):
        for k in ks:
            q, y = nm[k], nm[k][2:]
            sums = [one.get("%dQ%s" % (i, y)) for i in range(1, int(q[0]) + 1)]
            if None not in sums: cum.setdefault(q, round(sum(sums), 1))
            a, b = cum.get(q), cum.get(nm[k - 1]) if q[0] != "1" else 0
            if q not in one and a and b is not None: one[q] = round(a - b, 1)
            if q[0] != "1" and q in one and a and nm[k - 1] not in cum: cum[nm[k - 1]] = round(a - one[q], 1)
            if q[0] == "1" and q in cum: one.setdefault(q, cum[q])
    miss = [nm[k] for k in ks if nm[k] not in one]
    if miss: raise RuntimeError("베시 빠진 분기가 있음 %s" % miss)
    for k in ks:                                                # 회사가 함께 적은 앞 분기·전년 대비 %와 맞는지 본다
        q = nm[k]
        p = [float(x) for z in c.get(q, c.get(nm.get(k + 1), [])) for x in re.findall(r"([\d.]+)%", z)]
        r = [abs(one[q] / one[nm[j]] - 1) * 100 for j in (k - 1, k - 4) if nm[j] in one]
        if q not in c: r = [abs(one[nm[k + 1]] / one[q] - 1) * 100]
        if r and not any(abs(a - b) < .25 for a in r for b in p): raise RuntimeError("베시 %s 수주 %s가 회사가 적은 증감률과 안 맞음 %s %s" % (q, one[q], r, p))
        if q in cum and abs(cum[q] - sum(one["%dQ%s" % (i, q[2:])] for i in range(1, int(q[0]) + 1))) > .35: raise RuntimeError("베시 %s 누적 수주가 안 맞음" % q)
    d["besi"] = keep(d.get("besi"), {"x": [nm[k] for k in ks], "v": {"베시 신규 수주": [one[nm[k]] for k in ks]}}, "besi")


# 커밋에 남은 AI 도구 표시를 가리는 규칙과 62곳 목록은 공개 조사 CodeArchy/ai-authorship-study(2026.12)와 같다.
# 규칙은 CodeArchy 의 classifyCommit(MIT, Copyright (c) 2024 CodeArchy Contributors)을 파이썬으로 옮긴 것이고, 조사 뒤에 더해진 안티그래비티도 넣었다. 조사 숫자는 쓰지 않고 직접 센다
# 이름, 회사 메일 주소, 사람 이름과 헷갈리는지(회사 주소나 봇 계정일 때만), 이름 전체가 같아야 하는지
OSS_AI = [(re.compile(r"(?<![a-z0-9])(?:%s)(?![a-z0-9])" % "|".join(map(re.escape, n.split("|")))), n.split("|"), dm.split(), amb, ex) for n, dm, amb, ex in (
    ("mastra code|mastracode", "mastra.ai", 0, 0), ("claude", "anthropic.com", 1, 0), ("copilot", "", 0, 0), ("cursor|cursoragent", "cursor.com cursor.sh", 0, 0), ("codex", "", 0, 0), ("antigravity", "", 0, 0), ("gemini", "", 0, 0),
    ("aider", "aider.chat", 0, 0), ("devin", "", 1, 0), ("jules", "", 1, 0), ("windsurf|cascade", "windsurf.com codeium.com", 0, 0), ("openhands", "all-hands.dev", 0, 0), ("amazon q|amazon-q-developer", "", 0, 0), ("cline", "cline.bot", 0, 0),
    ("opencode", "opencode.ai", 0, 0), ("amp", "ampcode.com", 1, 1), ("continue|continue agent", "continue.dev", 1, 1), ("factory|factory-droid|droid", "factory.ai", 1, 1), ("coderabbitai|coderabbit", "", 1, 0), ("greptile", "", 1, 0),
    ("cubic-dev-ai", "", 1, 0), ("ellipsis-dev", "", 1, 0), ("codeflash-ai", "", 1, 0), ("open-swe", "", 1, 0))]
OSS_BY = re.compile(r"(?<![a-z0-9])(?:claude|codex|opencode|copilot|cursor|antigravity|gemini|aider|cline|amp|pi|devin|jules|windsurf|mastra code|continue|ai|agent|llm|model|gpt|chatgpt|openai|anthropic|opus|sonnet|haiku|fable|grok|llama|qwen|deepseek|glm|kimi|mistral)(?![a-z0-9])")
OSS_LINK = ("claude.ai/code/session_", "chatgpt.com/codex/tasks/", "ampcode.com/threads/", "opencode.ai/s/", "app.devin.ai/sessions/", "jules.google.com/session/")
OSS_BOT = re.compile(r"(dependabot|renovate|github-actions|greenkeeper|snyk-bot|pre-commit-ci|mergify|allcontributors|semantic-release-bot|changeset-bot|depfu|imgbot|web-flow)(\[bot\])?", re.I)   # 의존성 갱신·배포 봇은 분모에서도 뺀다
OSS = """vercel/next.js facebook/react microsoft/vscode microsoft/TypeScript vitejs/vite vitest-dev/vitest nestjs/nest expressjs/express prisma/prisma supabase/supabase n8n-io/n8n excalidraw/excalidraw shadcn-ui/ui
tailwindlabs/tailwindcss vercel/ai oven-sh/bun denoland/deno biomejs/biome sveltejs/svelte vuejs/core angular/angular nodejs/node withastro/astro remix-run/react-router microsoft/playwright storybookjs/storybook mui/material-ui
mastra-ai/mastra openai/codex google-gemini/gemini-cli cline/cline continuedev/continue django/django fastapi/fastapi pydantic/pydantic astral-sh/ruff astral-sh/uv langchain-ai/langchain huggingface/transformers home-assistant/core
python/cpython pandas-dev/pandas run-llama/llama_index BerriAI/litellm open-webui/open-webui golang/go kubernetes/kubernetes ollama/ollama hashicorp/terraform gohugoio/hugo grafana/grafana caddyserver/caddy rust-lang/rust tokio-rs/tokio
zed-industries/zed tauri-apps/tauri rails/rails laravel/framework spring-projects/spring-boot dotnet/runtime dotnet/aspnetcore ggml-org/llama.cpp""".split()
OSS_SHOW = {"VS Code": "microsoft/vscode", "판다스": "pandas-dev/pandas", "Node.js": "nodejs/node", "파이썬": "python/cpython"}
OSS_VER = 1                                                     # 규칙을 고치면 올린다. 처음부터 다시 센다


def oss_ai(name, mail, msg):
    """커밋에 AI 도구가 만들었거나 같이 만들었다는 표시가 있는가"""
    def tool(n, e):
        local, _, dom = e.rpartition("@"); bot = "[bot]" in n or "[bot]" in e
        bare = lambda t: t.removesuffix("[bot]").split("+", 1)[-1].strip()
        hit = lambda a: (bare(n) in a[1] or bare(local) in a[1]) if a[4] else bool(a[0].search(n) or a[0].search(local))
        return any(any(dom == x or dom.endswith("." + x) for x in a[2]) and (hit(a) or local in ("noreply", "no-reply", "donotreply", "do-not-reply")) or hit(a) and (bot or not a[3]) for a in OSS_AI)
    low = msg.lower(); name, mail = name.lower(), mail.lower()
    for l in low.split("\n"):
        l = l.strip().removeprefix("\U0001f916").strip()
        if l.startswith("co-authored-by:"):
            q = re.match(r"([^<]*)<([^>]*)>", l[15:])
            if tool(*((q[1].strip(), q[2].strip()) if q else (l[15:].strip(), ""))): return True
        if l.startswith(("generated with [claude code]", "generated with claude code", "made by [open swe]")): return True
        for t in ("assisted-by:", "made-with:", "ai-assisted:"):
            v = l[len(t):].strip()
            if l.startswith(t) and v and not re.match(r"(no|none|false|n/a)($|[ .])", v) and (t == "ai-assisted:" or OSS_BY.search(v)): return True
    return ("[bot]" in name or "[bot]" in mail) and tool(name, mail) or any(t in low for t in OSS_LINK) or low.startswith("aider: ")


def oss(d, raw):
    """유명 오픈소스 62곳의 커밋 가운데 AI 도구 표시가 남은 비중(합친 커밋 제외, 본 가지). 코드는 받지 않고 커밋 기록만 받는다. 날마다 최근 석 달만 다시 세고 그 전은 raw 에 굳힌다"""
    R = raw.get("oss", {})
    if R.get("ver") != OSS_VER: R = {"ver": OSS_VER, "v": {}}
    R = json.loads(json.dumps(R)); V = R["v"]
    end = (NOW - datetime.timedelta(hours=33)).date()           # 세계 표준시로 다 끝난 날까지
    x = span("2025-01", end.strftime("%Y-%m")); near = max("2025-01", add_m(x[-1], -2))

    def one(r):
        a = near if r in V else "2025-01"; day = datetime.date.fromisoformat(a + "-01")
        for i in range(3):
            with tempfile.TemporaryDirectory() as t:
                try:
                    subprocess.run(["git", "clone", "-q", "--bare", "--single-branch", "--no-tags", "--filter=tree:0", "--shallow-since=%s" % (day - datetime.timedelta(days=120)), "https://github.com/%s.git" % r, t], check=True, timeout=600, capture_output=True)
                    o = subprocess.run(["git", "-C", t, "log", "--no-merges", "--since=%sT00:00:00Z" % day, "--until=%sT23:59:59Z" % end, "--format=%ct%x1f%an%x1f%ae%x1f%B%x1e", "HEAD"], check=True, timeout=300, capture_output=True).stdout.decode("utf-8", "replace")
                    break
                except (subprocess.SubprocessError, OSError):
                    if i == 2: return r, None
                    # 그동안 새 커밋이 없는 곳은 깃이 오류를 낸다. 마지막 커밋이 정말 그 전인지 보고 0건으로 센다
                    if i == 1 and a > "2025-01":
                        with tempfile.TemporaryDirectory() as u:
                            try:
                                subprocess.run(["git", "clone", "-q", "--bare", "--depth=1", "--filter=tree:0", "https://github.com/%s.git" % r, u], check=True, timeout=300, capture_output=True)
                                if int(subprocess.run(["git", "-C", u, "log", "-1", "--format=%ct"], check=True, capture_output=True).stdout) < time.mktime((day - datetime.timedelta(days=100)).timetuple()): return r, {m: [0, 0] for m in x if m >= a}
                            except (subprocess.SubprocessError, OSError, ValueError): pass
                    time.sleep(15)
        c = {m: [0, 0] for m in x if m >= a}
        for z in o.split("\x1e"):
            p = z.lstrip("\n").split("\x1f", 3)
            if len(p) < 4 or OSS_BOT.fullmatch(p[1].strip()): continue
            m = datetime.datetime.fromtimestamp(int(p[0]), datetime.timezone.utc).strftime("%Y-%m")
            if m in c: c[m][0] += 1; c[m][1] += oss_ai(*p[1:])
        return r, c
    with concurrent.futures.ThreadPoolExecutor(8) as ex: got = dict(ex.map(one, OSS))
    lost = [r for r in OSS if got[r] is None]
    if len(lost) > 3 or any(r not in V for r in lost): raise RuntimeError("오픈소스 커밋 urlopen: 못 받은 곳 %s" % lost)
    if lost: print("::warning::오픈소스 커밋: 못 받아 앞서 센 값을 씀 %s" % lost)
    for r in OSS: V.setdefault(r, {}).update(got[r] or {})
    if end.day < 7: x.pop()                                     # 달이 막 바뀌면 며칠 모일 때까지 기다린다
    al, md = [], []
    for m in x:
        w = [V[r][m] for r in OSS if V[r].get(m, [0])[0]]
        al.append(round(100 * sum(b for _, b in w) / sum(a for a, _ in w), 1))
        md.append(round(statistics.median(100 * b / a for a, b in w if a >= 10), 1))       # 한 달 커밋이 10건은 돼야 비중을 본다
    full = x[-1] if end.strftime("%Y-%m") != x[-1] else x[-2]
    n = sum(V[r].get(full, [0])[0] for r in OSS)
    if n < 15000 or al[x.index(full)] < al[x.index(full) - 1] * .5: raise RuntimeError("오픈소스 커밋: 값이 이상함 %d건 %s" % (n, al[-5:]))
    raw["oss"] = R
    d["oss"] = {"x": x, "v": {"62곳 합계": al, "62곳 중간값": md}, "p": {k: [round(100 * V[r][m][1] / V[r][m][0], 1) if V[r].get(m, [0])[0] >= 10 else None for m in x] for k, r in OSS_SHOW.items()}, "to": end.isoformat()}


LAG = {"flash": 1, "cnpower": 4, "repos": 1, "oss": 1, "night": 1, "lobby": 5, "startup": 2, "kcs": 2, "nl": 3, "us": 3, "tw": 2, "ppi": 2, "elec": 3, "copper": 2, "plant": 3, "job": 2, "twx": 2, "swe": 2, "uk": 7, "paper": 3, "hire": 1, "hub": 2, "px": 2, "ip": 2, "fuel": 2, "state": 4, "layoff": 2, "sevco": 2, "elecp": 4,
       "cloud": 6, "rpo": 6, "rpom": 6, "rpop": 6, "rpos": 6, "rpoe": 6, "capcfo": 6, "dep": 6, "invd": 6, "opt": 6, "sto": 6, "pow": 6, "soft": 6, "bea": 7, "gov": 7, "debt": 6,
       "dc": 6, "mu": 6, "dell": 6, "dello": 6, "eme": 6, "emeb": 6, "anet": 6, "besi": 5, "cls": 6, "cien": 6, "rli": 3, "aeih": 4, "aeis": 4, "mcp": 2, "expl": 3, "rps": 5, "bics": 5, "mlp": 5, "mlt": 8, "paper2": 3, "aph": 5, "fixb": 5, "fixt": 6, "cnsh": 6, "net": 6, "gen": 6, "oci": 6,
       "sek": 6, "csco": 6, "hdd": 6, "fcf": 6, "sbc": 6, "cust": 6, "book": 5, "tsm": 6, "tsmn": 6, "fbil": 5, "gads": 5, "cloudm": 5, "metad": 5, "gasb": 5, "gaso": 5, "mpsv": 5, "fabc": 5, "fabcy": 5, "pltr": 5, "pltc": 5, "pltry": 5, "pltcy": 5, "util": 5, "adv": 5, "tery": 6, "amat": 5, "amaty": 5, "bookt": 5, "nrr": 6, "nrrs": 6, "fast": 5, "aivul": 5, "govs": 7, "twe": 3, "two": 2, "jpx": 3, "jpc": 3, "twm": 2, "eci": 4, "ecic": 4, "lease": 6, "nvsup": 6, "dlr": 6}


def stale(d, keys=None):
    out = []
    for k, n in LAG.items():
        if keys is not None and k not in keys: continue
        if k not in d: out.append(k + " 없음"); continue
        x = (d[k]["반도체"] if k == "flash" else d[k])["x"][-1]
        if "Q" in x: x = "20%s-%02d" % (x[2:], int(x[0]) * 3)
        if "H" in x: x = "20%s-%02d" % (x[2:], int(x[0]) * 6)
        if x[:7] < add_m(THIS, -n): out.append("%s %s 까지뿐" % (k, x))
    return out


JOBS = ["twx", "twm", "two", "jpx", "epoch", "eci", "rli", "aei", "mcp", "expl", "rps", "webs", "beige", "lobby", "repos", "oss", "cnpower", "aispend", "startup", "bics", "mlp", "mlt", "hub", "seg", "flash", "kcs", "nl", "us", "tw", "cloud", "rpo", "cash", "peers", "fred", "copper", "plant", "layoff", "sevco", "gov", "debt", "night", "elecp",
        "csco", "fcf", "cust", "nrr", "book", "tsm", "fbil", "gads", "cloudm", "metad", "gast", "mpsv", "fabc", "pltr", "util", "tst", "hdd", "dello", "eme", "anet", "cien", "cls", "aph", "besi", "fix", "amat", "lease", "nvsup", "dlr", "fast", "aivul", "govs", "twe"]


def main():
    want = [a for a in sys.argv[1:] if a in JOBS] or JOBS
    load = lambda p: json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    d, raw, bad, shut = load(DATA), load(RAW), [], set()
    todo = want
    for turn in (1, 2):                                         # 잠깐 끊긴 곳은 2분 뒤 한 번 더
        bad = []
        for name in todo:
            t = time.time()
            old = json.dumps(d)
            try:
                globals()[name](d, raw)
                raw.setdefault("_ok", {})[name] = NOW.strftime("%Y-%m-%d")
                print(name, "확인 완료 %.0f초" % (time.time() - t), flush=True)
            except Exception as e:
                d = json.loads(old)
                if refused(e) and name in LAG and name in d:       # 우리 접속을 거절하는 곳: 다시 두드리지 않고 전 값을 둔다
                    shut.add(name); lv = level(stale(d, [name]), NOW)
                    if lv == "error": bad.append(name)
                    print("::%s::%s 접속 거절 (기존 값 유지, %s까지): %r" % (lv, name, d[name]["x"][-1], e), flush=True)
                    continue
                # 저쪽 서버가 잠깐 안 열린 것은 이틀까지 경고로만 남기고 다음 날 다시 받는다. 그보다 길거나 다른 까닭이면 실패다
                net = re.search(r"timed out|urlopen|Connection|RemoteDisconnected|HTTP Error 5\d\d", repr(e))
                last = raw.get("_ok", {}).get(name, "")
                soft = turn == 2 and net and last >= (NOW - datetime.timedelta(days=2)).strftime("%Y-%m-%d")
                if not soft: bad.append(name)
                print("::%s::%s 갱신 실패 (기존 값 유지): %r" % ("error" if turn == 2 and not soft else "warning", name, e), flush=True)
        if not bad or turn == 2: break
        time.sleep(120); todo = bad
    d["at"] = NOW.strftime("%Y-%m-%d %H:%M")
    for p, j in ((DATA, d), (RAW, raw)):
        open(p, "w", encoding="utf-8").write(json.dumps(j, ensure_ascii=False, separators=(",", ":"), sort_keys=p == RAW))
    old = stale(d, set(LAG) - shut) if len(want) == len(JOBS) else []
    if old: print("::error::새 숫자가 제때 안 나옴:", old)
    if bad or old: sys.exit(1)


if __name__ == "__main__":
    main()
