"""Guru Samurai 자료 갱신. GitHub Actions(.github/workflows/guru-samurai.yml)가 돌린다.

미국 증권거래위원회(SEC) 원본만 쓴다.
  13F-HR     분기말 보유 종목 → f/<펀드>.json (1Q18부터)
  13D·13G    지분 5% 넘으면 내는 공시 → dg.json (400일치), 그중 200일치가 guru.json 의 dg
  결제 불이행 파일   CUSIP → 종목 코드 (cusip.json 에 쌓는다)
화면이 읽는 것: guru.json 요약, stock.json 종목마다 누가 언제 몇 %, v/<펀드>.json 펀드 화면
split.json(주식 분할)과 perf.json(수익률)은 분기에 한 번 scout.py 가 만든다
사용: python3 update.py [펀드 …]   (없으면 전부. 아무 펀드도 아닌 말을 주면 받지 않고 있는 자료로 화면 자료만 다시 만든다)
"""
import collections, concurrent.futures, datetime, functools, io, json, math, os, re, statistics, sys, threading, time, urllib.request, zipfile
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"
KST = datetime.timezone(datetime.timedelta(hours=9))
START = "2018-03-31"
XML = "2024-12-01"                                       # 13D·13G 를 읽을 수 있는 꼴(XML)로 내기 시작한 때

# (주소, 부르는 이름, 회사, 사람, 묶음, CIK 들, 소개). 위에 있을수록 화면에서도 위에 나온다. 새 펀드는 한 줄만 더하면 된다.
# 묶음은 매크로·테크·가치·행동주의·바이오·기업·개인 여섯 가운데 하나. 13F 없이 5% 공시만 내는 사람은 CIK 자리를 비우고 ALSO 에 적는다
STYLES = ("매크로", "테크", "가치", "행동주의", "바이오", "기업·개인")
FUNDS = [
    ("duquesne", "드러켄밀러", "듀케인", "스탠리 드러켄밀러", "매크로", [1536411], "소로스와 파운드를 공매도해 이름을 알린 매크로 투자자. 지금은 자기 돈만 굴림"),
    ("appaloosa", "테퍼", "아팔루사", "데이비드 테퍼", "매크로", [1656456], "2009년 은행주로 약 70억 달러를 번 투자자. 요즘은 반도체와 빅테크에 집중"),
    ("berkshire", "버크셔", "버크셔 해서웨이", "그레그 에이블", "가치", [1067983], "워런 버핏(26년 12월 별세)이 60년 키운 회사. 26년 1월부터 에이블이 맡음"),
    ("pershing", "애크먼", "퍼싱스퀘어", "빌 애크먼", "행동주의", [1336528, 2026053], "대형주 10여 개만 골라 몇 년씩 들고 경영에 목소리를 냄. 26년 뉴욕증시에 상장"),
    ("atreides", "개빈 베이커", "아트레이데스", "개빈 베이커", "테크", [1777813], "피델리티에서 기술주 펀드를 굴리던 사람이 세운 AI 펀드. 팟캐스트에서 생각을 자주 밝힘"),
    ("coatue", "코투", "코투", "필리프 라퐁", "테크", [1135730], "대형 기술주 펀드. 상장 전 AI 회사에도 투자"),
    ("tci", "TCI", "TCI", "크리스 혼", "가치", [1647251], "비자, 무디스처럼 경쟁자가 적은 회사 10여 개를 몇 년씩 보유. 경영에 압박도 함"),
    ("whalerock", "웨일록", "웨일록", "알렉스 새서도트", "테크", [1387322], "기술주만 다루는 보스턴 헤지펀드"),
    ("elliott", "엘리엇", "엘리엇", "폴 싱어", "행동주의", [1791786, 1048445], "세계에서 가장 활발한 행동주의 펀드. 삼성, 현대차와도 맞붙음"),
    ("altimeter", "알티미터", "알티미터", "브래드 거스너", "테크", [1541617], "실리콘밸리 기술주 펀드. 팟캐스트 BG2에서 AI에 대한 생각을 밝힘"),
    ("tiger", "타이거글로벌", "타이거글로벌", "체이스 콜먼", "테크", [1167483], "줄리언 로버트슨의 제자가 세운 기술주 펀드. 큰 종목을 오래 들고 감"),
    ("hh", "돤융핑", "H&H", "돤융핑", "가치", [1759760], "오포와 비보의 뿌리인 BBK를 세운 사업가. 자기 돈으로 애플 같은 몇 종목을 오래 보유"),
    ("nvidia", "엔비디아", "엔비디아", "회사가 투자한 주식", "기업·개인", [1045810], "엔비디아가 직접 보유한 주식. 스페이스X, 인텔, 코어위브 같은 AI 협력사에 넣은 돈"),
    ("himalaya", "리 루", "히말라야", "리 루", "가치", [1709323], "찰리 멍거가 돈을 맡긴 중국계 가치투자자. 몇 종목만 아주 오래 보유"),
    ("baker", "베이커브라더스", "베이커브라더스", "줄리언·펠릭스 베이커", "바이오", [1263508], "형제가 2000년에 세운 가장 큰 바이오 전문 펀드. 한번 사면 몇 년씩 보유"),
    ("softbank", "소프트뱅크", "소프트뱅크", "손정의", "기업·개인", [1065521], "손정의가 이끄는 일본 투자회사가 보유한 미국 주식. 25년에 산 인텔이 가장 큼"),
    ("viking", "할보르센", "바이킹글로벌", "안드레아스 할보르센", "테크", [1103804], "1999년에 세운 타이거 계열 대형 펀드. 80종목 안팎에 나눠 담고 AI 주식은 조심스럽게 봄"),
    ("greenlight", "아인혼", "그린라이트", "데이비드 아인혼", "가치", [1489933, 1079114], "리먼을 공매도해 유명해진 가치투자자. 공매도와 선물은 공시에 안 보임"),
    ("sa", "아셴브레너", "시추에이셔널 어웨어니스(SA)", "레오폴드 아셴브레너", "테크", [2045724], "오픈AI 출신이 세운 AI 펀드. 26년 7월 한 달에 67% 잃고 주식 대부분을 처분함"),
    ("thirdpoint", "댄 로브", "서드포인트", "댄 로브", "행동주의", [1040273], "경영진에게 보내는 독한 편지로 유명한 행동주의 투자자. 요즘은 종목을 자주 바꿈"),
    ("icahn", "아이칸", "아이칸엔터프라이즈", "칼 아이칸", "행동주의", [921669], "1980년대부터 이름난 기업사냥꾼. 보유액 대부분이 자기 회사 주식이라 그 밖의 종목만 보여 줌"),
    ("paulson", "존 폴슨", "폴슨앤코", "존 폴슨", "매크로", [1035674], "07년 미국 집값 하락에 걸어 큰돈을 번 투자자. 지금은 금광과 제약주를 오래 보유"),
    ("baupost", "클라만", "바우포스트", "세스 클라만", "가치", [1061768], "가치투자 책 '안전마진'의 저자. 싼 주식을 골라 담음"),
    ("thiel", "피터 틸", "틸 매크로", "피터 틸", "매크로", [1562087], "페이팔 공동창업자의 개인 펀드. 몇 종목만 들고 자주 통째로 바꿈"),
    ("soros", "소로스", "소로스펀드", "조지 소로스 가문", "매크로", [1029160], "소로스 가문의 돈을 굴림. 지금은 돈 피츠패트릭이 맡아 200여 종목에 분산"),
    ("discovery", "시트론", "디스커버리", "롭 시트론", "매크로", [1389507], "아르헨티나 같은 신흥국에 크게 거는 매크로 펀드. 23년 48%, 24년 52%, 25년 37% 수익"),
    ("slatepath", "슬레이트패스", "슬레이트패스", "데이비드 그린스펀", "매크로", [1559706], "업종을 안 가리고 40여 종목에 투자하는 뉴욕 펀드"),
    ("fairmount", "페어마운트", "페어마운트", "피터 하윈·토마스 키셀락", "바이오", [1802528], "신약사를 직접 세워 키우는 펀드. 그중 아포지는 애브비가 109억 달러에 인수"),
    ("vara", "VARA", "밸류얼라인드(VARA)", "벤 호스킨·데이비드 필드", "테크", [1963565], "퀀트 출신 둘이 세운 AI 전문 펀드. 25년 113% 벌고 26년 7월 44%, 10월 33% 잃음"),
    ("avoro", "아보로", "아보로", "베자드 아가자데", "바이오", [1633313], "이뮤노메딕스 이사회를 장악해 210억 달러 매각까지 이끈 펀드. 30종목 안팎에 집중"),
    ("baron", "배런", "배런캐피털", "론 배런", "테크", [1017918], "1982년에 세운 성장주 운용사. 테슬라와 스페이스X를 오래 들고 감. 스페이스X가 3분의 1 넘음"),
    ("fundsmith", "테리 스미스", "펀드스미스", "테리 스미스", "가치", [1569205], "좋은 회사를 사서 가만히 들고 가던 영국 운용사. 5년 연속 지수에 뒤진 뒤 1H26에 절반을 갈아탐"),
    ("glenview", "글렌뷰", "글렌뷰", "래리 로빈스", "가치", [1138995], "병원, 약국, 건강보험 주식에 크게 거는 미국 헤지펀드. 26년 9월까지 26% 수익"),
    ("cooperman", "쿠퍼먼", "오메가", "리언 쿠퍼먼", "가치", [898382, 898202], "골드만 자산운용을 이끌던 원로 가치투자자. 18년 말부터 자기 돈만 굴림"),
    ("fairfax", "왓사", "페어팩스", "프렘 왓사", "가치", [915191], "캐나다 보험회사 페어팩스를 세운 가치투자자. 08년 금융위기에 걸어 20억 달러 넘게 벎"),
    ("peconic", "피코닉", "피코닉", "빌 하니시", "가치", [1050464], "전력망과 통신망을 까는 공사 회사 몇 곳에 거의 다 걸고 오래 보유"),
    ("jericho", "제리코", "제리코", "조시 레스닉", "테크", [1525234], "기술, 미디어, 통신주에 집중하는 미국 헤지펀드"),
    ("d1", "D1", "D1", "댄 선하임", "테크", [1747057], "바이킹 출신이 세운 펀드. 20년에 상장 전이던 스페이스X를 사서 크게 들고 있음"),
    ("trian", "펠츠", "트라이언", "넬슨 펠츠", "행동주의", [1345471], "P&G, 디즈니와 이사 자리를 다툰 행동주의 투자자. 몇 종목만 오래 보유"),
    ("cohen", "라이언 코언", "게임스톱", "라이언 코언", "행동주의", [], "개인투자자들이 따르는 게임스톱 CEO. 26년 게임스톱 돈으로 이베이 지분을 9% 넘게 삼"),
    ("greenoaks", "그린옥스", "그린옥스", "닐 메타", "테크", [1840735], "카바나와 쿠팡에 몰아 오래 들고 가는 펀드. 쿠팡 일로 한국 정부에 국제중재 의향서를 냄"),
    ("ra", "RA캐피탈", "RA캐피탈", "피터 콜친스키", "바이오", [1346824], "상장 전후 바이오에 모두 투자. 26년 벤처 투자 건수 1위. 지씨셀 관계사 아티바의 최대주주"),
    ("analog", "아날로그센추리", "아날로그센추리", "발 즐라테프", "테크", [1753384], "반도체와 하드웨어 20여 종목을 비슷한 크기로 담는 뉴욕 펀드"),
    ("lingotto", "링고토", "링고토", "마테오 스콜라리", "가치", [1732768], "페라리 대주주 아넬리 가문이 만든 운용사. 에너지, 제약 같은 종목을 몇 년씩 보유"),
    ("bvf", "BVF", "BVF", "마크 램퍼트", "바이오", [1056807], "1993년부터 바이오 소형주를 사서 길게 들고 가는 펀드. 5% 넘는 지분 공시가 잦음"),
    ("starboard", "스타보드", "스타보드", "제프 스미스", "행동주의", [1517137], "중형 기술주와 소비재 지분을 사서 이사 교체를 요구하는 행동주의 펀드"),
    ("rv", "롭 비날", "RV캐피탈", "롭 비날", "가치", [1766596], "스위스에 있는 집중 투자 펀드. 열 종목 안팎을 오래 들고 감"),
    ("tcgx", "TCGX", "TCGX", "첸 유", "바이오", [1839948], "비보캐피탈 출신이 21년에 세운 펀드. 상장 직전 신약사에 넣고 상장 뒤에도 보유"),
    ("valueact", "밸류액트", "밸류액트", "메이슨 모핏·롭 헤일", "행동주의", [1418814], "이사회에 들어가 조용히 회사를 바꾸는 행동주의 펀드. 대형주 20개 안팎 보유"),
    ("helikon", "헬리콘", "헬리콘", "페데리코 리조", "가치", [1839497], "금과 은 광산주를 크게 담는 런던 펀드"),
    ("lonepine", "론파인", "론파인", "데이비드 크레이버", "테크", [1061165], "스티븐 맨델이 세운 타이거 계열 펀드. 2Q26에 51% 벌고 3Q26에 31% 잃음"),
    ("perceptive", "퍼셉티브", "퍼셉티브", "조셉 에델만", "바이오", [1224962], "1999년에 세운 대표적인 바이오 헤지펀드. 25년 수익률 82%"),
    ("rtw", "RTW", "RTW", "로드 웡", "바이오", [1493215], "의대 출신이 세운 바이오 펀드. 상장 전 신약사에도 투자하고 런던에 상장 펀드도 둠"),
    ("kopernik", "코페르닉", "코페르닉", "데이브 아이벤", "가치", [1599814], "금광, 가스, 신흥국의 싼 주식을 사는 운용사. KT를 10년 넘게 들고 있음"),
    ("avala", "아발라", "아발라", "디비야 네티미", "테크", [1948899], "바이킹 출신이 세운 헤지펀드. 23년부터 3년 연속 20% 넘는 수익"),
    ("orbimed", "오비메드", "오비메드", "칼 고든·카터 닐드", "바이오", [1055951], "약 210억 달러를 굴리는 헬스케어 전문 투자사. 비상장 투자가 많아 13F는 일부만 보여 줌"),
    ("dragoneer", "드래고니어", "드래고니어", "마크 스태드", "테크", [1602189], "상장 전후 성장주를 함께 사는 샌프란시스코 펀드. 26년 SK하이닉스를 크게 담음"),
    ("caligan", "캘리건", "캘리건", "데이비드 존슨", "바이오", [1727492], "소수 바이오주에 집중하고 이사회에도 직접 들어가는 펀드"),
    ("venrock", "벤록", "벤록", "봉 고·니미시 샤", "바이오", [1615982, 1738053, 1602263], "록펠러 가문이 세운 벤록에서 상장 바이오주를 맡는 펀드"),
    ("ark", "캐시 우드", "아크", "캐시 우드", "테크", [1697748], "테슬라를 오래 밀어온 ETF 운용사. 무엇을 사고팔았는지 날마다 공개함"),
    ("cas", "클리프 소신", "CAS", "클리프 소신", "가치", [1697591], "카바나 한 종목에 거의 다 건 투자자. 22년 폭락 때 주식을 두 배로 늘려 크게 벎"),
    ("gendell", "젠델", "톤틴", "제프리 젠델", "기업·개인", [1056581], "전기공사 회사 IES를 오래 들고 의장까지 맡은 투자자. 보유액 대부분이 IES"),
    ("dalal", "파브라이", "달랄스트리트", "모니시 파브라이", "가치", [1549575], "버핏을 본떠 몇 종목에만 크게 거는 가치투자자. 석탄과 시추 회사에 집중"),
    ("ecor1", "에코R1", "에코R1", "올레그 노델만", "바이오", [1587114], "BVF 출신이 소수 종목에 크게 싣는 바이오 펀드"),
    ("alphabet", "알파벳", "알파벳(구글)", "회사가 투자한 주식", "기업·개인", [1652044], "구글 모회사가 직접 보유한 주식. 일찍 투자한 스페이스X가 거의 전부"),
    ("amd", "AMD", "AMD", "회사가 투자한 주식", "기업·개인", [2488], "AMD가 직접 보유한 주식. 스페이스X, 세레브라스 같은 AI 관련 회사"),
]

assert all(F[4] in STYLES for F in FUNDS), "묶음 이름은 %s 가운데 하나" % ", ".join(STYLES)          # 화면의 탭이 이 이름으로 나뉜다
# 13D·13G 를 13F 와 다른 신고 번호로 내는 곳
ALSO = {"dalal": [1173334], "thiel": [1211060, 1426012], "elliott": [904495], "coatue": [1279618], "softbank": [1755163], "greenlight": [1240451], "paulson": [2168007], "valueact": [1418812], "bvf": [918923],
        "dragoneer": [1646303], "tcgx": [1969280, 1839947, 2062816], "venrock": [1738048, 1602264], "gendell": [1276922, 948904], "cohen": [1767470, 1822844, 1326380]}
# 자기 회사 주식은 명세에서도 지분 공시에서도 뺀다. 넣으면 투자한 종목이 안 보인다(퍼싱스퀘어 3Q26 명세의 3분의 1이 26년에 상장한 자기 주식)
OWN = {"berkshire": ["BRKB"], "nvidia": ["NVDA"], "pershing": ["PS", "PSUS"], "icahn": ["IEP", "CVI", "UAN"], "thirdpoint": ["Third Point Private Capital Income Fund", "Third Point Private Capital Partners"]}

_lock, _next, BAD = threading.Lock(), [0.0], []           # BAD 는 받지 못한 것. 나머지로 화면을 만들고 끝에 실패로 알린다


def get(url, timeout=60, tries=4):
    """SEC 는 1초에 10번까지 받는다. 여유를 두고 6번"""
    err = None
    for i in range(tries):
        with _lock:
            w = max(0, _next[0] - time.time()); _next[0] = max(time.time(), _next[0]) + 1 / 6
        time.sleep(w)
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=timeout).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: raise
            err = e
        except Exception as e:
            err = e
        time.sleep(4 * (i + 1))
    raise RuntimeError("%s 실패: %s" % (url, err))


def load(name, default):
    p = os.path.join(HERE, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else default


def save(name, d):
    p = os.path.join(HERE, name)
    json.dump(d, open(p + ".t", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); os.replace(p + ".t", p)


qn = lambda day: "%dQ%s" % ((int(day[5:7]) + 2) // 3, day[2:4])


def filings(cik):
    """[(양식, 제출일, 기준일, 접수번호, 문서)]"""
    d = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % cik))
    R = [d["filings"]["recent"]]
    for f in d["filings"]["files"]:
        if f["filingTo"] >= START: R.append(json.loads(get("https://data.sec.gov/submissions/" + f["name"])))
    return d["name"], [t for r in R for t in zip(r["form"], r["filingDate"], r["reportDate"], r["accessionNumber"], r["primaryDocument"])]


loc = lambda e: e.tag.split("}")[-1]


def table(cik, acc, end):
    """({CUSIP: [이름, 금액, 주식 수]}, {콜: 금액, 풋: 금액}, 정정 방식). 다 팔고 '0주'로 낸 분기는 빈 표가 온다"""
    B = "https://www.sec.gov/Archives/edgar/data/%d/%s/" % (cik, acc.replace("-", ""))
    n = [a["name"] for a in json.loads(get(B + "index.json"))["directory"]["item"] if a["name"].lower().endswith(".xml")]
    H, opt, px, kind, rows, seen = {}, collections.Counter(), [], "", "?", False
    for name in n:
        t = ET.fromstring(get(B + name))
        if loc(t) == "edgarSubmission":
            g = {loc(e): (e.text or "").strip() for e in t.iter()}; kind, rows = g.get("amendmentType", "").upper(), g.get("tableEntryTotal", "?"); continue
        if loc(t) != "informationTable": continue
        seen = True
        for r in t:
            v = {loc(e): (e.text or "").strip() for e in r.iter()}
            num = lambda *ks: sum(float((v.get(k) or "0").replace(",", "")) for k in ks)
            c, val, sh = v["cusip"].upper().zfill(9), num("value"), num("sshPrnamt")
            if val > 0 and not sh: sh = num("Sole", "Shared", "None")                # 주식 수 칸에 0을 적고 의결권 칸에만 진짜 수를 적은 곳(소프트뱅크 1Q21)
            if c in STOCK: v["sshPrnamtType"] = "SH"
            if v.get("sshPrnamtType") == "SH" and sh > 0 and val > 0: px.append(val / sh)
            o = v.get("putCall") or (v.get("titleOfClass", "") if sh % 100 == 0 and re.search(OPT, v.get("titleOfClass", "").upper()) else "")
            if o: opt["콜" if "CALL" in o.upper() else "풋"] += val; continue
            if v.get("sshPrnamtType") != "SH" or sh <= 0 or re.search(r"\b(NOTES?|BONDS?|DEBT|DBCV)(?![A-Z])", v.get("titleOfClass", "").upper()): continue          # 전환사채 원금은 주식이 아니다. 주식이라고 잘못 적은 곳도 있다(베이커 1Q26, RTW 1Q20 의 NOTE4.500%)
            if not c.strip("0"): c = "0:" + v["nameOfIssuer"].upper()          # 번호 없는 주식. 회사마다 따로 둔다
            c = TYPO.get((c, v["nameOfIssuer"].upper()), c)
            h = H.setdefault(c, [v["nameOfIssuer"], 0, 0]); h[1] += val; h[2] += sh
    if not seen and rows != "0": raise RuntimeError("보유표가 없음 " + acc)
    # 23년 전에는 천 달러 단위, 뒤로는 달러 단위인데 아직 천 달러로 내는 곳이 있다(듀케인). 한 주 값의 가운데가 0.5보다 작으면 천 달러다
    k = 1000 if (statistics.median(px) < .5 if px else end < "2022-12-31") else 1
    for h in H.values(): h[1] *= k
    return H, {a: b * k for a, b in opt.items()}, kind


def one(cik, fs, end):
    """한 신고 번호가 한 분기에 낸 것(정정·추가분까지)을 합친 (보유, 옵션)"""
    H, O = {}, {}
    for day, form, acc in fs:
        h, o, kind = table(cik, acc, end); again = sum(c in H and abs(H[c][2] - s) <= .005 * s for c, (_, _, s) in h.items())
        if form.endswith("/A") and "NEW" in kind and not (H and 2 * again >= len(H)):          # '추가분'이라면서 전부 다시 낸 것(밸류액트 3Q24)은 바꿔 낸 것으로 본다
            for c, (n, v, s) in h.items():
                if c in H and abs(H[c][2] - s) < 1: continue
                e = H.setdefault(c, [n, 0, 0]); e[1] += v; e[2] += s
            for a, b in o.items(): O[a] = O.get(a, 0) + b
        elif h or not H: H, O = h, o
    return H, O


def fund(F):
    """펀드 하나: 새로 나온 분기만 받아 f/<주소>.json 에 붙인다"""
    fid, name, ciks = F[0], F[1], F[5]
    raw, dg, per = load("f/%s.json" % fid, {"raw": {}})["raw"], [], {}
    for cik in ciks + ALSO.get(fid, []):
        sec, L = filings(cik)
        for form, day, end, acc, doc in L:
            if form in ("13F-HR", "13F-HR/A") and end >= START and cik in ciks and acc not in WRONG: per.setdefault(end, {}).setdefault(cik, []).append((day, form, acc))
            if re.match(r"(SC|SCHEDULE) 13[DG]", form) and day >= XML and doc.endswith(".xml"): dg.append((day, form, cik, acc))
    for end, by in sorted(per.items()):
        key = " ".join("+".join(a for _, _, a in sorted(fs)) for fs in by.values())
        if raw.get(end, {}).get("k") == key: continue
        H, O = {}, {}
        for cik, fs in by.items():
            h, o = one(cik, sorted(fs), end); s, b = sorted((h, H), key=len)
            if s and 2 * sum(c in b and abs(b[c][2] - s[c][2]) < 1 for c in s) >= len(s): H, O = (h, o) if b is h else (H, O); continue       # 신고 번호를 바꾸면서 같은 것을 두 번 냈으면 하나만
            for c, (n, v, x) in h.items(): e = H.setdefault(c, [n, 0, 0]); e[1] += v; e[2] += x          # 법인마다 나눠 냈으면 더한다(퍼싱스퀘어 2Q25~1Q26)
            for a, x in o.items(): O[a] = O.get(a, 0) + x
        raw[end] = {"k": key, "day": min(d for fs in by.values() for d, _, _ in fs), "h": {c: [n, round(v / 1e6, 3), round(x)] for c, (n, v, x) in H.items()}, "o": {a: round(x / 1e6, 1) for a, x in O.items()}}
    if not raw and ciks: raise RuntimeError("13F 가 없음")
    if raw: print(name, sec, len(raw), "분기", max(raw), round(sum(h[1] for h in raw[max(raw)]["h"].values())), "mil USD", flush=True)
    return fid, {"raw": dict(sorted(raw.items()))}, dg


def notice(b):
    """13D·13G 원문(XML). 제어문자, 홀로 쓴 &, 덜 닫힌 꼬리표를 고치고 읽는다. (꼬리표 이름으로 글을 찾는 함수, 회사 이름, CUSIP, 회사 번호, 지분율)"""
    t = ET.fromstring(re.sub(rb"(</[\w:]+)\s*(?=<)", rb"\1>", re.sub(rb"[\x00-\x08\x0b\x0c\x0e-\x1f]|&(?!#?\w+;)", b" ", b))); g = lambda *k: [(e.text or "").strip() for e in t.iter() if loc(e) in k and (e.text or "").strip()]
    p = [float(x) for x in g("classPercent", "percentOfClass") if re.fullmatch(r"\d*\.?\d+|\d+\.", x)]; n, c, i = g("issuerName"), g("issuerCusip", "issuerCusipNumber", "issuerCUSIP"), g("issuerCIK", "issuerCik")
    return g, n[0] if n else "", re.sub(r"\W", "", c[0]).upper().zfill(9) if c else "", int(i[0]) if i and i[0].isdigit() else 0, max(p) if p else None


def holders(F, dg, seen):
    """13D·13G 원문(XML)에서 회사 이름과 지분율. 앞 공시와 견주려고 24년 12월 것부터 모두 읽는다"""
    out = []
    for day, form, cik, acc in sorted(dg, reverse=True):
        m = {"m": 1} if form.endswith("/A") else {}          # 앞서 낸 것을 고쳐 낸 공시
        if (F[0], acc, cik) in seen: out.append({**seen[F[0], acc, cik], **m}); continue
        try:
            x = get("https://www.sec.gov/Archives/edgar/data/%d/%s/primary_doc.xml" % (cik, acc.replace("-", ""))); _, n, c, i, p = notice(x)
        except Exception as e:
            print("13D/G 못 읽음", F[1], acc, e, flush=True); continue
        both = re.search(r"hold (\d+(?:\.\d+)?)% [^.<]*in the aggregate", x.decode("utf-8", "ignore"))       # 운용사 둘이 나눠 들고 있으면 합친 숫자를 글로 적는다(오비메드)
        if n and p is not None: out.append({"a": acc, "d": day, "f": F[0], "n": n, "c": c, "i": i, "p": float(both[1]) if both else p, "k": "D" if "13D" in form else "G", "cik": cik, **m})
    return out


@functools.lru_cache(None)
def fails():
    """SEC 결제 불이행 파일 {202609b: 주소}. 폴더가 달마다 조금씩 달라서 목록 화면에서 읽는다"""
    h = get("https://www.sec.gov/data-research/sec-markets-data/fails-deliver-data").decode("utf-8", "ignore")
    L = {k: "https://www.sec.gov" + u for u, k in re.findall(r'href="([^"]*cnsfails(\d{6}[ab])[^"]*\.zip)"', h)}
    if len(L) < 200: raise RuntimeError("결제 불이행 파일 목록을 못 읽음")
    return L


def symbols(want):
    """CUSIP → 종목 코드. SEC 결제 불이행 파일에 둘이 같이 적혀 있다. 처음 보는 CUSIP 은 새 파일부터 옛 파일로 끝까지 찾고,
    못 찾은 것("")은 새 파일이 나올 때마다 다시 찾는다. "~" 는 마지막으로 본 파일"""
    M = load("cusip.json", {}); old = M.get("~", ""); first = {c for c in want if c not in M}; miss = {c for c in want if M.get(c) == ""}
    try: files = fails() if first or miss else {}
    except Exception as e: BAD.append("결제 불이행 파일: %s" % e); print("결제 불이행 파일 못 읽음", e, flush=True); files = {}       # 못 찾은 번호는 회사 이름으로 보이고 다음에 다시 찾는다
    try:
        for i, f in enumerate(sorted(files, reverse=True)):
            left = first | miss if f > old else first
            if not left: break
            if i > 13 and not (f[4:6] in ("03", "06", "09", "12") and f[-1] == "b"): continue       # 옛 파일은 분기에 하나씩
            z = zipfile.ZipFile(io.BytesIO(get(files[f])))
            for ln in z.read(z.namelist()[0]).decode("latin-1").splitlines()[1:]:
                p = ln.split("|")
                if len(p) > 4 and p[1] in left: M[p[1]] = p[2].strip(); left.discard(p[1]); first.discard(p[1]); miss.discard(p[1])
        if files: M.update(dict.fromkeys(first, "")); M["~"] = max(files); save("cusip.json", dict(sorted(M.items())))          # 어디에도 없으면 빈칸으로 두고 이름으로 보인다
    except Exception as e: BAD.append("결제 불이행 파일 %s: %s" % (f, e)); print("결제 불이행 파일 못 읽음", f, e, flush=True)
    M.pop("~", None); M.update({c: c for c in load("corp.json", {}).get("twin", ()) if c in M}); one = {(c[:6], t) for c, t in M.items()}          # 스팩이 주식과 신주인수권을 묶어 판 것(RTPYU)은 풀리면 주식(RTPY)이 된다. 같은 종목으로 센다
    return {c: next((x for x in (t[:-1], t[:-1] + "F") if t[-1:] == "U" and len(t) > 3 and t not in UNIT and (c[:6], x) in one), t) for c, t in M.items()}


# ---------- 페이지가 읽는 자료 ----------
ES = "https://raw.githubusercontent.com/CBturbomax/Earning-Samurai-Calendar/main/"
SAME = {"H5820Q150": "NVS", "GOOGN": "GOOGM", "GOOG": "GOOGL", "BRKA": "BRKB", "BRK.A": "BRKB", "BRK.B": "BRKB", "FOX": "FOXA", "LBRDK": "LBRDA", "LSXMK": "LSXMA", "LILAK": "LILA", "UHALB": "UHAL", "BGNE": "ONC", "FB": "META", "SQ": "XYZ",
        "LENB": "LEN", "LLYVK": "LLYVA", "LBTYK": "LBTYA", "VLD": "VELO", "VLDX": "VELO", "CMAXQ": "CMAX", "NKLAQ": "NKLA", "Z": "ZG", "NWS": "NWSA", "HEIA": "HEI", "ALURD": "ALUR", "BREA": "SLMT", "ADYEN": "ADYEY", "F104PAIROFF": "DISCA", "DISCK": "DISCA",
        "FWONA": "FWONK", "UA": "UAA", "PBRA": "PBR", "CWENA": "CWEN", "CASI": "CASIF", "CONXU": "CNXX", "14888D109": "14888D208",
        "90130A200": "90130A101", "G59669104": "MPNGY", "03965L100": "HWM", "D3207M102": "D3207M110"}
# 코드가 U 로 끝나지만 스팩이 아닌 것. 몇 해 뒤 주식으로 바뀌는 증권이라 주식과 따로 센다
UNIT = {"PCGU", "AQNU", "VSECU", "NOVTU"}
# 주식 수는 맞고 금액만 틀리게 낸 줄. 앞뒤 분기로는 어느 쪽이 틀렸는지 갈리지 않아서 적어 둔다(밸류액트 3Q25 몽고DB: 금액이 종가의 정수배가 아님)
RIGHT = {("valueact", "2025-09-30", "60937P106")}
# 두 줄의 숫자를 서로 바꿔 적은 신고 {(펀드, 분기): (CUSIP, CUSIP)}. 돤융핑 3Q19: 소거우 13만 6천 주가 한 주 50달러, 웰스파고 24만 주가 한 주 5달러로 적혀 있다
SWAP = {("hh", "2019-09-30"): ("83409V104", "949746101")}
WRONG = {"0001732768-23-000001"}                         # 분기를 잘못 적은 신고. 링고토가 4Q22 명세를 4Q21 것이라고 냈다가 이튿날 다시 냈다
# 다른 회사 번호를 적은 줄 {(적어 낸 CUSIP, 적어 낸 이름): 맞는 CUSIP}. 이름과 한 주 값이 가리키는 회사로 센다(톤틴 1Q26 리텔퓨즈는 NOV 번호로, 3Q26 KLX 는 KS 뱅코프 번호로 냈다)
TYPO = {("62955J103", "LITTELFUSE INC"): "537008104", ("48266R207", "KLX ENERGY SERVICES HOLDING"): "48253L205", ("848574109", "SPIRIT AIRLINES INC"): "848577102",
        ("576853105", "MATRIX IT LTD"): "M6859E153", ("J38997102", "MEITUAN DIANPING-CLASS B"): "G59669104",
        ("17253JAA4", "CIPHER MINING INC"): "17253J106", ("55024UAD1", "LUMENTUM HLDGS INC"): "55024U109", ("093712AH0", "BLOOM ENERGY CORP"): "093712107"}          # 아셴브레너 3Q25: 보통주를 전환사채 번호로
# 주식인데 종류를 채권 원금(PRN)이라고 적어 내던 것(오비메드의 메레오)
STOCK = {"589492107"}
# 옵션 표시 칸을 비우고 종목 칸에만 PUT 이라고 적은 옵션(알티미터 1Q25 의 QQQ). 100주 단위가 아니면 주식인데 SEC 종목표의 옛 옵션 줄을 골라 적은 것이다(BVF 3Q21 메루스). COVERD CALL 은 상장지수펀드
OPT = r"(?:^|[^D] )(?:CALLS?|PUTS?)$|^OPT(?:IONS?)?$"
# 거래가 멈춘 종목. 마지막 거래값은 뜻이 없어서 펀드가 스스로 매겨 낸 값을 그대로 쓴다(시노백: 19년부터 거래 정지)
HALT = {"SVA"}
# 들고 있던 곳이 적어서 scout.py 가 못 알아보는 합병과 주식합치기
MOVE = {"AVTE": [["2025-06-30", "JBIO"]], "IKNA": [["2025-09-30", "IMA"]], "ABIO": [["2024-09-30", "ORKA"]], "ALVR": [["2025-03-31", "KLRS"]], "CYBN": [["2025-12-31", "HELP"]],
        "MYL": [["2020-12-31", "VTRS"]], "DISCA": [["2022-06-30", "WBD"]], "ASGN": [["2018-09-30", "EFOR"]], "CFX": [["2022-06-30", "ENOV"]], "BHIL": [["2024-09-30", "BHILQ"]], "VBIV": [["2023-06-30", "VBIVQ"]],
        "DVMT": [["2018-12-31", "DELL"]], "UTX": [["2020-06-30", "RTX"]], "CBS": [["2019-12-31", "92556H206"]], "UMRX": [["2020-12-31", "COGT"]], "14875P206": [["2021-09-30", "ATXS"]], "IMRA": [["2023-03-31", "ELVN"]],
        "TPGE": [["2018-09-30", "MGY"]], "30734W109": [["2020-09-30", "GB"]], "30734W208": [["2020-09-30", "GB"]], "FVAC": [["2020-12-31", "MP"]], "FSRV": [["2021-06-30", "KPLT"]], "RTPZ": [["2021-09-30", "HIPO"]],
        "RTPY": [["2021-12-31", "AUR"]], "CMLT": [["2021-12-31", "EQRX"]], "CHACU": [["2019-12-31", "PHGE"]], "GDI": [["2020-03-31", "IR"]], "00738A106": [["2022-09-30", "00486H105"]]}
# 주주가 새 회사 주식을 일부만 받은 합병. 같은 회사로 잇지 않는다(21세기폭스: 대부분 디즈니가 사고 폭스는 3분의 1주씩)
APART = {"90130A101"}
# 들고 있던 곳이 적거나 인수한 회사를 누구나 사고팔아서 scout.py 가 비율을 못 세는 합병 {분기: {사라진 회사: [인수한 회사, 한 주에 받은 주식 수]}}
INTO = {"2018-06-30": {"MULE": ["CRM", .0711]}, "2018-09-30": {"HRG": ["SPB", .1613]}, "2018-12-31": {"ORIG": ["RIG", 1.6128], "PF": ["CAG", .6494], "PNK": ["PENN", .42]}, "2019-03-31": {"698354107": ["SIRI", 1.44], "752344309": ["B", 6.128], "HDP": ["CLDR", 1.305], "SEND": ["TWLO", .485]}, "2019-09-30": {"DATA": ["CRM", 1.103]}, "2019-12-31": {"GCI": ["TDAY", .5427]}, "2020-03-31": {"INXN": ["DLR", .7067]}, "2020-06-30": {"85207U105": ["TMUS", .10256]},
        "2020-12-31": {"CCR": ["CEIX", .73], "ETFC": ["MS", 1.0432], "NBL": ["CVX", .1191]}, "2021-03-31": {"PE": ["PXD", .1252], "EIDX": ["BBIO", 1.85]}, "2021-09-30": {"WORK": ["CRM", .0776], "PRAH": ["ICLR", .4125]}, "2021-12-31": {"SVBI": ["SHBI", .6207]}, "2022-03-31": {"SEAH": ["SGHC", 1]}, "2022-09-30": {"192479103": ["COHR", .91]}, "2022-12-31": {"G11196105": ["BHVN", .5]}, "2023-09-30": {"PDCE": ["CVX", .4638]}, "2023-12-31": {"DEN": ["XOM", .84]}, "2024-06-30": {"45720L107": ["INBX", .25]},
        "2024-09-30": {"LSXMA": ["SIRI", .8375]}, "2025-03-31": {"GATO": ["AG", 2.55], "ARCH": ["CNR", 1.326]}, "2025-06-30": {"MHLD": ["G5260K102", .05]}, "2025-09-30": {"AKYA": ["QTRX", .1461]}, "2026-03-31": {"ATXS": ["BCRX", .59], "05370A108": ["RNA", .1], "G2130T108": ["INFQ", 1]},
        "2026-06-30": {"CUK": ["CCL", 1], "UDMY": ["COUR", .8]}, "2026-09-30": {"G4405D107": ["68253E100", 1]}}
# 회사를 쪼개며 나눠 준 주식 가운데 받은 곳이 적어서 scout.py 가 못 찾는 것 {분기: {새 종목: [[나눠 준 회사, 한 주에 받은 주식 수]]}}. 셀진을 인수하며 준 조건부 권리, 스미스앤웨슨의 아메리칸아웃도어, 리간드의 옴니앱, 노바티스의 산도즈, 하워드휴즈의 시포트
SPUN = {"2019-12-31": {"BMYRT": [["CELG", 1]]}, "2020-09-30": {"02875D109": [["831754106", .25]]}, "2022-12-31": {"68218J103": [["LGND", 4.9]], "FG": [["FNF", .068]]}, "2023-12-31": {"799926100": [["NVS", .2]]}, "2024-09-30": {"SEG": [["HHH", .1111]]}}
# 산 것이 아니라 받았거나 상장 전부터 들고 있던 주식. 공시에는 산 것처럼 새로 나타난다. 회사 공시, 상장 서류, 투자 발표로 하나씩 확인한 것만 적는다 {펀드: {분기: 종목들}}
GIFT = {(f, q, t) for f, D in {
    # 상장 안 한 회사를 들고 있다가 상장사와 합치며 받은 주식: 윈드스트림→유니티, 커서→스페이스X, 모듈러→퀄컴, 셀레스티얼AI→마벨, 스트림릿→스노우플레이크, 세그먼트→트윌리오, 픽시랩스→뉴렐릭, 그레일→일루미나, 디짓→오포튼, 엑시엔시아→리커전, 라이비에라의 로안
    "elliott": {"2018-12-31": "ROAN", "2025-09-30": "UNIT"}, "nvidia": {"2026-09-30": "SPCX"}, "amd": {"2026-03-31": "MRVL"},
    # 받은 까닭이 다른 것: 플래닛랩스 조건부 주식, CME 우선주 전환, AST 전환사채 전환, 덱스콤이 공동 개발 대가로 준 주식. 나머지는 구글벤처스와 캐피털G가 상장 전에 투자한 회사
    "alphabet": {"2018-12-31": "DXCM", "2019-12-31": "DXCM", "2020-12-31": "TWLO NEWR", "2021-09-30": "ILMN", "2021-12-31": "OPRT FRSH TOST ME", "2022-03-31": "DXCM SNOW RANI", "2022-06-30": "GTLB", "2022-09-30": "DUOL", "2022-12-31": "GTLB", "2023-03-31": "GTLB",
                 "2023-06-30": "GTLB", "2023-12-31": "DXCM", "2024-03-31": "FRSH GTLB", "2024-09-30": "FRSH", "2025-03-31": "ASTS", "2026-03-31": "PL CME", "2026-09-30": "SPCX QCOM"},
    # 티모바일은 스프린트를 넘길 때 약속받은 주식, 팩바이오는 전환사채와 바꾼 주식
    "softbank": {"2023-09-30": "SYM", "2023-12-31": "TMUS", "2024-12-31": "RXRX PACB VTEX", "2025-06-30": "MTSR", "2025-12-31": "ETOR"},
    # 상장 전에 투자한 회사. 상장하고 한참 뒤에야 13F 에 나타났다
    "altimeter": {"2020-12-31": "SNOW", "2021-03-31": "SNOW"}, "coatue": {"2020-12-31": "XPEV API", "2021-09-30": "MQ BZ DDL", "2026-09-30": "SPCX"}, "dragoneer": {"2021-12-31": "CWAN"}, "d1": {"2022-03-31": "CZOO"},
    "tiger": {"2020-09-30": "DNK", "2021-06-30": "YSG", "2022-09-30": "PGY"}, "viking": {"2022-09-30": "DNA", "2023-03-31": "DNA"}, "orbimed": {"2023-09-30": "APLM"}, "ra": {"2021-06-30": "ACHL CNTB"}, "baupost": {"2018-09-30": "89374L104"}, "tcgx": {"2023-09-30": "GPCR", "2024-06-30": "ABVX"}}.items() for q, T in D.items() for t in T.split()}
# 같이 적어 내는 회사가 늘어서 들고 있던 주식이 새로 산 것처럼 나타난 분기. 2Q22는 SB노스스타와 SB에너지, 1Q23은 비전펀드 운용사(SB글로벌어드바이저스)가 소프트뱅크 공시에 합쳐졌다. 산 것인지 알 수 없는 칸으로 둔다
WIDE = {("softbank", "2022-06-30"), ("softbank", "2023-03-31")}
# 상장폐지됐는데 그대로 적어 내는 곳이 많아서 scout.py 가 못 알아보는 것
LOST = {"2018-09-30": ["SIGM"], "2020-06-30": ["TECD"]}
FIX = {("2025-06-30", "JBIO"): 1 / 35, ("2025-09-30", "IMA"): 1 / 12, ("2024-06-30", "NKLA"): 1 / 30, ("2024-09-30", "ORKA"): 1 / 12, ("2024-09-30", "SNTI"): 1 / 10, ("2019-03-31", "WES"): 1.525, ("2025-03-31", "KLRS"): 1 / 23, ("2023-06-30", "VBIVQ"): 1 / 30,
       ("2020-12-31", "COGT"): 1 / 4, ("2021-09-30", "ATXS"): 1 / 6, ("2023-03-31", "ELVN"): 1 / 4, ("2018-12-31", "DELL"): 1.8066, ("2025-09-30", "UNIT"): .6029, ("2026-09-30", "METCB"): 1.025, ("2025-09-30", "USAS"): .4,
       **{(q, "HWBK"): 1.04 for q in ("2018-06-30", "2019-06-30", "2020-06-30", "2021-09-30")}}          # 델 트래킹 주식 한 주에 델 1.8066주(또는 현금 120달러), 윈드스트림과 합친 유니티는 옛 한 주에 0.6029주
# 어닝사무라이 이름표에 없는 것(새로 상장한 곳, 상장지수펀드, 없어진 회사)
KO = json.load(open(os.path.join(HERE, "ko.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "ko.json")) else {}


def korean():
    """종목 코드 → 한글 이름. 어닝사무라이의 사람이 고른 이름, 그다음 나머지 이름표"""
    M = {}
    try:
        for i in range(6):
            for k, v in json.loads(get(ES + "data/names_ko_ai_s%d.json" % i))["ko"].items():
                if k.startswith("us:"): M[k[3:].replace(".", "")] = v
        M.update(re.findall(r'^\s*"([A-Z.]+)": \("([^"]+)"', get(ES + "companies_us.py").decode(), re.M))
        if len(M) < 3000: raise RuntimeError("이름표가 비었음")
    except Exception as e: BAD.append("한글 이름표: %s" % e); print("한글 이름표 못 읽음", e, flush=True); return {**{t: n for t, n, _ in load("stock.json", {"s": []})["s"]}, **KO}       # 지난번에 붙인 이름을 그대로 쓴다
    N = {k: short(v) for k, v in M.items()}; many = collections.defaultdict(set)
    for k, v in N.items(): many[v].add(M[k])
    return {**{k: v if len(many[v]) == 1 else M[k] for k, v in N.items()}, **KO}


TAIL = re.compile("\\s*(홀딩스?|그룹|테라퓨틱스|파마슈티컬스?|바이오(사이언시스|사이언스|테라퓨틱스|로직스|테크놀로지스?|파마)|테크놀로지스?|솔루션스|인터내셔널|인더스트리스|코퍼레이션|컴퍼니)$")


def short(n):
    """긴 이름은 뒤에 붙은 흔한 말을 뗀다(뉴로크라인 바이오사이언시스 → 뉴로크라인). 떼면 다른 회사와 같아지는 것은 korean() 이 그대로 둔다"""
    while len(n) > 8 and len(x := TAIL.sub("", n)) > 2 and x != n and not re.fullmatch("아메리칸|퍼시픽|유나이티드|글로벌|내셔널|제너럴|퍼스트|유니버설|노스|사우스", x): n = x
    return n


SPLIT = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14, 15, 16, 18, 20, 25, 30, 35, 40, 50, 60, 75, 100]
SPLIT += [1 / k for k in SPLIT]
# 새로 삼, 더 삼, 그대로, 줄임, 다 팜, 인수·상장폐지로 사라짐, 아직 안 냄, 이번에 상장함(상장 전부터 들고 있었을 수 있다), 합병으로 받음. 0 은 모름
NEW, UP, SAME_, DOWN, OUT, GONE, WAIT, LIST, GOT = 1, 2, 3, 4, 5, 6, 7, 8, 9


@functools.lru_cache(None)
def shares(cik):
    """회사가 공시 표지에 적은 발행주식 수 [(날짜, 수)]. 주식 종류가 여럿이면 총수가 없어서 빈칸"""
    try: u = json.loads(get("https://data.sec.gov/api/xbrl/companyconcept/CIK%010d/dei/EntityCommonStockSharesOutstanding.json" % cik))["units"].get("shares", [])
    except urllib.error.HTTPError: return []             # 404. 다른 까닭으로 못 받으면 get 이 멈추고, 지난 화면을 그대로 둔다
    return sorted({e["end"]: e["val"] for e in sorted(u, key=lambda e: e["filed"]) if e["val"] > 0}.items())


def split(t, E, a, b, ciks):
    """분기 사이 한 주 값이 크게 바뀐 종목이 정말 분할했는지. 회사가 공시 표지에 적는 발행주식 수가 같은 배수로 바뀌었나를 보고,
    표지에 총수가 없는 회사는 들고 있던 펀드들의 주식 수가 그 배수가 되었나를 본다. E 는 펀드별 (한 주 값 배수, 주식 수 배수, 앞 분기 한 주 값)"""
    ok = lambda k, lo, hi: any(lo < p / k < hi for p, _, _ in E)
    near = lambda k, d: sum(abs(x / k - 1) < d and .6 < p / k < 1.6 for p, x, _ in E)
    big = lambda k: k >= 4 or k <= .25
    held = lambda k: near(k, 3e-3) + (near(k, .1) > 1) + (max(k, 1 / k) >= 10 and near(k, .3) > 0) * .5
    far = lambda k: abs(math.log(k))
    px = statistics.median(e[2] for e in E); L = [k for k in SPLIT if (px > 20 if k > 1 else px < 8)]       # 쪼개는 건 비싼 주식, 합치는 건 싼 주식
    if not L: return 1
    u = shares(ciks[t]) if t in ciks else []
    i, j = [n for n, e in enumerate(u) if e[0] <= a][-1:], [n for n, e in enumerate(u) if e[0] > b][:1]
    if i and j:                                          # 표지 숫자가 한 번에 가장 크게 뛴 배수
        r = max((u[n + 1][1] / u[n][1] for n in range(i[0], j[0])), key=far); k = min(L, key=lambda k: far(r / k)); d = abs(r / k - 1)
        if not big(k): return k if d < .04 and held(k) or d < .01 and ok(k, .75, 1.3) else 1       # 두세 배는 유상증자로도 늘어나니 더 까다롭게
        if d > .15 or not ok(k, .5, 2): return 1
        return max((c for c in L if far(c / k) < .4), key=lambda c: (near(c, 3e-3), c == k and d < .03, near(c, .03), -far(r / c)))       # 분할하면서 주식을 더 찍은 회사는 배수가 어긋난다. 펀드 주식 수가 딱 맞는 쪽으로
    k = max(L, key=lambda k: (held(k), -min(far(p / k) for p, _, _ in E)))
    return k if held(k) and (big(k) or near(k, .1) * 2 >= len(E)) else 1


def corp():
    """코드가 바뀐 회사(same), 사라진 회사(gone), 주식을 주고받은 합병(into), 쪼개며 나눠 준 주식(spun), 새로 상장한 회사(new)"""
    d = load("corp.json", {}); return {**{k: d.get(k, {}) for k in ("gone", "into", "spun", "new", "ask", "px")}, "same": {**d.get("same", {}), **MOVE}}


def tick(c, C):
    """CUSIP → 종목 코드. ko.json 에 CUSIP 으로 이름을 적어 둔 것은 코드가 다른 회사로 넘어간 옛 회사라서 CUSIP 그대로 쓴다(P 는 판도라였다가 퓨어스토리지).
    결제 불이행 파일은 번호가 바뀐 옛 주식을 HONZZZZ, BDSXXXXX 처럼 적는다(BAMXXXX 는 지금의 BAM 이 아니라 BN)"""
    if c in SAME or c in KO: return SAME.get(c, c)
    t = C.get(c, "")
    if t[-4:] in ("XXXX", "ZZZZ") and t != "BAMXXXX": t = t[:-4]
    return SAME.get(t, t)


def tickers(L):
    """{CIK: 대표 종목 코드}. 주식 종류가 여럿이면 목록에서 먼저 나오는 것"""
    T = {}
    for t, c in L.items(): T.setdefault(c, t)
    T.pop(0, None); return T


@functools.lru_cache(None)
def listed():
    """지금 SEC 에 등록된 회사 {종목 코드: CIK}. 인수되거나 상장폐지되면 며칠 안에 빠진다. 새 분기의 분할과 인수를 판정하는 데 쓰니 못 받으면 멈춘다. 틀린 판정을 올리는 것보다 지난 화면을 그대로 두는 편이 낫다"""
    return {e["ticker"].replace("-", ""): e["cik_str"] for e in json.loads(get("https://www.sec.gov/files/company_tickers.json")).values()}


@functools.lru_cache(None)
def known():
    """listed() 와 같은데 이름을 맞추는 데에만 쓴다. 못 받으면 아는 코드는 다 있는 회사로 둔다"""
    try: return listed()
    except Exception as e: BAD.append("회사 목록: %s" % e); print("회사 목록 못 읽음", e, flush=True); return dict.fromkeys(load("cusip.json", {}).values(), 0)


def splits(P, qs):
    """{(분기, 종목): 배수}. scout.py 가 모든 제출자의 주식 수로 판정해 둔 분기("~")는 그대로 쓰고, 그 뒤에 나온 분기만 여기서 판정한다"""
    memo, want = load("split.json", {}), []
    for a, b in zip(qs, qs[1:]):
        if "~" in memo.get(b, {}): continue
        J = collections.defaultdict(list)
        for f in P:
            for t, (v, s) in P[f].get(b, {}).items():
                if v > 0 and P[f].get(a, {}).get(t, [0])[0] > 0: J[t].append((P[f][a][t][0] / P[f][a][t][1] / (v / s), s / P[f][a][t][1], 1e6 * P[f][a][t][0] / P[f][a][t][1]))
        want += [(a, b, t, L) for t, L in J.items() if any(not .62 < p < 1.4 for p, _, _ in L) and (b == qs[-1] or t not in memo.get(b, {}))]
    ciks = listed() if want else {}
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        for (a, b, t, _), k in zip(want, ex.map(lambda w: split(w[2], w[3], w[0], w[1], ciks), want)): memo.setdefault(b, {})[t] = k
    save("split.json", {b: dict(sorted(memo[b].items())) for b in sorted(memo)})
    K = {**{(b, t): k for b, d in memo.items() for t, k in d.items() if k != 1 and t != "~"}, **FIX}
    if want: print("한 주 값이 크게 바뀐 종목", len(want), "그중 분할", {qn(b) + " " + t: round(K[b, t], 3) for _, b, t, _ in want if (b, t) in K}, flush=True)
    return K


def now(t, q, S):
    """분기 q 때 쓰던 종목 코드를 지금 코드로. S 는 corp.json 의 same {옛 코드: [[바뀐 분기, 새 코드] …]}. LB 는 21년에 BBWI 가 됐고 24년에 다른 회사가 쓰기 시작해서 분기까지 본다"""
    for _ in range(9):
        n = next((n for b, n in S.get(t, []) if q < b), None)
        if not n: break
        t = n
    return t


def fresh(P, a, b, CO):
    """전체 자료가 아직 안 나온 분기에 새로 상장한 종목. 처음 보는 종목마다 회사가 분기·연간 보고서를 처음 낸 날을 본다. 물어본 것은 corp.json 의 ask 에 적어 둔다"""
    D = CO["ask"].setdefault(b, {}); T = listed()
    want = {t for f in P for t in P[f].get(b, {}) if a in P[f]} - {t for f in P for t in P[f].get(a, {})} - set(D)
    def ask(t):
        try: d = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % T[t]))["filings"]; r = d["recent"]
        except Exception as e: return BAD.append("%s 회사 기록: %s" % (t, e))          # 다음에 다시 물어본다
        return not d["files"] and min((day for form, day in zip(r["form"], r["filingDate"]) if re.match(r"10-[KQ]|20-F|40-F|6-K", form)), default="9") > a
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        L = sorted(t for t in want if T.get(t)); D.update((t, int(y)) for t, y in zip(L, ex.map(ask, L)) if y is not None)
    if want: d = load("corp.json", {}); d["ask"] = CO["ask"]; save("corp.json", d)
    return {t for t, y in D.items() if y}


def mend(R, code):
    """금액이나 주식 수를 잘못 적은 줄을 고쳐 센다. 다른 제출자들과 한 주 값이 크게 다른 줄은 scout.py 가 corp.json 의 px 에 제값을 적어 둔다.
    들고 있는 곳이 드물어 견줄 데가 없는 종목과 전체 자료가 아직 없는 분기는 앞뒤 두 분기와 수십 배 넘게 다른 줄만(아크 3Q19 의 이스라엘 주식 일곱 개)"""
    PX, K = corp()["px"], load("split.json", {}); log = []
    for f, d in R.items():
        Q = sorted(d["raw"]); H = {q: d["raw"][q]["h"] for q in Q}
        for q, (a, b) in ((q, L) for (g, q), L in SWAP.items() if g == f and q in H): H[q][a], H[q][b] = [H[q][a][0], *H[q][b][1:]], [H[q][b][0], *H[q][a][1:]]
        for i, q in enumerate(Q):
            whole = f in PX.get(q, {}).get("~", ())             # 신고서 한 장이 통째로 다른 날 값이거나 줄이 밀린 것
            for c, p in PX.get(q, {}).items():
                if c not in H[q] or code(c, "") in HALT: continue
                n, v, s = H[q][c]
                if whole and v > 0 and .6 < 1e6 * v / s / p < 1.67: H[q][c] = [n, round(s * p / 1e6, 3), s]; continue
                if v <= 0 or .6 < 1e6 * v / s / p < 1.67: continue
                k = K.get(q, {}).get(code(c, n), 1)                # 분할 전 주식 수를 적은 것(아크 2Q22 쇼피파이)
                if k != 1 and .7 < 1e6 * v / s / p / k < 1.43: log.append((f, qn(q), code(c, n), [round(v, 1), s], [round(s * k * p / 1e6, 3) if whole else v, round(s * k)])); H[q][c] = [n, *log[-1][4]]; continue
                near = [H[a][c][2] * k for a, k in ((Q[i - 1] if i else "", K.get(q, {}).get(code(c, n), 1)), (Q[i + 1] if i + 1 < len(Q) else "", 1 / K.get(Q[i + 1] if i + 1 < len(Q) else "", {}).get(code(c, n), 1))) if a and c in H[a]]
                far = lambda x: min((abs(math.log(x / e)) for e in near), default=0)
                w = [n, v, round(1e6 * v / p)] if (f, q, c) not in RIGHT and near and far(1e6 * v / p) < far(s) - .1 else [n, round(s * p / 1e6, 3), s]       # 앞뒤 분기 주식 수와 가까운 쪽이 맞는 숫자
                log.append((f, qn(q), code(c, n), [round(v, 1), s], w[1:])); H[q][c] = w
        for i, q in enumerate(Q):
            for c, (n, v, s) in H[q].items():
                was, then = [[H[a][c][1] / H[a][c][2] for a in A if c in H[a] and H[a][c][1] > 0 and .2 < H[a][c][2] / s < 5] for A in (Q[max(0, i - 2):i][::-1], Q[i + 1:i + 3])]; p = was + then
                if v > 0 and len(p) > 1 and max(p) < 5 * min(p) and (v / s > 50 * p[0] or v / s < .02 * p[0] and was and then): log.append((f, qn(q), code(c, n), [round(v, 1), s], [round(s * p[0], 3), s])); H[q][c] = [n, round(s * p[0], 3), s]
    return log


def units(R, code):
    """{(분기, CUSIP): 배수}. 같은 회사의 비싼 주식과 싼 주식을 한 줄로 합칠 때 주식 수를 싼 쪽으로 맞춘다(버크셔 A는 B의 1500배).
    한쪽만 분할하면 배수도 바뀐다(아디옌 본주는 ADR 의 50배, ADR 을 둘로 쪼갠 3Q21부터 100배)"""
    X, L, U, K, S = collections.defaultdict(lambda: collections.defaultdict(list)), collections.defaultdict(list), {}, load("split.json", {}), corp()["same"]
    cum = lambda q, t: math.prod(K[b].get(now(t, b, S), 1) for b in K if b <= q)
    for d in R.values():
        for q, r in d["raw"].items():
            for c, (n, v, s) in r["h"].items(): X[q, code(c, n)][c].append(v / s)
    for (q, t), D in X.items():
        p = {c: statistics.median(x) for c, x in D.items()}; lo = min(p.values())
        for c in p:
            if lo > 0 and p[c] > 1.5 * lo: L[c].append((p[c] / lo, cum(q, t)))
    for c, x in L.items():
        for k in (lambda q, t: 1), cum:                   # 배수가 그때그때 다른 것(신주인수권)은 뺀다. 싼 쪽을 아무도 안 든 분기에도 같은 배수를 쓴다
            z = [r / (m if k is cum else 1) for r, m in x]
            if len(z) > 2 and max(z) < 1.1 * min(z): U.update({(q, c): round(statistics.median(z) * k(q, t), 1) for (q, t), D in X.items() if c in D}); break
    return U


def coder(R, C):
    """(CUSIP, 회사 이름) → 종목 코드. CUSIP 을 잘못 적은 줄(0 대신 O, 000000000)은 같은 이름을 쓴 다른 줄에서 찾는다"""
    key = lambda n: re.sub(r"[^A-Z0-9]", "", nice(n).upper()); by = {}
    for d in R.values():
        for q, r in sorted(d["raw"].items()):
            for c, h in r["h"].items():
                if tick(c, C): by[key(h[0])] = tick(c, C)
    return lambda c, n: tick(c, C) or tick(c.replace("O", "0"), C) or by.get(key(n)) or c


def nice(n):
    """이름표에 없는 회사: 대문자 원문에서 꼬리말만 떼고 읽기 좋게"""
    n = re.sub(r"[,.]", " ", re.sub(r"\bU\. ?S\.", "US", n)); n = re.sub(r"\b(INC|CORP|CO|LTD|PLC|HLDGS?|HOLDINGS?|GROUP|NV|N V|SA|S A|AG|LLC|LP|COM|(?<!^)NEW|DEL|CL [A-C]|ADR|SPONSORED|THE|LIMITED|CORPORATION)\b", " ", n, flags=re.I)
    return " ".join(w if len(w) < 3 or w != w.upper() else w.capitalize() for w in n.split()) or n


def page(R, C, KN):
    """stock.json 과 v/<펀드>.json, 그리고 guru.json 에 들어갈 요약"""
    R = {f: d for f, d in R.items() if d["raw"]}; qs = sorted({q for d in R.values() for q in d["raw"]}); at = {q: i for i, q in enumerate(qs)}
    code, NM, P, CO = coder(R, C), {}, {}, corp(); L = mend(R, code); print("고쳐 센 줄", len(L), L[-12:], flush=True); gone, new = [{q: {now(t, q, CO["same"]) for t in L} for q, L in CO[k].items()} for k in ("gone", "new")]; U = units(R, code)          # corp.json 에는 그때 쓰던 코드로 적혀 있다(상장 때 SVMK, 지금 MNTV)
    ex = collections.defaultdict(set)                     # 코드가 바뀌기 전에 쓰던 회사 번호. 바뀐 뒤에도 옛 번호로 적는 곳이 있다(알티미터의 그랩)
    for d in R.values():
        for q, r in d["raw"].items():
            for c, (n, _, _) in r["h"].items():
                if any(q < b for b, _ in CO["same"].get(code(c, n), ())): ex[code(c, n)].add(c[:6])
    for f, d in R.items():
        P[f] = {}
        for q, r in sorted(d["raw"].items()):
            o = P[f][q] = {}
            for c, (n, v, s) in r["h"].items():
                t = code(c, n); t = now(t, "" if c[:6] in ex.get(t, ()) else q, CO["same"])
                if t in OWN.get(f, ()): continue
                e = o.setdefault(t, [0, 0]); e[0] += v; e[1] += s * U.get((q, c), 1)
                if t not in NM or q >= NM[t][1]: NM[t] = (n, q)
    K = splits(P, qs); name = lambda t: KN.get(t) or KN.get(t.replace(".", "")) or nice(NM[t][0])
    for a, b in zip(qs, qs[1:]):                          # 전체 자료가 아직 안 나온 분기: SEC 회사 목록에서 빠진 종목을 사라진 것으로 본다. 나오면 scout.py 가 제대로 가른다
        if b not in gone: gone[b] = {t for f in P if a in P[f] and b in P[f] for t in P[f][a] if t not in P[f][b] and re.fullmatch("[A-Z]{1,5}", t) and "ETF" not in name(t) and t not in listed()}
        if b not in new: new[b] = fresh(P, a, b, CO)
    got = collections.defaultdict(list)                   # {(분기, 받은 종목): [(인수된 회사나 나눠 준 회사, 한 주에 받은 주식 수)]}
    for q, d in ((q, {**CO["into"].get(q, {}), **INTO.get(q, {})}) for q in {*CO["into"], *INTO}):
        for t, (n, r) in d.items(): got[q, now(n, q, CO["same"])].append((now(t, q, CO["same"]), r))
    for q, d in ((q, {**CO["spun"].get(q, {}), **SPUN.get(q, {})}) for q in {*CO["spun"], *SPUN}):
        for t, L in d.items(): got[q, now(t, q, CO["same"])] += [(now(o, q, CO["same"]), r) for o, r in L]; new.get(q, set()).discard(now(t, q, CO["same"]))          # 나눠 준 회사를 안 들고 있던 곳은 시장에서 산 것이다
    TOT = {f: {q: sum(v for v, _ in h.values()) for q, h in P[f].items()} for f in P}
    wt = lambda f, q, t: 100 * P[f][q][t][0] / TOT[f][q] if t in P[f].get(q, {}) else 0
    r2 = lambda w: 0 if not w else max(round(w, 2), .01)
    ids = [F[0] for F in FUNDS if F[0] in P]
    # 화면의 기준 분기는 열에 여섯 곳 넘게 낸 가장 최근 분기. 먼저 낸 곳의 새 분기는 그 펀드 화면에서 보인다
    q1 = next(q for q in reversed(qs) if sum(q in P[f] for f in ids) >= .6 * len(ids)); q0 = qs[at[q1] - 1]
    # 마감(분기말+45일) 무렵에는 아직 안 낸 곳이 있다. 다 판 것처럼 보이지 않게 앞 분기 보유로 채워 둔다
    late = str(datetime.date.fromisoformat(q1) + datetime.timedelta(days=50)) >= str(datetime.datetime.now(KST).date())
    wait = [f for f in ids if late and max(P[f]) == q0]

    spac = lambda x, p: x > (3 if p < 20e-6 else 5) and p < 25e-6          # 주식 수가 몇 배로 뛰었나, 앞 분기 주가(mil USD). 비싼 주식은 스팩이 아니라 정말 더 산 것이다(가드너덴버가 이름을 바꾼 잉거솔 랜드)

    @functools.lru_cache(None)
    def act(f, q, t):
        """(한 일, 주식 수 변화 %, 사고판 몫 %, 금액 mil USD). 산 것은 지금 자산의 몇 %어치, 판 것은 앞 분기 자산의 몇 %어치인지. 앞 분기 공시가 없으면 모른다"""
        i = at[q]; A = P[f].get(qs[i - 1]) if i else None; B = P[f].get(q)
        if B is None or A is None: return 0, None, 0, 0
        if t not in B: return (GONE if t in gone.get(q, ()) else OUT, None, -wt(f, qs[i - 1], t), -A[t][0]) if t in A else (0, None, 0, 0)
        if (f, q, t) in GIFT: return GOT, 0, 0, 0
        G = [(o, r) for o, r in got.get((q, t), ()) if o in A and o != t]
        if t not in A and not G: return (0, None, 0, 0) if (f, q) in WIDE and t not in new.get(q, ()) else (LIST if t in new.get(q, ()) else NEW, None, wt(f, q, t), B[t][0])
        (v0, s0), (v1, s1), k = A.get(t, (0, 0)), B[t], K.get((q, t), 1)
        if G:                                             # 합병으로 받은 만큼은 산 것이 아니다. 받은 것보다 많거나 적은 만큼만 사고판 것으로 센다
            x = s1 / (s0 * k + sum(A[o][1] * r for o, r in G))
            if spac(x, max(A[o][0] / A[o][1] for o, _ in G if A[o][1])) and t in new.get(q, ()): return LIST, None, wt(f, q, t), v1          # 스팩을 조금 들고 있다가 합병하면서 상장 전 회사 주식을 받은 곳(에코R1의 누베이션)
            return (GOT, 0, 0, 0) if abs(x - 1) < .01 else (UP, 100 * (x - 1), wt(f, q, t) * (1 - 1 / x), v1 * (1 - 1 / x)) if x > 1 else (DOWN, 100 * (x - 1), 100 * v1 * (1 - 1 / x) / TOT[f][qs[i - 1]], v1 * (1 - 1 / x))
        if k != 1 and (q, t) not in FIX and v0 > 0 and v1 > 0 and not .5 < v0 / s0 / (v1 / s1) / k < (5 if k <= 1 / 8 else 2): k = min((k, 1), key=lambda j: abs(math.log(s1 / (s0 * j))))       # 벌써 분할 뒤 숫자로 낸 펀드(주식 수까지, 또는 값만)
        x = s1 / (s0 * k)
        if abs(x - 1) < .005: return SAME_, 0, 0, 0
        if s0 and spac(x, v0 / s0) and t in new.get(q, ()): return LIST, None, wt(f, q, t), v1          # 위와 같은 경우(RA캐피탈의 프리놈)
        if x > 1 and (f, q) in WIDE: return 0, None, 0, 0
        return (UP, 100 * (x - 1), wt(f, q, t) * (1 - 1 / x), v1 * (1 - 1 / x)) if x > 1 else (DOWN, 100 * (x - 1), -wt(f, qs[i - 1], t) * (1 - x), -v0 * (1 - x))

    def stay(f):
        """평균 보유 기간(달). 최근 3년 동안 분기마다 자산의 몇 %를 갈아탔는지에서 거꾸로 센다. 25%씩 갈아타면 네 분기, 1년.
        갈아탄 몫은 하나도 안 사고팔았다면 이번 분기말에 나왔을 비중과 실제 비중의 차이다. 돈이 새로 들어와 산 것은 비중이 그대로라 안 세어지고, 사기만 하거나 팔기만 한 분기도 세어진다.
        낸 기간보다 길게는 말할 수 없다. 회사가 투자한 주식은 사고파는 곳이 아니라서 비운다"""
        T = []
        for q in sorted(P[f])[-12:]:
            if not at[q] or qs[at[q] - 1] not in P[f]: continue
            A, L = P[f][qs[at[q] - 1]], []
            for t in {*P[f][q], *A}:
                k, x, _, _ = act(f, q, t)
                if k not in (GONE, LIST): v = P[f][q].get(t, [0])[0]; L.append((v, A[t][0] if k == OUT else 0 if k == NEW else v / (1 + (x or 0) / 100)))
            a, b = (sum(e[i] for e in L) for i in (0, 1))
            if a > 0 and b > 0: T.append(sum(abs(v / a - w / b) for v, w in L) / 2)
        return min(round(3 / max(statistics.mean(T), .01)), 3 * len(P[f])) if len(T) > 3 and next(F for F in FUNDS if F[0] == f)[3] != "회사가 투자한 주식" else None

    # ---- 펀드 화면 맨 위 비중 차트. old.py 가 받아 둔 1Q18 앞 분기를 앞에 잇는다. 여기에만 쓰고 다른 셈에는 넣지 않는다
    OK_ = load("old/ko.json", {}); X = {**load("old/~.json", {}), **{c: n[1:] for c, n in OK_.items() if n[0] == "="}}; OQ, ON = {}, {}
    for f in ids:
        for q, r in load("old/%s.json" % f, {}).items():
            o = OQ.setdefault(f, {})[q] = {}
            for c, (n, v, s) in r["h"].items():
                t = c if OK_.get(c, "=")[0] != "=" else tick(c, X); t = now(t, q, CO["same"]) if t else c; e = o.setdefault(t, [0, 0, 100 * v / r["t"]]); e[2] = 100 * (e[0] + v) / r["t"]; e[0] += v; e[1] += s
                n = n if re.search(r"\w{2}", nice(n)) else ""          # 회사 꼬리말(INC, CORP)만 읽힌 줄은 이름으로 안 쓴다
                if t not in ON or n and (q >= ON[t][1] or not ON[t][0]): ON[t] = (n, q)
    aq = sorted({q for d in OQ.values() for q in d} | set(qs)); nx = dict(zip(aq, aq[1:])); jump = collections.defaultdict(list); gonef = collections.defaultdict(lambda: [0, 0])
    side = lambda f, q: OQ.get(f, {}).get(q) if q < qs[0] else {t: [v, s, wt(f, q, t)] for t, (v, s) in P[f][q].items()} if q in P[f] else None
    for f in OQ:                                          # 분할: 한 주 값과 주식 수가 같은 배수로 바뀐 것
        for q in OQ[f]:
            B = side(f, nx[q])
            for t, (v, s, w) in OQ[f][q].items() if B else ():
                gonef[nx[q], t][0] += 1; gonef[nx[q], t][1] += t not in B
                if t in B and v and B[t][0]: jump[nx[q], t].append((v / s / (B[t][0] / B[t][1]), B[t][1] / s))
    OK = {}
    for e, L in jump.items():
        for k in (1.5, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25, 30, 50, 1 / 2, 1 / 3, 1 / 4, 1 / 5, 1 / 6, 1 / 7, 1 / 8, 1 / 10, 1 / 15, 1 / 20, 1 / 25, 1 / 30):
            if any(abs(x / k - 1) < .01 and abs(math.log(p / k)) < (.25 if k == 1.5 else .4) for p, x in L): OK[e] = k; break
        else:
            if statistics.median(p for p, _ in L) > 1.7 or statistics.median(p for p, _ in L) < .55: OK[e] = 0          # 한 주 값이 크게 뛰었는데 분할인지 가릴 수 없는 것

    def long(f):
        """{"q": 분기들, "s": [[코드, 이름, [[첫 자리, 비중들, 한 일들, 사고판 크기들] …]]]}. 가장 클 때 1%를 넘은 종목 160개까지와 지금 들고 있는 종목. 1Q18 앞은 합병과 인수를 가리지 못해 산 것이나 판 것으로 나온다"""
        Q = [q for q in aq if q >= min([*OQ.get(f, {}), *P[f]])]; Q = Q[:Q.index(max(P[f])) + 1]; D = {q: side(f, q) for q in Q}; R = {}
        def deed(q, a, t):
            """(한 일, 크기 %)"""
            if a and a >= qs[0]: k, _, p, _ = act(f, q, t); return k, r2(abs(p))
            A, B = D.get(a) if a else None, D[q]
            if A is None: return 0, 0
            if t not in B: n, g = gonef[q, t]; return GONE if n > 2 and n == g else OUT, r2(A[t][2])
            if t not in A: return (GOT, 0) if any(o not in B and abs(A[o][1] / B[t][1] - 1) < .001 for o in A) else (NEW, r2(B[t][2]))
            k = OK.get((q, t), 1); x = B[t][1] / (A[t][1] * k) if k else 0
            if not k: x = B[t][1] / A[t][1]; return (0, 0) if x > 1.25 or x < .8 else (SAME_, 0) if abs(x - 1) < .005 else (UP, r2(B[t][2] * (1 - 1 / x))) if x > 1 else (DOWN, r2(A[t][2] * (1 - x)))
            return (SAME_, 0) if abs(x - 1) < .005 else (UP, r2(B[t][2] * (1 - 1 / x))) if x > 1 else (DOWN, r2(A[t][2] * (1 - x)))
        for t in {t for h in D.values() if h for t, e in h.items() if e[2] >= 1} | {t for t, e in D[Q[-1]].items() if e[2] >= .1}:
            run, L = None, []
            for i, q in enumerate(Q):
                h = D[q]; has = h is not None and t in h
                if h is None: run = None; continue
                if not has and not run: continue
                if not run: run = [i, [], "", []]; L.append(run)
                k, p = deed(q, Q[i - 1] if i else None, t); run[1].append(r2(h[t][2]) if has else 0); run[2] += str(k); run[3].append(round(p, 1))
                if not has: run = None
            R[t] = L
        top = lambda t: max(w for r in R[t] for w in r[1])
        return {"q": [qn(q) for q in Q], "s": [[t, OK_.get(t) or (name(t) if t in NM else KN.get(t) or KN.get(t.replace(".", "")) or re.sub(r"^\W*(?:D|\d+)\s+(?=\w)", "", nice(ON[t][0])) or t), R[t]] for i, t in enumerate(sorted(R, key=lambda t: (-top(t), t))) if i < 160 or t in D[Q[-1]]]}

    S, PF, top = {}, load("perf.json", {"q": [], "spy": [], "f": {}}), {}
    for n, f in enumerate(ids):
        Q = sorted(P[f]); last = Q[-1]; span = qs[at[Q[0]]:at[last] + 1]
        # 들고 있던 동안을 한 줄로: [펀드 번호, 첫 분기, 비중들, 한 일들]. 다 판 분기는 비중 0 으로 한 칸 더 적는다
        for t in {t for h in P[f].values() for t in h}:
            run = None
            for q in Q:
                i = at[q]
                if run and i != run[1] + len(run[2]): run = None              # 공시를 건너뛴 분기에서 끊는다
                if t in P[f][q]:
                    if not run: run = [n, i, [], ""]; S.setdefault(t, []).append(run)
                    run[2].append(r2(wt(f, q, t))); run[3] += str(act(f, q, t)[0])
                elif run: run[2].append(0); run[3] += str(act(f, q, t)[0]); run = None
            if f in wait and t in P[f][q0]: run[2].append(run[2][-1]); run[3] += str(WAIT)
        def trades(q):
            """(산 것, 판 것) [이름, 코드, 한 일, 주식 수 변화 %, 자산의 몇 %어치, mil USD, 앞 비중, 지금 비중]. 자산의 0.05%도 안 되는 매매는 뺀다"""
            L = sorted(((t, *act(f, q, t)) for t in {*P[f][q], *P[f].get(qs[at[q] - 1], {})}), key=lambda e: -abs(e[3]))
            L = [[name(t), t, k, None if x is None else round(x) or (x > 0) - (x < 0), r2(abs(w)), round(abs(v), 1), r2(wt(f, qs[at[q] - 1], t)), r2(wt(f, q, t))] for t, k, x, w, v in L if abs(w) >= .05]
            return [e for e in L if e[2] in (NEW, UP, LIST)], [e for e in L if e[2] in (DOWN, OUT, GONE)]
        buy, sell = trades(last)
        has = lambda q, x: x if q in P[f] else None; o = lambda k: [has(q, 0) if q not in P[f] else R[f]["raw"][q]["o"].get(k, 0) for q in span]
        g = dict(zip(PF["q"], PF["f"].get(f, []))); sp = dict(zip(PF["q"], PF["spy"]))
        save("v/%s.json" % f, {"q": [qn(q) for q in span], "day": R[f]["raw"][last]["day"], "k": len(P[f][last]), "tot": [has(q, 0) if q not in P[f] else round(TOT[f][q], 1) for q in span], "call": o("콜"), "put": o("풋"),
             "ret": [g.get(qn(q)) for q in span], "spy": [sp.get(qn(q)) for q in span], "buy": buy, "sell": sell, "h": long(f)})
        q = q1 if q1 in P[f] else last; buy, sell = trades(q); L = sorted(P[f][q], key=lambda t: -P[f][q][t][0]); v = PF["f"].get(f, [])          # 요약에는 화면의 기준 분기 것을 보낸다
        pa = lambda n: None if len(v) < n or None in v[-n:] else round(100 * (math.prod(1 + x / 100 for x in v[-n:]) ** (4 / n) - 1))
        top[f] = {"q": qn(q), "day": R[f]["raw"][q]["day"], "tot": round(TOT[f][q]), "k": len(L), "hp": stay(f), "r": [pa(4), pa(12), pa(20)], "top": [[name(t), t, r2(wt(f, q, t)), act(f, q, t)[0]] for t in L[:10]], **({} if at[q] and qs[at[q] - 1] in P[f] else {"x": 1}), "buy": buy[:5], "sell": [e for e in sell if e[2] != GONE][:5]}
    z = at[q1]; order = sorted(S, key=lambda t: (-sum(r[1] <= z < r[1] + len(r[2]) and r[2][z - r[1]] > 0 for r in S[t]), t))
    M = {}                                                # 이번 분기 매매 {종목: [[펀드, 한 일, 자산의 몇 %어치, 주식 수 변화 %, 앞 비중, 지금 비중]]}. 자산의 0.05%도 안 되게 사고판 것은 뺀다
    for f in ids:
        for t in {*P[f].get(q1, {}), *P[f].get(q0, {})}:
            k, x, p, _ = act(f, q1, t)
            if k in (NEW, UP, DOWN, OUT, LIST) and abs(p) >= .05: M.setdefault(t, []).append([f, k, r2(abs(p)), None if x is None else round(x) or (x > 0) - (x < 0), r2(wt(f, q0, t)), r2(wt(f, q1, t))])
    for L in M.values(): L.sort(key=lambda e: (-e[2], e[0]))
    save("stock.json", {"q": [qn(q) for q in qs], "f": ids, "r": ["".join(str(int(q in P[f])) for q in qs) for f in ids], "s": [[t, name(t), S[t]] for t in order],
         "m": {t: [[ids.index(e[0]), *e[1:4]] for e in M[t]] for t in sorted(M)}})

    def how(f, t, day):
        """처음 나온 5% 공시가 13F 로 보면 어떤 것인지. 전부터 들고 있었거나 합병으로 받은 것 h, 이번에 상장한 회사 l, 새로 산 것 빈칸, 13F 로 알 수 없으면 None"""
        a, b = max((q for q in P.get(f, {}) if q < day), default=""), min((q for q in P.get(f, {}) if q >= day), default=""); A, B = [act(f, q, t)[0] if q else 0 for q in (a, b)]
        if a and t in P[f][a] and A not in (NEW, LIST) or GOT in (A, B): return "h"
        return "l" if LIST in (A, B) or NEW not in (A, B) and any(t in new.get(q, ()) for q in [q for q in qs if q < day][-1:] + [q for q in qs if q >= day][:1]) else "" if NEW in (A, B) else None

    sp = PF["spy"]; spa = lambda n: round(100 * (math.prod(1 + x / 100 for x in sp[-n:]) ** (4 / n) - 1)) if len(sp) >= n else None
    return {"q": qn(q1), "wait": wait, "funds": [{"id": F[0], "n": F[1], "o": F[2], "w": F[3], "g": F[4], "d": F[6], **top[F[0]]} for F in FUNDS if F[0] in P], "only": [dict(zip(("id", "n", "o", "w", "g", "d"), (*F[:5], F[6]))) for F in FUNDS if not F[5]], "spy": [spa(4), spa(12), spa(20)], "pq": (PF["q"] or [None])[-1],
            "moves": [[t, name(t), M[t]] for t in sorted(M) if len(M[t]) > 1]}, {t: name(t) for t in NM}, code, how


def debut(ciks):
    """{CIK: 상장한 날쯤}. 첫 분기·연간 보고서를 낸 날. 상장 전 회사가 상장사와 합치면서 이름을 바꾼 것(펄크럼 → 슬레이트)은 이름을 바꾼 날. 물어본 것은 corp.json 의 ask 에 적어 둔다"""
    d = load("corp.json", {}); D = d.setdefault("ask", {}).setdefault("debut", {})
    def ask(c):
        j = json.loads(get("https://data.sec.gov/submissions/CIK%010d.json" % c)); r = j["filings"]["recent"]
        return max([min([day for form, day in zip(r["form"], r["filingDate"]) if re.match(r"10-[KQ]|20-F|40-F|6-K", form)] or ["9"]) if not j["filings"]["files"] else "", *[(n.get("to") or "")[:10] for n in j.get("formerNames") or []]])
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        L = sorted(c for c in ciks if c and str(c) not in D)
        for c, x in zip(L, ex.map(ask, L)): D[str(c)] = x
    if L: save("corp.json", d)
    return D


def feed(DG, NM, KN, code, how):
    """13D·13G. 같은 펀드가 같은 종목에 앞서 낸 지분율(b)을 옆에 붙이고, 최근 200일치만 화면에 보낸다. 앞 공시는 없지만 13F 로 보면 전부터 들고 있던 것은 h, 이번에 상장한 회사는 l"""
    # 회사 번호로 받은 목록에는 남이 이 회사 주식을 샀다고 낸 공시(게임스톱, 엔비디아)도 섞여 있다
    out = sorted({(r["f"], r["a"]): r for r in DG if r["i"] != r["cik"]}.values(), key=lambda r: (r["d"], r["a"], r["f"]), reverse=True); T = tickers(known())
    for r in out:
        t = code(r["c"], r["n"]) if r["c"].strip("0") else r["c"]
        if t == r["c"]: t = T.get(r["i"]) or (nice(r["n"]) if not r["c"].strip("0") else t); t = SAME.get(t, t)       # 갓 상장한 회사: 공시에 적힌 회사 번호로 찾는다
        r["t"] = t; r["ko"] = KN.get(t) or NM.get(t) or nice(r["n"])
    out = [r for r in out if r["t"] not in OWN.get(r["f"], ())]; at = {}
    for r in out: at.setdefault((r["f"], r["t"], r["d"]), r)          # 같은 날 같은 종목을 두 번 냈으면 나중 것만
    out = [r for r in out if at[r["f"], r["t"], r["d"]] is r]
    for i, r in enumerate(out):
        r["b"] = next((e["p"] for e in out[i + 1:] if e["f"] == r["f"] and (e["t"] == r["t"] or 0 < e["i"] == r["i"] and e["t"] not in known())), None)          # 이름과 코드를 바꾼 회사(스탠더드바이오툴스 → 트리라인)는 회사 번호로 잇는다. 앞 코드가 아직 살아 있으면 다른 주식이다
    day = str(datetime.date.today() - datetime.timedelta(days=200)); out = [r for r in out if r["d"] >= day]
    H = {(r["f"], r["a"]): how(r["f"], r["t"], r["d"]) for r in out if r["b"] is None and "m" not in r}
    try: D = debut({r["i"] for r in out if H.get((r["f"], r["a"]), "") is None and r["p"] >= 4.95})
    except Exception as e: BAD.append("새로 상장한 회사: %s" % e); print("새로 상장한 회사 못 물어봄", e, flush=True); D = {}
    for r in out:                                         # 13F 에 아직 안 나온 종목은 석 달 안에 상장했으면 상장 전부터 들고 있던 것으로 본다
        x = H.get((r["f"], r["a"]), "")
        if x is None: x = "l" if D.get(str(r["i"]), "") > str(datetime.date.fromisoformat(r["d"]) - datetime.timedelta(days=100)) else ""
        if x: r[x] = 1
    return [{k: r[k] for k in ("d", "f", "t", "ko", "p", "b", "k", "m", "h", "l") if k in r} for r in out]


def solo():
    """scout.py 가 찾은 개인(발굴 탭). 13F 없이 5% 공시만 낸다. 지분 공시를 펀드와 같이 따라간다. 이름과 소개는 who.json"""
    W, L = load("who.json", {}), []
    for e in load("scout.json", {}).get("solo", ()): f = "p%d" % e["c"]; n, d = W.get(str(e["c"])) or (e["n"], ""); ALSO[f] = [e["c"], *e.get("v", ())]; L.append((f, n, "", n, "개인", [], d))
    return L


def main():
    ids = sys.argv[1:]; G, old = load("guru.json", {}), load("dg.json", []); seen = {(r["f"], r["a"], r["cik"]): r for r in old}; bad = []; DG = []; R = {}; SOLO = solo(); ALL = FUNDS + SOLO
    with concurrent.futures.ThreadPoolExecutor(5) as ex:
        jobs = {ex.submit(fund, F): F for F in ALL if not ids or F[0] in ids}
        for j in concurrent.futures.as_completed(jobs):
            F = jobs[j]
            try: fid, d, dg = j.result()
            except Exception as e: bad.append("%s: %s" % (F[1], e)); print("실패", F[1], e, flush=True); DG += [r for r in old if r["f"] == F[0]]; continue
            if F in FUNDS: save("f/%s.json" % fid, d); R[fid] = d
            DG += holders(F, dg, seen)
    if ids: DG += [r for r in old if r["f"] not in ids and any(r["f"] == F[0] for F in ALL)]
    for F in FUNDS:
        if F[0] not in R and os.path.exists(os.path.join(HERE, "f/%s.json" % F[0])): R[F[0]] = load("f/%s.json" % F[0], None)
    R = {F[0]: R[F[0]] for F in FUNDS if F[0] in R}       # 받은 차례에 따라 이름이 달라지지 않게
    save("dg.json", sorted(DG, key=lambda r: (r["d"], r["a"]), reverse=True))
    C = symbols({c for d in R.values() for q in d["raw"].values() for c in q["h"] if c[1] != ":"} | {r["c"] for r in DG if r["c"].strip("0")}); T = tickers(known())
    for r in DG:                                          # 결제 불이행 파일에 아직 없는 새 회사
        if r["c"].strip("0") and not C.get(r["c"]) and r["i"] in T: C[r["c"]] = T[r["i"]]
    KN = korean(); S, NM, code, how = page(R, C, KN)
    new = json.loads(json.dumps({**S, "solo": [{"id": F[0], "n": F[1], "d": F[6]} for F in SOLO], "dg": feed(DG, NM, KN, code, how)}))
    if new != {k: v for k, v in G.items() if k != "at"}: save("guru.json", {"at": datetime.datetime.now(KST).strftime("%Y-%m-%d %H:%M"), **new})
    else: print("새 공시 없음")
    if bad or BAD: sys.exit("받지 못한 곳: " + " / ".join(bad + BAD))


if __name__ == "__main__":
    main()
