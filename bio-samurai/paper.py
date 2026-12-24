"""논문과 연구 자료로 보는 AI: 어느 단계가 AI 를 쓰는지, 어느 나라와 회사가 쓰는지, 연구실이 쓰는 AI 도구

pstep   약이 나오는 단계마다, 논문에서 AI 를 말한 비율 (펍메드)
pwork   연구실에서 하는 일마다, 논문에서 AI 를 말한 비율. 최근 1년 (펍메드)
pgen    생성형 AI 논문, AI 에이전트·파운데이션 모델·자율 실험실 논문 (펍메드)
pnat    나라별 AI 신약 논문, 신약 연구 논문, 네이처·사이언스·셀 논문 (펍메드)
pland   나라마다, 의학 논문에서 AI 를 말한 비율 (펍메드)
pfirm   대형 제약사 논문에서 AI 를 말한 비율 (펍메드)
pdx     검사 종류별, 논문에서 AI 를 말한 비율 (펍메드)
pmoda   약 종류별 논문, 동물 모델과 그것을 대신할 방법을 다룬 논문, 쥐를 쓴 논문 비율 (펍메드)
ptext   본문에 알파폴드와 AI 도구가 나온 논문, 감사의 글에 밝힌 AI 도우미 (펍메드 센트럴 본문 검색)
pdata   단일세포 연구(GEO), 유전자 해독 자료와 장비 비중(SRA), 실험으로 밝힌 단백질 구조(NCBI Structure)
nih     미국 국립보건원이 새로 연구비를 준 과제와 그 가운데 AI 를 쓰는 과제 (NIH RePORTER)

날짜는 모두 나중에 바뀌지 않는 날로 센다: 펍메드는 등재일(crdt), 본문은 공개일, 유전자 자료와 구조도 공개일. 그래서 최근 분기가 덜 모여 적게 나오는 일이 없다"""
import concurrent.futures, json, threading, time, urllib.parse, zlib

from kit import *

# ---------- 미국 국립의학도서관(NCBI)에서 분기마다 세기 ----------
EU, LOCK, LAST = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?", threading.Lock(), [0.0]
keep = lambda raw: save("raw/paper.json", raw)          # 천 번 넘게 물어야 해서 받는 중간에도 남긴다


def ask(db, term, q, **more):
    """한 분기에 올라온 것 가운데 검색식에 맞는 것. 열쇠 없이는 1초에 세 번까지만 물을 수 있다"""
    a, b = [e.strftime("%Y/%m/%d") for e in ends(q)]; p = {"db": db, "retmode": "json", "term": term, **more}
    if db == "pmc":                                      # 본문 공개일로 센다. 나온 지 오래된 논문을 뒤늦게 올린 것은 빼려고 낸 날이 1년 안쪽인 것만
        p["term"] = '(%s) AND ("%s"[PmcLiveDate] : "%s"[PmcLiveDate]) AND ("%d%s"[pdat] : "%d/12/31"[pdat])' % (term, a, b, int(a[:4]) - 1, a[4:], int(a[:4]) + 1)
    elif db == "structure": p["term"] = '(%s) AND ("%s"[MMDB Entry Date] : "%s"[MMDB Entry Date])' % (term, a, b)
    else: p.update(datetype="crdt" if db == "pubmed" else "pdat", mindate=a, maxdate=b)
    for k in range(5):
        with LOCK: time.sleep(max(0, LAST[0] + .36 - time.time())); LAST[0] = time.time()
        r = json.loads(get(EU + urllib.parse.urlencode(p), timeout=90), strict=False).get("esearchresult", {})
        if "count" in r: return r
        time.sleep(3 * (k + 1))
    raise RuntimeError("NCBI 가 답하지 않음: %s %s" % (q, term[:90]))


def tally(raw, job, S, x, db="pubmed"):
    """{이름: 검색식} → {이름: [분기별 건수]}. 끝난 지 30일이 지나서 센 분기는 raw 에 남겨 다시 묻지 않는다. 검색식을 고치면 그 줄만 처음부터 다시 센다"""
    R, out = raw.setdefault(job, {}), {}
    for n, w in S.items():
        k = "%08x" % zlib.crc32((db + w).encode()); e = R.get(n)
        if not e or e["w"] != k: e = R[n] = {"w": k, "n": {}, "re": []}
        need = [q for q in x if q not in e["n"] or q in e["re"]]
        with concurrent.futures.ThreadPoolExecutor(2) as ex: e["n"].update(zip(need, ex.map(lambda q: int(ask(db, w, q, rettype="count")["count"]), need)))
        e["re"] = [q for q in need if (TODAY - ends(q)[1]).days < 30]; out[n] = [e["n"][q] for q in x]; keep(raw)
    return out


def sane(n, v, lo):
    """마지막 네 분기에 너무 작은 값이 있거나 한 분기 만에 반 토막이 나면 자료가 덜 들어온 것으로 보고 멈춘다"""
    if min(v[-4:]) < lo or v[-1] < .5 * v[-2]: raise RuntimeError("%s 이상함: %s" % (n, v[-4:]))


pc = lambda a, b, nd=1, lo=50: [round(100 * p / t, nd) if t >= lo else None for p, t in zip(a, b)]
year = lambda a, b, lo=100: pc(*[[sum(z[i - 3:i + 1]) for i in range(3, len(z))] for z in (a, b)], lo=lo)      # 최근 네 분기를 더한 비율. 첫 값은 네 번째 분기
any_ = lambda f, *w: "(" + " OR ".join("%s[%s]" % (e if e.isalnum() or e.rstrip("*").isalnum() else '"%s"' % e, f) for e in w) + ")"
tx = lambda *w: any_("tiab", *w)                         # 제목·요약·저자가 적은 핵심어

# AI 논문으로 치는 말. 요즘은 풀어 쓰지 않고 'AI-driven' 처럼만 적는 논문이 늘어서(26년에 4%) 그 말도 넣는다. 'AI' 두 글자만으로는 아로마타제 억제제 같은 다른 뜻이 섞여서 안 쓴다
AIW = tx("artificial intelligence", "machine learning", "deep learning", "convolutional neural network*", "deep neural network*", "artificial neural network*", "graph neural network*", "language model*", "generative AI",
         "AI-based", "AI-driven", "AI-powered", "AI-assisted", "AI-enabled", "AI-generated", "AI model*", "AI tool*", "AI system*", "AI agent*", "agentic AI", "ChatGPT*", "AlphaFold*")
NR = " NOT review[pt]"                                   # 남의 연구를 모아 정리한 리뷰 논문은 뺀다. 유행어로 AI 를 적는 일이 많다


def ratio(raw, job, S, x, lo, **k):
    """{이름: 분모 검색식} → {이름: AI 를 말한 논문의 비율(%)}"""
    A = tally(raw, job, S, x); B = tally(raw, job, {n + "+": w + " AND " + AIW for n, w in S.items()}, x)
    for n in S: sane(n, A[n], lo)
    return {n: pc(B[n + "+"], A[n], **k) for n in S}


# ---------- 단계마다 AI 를 말한 비율 ----------
STEP = {"병 원인 찾기": tx("therapeutic target*", "drug target*", "target identification", "target discovery"),
        "단백질 구조": tx("protein structure*", "protein folding", "structural biology", "cryo-EM", "cryo-electron microscopy"),
        "약 설계": tx("drug design", "drug discovery", "medicinal chemistry", "structure-activity relationship*", "lead optimization", "lead compound*"),
        "독성·동물시험": tx("preclinical", "pre-clinical", "drug toxicity", "drug-induced liver injury", "ADMET", "hepatotoxicity", "cardiotoxicity", "nephrotoxicity"),
        "임상시험": any_("ti", "clinical trial*", "randomized", "randomised"),
        "약 생산": tx("pharmaceutical manufactur*", "drug manufactur*", "biopharmaceutical*", "biomanufactur*", "bioprocess*"),
        "영상·병리 진단": "(" + tx("magnetic resonance imaging", "computed tomography", "mammogra*", "radiograph*", "ultrasound", "histopatholog*") + " AND diagnos*[tiab])",
        "전체 논문": "all[sb]"}


def pstep(d, raw):
    x = quarters("1Q18", done(10)); d["pstep"] = {"x": x, "v": ratio(raw, "pstep", {n: w + NR for n, w in STEP.items()}, x, 200)}


# 단계보다 잘게 나눈 일. 한 분기에 60편뿐인 일도 있어서 최근 네 분기를 더한다
WORK = {"새 단백질 설계": tx("protein design", "de novo design*"), "항체 설계": tx("antibody design", "antibody engineering", "antibody discovery", "antibody optimization"), "후보 물질 고르기": tx("virtual screening"),
        "기존 약 새 쓰임새 찾기": tx("drug repurposing", "drug repositioning"), "단일세포 분석": tx("single-cell"), "유전자가위": tx("CRISPR*")}


def pwork(d, raw):
    x = quarters("1Q18", done(10)); A = tally(raw, "pwork", {n: w + NR for n, w in WORK.items()}, x); B = tally(raw, "pwork", {n + "+": w + NR + " AND " + AIW for n, w in WORK.items()}, x)
    sane("후보 물질 고르기 논문", A["후보 물질 고르기"], 200); d["pwork"] = {"x": x[3:], "v": {n: year(B[n + "+"], A[n], 60) for n in WORK}}


# ---------- 생성형 AI 와 AI 에이전트 ----------
GEN = tx("large language model*", "ChatGPT*", "generative AI", "generative artificial intelligence")
NEW = {"파운데이션 모델": tx("foundation model*"), "디지털 트윈": tx("digital twin*"),
       "AI 에이전트": tx("AI agent*", "agentic AI", "agentic artificial intelligence", "LLM agent*", "LLM-based agent*", "agentic workflow*", "agentic framework*", "agentic system*"),
       "단백질 언어모델": tx("protein language model*"), "자율 실험실": tx("self-driving lab*", "autonomous laborator*", "autonomous experimentation"), "가상세포": tx("virtual cell", "virtual cells")}


def pgen(d, raw):
    x = quarters("1Q20", done(10)); v = tally(raw, "pgen", {"생성형 AI": GEN, **NEW}, x)
    sane("생성형 AI 논문", v["생성형 AI"], 1500); sane("에이전트 논문", v["AI 에이전트"], 80)
    d["pgen"] = {"x": x, "v": {"생성형 AI": v["생성형 AI"]}}; d["pagent"] = {"x": x, "v": {n: v[n] for n in NEW}}


# ---------- 나라별 논문 ----------
# 미국 저자는 나라 이름 없이 주 이름만 적는 일이 많다(18년 전체 논문의 넷 중 하나). 주 이름과 큰 도시도 미국으로 센다. 조지아는 나라 이름과 겹쳐 애틀랜타로 대신한다
USA = ("USA|United States|U.S.A.|Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|"
       "Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|"
       "Virginia|Washington|Wisconsin|Wyoming|Atlanta|Boston|Houston|Philadelphia|Chicago|Baltimore|Bethesda|San Francisco|Los Angeles|San Diego|Seattle")
EUR = ("Germany|France|United Kingdom|UK|England|Scotland|Spain|Italy|Netherlands|Belgium|Poland|Sweden|Denmark|Switzerland|Austria|Czechia|Czech Republic|Hungary|Bulgaria|Romania|Greece|Portugal|Finland|Norway|Ireland|Slovakia|"
       "Croatia|Estonia|Latvia|Lithuania|Slovenia")
LAND = {"미국": any_("ad", *USA.split("|")), "중국": "China[ad]", "유럽": any_("ad", *EUR.split("|")), "인도": "India[ad]", "일본": "Japan[ad]", "한국": "Korea[ad]"}
# 앞줄은 update.py 의 PAPER["AI 신약"] 과 같은 검색식이라 전체 수가 화면에 있는 차트와 맞는다
AIDRUG = ("(\"artificial intelligence\"[tiab] OR \"machine learning\"[tiab] OR \"deep learning\"[tiab] OR \"generative AI\"[tiab] OR \"language model\"[tiab] OR \"language models\"[tiab])"
          ' AND ("drug discovery"[tiab] OR "drug design"[tiab] OR "antibody design"[tiab] OR "protein design"[tiab])')
DRUG = "(" + STEP["병 원인 찾기"] + " OR " + STEP["약 설계"] + ")"
NN = " AND hasabstract AND \"journal article\"[pt] NOT (news[pt] OR comment[pt] OR editorial[pt] OR review[pt])"      # 기사와 해설은 빼고 연구 논문만. 사이언스가 22년부터 기사에도 요약을 붙여서 안 빼면 비율이 꺾인다
TOP = '("Nature"[jour] OR "Science"[jour] OR "Cell"[jour])' + NN


def pnat(d, raw):
    """여러 나라가 같이 쓴 논문은 나라마다 한 번씩 센다"""
    x = quarters("1Q18", done(10))
    for k, w, lo in (("pnat", AIDRUG, 200), ("pcn", DRUG, 3000), ("pcntop", TOP, 400)):
        v = tally(raw, k, {"전체": w, **{n: "(%s) AND %s" % (w, c) for n, c in LAND.items()}}, x); sane(k, v["전체"], lo); sane(k + " 중국", v["중국"], 50)
        d[k] = {"x": x, "v": v if k == "pnat" else {n: pc(v[n], v["전체"]) for n in LAND}}


# ---------- 나라마다 AI 를 말한 비율 ----------


def pland(d, raw):
    x = quarters("1Q18", done(10)); d["pland"] = {"x": x, "v": ratio(raw, "pland", {n: LAND[n] + NR for n in ("한국", "중국", "인도", "미국", "유럽", "일본")}, x, 5000)}


# ---------- 대형 제약사 ----------
FIRM = {"로슈": ["Genentech", "Hoffmann-La Roche", "Roche Diagnostics", "Roche Pharma*"], "아스트라제네카": ["AstraZeneca"], "노바티스": ["Novartis"], "머크": ["Merck & Co", "Merck Sharp", "MSD"], "화이자": ["Pfizer"],
        "존슨앤드존슨": ["Janssen", "Johnson & Johnson"], "BMS": ["Bristol Myers Squibb", "Bristol-Myers Squibb"], "사노피": ["Sanofi"], "GSK": ["GSK", "GlaxoSmithKline"], "애브비": ["AbbVie"], "일라이릴리": ["Eli Lilly"],
        "노보노디스크": ["Novo Nordisk A/S"], "바이엘": ["Bayer"], "암젠": ["Amgen"], "베링거인겔하임": ["Boehringer Ingelheim"], "다케다": ["Takeda Pharm*", "Takeda Development"]}      # 노보노디스크 재단이 돈을 댄 대학 연구소는 뺀다


def pfirm(d, raw):
    """회사 하나는 분기에 200~300편이라 분기 비율은 튄다. 최근 네 분기를 더해 비율을 낸다"""
    x = quarters("1Q18", done(10)); big = any_("ad", *[e for v in FIRM.values() for e in v])
    S = {"대형 제약사 16곳": big + NR, **{n: any_("ad", *v) + NR for n, v in FIRM.items()}}
    A = tally(raw, "pfirm", S, x); B = tally(raw, "pfirm", {n + "+": w + " AND " + AIW for n, w in S.items()}, x)
    sane("제약사 논문", A["대형 제약사 16곳"], 1000)
    w = STEP["전체 논문"] + NR; T = tally(raw, "pstep", {"전체 논문": w, "전체 논문+": w + " AND " + AIW}, x)          # 견줄 기준선. 단계별 비율(pstep)에서 센 것을 그대로 쓴다
    d["pfirm"] = {"x": x[3:], "v": {**{n: year(B[n + "+"], A[n]) for n in S}, "전체 논문": year(T["전체 논문+"], T["전체 논문"])}}


# ---------- 검사 종류별 AI 비율 ----------
DX = {"병리 사진": "(" + tx("whole slide image*", "digital pathology") + " OR histopatholog*[ti])", "유방 촬영": tx("mammogra*"), "가슴 엑스레이": tx("chest radiograph*", "chest X-ray*"),
      "당뇨 망막 사진": tx("diabetic retinopathy"), "심전도": tx("electrocardiogra*"), "대장내시경": tx("colonoscop*")}


def pdx(d, raw):
    x = quarters("1Q18", done(10)); d["pdx"] = {"x": x, "v": ratio(raw, "pdx", {n: w + NR for n, w in DX.items()}, x, 150)}


# ---------- 약 기술별 논문, 동물 모델과 그 대안 ----------
MODA = {"GLP-1 비만약": tx("GLP-1 receptor agonist*", "GLP-1RA*", "glucagon-like peptide-1 receptor agonist*", "semaglutide", "tirzepatide", "liraglutide", "retatrutide", "orforglipron"), "CAR-T": tx("chimeric antigen receptor*", "CAR-T"),
        "ADC": tx("antibody-drug conjugate*", "trastuzumab deruxtecan"), "이중항체": tx("bispecific antibod*", "T-cell engager*"), "단백질 분해제": tx("PROTAC*", "targeted protein degradation", "molecular glue*", "proteolysis targeting chimera*"),
        "RNA 간섭·안티센스": tx("siRNA therap*", "RNAi therap*", "siRNA delivery", "antisense oligonucleotide*", "inclisiran", "patisiran"), "방사성 치료제": tx("radioligand therap*", "177Lu", "Lu-177", "225Ac", "targeted alpha therap*"),
        "mRNA 백신·치료제": tx("mRNA vaccine*", "mRNA therap*")}
ALT = {"동물 모델": tx("animal model*"), "컴퓨터 시험": tx("in silico"), "오가노이드": tx("organoid*"), "장기칩": tx("organ-on-a-chip", "organs-on-chips", "organ-on-chip", "microphysiological system*")}


def pmoda(d, raw):
    x = quarters("1Q18", done(10)); v = tally(raw, "pmoda", {**MODA, **ALT}, x); sane("ADC 논문", v["ADC"], 200); sane("동물 모델 논문", v["동물 모델"], 1000)
    d["pmoda"] = {"x": x, "v": {n: v[n] for n in MODA}}; d["palt"] = {"x": x, "v": {n: v[n] for n in ALT}}
    m = tally(raw, "pmoda", {"쥐": tx("mice", "mouse", "rats", "rat") + NR, "전체": "all[sb]" + NR}, x); d["pmice"] = {"x": x, "v": {"쥐를 쓴 논문": pc(m["쥐"], m["전체"])}}


# ---------- 본문에 나온 AI 와 코드 ----------
bd = lambda *w: any_("Body - All Words", *w)
ack = lambda *w: any_("ACK", *w)                         # 감사의 글. 학술지들이 글쓰기에 AI 를 썼으면 여기에 이름과 판을 적으라고 한다
HELP = {"챗GPT": ack("ChatGPT", "GPT-4", "GPT-4o", "GPT-5", "OpenAI"), "클로드": ack("Anthropic", "Claude Opus", "Claude Sonnet", "Claude AI", "Claude Code"), "제미나이": ack("Gemini"), "딥시크": ack("DeepSeek"), "코파일럿": ack("Copilot"), "퍼플렉시티": ack("Perplexity")}
TEXT = {"알파폴드": bd("AlphaFold*")}
TOOL = {"엔엔유넷": bd("nnU-Net", "nnUNet"), "셀포즈": bd("Cellpose"), "딥랩컷": bd("DeepLabCut"), "볼츠·차이": bd("Boltz-1", "Boltz-2", "Boltz1", "Boltz2", "Chai-1"), "알에프디퓨전·프로틴MPNN": bd("RFdiffusion", "ProteinMPNN"), "토털세그멘테이터": bd("TotalSegmentator")}


def ptext(d, raw):
    """초록이 아니라 본문을 뒤진다. 실제로 그 도구를 쓴 논문은 초록보다 본문에 이름이 나온다(알파폴드는 아홉 배쯤)"""
    x = quarters("1Q18", done(10)); v = tally(raw, "ptext", {"전체": "all[sb]", **TEXT}, x, "pmc"); sane("본문 공개 논문", v["전체"], 150000)
    y = quarters("1Q20", x[-1]); t = tally(raw, "ptext", TOOL, y, "pmc"); sane("셀포즈 논문", t["셀포즈"], 100)
    d["paf"] = {"x": y, "v": {"알파폴드": v["알파폴드"][len(x) - len(y):]}}; d["ptool"] = {"x": y, "v": t}
    z = quarters("1Q23", x[-1]); h = tally(raw, "ptext", HELP, z, "pmc"); sane("챗GPT 도움", h["챗GPT"], 1000); d["phelp"] = {"x": z, "v": h}


# ---------- 연구 자료: 단일세포, 유전자 해독, 단백질 구조 ----------
GSE = '"gse"[Entry Type] NOT encode[Project] NOT "encode dcc"[All Fields] AND '          # 미국 정부 사업 ENCODE 는 실험 하나를 연구 하나로 올려 한 분기에 1,400건씩 몰리므로 뺀다. 쥐 실험(Mouse ENCODE)은 사업 이름이 달라서 올린 사람 이름(encode dcc)으로도 뺀다
GEO = {"단일세포": GSE + '("single cell"[All Fields] OR "single nucleus"[All Fields] OR "single nuclei"[All Fields] OR scRNA*[All Fields] OR snRNA*[All Fields])', "공간전사체": GSE + '(spatial transcriptom*[All Fields] OR visium[All Fields] OR xenium[All Fields] OR cosmx[All Fields] OR geomx[All Fields] OR merfish[All Fields] OR "stereo-seq"[All Fields])',
       "마이크로어레이": GSE + '"expression profiling by array"[DataSet Type]', "전체": GSE + "all[filter]"}
# 장비 비중은 실험 수가 아니라 연구 수로 센다. 실험 수로 세면 연구 하나가 한꺼번에 올린 수십만 건에 비중이 휘둘린다
NGS = GSE + "(" + " OR ".join('"%s profiling by high throughput sequencing"[DataSet Type]' % e for e in ("expression", "genome binding/occupancy", "methylation", "non coding rna", "genome variation")) + ")"
af = lambda *w: any_("All Fields", *w)
PLAT = {"일루미나": af("illumina", "hiseq", "novaseq", "nextseq", "miseq"), "MGI": af("dnbseq*", "mgiseq*", "bgiseq*"), "옥스퍼드 나노포어": af("nanopore", "minion", "promethion", "gridion"), "팩바이오": af("pacbio*", "sequel ii", "revio"), "엘리먼트": af("aviti")}
# 코로나 변이 감시, 세균 종류만 보는 앰플리콘 검사, 종류를 안 밝힌 것, 옛 방식 장비로 읽은 것은 뺀다. 연구 하나가 수십만 건을 한꺼번에 올려 23년 3분기 같은 때 두 배로 튀게 한다
SRA = 'all[sb] NOT "Severe acute respiratory syndrome coronavirus 2"[orgn] NOT "amplicon"[Strategy] NOT "other"[Strategy] NOT "capillary"[Platform]'
PDB = {"엑스선": '"x-ray diffraction"[Experimental Method]', "초저온 전자현미경": '"electron microscopy"[Experimental Method]', "전체": "all[sb]"}


def pdata(d, raw):
    x = quarters("1Q18", done(10)); g = tally(raw, "geo", GEO, x, "gds"); sane("GEO", g["전체"], 3000); sane("단일세포", g["단일세포"], 800)
    d["pgeo"] = {"x": x, "v": {n: g[n] for n in GEO if n != "전체"}}
    s = tally(raw, "sra", {"전체": SRA}, x, "sra"); sane("SRA", s["전체"], 300000); d["psra"] = {"x": x, "v": {"유전자 해독 자료": s["전체"]}}
    m = tally(raw, "geo", {"해독 연구": NGS, **{n: NGS + " AND " + w for n, w in PLAT.items()}}, x, "gds"); sane("해독 연구", m["해독 연구"], 3000); d["pseq"] = {"x": x, "v": {n: pc(m[n], m["해독 연구"]) for n in PLAT}}
    p = tally(raw, "pdb", PDB, x, "structure"); sane("단백질 구조", p["전체"], 2500); d["ppdb"] = {"x": x, "v": {n: p[n] for n in ("엑스선", "초저온 전자현미경")}}


# ---------- 미국 정부가 새로 연구비를 준 과제 ----------
def nih(d, raw):
    """미국 국립보건원이 새로 고른 연구 과제와, 그 가운데 제목이나 요약에 AI 가 나온 과제. 연구비를 준다고 알린 날로 센다. 큰 과제에 딸린 작은 과제와, 같은 곳에 올라오는 식품의약국·질병통제예방센터·보훈부 과제는 뺀다.
    1초에 한 번만 물을 수 있어서 가장 오래된 것부터 한 번만 세어 raw 에 두고, 지난 네 분기만 이레에 한 번 다시 센다(뒤늦게 올라오거나 날짜가 고쳐지는 과제가 있다)"""
    R, x = raw.setdefault("nih", {}), quarters("1Q17", done(20))
    for q in x:
        if q in R and (q not in x[-4:] or (TODAY - datetime.date.fromisoformat(R[q][2])).days < 7): continue
        a, b = [e.isoformat() for e in ends(q)]; c, n = {"award_notice_date": {"from_date": a, "to_date": b}, "award_types": ["1"], "exclude_subprojects": True, "agencies": ["NIH"]}, []
        for w in (c, {**c, "advanced_text_search": {"operator": "or", "search_field": "projecttitle,abstracttext", "search_text": '"machine learning" "deep learning" "artificial intelligence"'}}):
            j = get("https://api.reporter.nih.gov/v2/projects/search", json.dumps({"criteria": w, "limit": 1, "offset": 0, "include_fields": ["ProjectNum"]}).encode(), {"Content-Type": "application/json"}, timeout=90); n.append(json.loads(j)["meta"]["total"]); time.sleep(1.1)
        p = R.get(q)
        if not n[1] < n[0] < 2e4 or p and (n[0] < .9 * p[0] - 9 or n[1] < .8 * p[1] - 9): raise RuntimeError("국립보건원 과제 수가 이상함: %s %s, 전에는 %s" % (q, n, p))          # 전에 센 숫자를 그대로 두고 다음에 다시 묻는다
        R[q] = [*n, TODAY.isoformat()]; keep(raw)
    a, b = [[sum(R[q][k] for q in x[i - 3:i + 1]) for i in range(3, len(x))] for k in (0, 1)]          # 정부 회계연도가 끝나는 3분기에 몰려서 최근 1년을 더해 본다
    if a[-1] < 5000 or not .03 < b[-1] / a[-1] < .5: raise RuntimeError("국립보건원 과제 수가 이상함: %s %s" % (a[-1], b[-1]))
    d["nih"] = {"x": x[3:], "v": {"새 연구 과제": a, "AI를 쓰는 과제": [round(100 * f / e, 1) for e, f in zip(a, b)]}, "n": b}


JOBS = [pstep, pwork, pgen, pnat, pland, pfirm, pdx, pmoda, ptext, pdata, nih]
