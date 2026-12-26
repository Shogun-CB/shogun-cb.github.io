"""AI 산업 > 코딩·GPU·모델·전력 칸 자료(ai_live.json) 갱신. GitHub Actions(.github/workflows/tech-ai-live.yml)가 하루 네 번 돌린다.

모두 달마다 묶고, 구할 수 있으면 2023년 12월부터 담는다. 마지막 달은 지금까지 모인 날만으로 낸 값이다.
git    깃허브 공개 저장소에 올라온 코드 제출(PR) 가운데 AI 도구가 만든 가지 이름(codex/·claude/ …)으로 센 것
sdk    파이썬 공식 저장소 내려받기 기록(ClickHouse 공개 창고 ClickPy). 미러 복사는 뺀다
rent   GPU 세대별 값: 아마존 공식 요금표의 지난 판(17년 10월~)과, 스카이파일럿이 받아 둔 람다 요금표의 깃 기록(23년 1월~)
gpuw   GPU 종류별 대여료: GetDeploying (CC BY 4.0). 1년만 주므로 쌓아 간다
arena  LM아레나 글쓰기 순위: 회사별 가장 높은 점수 (CC BY 4.0)
media  LM아레나 그림·영상 순위: 회사별 가장 높은 점수 (CC BY 4.0)
grid   미국 에너지정보청: 버지니아 도미니언 구역 전력 수요 (시간별 → 하루 평균 → 달 평균)
사용: python3 ai_live.py [이름 ...]   (없으면 전부). 실패한 자료는 기존 값을 둔다
"""
import calendar, collections, concurrent.futures, csv, datetime, io, json, os, statistics, subprocess, sys, tempfile, time, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from update import get

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ai_live.json")
NOW = datetime.datetime.now(datetime.timezone.utc)
D0 = NOW.date()
DAY = datetime.timedelta(days=1)
iso = lambda s: datetime.date.fromisoformat(s)


def rows(url):
    return list(csv.DictReader(io.StringIO(get(url, timeout=240).decode("utf-8-sig"))))


def months(first, last=None):
    y, m = map(int, first.split("-")); out = []
    while "%d-%02d" % (y, m) <= (last or D0.isoformat()[:7]):
        out.append("%d-%02d" % (y, m)); m += 1
        if m > 12: y, m = y + 1, 1
    return out


def monthly(s, first, need=5):
    """{이름: {날: 값}} → 달마다 하루 평균. 날이 need 개 안 되는 달은 비운다(첫 달·마지막 달)"""
    x = months(first, max(max(m) for m in s.values())[:7])
    c = {n: collections.defaultdict(list) for n in s}
    for n, m in s.items():
        for k, v in m.items():
            if v is not None: c[n][k[:7]].append(v)
    if all(len(c[n][x[-1]]) < need for n in s): x.pop()       # 달이 막 바뀜
    return {"x": x, "v": {n: [round(sum(c[n][k]) / len(c[n][k])) if len(c[n][k]) >= need else None for k in x] for n in s}}


def fresh(day, limit, name):
    if (D0 - iso(day)).days > limit:
        raise RuntimeError("%s: 최신 날짜가 %s 에서 멈춤" % (name, day))


# ---------- 내려받기 ----------
SDK = {"openai": "오픈AI", "anthropic": "앤트로픽", "google-generativeai": "구글", "google-genai": "구글"}      # 구글은 옛 것과 새 것(24년 12월)을 더한다


def click(q):
    """ClickHouse 공개 창고(읽기 전용 demo 계정)"""
    u = "https://sql-clickhouse.clickhouse.com/?user=demo&query=" + urllib.parse.quote(q + " FORMAT JSONCompact")
    return json.loads(get(u, timeout=240, tries=4))["data"]


def sdk(d):
    q = ("SELECT project, date, sum(count) FROM pypi.pypi_downloads_per_day_by_version_by_installer_by_type WHERE project IN (%s) AND date >= '2023-12-01' "
         "AND installer NOT IN ('bandersnatch', 'z3c.pypimirror', 'Artifactory', 'devpi') GROUP BY project, date" % ", ".join("'%s'" % p for p in SDK))
    s = {n: collections.Counter() for n in SDK.values()}
    for p, k, c in click(q): s[SDK[p]][k] += int(c)
    last = max(max(m) for m in s.values())
    fresh(last, 6, "파이썬 내려받기")
    for m in s.values(): m.pop(last, None)             # 마지막 날은 덜 모였을 수 있다
    n = {p: len(m) for p, m in s.items()}
    if min(n.values()) < 1000: raise RuntimeError("지난 날이 빠짐: %s" % n)
    d["sdk"] = monthly(s, "2023-12")


# ---------- GPU 대여료 ----------
CARD = {"B300": "nvidia-b300", "B200": "nvidia-b200", "H200": "nvidia-h200", "H100": "nvidia-h100"}


def gpuw(d):
    o = d.get("gpuw", {"x": [], "v": {}})
    w = {n: dict(zip(o["x"], o["v"].get(n, []))) for n in CARD}
    for n, f in CARD.items():
        for r in rows("https://getdeploying.com/dataset/gpu-prices/%s.csv" % f):
            if r["billing_type"] == "ON_DEMAND" and r["median_price"] and int(r["provider_count"]) >= 4: w[n][r["date"]] = round(float(r["median_price"]), 2)
        time.sleep(1)
    x = sorted({k for m in w.values() for k in m})
    if len(x) < 45:
        raise RuntimeError("주간 자료가 짧음: %d" % len(x))
    fresh(x[-1], 14, "GPU 주간")
    d["gpuw"] = {"x": x, "v": {n: [w[n].get(k) for k in x] for n in CARD}}


# 8장짜리 서버의 정가를 한 장 값으로 나눈 것. 앞에 적은 글자로 시작하는 서버 가운데 가장 싼 값
AWS = {"V100": ("p3.16xlarge",), "A100": ("p4d.24xlarge",), "H100": ("p5.48xlarge",), "H200": ("p5en.48xlarge", "p5e.48xlarge"), "B200": ("p6-b200.48xlarge",), "B300": ("p6-b300.48xlarge",)}
LAM = {"V100": ("gpu_8x_v100",), "A100": ("gpu_8x_a100", "gpu_8x_a100_sxm4"), "H100": ("gpu_8x_h100_sxm5",), "B200": ("gpu_8x_b200_sxm6", "gpu_8x_b200_1800gib_e")}
OFFER = "https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/AmazonEC2/"


def aws(ver, reg):
    """아마존이 공개하는 그 달의 요금표(수백 MB)에서 GPU 서버 줄만 골라 읽는다"""
    names = {i: n for n, v in AWS.items() for i in v}
    for k in range(4):
        try:
            head, out, n = None, {}, 0
            with urllib.request.urlopen(urllib.request.Request("%s%s/%s/index.csv" % (OFFER, ver, reg), headers={"User-Agent": "tech-samurai"}), timeout=300) as r:
                for l in r:
                    n += 1
                    if l.startswith(b'"SKU"'): head = next(csv.reader([l.decode()]))
                    elif b'"p' in l and b'"OnDemand"' in l and any(b'"%s"' % i.encode() in l for i in names):
                        q = dict(zip(head, next(csv.reader([l.decode()]))))
                        if q["TermType"] == "OnDemand" and q["Operating System"] == "Linux" and q["Tenancy"] == "Shared" and q["Pre Installed S/W"] == "NA" and q.get("CapacityStatus", "Used") == "Used" and float(q["PricePerUnit"]) > 0:
                            c = names[q["Instance Type"]]; out[c] = min(out.get(c, 1e9), round(float(q["PricePerUnit"]) / 8, 2))
            if n < 10000: raise RuntimeError("요금표가 짧음")
            return out
        except Exception:
            if k == 3: raise
            time.sleep(10)


def rent(d):
    """GPU 세대별 값. 아마존은 공식 요금표의 지난 판(17년 10월~), 람다는 스카이파일럿 깃 기록(23년 1월~). 지난 달은 받아 둔 값을 쓴다"""
    old, now = d.get("rent", {}), D0.isoformat()[:7]
    A, L = {k: dict(v) for k, v in old.get("aws", {}).items()}, {k: dict(v) for k, v in old.get("lam", {}).items()}
    vs = json.loads(get(OFFER + "index.json", tries=4))["versions"]
    vs = {v["versionEffectiveBeginDate"][:7]: k for k, v in sorted(vs.items()) if v["versionEffectiveBeginDate"][:7] >= "2017-10"}
    todo = [m for m, k in vs.items() if A.get(m, {}).get("ver") != k]
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda q: (q[0], aws(vs[q[0]], q[1])), [(m, r) for m in todo for r in ("us-east-1", "us-west-2")]))
    for m in todo:
        A[m] = {"ver": vs[m]}
        for k, o in res:
            if k == m:
                for c, p in o.items(): A[m][c] = min(p, A[m].get(c, 1e9))
    fresh(max(vs.values())[:4] + "-" + max(vs.values())[4:6] + "-" + max(vs.values())[6:8], 40, "아마존 요금표")
    if "H100" not in A[max(A)]: raise RuntimeError("아마존 H100 요금이 없음")
    past = [m for m in months("2023-01") if m not in L and m != now]
    with tempfile.TemporaryDirectory() as t:
        g = lambda *a: subprocess.run(["git", *a], cwd=t, capture_output=True, text=True, check=True, timeout=900).stdout
        since = [] if past else ["--shallow-since=" + (D0 - 45 * DAY).isoformat()]      # 빠진 달이 있으면 기록 전체를 받아 채운다
        g("clone", "-q", "--filter=blob:none", "--no-checkout", *since, "https://github.com/skypilot-org/skypilot-catalog", ".")
        for m in [*past, now]:
            y, q = map(int, m.split("-"))
            c = g("rev-list", "-1", "--before=%s-%02dT23:59:59Z" % (m, calendar.monthrange(y, q)[1]), "HEAD").strip()
            f = sorted((int(p.split("/")[1][1:]), p) for p in g("ls-tree", "-r", "--name-only", c, "catalogs").split() if p.endswith(("/lambda/vms.csv", "/lambda.csv")))
            box = {}
            for r in csv.DictReader(io.StringIO(g("show", c + ":" + f[-1][1]))):
                for n, v in LAM.items():
                    if r["InstanceType"] in v and r["Price"]: box[n] = min(box.get(n, 1e9), round(float(r["Price"]) / float(r["AcceleratorCount"]), 2))
            if not box: raise RuntimeError(m + " 람다 요금이 없음")
            L[m] = box
        if not g("log", "-1", "--since=" + (D0 - 40 * DAY).isoformat(), "--format=%cs").strip(): raise RuntimeError("스카이파일럿 요금표가 40일 넘게 멈춤")
    out = {"aws": A, "lam": L}
    for k, raw, cards, y0 in (("a", A, AWS, "2018-01"), ("l", L, LAM, "2023-01")):
        qs = {}
        for m in sorted(raw):                          # 분기마다 마지막 달 값
            if m >= y0: qs.setdefault("%dQ%s" % ((int(m[5:]) + 2) // 3, m[2:4]), {}).update({c: p for c, p in raw[m].items() if c in cards})
        out[k] = {"x": list(qs), "v": {c: [q.get(c) for q in qs.values()] for c in cards}}
    d["rent"] = out


SPOT = {"A100": "p4d.24xlarge", "H100": "p5.48xlarge", "H200": "p5en.48xlarge", "B200": "p6-b200.48xlarge"}
SPOTR = ("us-east-1", "us-east-2", "us-west-2")


def spot(d):
    """아마존 GPU 스팟 가격(8장 서버를 장당으로). 스카이파일럿 깃 기록에서 사흘에 하나씩 뽑아, 값을 파는 구역이 늘어도 흔들리지 않게 미국 세 지역만 보고 구역들의 중간값을 달마다 평균한다.
    26년 4월~7월 중순은 원본 기록이 비어 있어 그대로 비운다. 끝난 달은 받아 둔 값을 쓴다"""
    raw, all_m = dict(d.get("spot", {}).get("raw", {})), months("2022-12")
    first = not raw
    want = all_m if first else all_m[-2:]
    with tempfile.TemporaryDirectory() as t:
        g = lambda *a: subprocess.run(["git", *a], cwd=t, capture_output=True, text=True, check=True, timeout=900).stdout
        g("clone", "-q", "--filter=blob:none", "--no-checkout", *([] if first else ["--shallow-since=" + (D0 - 70 * DAY).isoformat()]), "https://github.com/skypilot-org/skypilot-catalog", ".")
        pick = {}
        for l in g("log", "--reverse", "--format=%H %cs", "--", "catalogs/*/aws/vms.csv", "catalogs/*/aws.csv").split("\n"):
            if l and l.split()[1][:7] in want: pick[iso(l.split()[1]).toordinal() // 3] = l.split()

        def one(q):
            f = sorted((int(p.split("/")[1][1:]), p) for p in g("ls-tree", "-r", "--name-only", q[0], "catalogs").split() if p.endswith(("/aws/vms.csv", "/aws.csv")))
            v = collections.defaultdict(list)
            for r in csv.DictReader(io.StringIO(g("show", q[0] + ":" + f[-1][1]))):
                if r["InstanceType"] in SPOT.values() and r["Region"] in SPOTR and r["SpotPrice"]: v[r["InstanceType"]].append(float(r["SpotPrice"]) / 8)
            return q[1], {n: statistics.median(v[i]) for n, i in SPOT.items() if len(v[i]) >= 3}       # 구역이 세 곳은 있어야 쓴다
        with concurrent.futures.ThreadPoolExecutor(6) as ex: res = list(ex.map(one, pick.values()))
    if not res: raise RuntimeError("스팟 기록이 없음")
    fresh(max(k for k, _ in res), 15, "아마존 스팟")
    box = collections.defaultdict(lambda: collections.defaultdict(list))
    for k, v in res:
        for n, p in v.items(): box[k[:7]][n].append(p)
    for m, v in box.items():
        if first or m in want: raw[m] = {n: round(sum(p) / len(p), 2) for n, p in v.items() if len(p) >= 2}
    x = months("2022-12", max(m for m, v in raw.items() if v))
    if any(n not in raw[x[-1]] or not .2 < raw[x[-1]][n] < 40 for n in SPOT): raise RuntimeError("아마존 스팟: 값이 이상함 %s" % raw[x[-1]])
    d["spot"] = {"x": x, "v": {n: [raw.get(m, {}).get(n) for m in x] for n in SPOT}, "raw": raw, "to": max(k for k, _ in res)}


# ---------- LM아레나 ----------
LAB = {"앤트로픽": "anthropic", "오픈AI": "openai", "구글": "google", "xAI": "xai", "딥시크": "deepseek", "알리바바": "alibaba"}


# 24년 1월~25년 8월은 LM아레나가 그때 올린 순위표 파일(허깅페이스 lmarena-ai/chatbot-arena-leaderboard 의 elo_results_날짜.pkl, 그달 마지막 것)에서 옮겼다.
# 지금 주는 자료에는 그 뒤 없어진 모델(제미나이 2.5 프로 시험판 등)이 빠져 있어서다. 남아 있는 모델의 점수는 두 자료가 같다. 순서는 LAB 과 같다
ARENA_OLD = {
    "2024-01": [1150, 1249, 1215, None, None, 1034], "2024-02": [1150, 1254, 1218, None, 1080, 1147], "2024-03": [1254, 1251, 1204, None, 1075, 1148],
    "2024-04": [1251, 1257, 1248, None, 1079, 1153], "2024-05": [1248, 1287, 1268, None, 1077, 1184], "2024-06": [1271, 1287, 1266, None, 1179, 1185],
    "2024-07": [1271, 1286, 1266, None, 1221, 1187], "2024-08": [1270, 1316, 1301, 1295, 1219, 1187], "2024-09": [1269, 1339, 1299, 1293, 1252, 1257],
    "2024-10": [1286, 1340, 1303, 1290, 1256, 1263], "2024-11": [1282, 1361, 1365, 1289, 1258, 1263], "2024-12": [1283, 1365, 1373, 1288, 1315, 1279],
    "2025-01": [1284, 1365, 1382, 1288, 1358, 1282], "2025-02": [1313, 1377, 1385, 1288, 1363, 1335], "2025-03": [1306, 1406, 1440, 1404, 1370, 1340],
    "2025-04": [1301, 1418, 1439, 1402, 1373, 1340], "2025-05": [1296, 1409, 1446, 1399, 1368, 1337], "2025-06": [1373, 1428, 1477, 1422, 1424, 1388],
    "2025-07": [1375, 1431, 1474, 1438, 1426, 1390], "2025-08": [1417, 1429, 1466, 1431, 1424, 1429],
}


def arena(d):
    import pyarrow.parquet as pq
    b = get("https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/resolve/main/text/full-00000-of-00001.parquet", timeout=240)
    t = pq.read_table(io.BytesIO(b))
    r = [q for q in t.to_pylist() if q.get("category", "overall") == "overall"]
    inv, s = {v: k for k, v in LAB.items()}, collections.defaultdict(lambda: collections.defaultdict(dict))
    for q in r:
        n, k = inv.get(str(q["organization"]).lower()), str(q["leaderboard_publish_date"])[:10]
        if n: s[k[:7]][k][n] = max(s[k[:7]][k].get(n, 0), round(float(q["rating"])))
    fresh(max(k for m in s.values() for k in m), 30, "LM아레나")
    raw = {m: dict(zip(LAB, v)) for m, v in ARENA_OLD.items()}
    raw.update(d.get("arena", {}).get("raw", {}))
    x = months("2024-01", max(s))
    for m in x:                                        # 그달 마지막 순위표. 없어진 모델이 나중에 자료에서 빠지므로 지난 달 값은 굳힌다
        if m in s and (m not in raw or m in x[-2:]): raw[m] = s[m][max(s[m])]
    d["arena"] = {"x": x, "v": {n: [raw.get(m, {}).get(n) for m in x] for n in LAB}, "raw": raw}


ORG = {"openai": "오픈AI", "google": "구글", "meta": "메타", "microsoft-ai": "마이크로소프트", "microsoft": "마이크로소프트", "xai": "xAI", "bytedance": "바이트댄스",
       "kling": "콰이쇼우", "alibaba": "알리바바", "minimax": "미니맥스", "tencent": "텐센트", "bfl": "블랙포레스트랩스", "reve": "리브", "luma-ai": "루마", "recraft": "리크래프트",
       "ideogram": "아이디오그램", "skyreel": "스카이릴스", "runway": "런웨이", "baidu": "바이두", "amazon": "아마존", "pixverse": "픽스버스"}


def media(d):
    """그림·영상 만드는 AI. 이번 달 점수가 높은 회사 8곳만 담는다. 앞 4곳을 먼저 보인다"""
    import pyarrow.parquet as pq
    out = d.get("media", {})
    for name, sub, first in (("img", "text_to_image", "2025-01"), ("vid", "text_to_video", "2025-08")):
        b = get("https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/resolve/main/%s/full-00000-of-00001.parquet" % sub, timeout=240)
        s = collections.defaultdict(lambda: collections.defaultdict(dict))
        for q in pq.read_table(io.BytesIO(b)).to_pylist():
            o, k = str(q["organization"] or "").strip(), str(q["leaderboard_publish_date"])[:10]
            if q["category"] != "overall" or not o: continue
            n = ORG.get(o.lower(), o)
            s[k[:7]][k][n] = max(s[k[:7]][k].get(n, 0), round(float(q["rating"])))
        fresh(max(k for m in s.values() for k in m), 45, "LM아레나 " + sub)
        raw, x = dict(out.get(name, {}).get("raw", {})), months(first, max(s))
        for m in x:
            if m in s and (m not in raw or m in x[-2:]): raw[m] = s[m][max(s[m])]
        top = sorted(raw[x[-1]], key=lambda n: -raw[x[-1]][n])[:8]
        out[name] = {"x": x, "v": {n: [raw.get(m, {}).get(n) for m in x] for n in top}, "raw": raw}
    d["media"] = out


# ---------- 전력 ----------
def grid(d):
    m = dict(d.get("grid", {}).get("raw", {}))
    todo = [(y, h) for y in range(2022, D0.year + 1) for h in (1, 2) if (y, h) <= (D0.year, (D0.month + 5) // 6)]
    if m: todo = todo[-2:]                             # 지난 반년 치도 고쳐질 수 있어 두 개를 다시 받는다
    for y, h in todo:
        c = collections.defaultdict(list)
        try:
            r = rows("https://www.eia.gov/electricity/gridmonitor/sixMonthFiles/EIA930_SUBREGION_%d_%s.csv" % (y, ["Jan_Jun", "Jul_Dec"][h - 1]))
        except urllib.error.HTTPError:
            if (y, h) == todo[-1] and D0.day < 8: continue      # 반년이 막 시작돼 아직 파일이 없음
            raise
        for q in r:
            if q["Sub-Region"] == "DOM" and q["Demand (MW)"]:
                v = float(q["Demand (MW)"].replace(",", ""))
                if 5000 < v < 60000: c[q["Data Date"]].append(v)
        for k, v in c.items():
            if len(v) >= 23: m["%s-%s-%s" % (k[6:], k[:2], k[3:5])] = round(sum(v) / len(v))
    fresh(max(m), 8, "전력")
    year = lambda k: "%d%s" % (int(k[:4]) - 1, k[4:])
    ago = {k: m.get(year(k)) for k in m if k[:4] > "2022"}                                # 같은 날짜끼리 견준다
    d["grid"] = {**monthly({"now": {k: v for k, v in m.items() if k[:4] > "2022"}, "ago": ago}, "2023-01"), "raw": m}


# ---------- 깃허브 ----------
HEAD = {"클로드 코드": ("claude", "2025-02"), "코덱스": ("codex", "2025-05"), "커서": ("cursor", "2025-05"), "코파일럿": ("copilot", "2025-05")}      # 가지 앞이름, 도구가 나온 달


class Stop(Exception): pass


def git(d):
    T0, H = time.time(), {"Accept": "application/vnd.github+json", "User-Agent": "tech-samurai", **({"Authorization": "Bearer " + os.environ["GH_TOKEN"]} if os.environ.get("GH_TOKEN") else {})}

    def count(h, a, b):
        q = "is:pr %screated:%s..%s" % ("head:%s/ " % h if h else "", a, b)
        for i in range(6):
            if time.time() - T0 > 60 * float(os.environ.get("GIT_MIN", 25)): raise Stop
            time.sleep(6)
            try:
                j = json.load(urllib.request.urlopen(urllib.request.Request("https://api.github.com/search/issues?per_page=1&q=" + urllib.parse.quote(q), headers=H), timeout=60))
                if not j["incomplete_results"]: return j["total_count"]
                if i > 0 and a < b: break              # 너무 넓어 다 못 셈 → 반씩 나눠 센다
            except urllib.error.HTTPError as e:
                if e.code not in (403, 429, 502, 503): raise
                time.sleep(max(60, int(e.headers.get("Retry-After") or 0)))
        else: raise RuntimeError("깃허브가 계속 막음: " + q)
        c = a + (b - a) // 2
        return count(h, a, c) + count(h, c + DAY, b)
    raw = d.setdefault("gitraw", {})
    names, now, y = {**HEAD, "전체": (None, "2025-02")}, D0.isoformat()[:7], D0 - DAY
    try:
        for m in reversed(months("2025-02", y.isoformat()[:7])):                          # 최근 달부터. 끝난 달은 다음 달 7일까지 다시 센다
            a = iso(m + "-01"); b = min(a.replace(day=calendar.monthrange(a.year, a.month)[1]), y)
            if raw.get(m, {}).get("to") != b.isoformat() or (D0 - b).days <= 7 and raw[m].get("at") != D0.isoformat(): raw[m] = {"to": b.isoformat(), "at": D0.isoformat()}
            for n, (h, first) in names.items():
                if m >= first and n not in raw[m]: raw[m][n] = count(h, a, b)
    except Stop:
        print("시간을 다 써서 나머지는 다음에 이어서 셈")
    x = sorted(m for m, v in raw.items() if all(n in v for n, (h, f) in names.items() if m >= f))
    if not x: raise RuntimeError("깃허브 자료 없음")
    if int(raw[x[-1]]["to"][8:]) < 5: x.pop()          # 달이 막 바뀌면 며칠 모일 때까지 기다린다
    fresh(raw[x[-1]]["to"], 9, "깃허브")
    d["git"] = {"x": x, "v": {n: [round(raw[m][n] / int(raw[m]["to"][8:])) if n in raw[m] else None for m in x] for n in names}}


def main():
    raw = open(DATA, encoding="utf-8").read() if os.path.exists(DATA) else "{}"
    bad = []
    for name in sys.argv[1:] or ["sdk", "rent", "spot", "gpuw", "arena", "media", "grid", "git"]:
        d = json.loads(raw)
        try:
            globals()[name](d)
            d["at"] = NOW.isoformat(timespec="minutes")
            raw = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
            print(name, "확인 완료", flush=True)
        except Exception as e:
            bad.append(name); print("::error::%s 갱신 실패 (기존 값 유지): %r" % (name, e), flush=True)
        open(DATA, "w", encoding="utf-8").write(raw)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
