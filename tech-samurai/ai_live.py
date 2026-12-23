"""AI 산업 > 실시간 칸 자료(ai_live.json) 갱신. GitHub Actions(.github/workflows/tech-ai-live.yml)가 하루 네 번 돌린다.

tool   npm 공식 집계: AI 코딩 도구 내려받기 (하루)
sdk    파이썬 패키지 집계(pypistats): AI 회사 개발 라이브러리 내려받기 (하루). 180일만 주므로 받은 값을 쌓아 간다
gpu    GPU 대여료. 하루: United Compute, 주: GetDeploying (둘 다 CC BY 4.0). 주간은 1년만 주므로 쌓아 간다
arena  LM아레나 글쓰기 순위: 회사별 가장 높은 점수 (CC BY 4.0)
wiki   영어 위키백과 문서 조회수 (하루)
grid   미국 에너지정보청: 버지니아 도미니언 구역 전력 수요 (시간별 → 하루 평균)
git    깃허브 공개 저장소에 올라온 코드 제출(PR) 가운데 AI 도구가 만든 가지 이름(codex/·claude/ …)으로 센 것
하루 자료는 최근 날부터 거꾸로 7일씩 묶어 평균 낸다. 그래서 맨 오른쪽 점은 늘 '최근 7일'이고 매일 움직인다.
사용: python3 ai_live.py [이름 ...]   (없으면 전부). 실패한 자료는 기존 값을 둔다
"""
import collections, csv, datetime, io, json, os, sys, time, urllib.error, urllib.parse, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from update import get

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ai_live.json")
NOW = datetime.datetime.now(datetime.timezone.utc)
D0 = NOW.date()
DAY = datetime.timedelta(days=1)
iso = lambda s: datetime.date.fromisoformat(s)


def rows(url):
    return list(csv.DictReader(io.StringIO(get(url, timeout=240).decode("utf-8-sig"))))


def week7(s, since, digits=0, need=5, ref=None):
    """{이름: {날: 값}} → 최근 날부터 7일씩 묶은 하루 평균. x 는 묶음의 마지막 날"""
    end = iso(min(max(m) for m in s.values()))
    x = []
    while end >= iso(since):
        x.append(end); end -= 7 * DAY
    x.reverse()

    def avg(m, e):
        v = [m[k] for k in ((e - i * DAY).isoformat() for i in range(7)) if m.get(k) is not None]
        return round(sum(v) / len(v), digits) if len(v) >= need else None
    return {"x": [e.isoformat() for e in x], "v": {n: [avg(m, e) for e in x] for n, m in s.items()}}


def fresh(day, limit, name):
    if (D0 - iso(day)).days > limit:
        raise RuntimeError("%s: 최신 날짜가 %s 에서 멈춤" % (name, day))


# ---------- 내려받기 ----------
TOOL = {"클로드 코드": "@anthropic-ai/claude-code", "코덱스": "@openai/codex", "제미나이 CLI": "@google/gemini-cli", "코파일럿 CLI": "@github/copilot", "오픈코드": "opencode-ai"}
SDK = {"오픈AI": "openai", "앤트로픽": "anthropic", "구글": "google-genai"}


def tool(d):
    s = {}
    for n, p in TOOL.items():
        j = json.loads(get("https://api.npmjs.org/downloads/range/%s:%s/%s" % (D0 - 540 * DAY, D0 - DAY, p), tries=6))
        m = {r["day"]: r["downloads"] for r in j["downloads"]}
        while m and not m[max(m)]: m.pop(max(m))      # 아직 집계 안 된 날은 0 으로 온다
        for k in sorted(m):                            # 처음 나오기 전 날도 0 으로 온다
            if m[k]: break
            del m[k]
        # 하루만 비정상으로 튄 날(앞뒤 2주 가운데값의 8배 넘음)은 뺀다
        for k in list(m):
            v = sorted(m[q] for q in ((iso(k) + i * DAY).isoformat() for i in range(-14, 15)) if m.get(q) is not None)
            if m[k] > 5e6 and m[k] > 8 * v[len(v) // 2]: m[k] = None
        s[n] = m; time.sleep(4)
    d["tool"] = week7(s, (D0 - 530 * DAY).isoformat())
    fresh(d["tool"]["x"][-1], 5, "npm")


def sdk(d):
    s = {n: dict(m) for n, m in d.get("sdk", {}).get("raw", {}).items()}
    for n, p in SDK.items():
        for r in json.loads(get("https://pypistats.org/api/packages/%s/overall?mirrors=false" % p, tries=6))["data"]:
            s.setdefault(n, {})[r["date"]] = r["downloads"]
        time.sleep(3)
    d["sdk"] = {**week7(s, min(min(m) for m in s.values())), "raw": s}
    fresh(d["sdk"]["x"][-1], 6, "pypistats")


# ---------- GPU 대여료 ----------
CARD = {"B300": "nvidia-b300", "B200": "nvidia-b200", "H200": "nvidia-h200", "H100": "nvidia-h100"}


def gpu(d):
    s = collections.defaultdict(dict)
    for r in rows("https://raw.githubusercontent.com/United-Compute/gpu-price-tracker/main/data/index_daily.csv"):
        n = r["index"].upper()
        if n in CARD and r["close"]: s[n][r["date"]] = round(float(r["close"]), 2)
    x = sorted({k for m in s.values() for k in m})
    if set(s) != set(CARD) or len(x) < 30:
        raise RuntimeError("하루 자료 모양이 바뀜: %s" % {n: len(m) for n, m in s.items()})
    fresh(x[-1], 5, "GPU 하루")
    day = {"x": x, "v": {n: [s[n].get(k) for k in x] for n in CARD}}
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
    d["gpu"], d["gpuw"] = day, {"x": x, "v": {n: [w[n].get(k) for k in x] for n in CARD}}


# ---------- LM아레나 ----------
LAB = {"앤트로픽": "anthropic", "오픈AI": "openai", "구글": "google", "xAI": "xai", "딥시크": "deepseek", "알리바바": "alibaba"}


def arena(d):
    import pyarrow.parquet as pq
    b = get("https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset/resolve/main/text/full-00000-of-00001.parquet", timeout=240)
    t = pq.read_table(io.BytesIO(b))
    print(t.schema.names, t.num_rows)
    r = [q for q in t.to_pylist() if q.get("category", "overall") == "overall"]
    print(r[0], r[-1], collections.Counter(str(q.get("organization")) for q in r).most_common(25))
    s = collections.defaultdict(dict)
    inv = {v: k for k, v in LAB.items()}
    for q in r:
        n, k = inv.get(str(q["organization"]).lower()), str(q["leaderboard_publish_date"])[:10]
        if n: s[n][k] = max(s[n].get(k, 0), round(float(q["rating"])))
    al = sorted({k for m in s.values() for k in m})
    fresh(al[-1], 30, "LM아레나")
    x, e = [], iso(al[-1])
    while e >= iso("2025-01-01"): x.append(e.isoformat()); e -= 7 * DAY
    x.reverse()

    def at(m, e):                                      # 그날까지 나온 가장 최근 순위표
        k = [q for q in m if q <= e]
        return m[max(k)] if k and (iso(e) - iso(max(k))).days <= 28 else None
    d["arena"] = {"x": x, "v": {n: [at(s[n], e) for e in x] for n in LAB}}


# ---------- 위키백과 ----------
PAGE = {"챗GPT": ["ChatGPT"], "제미나이": ["Google_Gemini"], "클로드": ["Claude_(AI)", "Claude_(language_model)"], "그록": ["Grok_(chatbot)"], "딥시크": ["DeepSeek", "DeepSeek_(chatbot)"], "퍼플렉시티": ["Perplexity_AI"]}


def wiki(d):
    H = {"User-Agent": "TechSamurai/1.0 (https://shogun-cb.github.io/tech-samurai/; https://github.com/Shogun-CB/shogun-cb.github.io)"}
    s = {}
    for n, ps in PAGE.items():
        c = collections.Counter()
        for p in ps:                                   # 문서 이름이 바뀐 적이 있으면 더한다
            u = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/%s/daily/20221201/%s" % (urllib.parse.quote(p, safe=""), D0.strftime("%Y%m%d"))
            for r in json.loads(get(u, headers=H))["items"]:
                t = r["timestamp"]; c["%s-%s-%s" % (t[:4], t[4:6], t[6:8])] += r["views"]
            time.sleep(1)
        s[n] = c = dict(c)
        for k in list(c):                              # 자동 접속으로 하루만 튄 날은 뺀다
            v = sorted(c[q] for q in ((iso(k) + i * DAY).isoformat() for i in range(-14, 15)) if c.get(q) is not None)
            if len(v) > 14 and c[k] > 8 * v[len(v) // 2] and all((c.get((iso(k) + i * DAY).isoformat()) or 0) < c[k] / 4 for i in (-1, 1)): c[k] = None
    d["wiki"] = week7(s, "2024-01-01")
    fresh(d["wiki"]["x"][-1], 6, "위키백과")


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
    w = week7({"now": m, "ago": {(iso(k) + 364 * DAY).isoformat(): v for k, v in m.items() if (iso(k) + 364 * DAY).isoformat() <= max(m)}}, "2023-01-08")
    fresh(w["x"][-1], 8, "전력")
    d["grid"] = {**w, "raw": m}


# ---------- 깃허브 ----------
HEAD = {"클로드 코드": "claude", "코덱스": "codex", "커서": "cursor", "코파일럿": "copilot"}


class Stop(Exception): pass


def git(d):
    T0, H = time.time(), {"Accept": "application/vnd.github+json", "User-Agent": "tech-samurai", **({"Authorization": "Bearer " + os.environ["GH_TOKEN"]} if os.environ.get("GH_TOKEN") else {})}

    def count(q):
        for i in range(8):
            if time.time() - T0 > 60 * float(os.environ.get("GIT_MIN", 25)): raise Stop
            time.sleep(6)
            try:
                j = json.load(urllib.request.urlopen(urllib.request.Request("https://api.github.com/search/issues?per_page=1&q=" + urllib.parse.quote(q), headers=H), timeout=60))
                if not j["incomplete_results"]: return j["total_count"]
            except urllib.error.HTTPError as e:
                if e.code not in (403, 429, 502, 503): raise
                time.sleep(max(60, int(e.headers.get("Retry-After") or 0)))
        raise RuntimeError("깃허브가 계속 막음: " + q)
    raw = d.setdefault("gitraw", {"day": {}, "week": {}})
    names = {**HEAD, "전체": None}

    def fill(box, key, rng):
        for n, h in names.items():
            if n not in box.setdefault(key, {}): box[key][n] = count("is:pr %screated:%s" % ("head:%s/ " % h if h else "", rng))
    try:
        for i in range(1, 36):                         # 하루: 최근 35일. 어제·그제는 다시 센다
            k = (D0 - i * DAY).isoformat()
            if i <= 2 and raw.get("asof") != D0.isoformat(): raw["day"].pop(k, None)
            fill(raw["day"], k, k)
        raw["asof"] = D0.isoformat()
        e = D0 - DAY * (D0.weekday() + 1)              # 지난 일요일
        while e >= iso("2025-05-25"):
            fill(raw["week"], e.isoformat(), "%s..%s" % (e - 6 * DAY, e)); e -= 7 * DAY
    except Stop:
        print("시간을 다 써서 나머지는 다음에 이어서 셈")
    raw["day"] = {k: v for k, v in raw["day"].items() if k >= (D0 - 60 * DAY).isoformat()}
    ok = lambda box: sorted(k for k, v in box.items() if len(v) == len(names))
    a, b = ok(raw["day"]), ok(raw["week"])
    if not a: raise RuntimeError("하루 자료 없음")
    fresh(a[-1], 4, "깃허브")
    d["gitd"] = {"x": a, "v": {n: [raw["day"][k][n] for k in a] for n in names}}
    d["gitw"] = {"x": b, "v": {n: [round(raw["week"][k][n] / 7) for k in b] for n in names}}


def main():
    raw = open(DATA, encoding="utf-8").read() if os.path.exists(DATA) else "{}"
    bad = []
    for name in sys.argv[1:] or ["tool", "sdk", "gpu", "arena", "wiki", "grid", "git"]:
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
