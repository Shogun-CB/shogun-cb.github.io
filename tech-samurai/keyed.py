"""무료 열쇠가 있어야 받는 자료(keyed.json) 갱신. GitHub Actions(.github/workflows/tech-keyed.yml)가 매일 돌린다.

openrouter  오픈라우터 공식 자료(CC BY 4.0): AI 모델·회사별 토큰 사용량. 열쇠 이름 OPENROUTER_KEY
kosis       국가데이터처(통계청) 국가통계포털: 반도체 생산·출하·재고, 가동률·생산능력. 열쇠 이름 KOSIS_KEY
radar       클라우드플레어 레이더(CC BY-NC 4.0): AI 봇 접속량, 생성형 AI 접속 순위, 디도스. 열쇠 이름 CLOUDFLARE_TOKEN

열쇠는 저장소 Secrets 에만 둔다. 열쇠가 없는 자료는 조용히 건너뛰고(실패가 아님) 화면에도 그 칸이 안 나온다.
열쇠가 주소에 들어가는 곳이 있어, 실패해도 주소와 응답 머리글을 기록에 남기지 않는다(hide).
사용: python3 keyed.py [이름 ...]      python3 keyed.py check  → 열쇠 없이 세 곳에 닿는지만 본다
"""
import collections, datetime, json, os, re, statistics, sys, time, urllib.error, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "keyed.json")
UTC = datetime.timezone.utc
NOW = datetime.datetime.now(UTC)
TODAY = NOW.date()
KST = NOW.astimezone(datetime.timezone(datetime.timedelta(hours=9)))
KEYS = {"openrouter": "OPENROUTER_KEY", "kosis": "KOSIS_KEY", "radar": "CLOUDFLARE_TOKEN"}
key = lambda n: os.environ.get(KEYS[n], "").strip()


def hide(s):
    """기록에 열쇠가 남지 않게 지운다. 주소에 넣으려고 바꾼 모양까지 지운다"""
    s = str(s)
    for n in KEYS:
        k = key(n)
        if k:
            for v in {k, urllib.parse.quote(k, safe=""), urllib.parse.quote(k), urllib.parse.quote_plus(k)}:
                s = s.replace(v, "***")
    return s


def ask(url, params=None, headers=None, tries=4, timeout=90):
    """JSON 을 받는다. 열쇠가 틀렸으면(401·403) 되풀이하지 않는다"""
    q = url + ("?" + urllib.parse.urlencode(params, doseq=True) if params else "")
    err = ""
    for i in range(tries):
        try:
            r = urllib.request.Request(q, headers={"User-Agent": "Mozilla/5.0 (compatible; tech-samurai-bot/1.0)", "Accept": "application/json", **(headers or {})})
            return json.loads(urllib.request.urlopen(r, timeout=timeout).read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")[:300]
            err = "HTTP %d %s" % (e.code, body)
            if e.code in (400, 401, 403, 404):
                break
            if e.code == 429:
                time.sleep(30)
        except Exception as e:
            err = "%s: %s" % (type(e).__name__, e)
        time.sleep(5 * (i + 1))
    raise RuntimeError(hide("%s 실패: %s" % (url, err)))


def months(a, b):
    out, (y, m) = [], (int(a[:4]), int(a[5:7]))
    while "%04d-%02d" % (y, m) <= b:
        out.append("%04d-%02d" % (y, m)); y, m = (y, m + 1) if m < 12 else (y + 1, 1)
    return out


def sig(v, n=4):
    return None if v is None else float("%.*g" % (n, v))


# ---------- 오픈라우터 ----------
LAB = {"anthropic": "앤트로픽", "openai": "오픈AI", "google": "구글", "x-ai": "xAI", "deepseek": "딥시크", "moonshotai": "문샷", "z-ai": "지푸", "qwen": "알리바바", "alibaba": "알리바바",
       "minimax": "미니맥스", "xiaomi": "샤오미", "tencent": "텐센트", "stepfun": "스텝펀", "stepfun-ai": "스텝펀", "bytedance": "바이트댄스", "bytedance-seed": "바이트댄스", "baidu": "바이두",
       "kwaipilot": "콰이쇼우", "meituan": "메이퇀", "inclusionai": "앤트그룹", "thudm": "지푸", "nvidia": "엔비디아", "meta-llama": "메타", "meta": "메타", "mistralai": "미스트랄",
       "microsoft": "마이크로소프트", "amazon": "아마존", "perplexity": "퍼플렉시티", "cohere": "코히어"}
CN = {"딥시크", "문샷", "지푸", "알리바바", "미니맥스", "샤오미", "텐센트", "스텝펀", "바이트댄스", "바이두", "콰이쇼우", "메이퇀", "앤트그룹"}
US = {"앤트로픽", "오픈AI", "구글", "xAI", "엔비디아", "메타", "마이크로소프트", "아마존", "퍼플렉시티"}
WORD = {"claude": "클로드", "gpt": "GPT", "gemini": "제미나이", "gemma": "젬마", "deepseek": "딥시크", "grok": "그록", "kimi": "키미", "glm": "GLM", "qwen": "큐원", "llama": "라마", "mistral": "미스트랄",
        "opus": "오퍼스", "sonnet": "소넷", "haiku": "하이쿠", "fable": "페이블", "flash": "플래시", "lite": "라이트", "pro": "프로", "mini": "미니", "nano": "나노", "fast": "패스트", "code": "코드", "coder": "코더",
        "max": "맥스", "plus": "플러스", "turbo": "터보", "minimax": "미니맥스", "mimo": "미모", "nemotron": "네모트론", "sol": "솔", "chat": "챗", "large": "라지", "small": "스몰", "medium": "미디엄",
        "codex": "코덱스", "air": "에어", "super": "슈퍼", "ultra": "울트라", "thinking": "생각", "oss": "오픈소스", "step": "스텝", "hunyuan": "훈위안", "seed": "시드", "devstral": "데브스트랄", "free": "", "muse": "뮤즈", "ember": "엠버", "luna": "루나", "terra": "테라", "instruct": "", "preview": "", "exp": "", "latest": ""}


def label(slug):
    """anthropic/claude-4.6-sonnet-20260217 → 클로드 4.6 소넷"""
    out = []
    for w in re.split(r"[-:_]", slug.split("/")[-1]):
        if re.fullmatch(r"20\d{6}|20\d\d|\d{4}", w):
            continue
        m = re.fullmatch(r"([a-z]+)(\d[\d.]*)", w)                 # qwen3.5 → 큐원 3.5
        if m and m[1] == "hy": out.append("훈위안 " + m[2]); continue
        if m and m[1] in ("k", "m", "o", "v"): out.append(w.upper() if m[1] != "v" and m[1] != "o" else w); continue
        w = WORD[m[1]] + " " + m[2] if m and m[1] in WORD else WORD.get(w, w.upper() if len(w) <= 2 else w)
        if w: out.append(w)
    return " ".join(out)


def openrouter(d):
    a, end, rows = datetime.date(2025, 1, 1), TODAY - datetime.timedelta(days=1), []
    while a <= end:                                               # 한 번에 366일까지
        b = min(a + datetime.timedelta(days=364), end)
        j = ask("https://openrouter.ai/api/v1/datasets/rankings-daily", {"start_date": str(a), "end_date": str(b)}, {"Authorization": "Bearer " + key("openrouter")})
        rows += j["data"]; meta = j.get("meta", {}); a = b + datetime.timedelta(days=1)
    day, lab, mod = collections.Counter(), collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    new = collections.Counter()
    for r in rows:
        t, s, v = r["date"][:10], r["model_permaslug"], int(r["total_tokens"])
        day[t] += v
        if s == "other" or "/" not in s:
            lab[t]["그 밖"] += v; continue
        o = s.split("/")[0]
        n = LAB.get(o)
        if not n: new[o] += v
        lab[t][n or "그 밖"] += v
        mod[t][s] += v
    D = sorted(day)
    if len(D) < 300 or D[-1] < str(end - datetime.timedelta(days=3)):
        raise RuntimeError("날짜가 비었거나 멈춤: %d일, 마지막 %s" % (len(D), D[-1] if D else "-"))
    if new: print("이름을 모르는 회사(그 밖으로 셈):", new.most_common(8))
    ms = months(D[0][:7], D[-1][:7])
    in_m = {m: [t for t in D if t[:7] == m] for m in ms}
    avg = lambda f, ts: sum(f(t) for t in ts) / len(ts) / 1e12     # 하루 평균, 조 개
    x = [m for m in ms if in_m[m]]
    names = collections.Counter()
    for t in D: names.update(lab[t])
    names = [n for n, _ in names.most_common() if n != "그 밖"]
    V = {n: [sig(avg(lambda t: lab[t][n], in_m[m])) or None for m in x] for n in names}   # 0 은 안 쓴 게 아니라 상위 50위 밖이라 빈칸
    tot = [sig(avg(lambda t: day[t], in_m[m]), 5) for m in x]
    side = lambda S: [sig(avg(lambda t: sum(lab[t][n] for n in S), in_m[m])) for m in x]
    # 주별 모델: 월요일부터 일요일까지 다 찬 주만
    wk = collections.defaultdict(list)
    for t in D:
        q = datetime.date.fromisoformat(t); wk[str(q - datetime.timedelta(days=q.weekday()))].append(t)
    wx = [w for w in sorted(wk) if len(wk[w]) == 7]
    rec, by = collections.Counter(), collections.defaultdict(dict)
    for w in wx:
        c = collections.Counter()
        for t in wk[w]:
            for s, v in mod[t].items(): c[label(s)] += v           # 무료판·날짜만 다른 판은 합친다
        for n, v in c.items(): by[n][w] = v / 7e12
        if w in wx[-4:]: rec.update(c)
    top = [n for n, _ in rec.most_common(8)]
    new_ = {"asof": meta.get("as_of", D[-1]), "x": x, "part": in_m[x[-1]][-1], "tot": tot, "v": V, "us": side(US), "cn": side(CN),
            "wx": wx, "wt": [sig(avg(lambda t: day[t], wk[w])) for w in wx], "model": {n: [sig(by[n].get(w)) for w in wx] for n in top}}
    old = d.get("openrouter")
    if old and len(new_["x"]) < len(old["x"]):
        raise RuntimeError("전보다 기간이 줄어듦 %d → %d" % (len(old["x"]), len(new_["x"])))
    d["openrouter"] = new_


# ---------- 국가통계포털 ----------
def ko(path, **p):
    j = ask("https://kosis.kr/openapi/" + path, {"apiKey": key("kosis"), "format": "json", "jsonVD": "Y", "orgId": "101", **p}, timeout=120)
    if isinstance(j, dict):
        raise RuntimeError(hide("국가통계포털 응답 오류 %s %s" % (j.get("err"), j.get("errMsg"))))
    return j


def table(tbl, want):
    """want: {이름: 항목 이름 고르는 함수}. 분류·항목 번호를 외우지 않고 표 설명에서 이름으로 찾는다"""
    dims, items = collections.defaultdict(list), []
    for r in ko("statisticsData.do", method="getMeta", type="ITM", tblId=tbl):
        (items if r["OBJ_ID"] == "ITEM" else dims[(int(r.get("OBJ_ID_SN") or 1), r["OBJ_NM"])]).append((r["ITM_ID"], re.sub(r"\s+", " ", r["ITM_NM"]).strip()))
    p = {}
    for i, k in enumerate(sorted(dims), 1):
        c = dims[k]
        hit = [q for q in c if q[1] in ("전국", "계")] if any("전국" == q[1] for q in c) else \
            [q for q in c if re.fullmatch(r"반도체( 제조업| 및 부품)?", q[1])] or sorted((q for q in c if "반도체" in q[1] and "장비" not in q[1] and "제외" not in q[1]), key=lambda q: len(q[1]))
        if not hit:
            raise RuntimeError("%s 분류 '%s'에서 반도체를 못 찾음: %s" % (tbl, k[1], [q[1] for q in c][:40]))
        print(tbl, k[1], "→", hit[0][1], "| 후보", [q[1] for q in c if "반도체" in q[1]])
        p["objL%d" % i] = hit[0][0]
    pick = {n: [q for q in items if f(q[1])] for n, f in want.items()}
    print(tbl, "항목", [q[1] for q in items], "→", {n: q[0][1] if q else None for n, q in pick.items()})
    pick = {n: q[0][0] for n, q in pick.items() if q}
    if not pick: raise RuntimeError(tbl + " 항목을 못 찾음")
    got = collections.defaultdict(dict)
    for r in ko("Param/statisticsParameterData.do", method="getList", tblId=tbl, itmId="+".join(pick.values()) + "+", prdSe="M", startPrdDe="200001", endPrdDe=KST.strftime("%Y%m"), **p):
        if re.fullmatch(r"-?[\d.]+", str(r.get("DT") or "")):
            got[r["ITM_ID"]][r["PRD_DE"][:4] + "-" + r["PRD_DE"][4:6]] = float(r["DT"])
    x = months(min(m for g in got.values() for m in g), max(m for g in got.values() for m in g))
    return {"x": x, "v": {n: [got[i].get(m) for m in x] for n, i in pick.items() if got.get(i)}}


def kosis(d):
    raw, sa = lambda s: "원지수" in s or "원계열" in s, lambda s: "계절" in s
    a = table("DT_1F02001", {n + t: (lambda s, n=n, f=f: n + "지수" in s and f(s)) for n in ("생산", "출하", "재고") for t, f in (("", raw), ("sa", sa))})
    if any(n not in a["v"] for n in ("생산", "출하", "재고")):
        raise RuntimeError("생산·출하·재고 가운데 빠진 것이 있음: %s" % list(a["v"]))
    b = table("DT_1F32001", {"가동률": lambda s: "가동률" in s and not sa(s), "생산능력": lambda s: "능력" in s and not sa(s)})
    for n, g, lo in (("prod", a, 3), ("cap", b, 3)):
        lim = months("2000-01", KST.strftime("%Y-%m"))[-1 - lo]
        if g["x"][-1] < lim: raise RuntimeError("%s 자료가 %s에서 멈춤" % (n, g["x"][-1]))
        old = (d.get("kosis") or {}).get(n)
        if old and len(g["x"]) < len(old["x"]): raise RuntimeError(n + " 기간이 전보다 줄어듦")
    d["kosis"] = {"prod": a, "cap": b}


# ---------- 클라우드플레어 레이더 ----------
def cf(path, **p):
    H = {"Authorization": "Bearer " + key("radar")}
    end = NOW.replace(hour=0, minute=0, second=0, microsecond=0)
    err = None
    for start in ("2024-01-01", "2024-07-01", "2025-01-01", None):   # 얼마나 오래된 것까지 주는지 적혀 있지 않아 긴 것부터 묻는다
        q = {"dateStart": start + "T00:00:00Z", "dateEnd": end.strftime("%Y-%m-%dT%H:%M:%SZ")} if start else {"dateRange": "52w"}
        try:
            j = ask("https://api.cloudflare.com/client/v4/radar/" + path, {**q, "format": "json", **p}, H)
            s = next(v for k, v in j["result"].items() if k != "meta" and isinstance(v, dict) and v.get("timestamps"))
            return s, j["result"]["meta"]
        except RuntimeError as e:
            err = e
            if "HTTP 400" not in str(e): raise
    raise err


def bym(ts, vs, f=statistics.mean):
    g = collections.defaultdict(list)
    for t, v in zip(ts, vs):
        if v not in (None, ""): g[t[:7]].append(float(v))
    x = months(min(g), max(g))
    return x, [sig(f(g[m])) if g.get(m) else None for m in x]


BOT = {"gptbot": "오픈AI 학습(GPTBot)", "oai-searchbot": "오픈AI 검색", "chatgpt-user": "챗GPT 이용자 요청", "claudebot": "앤트로픽(ClaudeBot)", "googlebot": "구글(Googlebot)", "bingbot": "마이크로소프트(Bingbot)", "meta-externalagent": "메타",
       "amazonbot": "아마존", "bytespider": "바이트댄스", "perplexitybot": "퍼플렉시티", "applebot": "애플", "ccbot": "커먼크롤", "other": "그 밖"}
WHY = {"training": "AI 학습", "search": "AI 검색", "user action": "이용자가 시킨 일", "mixed purpose": "검색과 학습 겸용", "undeclared": "밝히지 않음"}
SVC = {"chatgpt": "챗GPT", "openai": "챗GPT", "claude": "클로드", "claude / anthropic": "클로드", "anthropic": "클로드", "google gemini": "제미나이", "gemini": "제미나이", "deepseek": "딥시크", "perplexity": "퍼플렉시티", "grok": "그록", "grok / xai": "그록",
       "character.ai": "캐릭터AI", "character.ai ": "캐릭터AI", "github copilot": "깃허브 코파일럿", "windows copilot": "마이크로소프트 코파일럿", "microsoft copilot": "마이크로소프트 코파일럿", "quillbot": "퀼봇", "suno ai": "수노", "suno": "수노", "doubao": "더우바오", "windsurf": "윈드서프", "codeium": "윈드서프", "wordtune": "워드튠"}


def radar(d):
    out = {}
    s, m = cf("ai/bots/timeseries", aggInterval="1w")
    x, v = bym(s["timestamps"], s["values"])
    b0 = next(a for a in v if a)
    out["bots"] = {"x": x, "v": [None if a is None else sig(a / b0 * 100) for a in v]}
    for n, path, names, kw in (("who", "ai/bots/timeseries_groups/USER_AGENT", BOT, {"limitPerGroup": 9}), ("why", "ai/bots/timeseries_groups/CRAWL_PURPOSE", WHY, {})):
        s, _ = cf(path, aggInterval="1w", **kw)
        ts = s["timestamps"]; g = {names.get(k.lower(), k): bym(ts, z) for k, z in s.items() if k != "timestamps"}
        out[n] = {"x": next(iter(g.values()))[0], "v": {k: z[1] for k, z in g.items()}}
    s, _ = cf("ranking/internet_services/timeseries_groups", serviceCategory="Generative AI", limit=10)
    ts = s["timestamps"]
    g = {}
    for k, z in s.items():
        if k == "timestamps": continue
        q = bym(ts, [a if str(a).replace(".", "").isdigit() else None for a in z], statistics.median)
        g[SVC.get(k.lower(), k)] = dict(zip(*q))
    x = months(min(min(q) for q in g.values()), max(max(q) for q in g.values()))
    out["rank"] = {"x": x, "v": {k: [q.get(m) for m in x] for k, q in g.items()}}
    for n, path, kw in (("l7", "attacks/layer7/timeseries", {}), ("l3", "attacks/layer3/timeseries", {"metric": "bytes"})):
        s, _ = cf(path, aggInterval="1w", **kw)
        x, v = bym(s["timestamps"], s["values"]); b0 = next(a for a in v if a)
        out[n] = {"x": x, "v": [None if a is None else sig(a / b0 * 100) for a in v]}
    if out["bots"]["x"][-1] < months("2024-01", TODAY.isoformat()[:7])[-2]: raise RuntimeError("레이더 자료가 멈춤")
    d["radar"] = out


def check():
    """열쇠 없이도 답(열쇠가 없다는 오류)은 와야 한다. 깃허브 서버에서 세 곳에 닿는지 보는 용도"""
    for u in ("https://openrouter.ai/api/v1/datasets/rankings-daily", "https://kosis.kr/openapi/statisticsData.do?method=getMeta&type=ITM&orgId=101&tblId=DT_1F02001&format=json&jsonVD=Y",
              "https://api.cloudflare.com/client/v4/radar/ai/bots/timeseries?dateRange=7d"):
        t = time.time()
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (compatible; tech-samurai-bot/1.0)"}), timeout=60); s = "%d %s" % (r.status, r.read(200))
        except urllib.error.HTTPError as e: s = "%d %s" % (e.code, e.read(200))
        except Exception as e: s = "닿지 않음 %r" % e
        print(u.split("?")[0], "%.1f초" % (time.time() - t), s, flush=True)


def main():
    if "check" in sys.argv: return check()
    want = [a for a in sys.argv[1:] if a in KEYS] or list(KEYS)
    d = json.load(open(DATA, encoding="utf-8")) if os.path.exists(DATA) else {}
    bad, done = [], 0
    for n in want:
        if not key(n):
            print(n, "열쇠 없음, 건너뜀"); continue
        old = json.dumps(d)
        try:
            globals()[n](d); done += 1; print(n, "확인 완료", flush=True)
        except Exception as e:
            d = json.loads(old); bad.append(n)
            print("::error::%s 갱신 실패 (기존 값 유지): %s" % (n, hide(repr(e))), flush=True)
    if done:
        d["at"] = KST.strftime("%Y-%m-%d %H:%M")
        open(DATA, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, separators=(",", ":")))
    if bad: sys.exit(1)


if __name__ == "__main__":
    main()
