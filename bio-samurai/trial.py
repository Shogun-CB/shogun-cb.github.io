"""바이오사무라이 임상·승인 자료

tr    새로 등록된 제약사 신약 임상을 약 종류, 병, 회사 국적으로 나눈 것 (미국 국립보건원 ClinicalTrials.gov)
cand  개발 코드로 따라간 신약 후보: 사람에게 처음 시험한 수, 3상에 처음 들어간 수, 거기까지 걸린 햇수, 3년 안에 2상으로 넘어간 비율 (ClinicalTrials.gov)
long  임상 한 건에 걸린 달수, 참가자 수, 한 달에 모은 사람, 중간에 멈춘 비율과 까닭 (ClinicalTrials.gov)
fih   사람에게 처음 시험한 날부터 FDA 승인까지 걸린 햇수 (openFDA + ClinicalTrials.gov)
fda2  신약 가운데 희귀질환·우선심사 비중, 바이오시밀러 승인 (openFDA)
anda  복제약 승인 (openFDA)
crl   FDA 가 승인을 미룬 편지와 까닭 (openFDA)
aitr  AI 를 쓰는 임상시험 수와 비중 (ClinicalTrials.gov)"""
import collections, concurrent.futures, datetime, functools, json, re, statistics, time, urllib.parse

from kit import *

NEW = ("AREA[StudyType]INTERVENTIONAL AND AREA[LeadSponsorClass]INDUSTRY AND (AREA[InterventionType]DRUG OR AREA[InterventionType]BIOLOGICAL) "
       "AND (AREA[Phase]EARLY_PHASE1 OR AREA[Phase]PHASE1 OR AREA[Phase]PHASE2 OR AREA[Phase]PHASE3)")          # update.py 의 trials() 와 같은 조건


def studies(w, fields, size=1000, **more):
    """조건에 맞는 시험을 모두. protocolSection 과 derivedSection"""
    out, tok = [], ""
    while True:
        j = json.loads(get(CT + urllib.parse.urlencode({"filter.advanced": w, "fields": fields, "pageSize": size, **more, **({"pageToken": tok} if tok else {})}), timeout=180))
        out += j["studies"]; tok = j.get("nextPageToken")
        if not tok: return out


def stale(R, x, key, n):
    """이번에 다시 받을 분기: 없는 것, 최근 n 분기, 그리고 받은 지 가장 오래된 세 분기. 옛 분기도 돌아가며 고친다"""
    old = sorted((q for q in x[:-n] if q in R), key=lambda q: R[q][key])
    return [q for q in x if q not in R or q in x[-n:]] + old[:3]


# ---------- 새 임상을 약 종류·병·회사 국적으로 ----------
RULE = 4                                                 # 아래 말 찾기 규칙을 고치면 1 올린다. 그러면 처음부터 다시 받는다
PAY = r"(?:vedotin|deruxtecan|emtansine|mafodotin|ozogamicin|\w*tesirine|\w*duocarmazine|\w*tansine|\w*dotin|(?!irino|topo|exa|belo|lurto|gima)\w*tecan|\w*sunirine)\b"
RAY = "|".join(r"(?<![A-Za-z0-9])\[?%s\]?\s?-?\s?%s\b|\b%s\s?-?\s?[\[(]?%s\b" % (n, a, a, n) for n, a in (e.split() for e in "177 Lu,225 Ac,131 I,90 Y,212 Pb,211 At,223 Ra,161 Tb,67 Cu,188 Re,186 Re,227 Th,153 Sm".split(",")))
# 종류: (종류를 가리키는 말, 약 이름, 어디서 찾나). n 약 이름, t 제목, d 약 설명, k 열쇠말, s 요약
KIND = {
    "GLP-1": (r"(?i:\bglp-?\s?1(?:\b|r)|glucagon[- ]like peptide[- ]?1|\bincretin)",
              r"(?i:\b(?!tedu|apra|glepa|dapi)\w+glutide\b|\w+glipron\b|tirzepatide|retatrutide|\w+dutide\b|cagrilintide|cagrisema|maridebart|maritide|exenatide|lixisenatide|ribupatide|berobenatide|ozempic|wegovy|mounjaro|zepbound|victoza|saxenda|trulicity|rybelsus)", "ntdks"),
    "ADC": (r"(?i:antibody[-\s]*(?:based[-\s]*)?drug[-\s]*conjugat|antibody[- ]conjugated drug|immunoconjugate)|\bADCs?\b(?![- ]?\d)",
            r"(?i:\b" + PAY + r"|\bT-?DXd\b|\bDato-?DXd|HER3-?DXd|\bI-?DXd|-dxd\b|\bT-DM1|enhertu|kadcyla|padcev|trodelvy|adcetris|polivy|besponsa|mylotarg|zynlonta|blenrep|tivdak|elahere|aidixi|datroway|\biza-?bren|sac-?tmt|\bSHR-?\s?A\d{4}\b|\bBL-?[BM]\d{2}D1\b)", "ntdks"),
    "이중항체": (r"(?i:\b(?:bi|tri|multi|tetra|quadri)-?\s?specific\b(?![- ]+(?:car|chimeric|t[- ]cells?|aptamer|ligand|peptide)\b)|t[- ]cell engag|\bbsabs?\b)|\bBiTEs?\b",
              r"(?i:\b\w{4,}mig\b|blinatumomab|emicizumab|amivantamab|teclistamab|talquetamab|elranatamab|epcoritamab|glofitamab|mosunetuzumab|tarlatamab|faricimab|cadonilimab|ivonescimab|zanidatamab|odronextamab|linvoseltamab|tebentafusp|catumaxomab|cevostamab|zenocutuzumab|tebotelimab|erfonrilimab|vabysmo|hemlibra|blincyto|rybrevant|imdelltra)", "ntdks"),
    "CAR-T": (r"\bCAR[- ]?T\b|\bCARTs?\b|\bCAR(?= gene| cells?\b)|(?i:chimeric antigen receptor)", r"(?i:\b\w+(?:cabta|melagen|mara)\w*leucel|\b\w+cabtagene\b|kymriah|yescarta|breyanzi|abecma|carvykti|tecartus|aucatzyl)", "ntdks"),
    "방사성 치료제": (r"(?i:radioligand therap|radionuclide therap|radioimmunotherap|targeted alpha|radiopharmaceutical therap)|\bPRRT\b|" + RAY,
                r"(?i:\blutetium|\bactinium|\bastatine|radium[- ]?223|xofigo|pluvicto|lutathera|vipivotide|satoreotide)", "ntdks"),
    "siRNA·ASO": (r"(?i:\bsi-?rnas?\b|small[- ]interfering|rna interference|\brnai\b|antisense|oligonucleotide)|\bASOs?\b", r"(?i:\b\w+siran\b|\b(?!ander|peter|peder)\w{3,}rsen\b|leqvio|onpattro|amvuttra|spinraza|givlaari|oxlumo)", "ntdks"),
    "mRNA": (r"(?i:\bm-?rna(?:[- ]based)?[- ](?:\w+[- ])?(?:vaccin|therap|encod|medicine|drug|candidate|platform|immuni|influenza|covid)|messenger (?:rna|ribonucleic acid)[^.]{0,30}(?:vaccin|therap|encod)|self-?amplifying (?:m-?|messenger )?rna|\bsa-?m?rna\b|\bmodrna|nucleoside[- ]modified|\bbnt162)", r"(?i:\bmrna-\d+|\b\w+meran\b|comirnaty|spikevax|cevumeran)", "ntd"),
    "유전자편집": (r"(?i:crispr|\bcas-?9\b|\bcas-?12\w?\b|base[- ]edit|prime[- ]edit|gene[- ]edit|genome[- ]edit|\btalens?\b|zinc[- ]finger nuclease|meganuclease)", r"(?i:exagamglogene|casgevy|\bctx001\b|\bntla-?\d+|\bverve-?\d+|\bbeam-?\d+|renizgamglogene|nexiguran|lonvoguran)", "ntdks"),
    "유전자치료": (r"(?i:adeno-?\s?associated|\bgene therapy|\bgene transfer)|\br?AAV(?:\d|rh|[- ](?:vector|based|mediated|gene|serotype))", r"(?i:\b\w+(?:parvovec|repvec|lentivec|tibvec)\b|onasemnogene|zolgensma|hemgenix|elevidys|luxturna|roctavian)", "ntdks"),
    "단백질 분해제": (r"(?i:\bprotacs?\b|proteolysis[- ]targeting|(?<!receptor )(?<!receptor down)(?:protein |targeted |btk |molecular glue |brd\d |irak4 |stat\d |bcl\S* |ikzf\S* |gspt1 |smarca2 |ar |kras\S* |chimeric )degraders?\b|molecular glue|protein degradation|cereblon e3 ligase)", r"(?i:\b\w*deg(?:alutamide|estrant|brutinib)\b|\b\w+(?:ti|i)deg\b|iberdomide|mezigdomide|golcadomide)", "ntdks"),
    "백신": (r"(?i:(?<!biological/)\bvaccin)", r"(?i:comirnaty|spikevax|gardasil|shingrix|prevnar)", "nt")}
KIND = {k: (re.compile(a), re.compile(b), w) for k, (a, b, w) in KIND.items()}
LEARN = {"GLP-1": .2, "ADC": .2, "이중항체": .2, "CAR-T": .4, "방사성 치료제": .2, "siRNA·ASO": .2, "유전자편집": .2, "단백질 분해제": .2}          # 약 코드를 배워서 더 찾는 종류. 그 코드가 붙은 시험 가운데 스스로도 그 종류라고 밝힌 비중이 이만큼은 돼야 믿는다
RIVAL = re.compile(r"comirnaty|spikevax|\bbnt162|mrna-1273|tozinameran|elasomeran|pfizer|moderna\b", re.I)          # 다른 회사가 견줄 때 쓴 mRNA 백신
PRIOR = re.compile(r"(?:previous|prior|prim(?:ed|ing)|complet|received|vaccinated|after)[^|.]{0,80}m-?rna[^|.]*", re.I)

# 병. 조건 칸에 적힌 말로 찾는다
ILLS = {
    "암": r"cancer|carcinoma|tumou?r|neoplas|malignan|lymphoma|leuka?emia|myeloma|melanoma|sarcoma|glioma|blastoma|metasta|\bn?sclc\b|\bnhl\b|\baml\b|\bcll\b|\bdlbcl\b|myelodysplas|myelofibros|polycyth|oncolog|mesothelioma|macroglobulin",
    "비만·당뇨": r"obes|overweight|weight (?:loss|management|reduction)|\bt[12]dm?\b|diabetes|hyperglyc|adiposity",
    "자가면역·염증": r"psoria|atopic|eczema|dermatitis|rheumatoid|lupus|ulcerative colitis|crohn|inflammatory bowel|spondyl|myasthenia|hidradenitis|alopecia areata|vitiligo|sj[oö]gren|urticaria|eosinophilic|pemphig|\bcidp\b|demyelinating poly|arteritis|systemic sclerosis|scleroderma|autoimmun|multiple sclerosis|neuromyelitis|uveitis|c[ao]?eliac|myositis|immune thrombocytop|iga nephropathy|graves|thyroid eye|vasculitis|graft[- ]versus|juvenile idiopathic|\bstill'?s disease|asthma|rhinosinusitis|nasal polyp|prurigo|membranous nephro|sarcoidosis|polymyalgia|lichen",
    "뇌·신경·정신": r"alzheimer|dementia|cognitive impair|parkinson|huntington|amyotrophic|\bals\b|multiple sclerosis|epilep|seizure|migraine|headache|depress|schizophren|bipolar|psychosis|psychotic|attention[- ]deficit|\badhd\b|autis|stroke|insomnia|narcolep|hypersomn|spinal muscular|muscular dystroph|neuropath|ataxia|restless|tourette|dyskinesia|anxiety|post[- ]?traumatic stress|\bptsd\b|obsessive|agitation|rett syndrome|dravet|lennox|myasthenia|friedreich|alcohol use|opioid use|smoking|addiction|neurodegener",
    "감염병": r"covid|sars-cov|coronavirus|influenza|\bflu\b|\brsv\b|respiratory syncytial|\bhiv|hepatitis [bcd]\b|\bhbv\b|\bhcv\b|pneumococc|meningococc|infection|sepsis|bacter[ie]|fung|candid|aspergill|malaria|tubercul|dengue|zika|chikungunya|ebola|herpes|zoster|papilloma|\bhpv|cytomegalo|\bcmv\b|epstein|rabies|measles|polio|tetanus|pertussis|diphtheria|rotavirus|norovirus|cholera|typhoid|pneumonia|anthrax|smallpox|mpox|lyme|difficile|onychomyc",
    "심장·혈관": r"heart|cardi(?!a cancer)|myocard|coronary|hypertens|atrial fib|atheroscl|cholesterol|dyslipid|lipida?emia|triglycerid|lipoprotein|angina|thrombo(?:sis|embol)|peripheral arter|aortic|vascular disease",
    "알츠하이머": r"alzheimer", "지방간": r"\bn?m?ash\b|steatohepat|fatty liver|\bnafld\b|\bmasld\b|steatotic liver"}
ILLS = {k: re.compile(w, re.I) for k, w in ILLS.items()}
# 당뇨에서 온 눈·콩팥·신경 병과 폐·눈의 높은 압력은 당뇨나 심장병 약이 아니다
NOTILL = re.compile(r"diabetic (?:macular|retinopath|foot|kidney|nephro|neuropath|peripheral|gastropar|ulcer)\w*[^|]*|diabetes insipidus|(?:pulmonary|ocular|portal|intracranial)(?: arterial)? hypertension", re.I)
# 약 코드(LY3437943, SHR-A1811). 표적 이름과 단계 이름은 뺀다
CODE = re.compile(r"(?<![A-Za-z0-9-])(?!(?:COVID|SARS|HER|PD|PDL|CD|IL|CYP|KRAS|EGFR|TROP|CLDN|CLD|GLP|TNF|CTLA|BCMA|GPRC|DLL|FGF|FGFR|VEGF|NSCLC|SCLC|DAY|WEEK|PART|DOSE|COHORT|ARM|PHASE|STAGE|TYPE|GRADE|HPV|HCV|HBV|HIV|RSV|CDH|MUC|FAP|SN|TOP|GD|CA|BRCA|HLA|DM|AUC|MIN|LOT|ECOG|G|C|Q|T|H|V|X|N|OF|IN|AT|TO|FOR|AND|THE|VS)[- ]?\d+(?:[A-Z]\d*)?(?![A-Za-z0-9]))"
                  r"(BAY ?\d{2}-\d{4}|\d[A-Z]{2}\d{3,5}|[A-Z]\d{3,8}|[A-Z]{2,6}(?:-| ?)[A-Z]{0,3}\d{2,8}(?:[A-Z]{1,2}\d{0,3})?|[A-Z]{2,5}-[A-Z]\d+[A-Z]\d*|SGN-[A-Z0-9]{3,8})(?![A-Za-z0-9])")
JOIN = re.compile(r"\+|&|;|\band\b|\bwith\b|combin|\bplus\b|±|\bor\b|\bvs\b|versus|, |[；，、]", re.I)          # 여러 약을 한 칸에 적은 것
codes = lambda s: {re.sub(r"[- ]", "", c.upper()) for c in CODE.findall(s)}
PLACE = re.compile(r"shanghai|beijing|jiangsu|suzhou|hangzhou|guangdong|guangzhou|shenzhen|chengdu|sichuan|chongqing|zhejiang|nanjing|hainan|shandong|qilu|hebei|hubei|wuhan|hunan|changsha|henan|zhengzhou|tianjin|xi'?an\b|shaanxi|jilin|changchun|liaoning|shenyang|dalian|anhui|hefei|fujian|xiamen|jiangxi|\bcspc\b|heng ?rui|china|sino(?:vac|pharm|cell|mab)|guizhou|guangxi|yunnan|shanxi|lianyungang|wuxi|changzhou|zhuhai|taizhou|ningbo|qingdao|hansoh|innovent|junshi|akeso|beigene|beone|zai lab|hutch", re.I)
KOREA = re.compile(r"\bkorea|seoul|samsung|celltrion|\blg chem|\bsk[- ]?(?:bio|life|chem|plasma)|hanmi|yuhan|daewoong|chong ?kun ?dang|green ?cross|\bgc (?:bio|cell)|genexine|helixmith|\babl bio|bridge biother|aptabio|oscotec|geneone life|legochem|ligachem|alteogen|abxis|\babion\b|curacle|tiumbio|pharmabcine|medy-?tox|hugel|kolon|sillajen|immunemed|gi innovation|aston sci|hk inno|boryung|ildong|dong-?a |voronoi|qurient|\bolix|olipass|prestige bio|vivozon|canariabio|onconic|cellivery|artiva|\bnibec|naibec|rznomics", re.I)
firm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\b(?:co|ltd|inc|llc|corp|corporation|limited|company|group|holdings?|plc|the)\b", "", s.lower()))


def land(R):
    """회사 이름 → 국적. 병원이 적힌 시험의 절반 이상을 자기 나라에서만 하는 회사(sort_out 이 찾아 둔 것)이거나, 이름에 지역·회사 이름이 든 것"""
    C, K = set(R["cn"]), set(R["kr"]); return lambda sp: "중국" if firm(sp) in C or PLACE.search(sp) else "한국" if firm(sp) in K or KOREA.search(sp) else "그 밖"


where_at = lambda p: {l.get("country") for l in p.get("contactsLocationsModule", {}).get("locations", [])} - {None, "Hong Kong", "Taiwan", "Macau"}          # 시험하는 병원이 있는 나라


def pull(q):
    """한 분기에 새로 등록된 제약사 신약 시험을 가볍게"""
    a, b = ends(q); out = []
    for s in studies("AREA[StudyFirstSubmitDate]RANGE[%s,%s] AND %s" % (a, b, NEW), "NCTId|BriefTitle|OfficialTitle|BriefSummary|Keyword|Condition|ConditionMeshTerm|InterventionName|InterventionOtherName|InterventionDescription|Phase|LeadSponsorName|LocationCountry", 500):
        p = s["protocolSection"]; i, c = p["identificationModule"], p.get("conditionsModule", {}); iv = [(e.get("name", ""), e.get("otherNames", []), e.get("description", "")) for e in p.get("armsInterventionsModule", {}).get("interventions", [])]
        out.append({"id": i["nctId"], "n": " | ".join(x for n, o, _ in iv for x in [n, *o]), "t": i.get("briefTitle", "") + " | " + i.get("officialTitle", ""), "d": " | ".join(e[2] for e in iv), "k": " | ".join(c.get("keywords", [])), "s": p.get("descriptionModule", {}).get("briefSummary", ""),
                    "c": " | ".join(c.get("conditions", []) + [m["term"] for m in s.get("derivedSection", {}).get("conditionBrowseModule", {}).get("meshes", [])]), "iv": iv, "ph": phase(p), "sp": p["sponsorCollaboratorsModule"]["leadSponsor"]["name"],
                    "co": where_at(p)})
    return q, out


def says(t, term, name):
    """시험이 '이 약은 이런 종류'라고 직접 밝힌 약 코드. 중국 회사는 코드만 적는 시험이 많아서, 밝힌 시험에서 배워 안 밝힌 시험도 찾는다"""
    out = set()
    for n, o, d in t["iv"]:
        if re.search("placebo", n, re.I) or JOIN.search(n): continue
        me = [n, *(e for e in o if not JOIN.search(e))]; cs = codes(" | ".join(me)); one = re.split(r"\. |\n", d)[0][:160]; m = term.search(one)
        if cs and (any(term.search(e) or name.search(e) for e in me) or m and not JOIN.search(one[:m.start()])): out |= cs
    for s in (t["t"], t["s"]):
        for m in CODE.finditer(s):
            r = re.match(r"\s*(?:for injection|injection)?\s*(?:\(|,|-|is |was )[^.;|)]{0,95}", s[m.end():m.end() + 110], re.I); w = r and term.search(r[0])
            if w and not JOIN.search(r[0][:w.start()]): out |= codes(m[1])
    return out


def mostly(sp, home):
    """이 회사가 이제까지 낸 시험의 절반 이상을 자기 나라에서만 했나"""
    L = [where_at(s["protocolSection"]) for s in studies("AREA[LeadSponsorClass]INDUSTRY", "LeadSponsorName|LocationCountry", **{"query.lead": '"%s"' % sp.replace('"', " ")}) if firm(s["protocolSection"]["sponsorCollaboratorsModule"]["leadSponsor"]["name"]) == firm(sp)]
    L = [e for e in L if e]; return sum(e == {home} for e in L) >= max(.5 * len(L), 1)


def sort_out(T, R):
    """시험마다 종류·병(has)과 회사 국적(home)을 단다. 배운 약 코드와 중국·한국 회사 이름은 R 에 쌓는다"""
    A = [t for L in T.values() for t in L]
    for t in A:
        t["h"] = {k for k, (a, b, w) in KIND.items() if any(a.search(t[c]) or b.search(t[c]) for c in w)}; t["code"] = codes(t["n"] + " | " + t["t"])
        if "mRNA" in t["h"] and not re.search("pfizer|biontech|moderna", t["sp"], re.I):
            w = " | ".join([PRIOR.sub(" ", t["t"])] + [x for n, o, e in t["iv"] for x in [" | ".join([n, *o, e])] if not RIVAL.search(x)])
            if not any(a.search(w) for a in KIND["mRNA"][:2]): t["h"].discard("mRNA")
    n = collections.Counter(c for t in A for c in t["code"])
    for k, least in LEARN.items():
        ev = collections.Counter(c for t in A for c in says(t, *KIND[k][:2])); hit = collections.Counter(c for t in A if k in t["h"] for c in t["code"])
        R["code"][k] = sorted(set(R["code"].get(k, [])) | {c for c, v in ev.items() if n[c] and hit[c] >= least * n[c]})
    for k, home in (("cn", "China"), ("kr", "South Korea")):
        S = collections.defaultdict(lambda: [0, 0, ""])          # 회사: 병원이 적힌 시험, 그중 자기 나라에서만, 이름
        for t in A:
            if t["co"]: e = S[firm(t["sp"])]; e[0] += 1; e[1] += t["co"] == {home}; e[2] = t["sp"]
        new = {f: e[2] for f, e in S.items() if e[1] >= .5 * e[0] and f not in R[k]}; no = R["no"][k]
        if R[k]:                                         # 매일은 최근 분기만 보므로, 거기서 새로 걸린 회사는 이제까지 낸 시험을 다 받아 확인한다
            for f in sorted(set(new) - set(no)):
                if not mostly(new[f], home): no.append(f)
        R[k] = sorted({*R[k], *new} - set(no))
    where, K = land(R), {k: set(v) for k, v in R["code"].items()}
    for t in A:
        t["home"] = where(t["sp"]); has = {k for k in KIND if k in t["h"] or t["code"] & K.get(k, set())}
        if "CAR-T" in has: has.discard("유전자치료")
        ill = NOTILL.sub(" ", t["c"]); t["has"] = has | {k for k, w in ILLS.items() if w.search(ill if k in ("비만·당뇨", "심장·혈관") else t["c"])}


def tr(d, raw):
    """등록한 날로 센다(update.py 의 ct 와 같은 조건, 같은 기다림). 한 시험이 두 종류에 들 수 있다(이중항체 ADC).
    회사 국적: 병원이 적힌 시험의 절반 이상을 한 나라에서만 하면 그 나라 회사. 병원은 등록 뒤에 더해지기도 하지만 회사 국적은 안 바뀌어서 최근 분기도 바로 셀 수 있다"""
    x = quarters("1Q18", done(45)); R = raw.get("tr", {})
    if R.get("rule") != RULE: R = raw["tr"] = {"rule": RULE, "code": {}, "cn": [], "kr": [], "no": {"cn": [], "kr": []}, "q": {}}
    Q = R["q"]; want = sorted(set(stale(Q, x, "day", 3)), key=qkey)
    with concurrent.futures.ThreadPoolExecutor(2) as ex: T = dict(ex.map(pull, want))
    sort_out(T, R)
    for q, L in T.items():
        N = collections.Counter({"전체": len(L)})
        for t in L:
            N[t["home"]] += 1
            for k in t["has"] | {"%d상" % t["ph"]}: N[k] += 1; N["중국 " + k] += t["home"] == "중국"
        Q[q] = {"day": str(TODAY), **N}
    at = lambda k: [Q[q].get(k, 0) for q in x]
    if min(at("전체")) < 400 or min(at("전체")[-4:]) < 700: raise RuntimeError("임상 건수가 너무 적음")
    if min(sum(at(k)[-4:]) for k in KIND) < 5: raise RuntimeError("약 종류 하나가 거의 0: %s" % {k: at(k)[-4:] for k in KIND})
    pc = lambda a, b: round(100 * a / b, 1) if b >= 20 else None; s4 = lambda v: [sum(v[i - 3:i + 1]) if i > 2 else None for i in range(len(v))]
    d["kind"] = {"x": x, "v": {k: at(k) for k in KIND}}
    d["ill"] = {"x": x, "v": {k: at(k) for k in ILLS}}
    d["from"] = {"x": x, "v": {"%s 회사" % k: at(k) for k in ("중국", "한국", "그 밖")}}; d["from"]["v"]["그 밖의 회사"] = d["from"]["v"].pop("그 밖 회사")
    d["cn"] = {"x": x, "v": {"전체": [pc(a, b) for a, b in zip(at("중국"), at("전체"))], **{"%d상" % p: [pc(a, b) for a, b in zip(at("중국 %d상" % p), at("%d상" % p))] for p in (1, 2, 3)}}}
    d["cnk"] = {"x": x[3:], "v": {k: [pc(a, b) for a, b in list(zip(s4(at("중국 " + k)), s4(at(k))))[3:]] for k in ("ADC", "이중항체", "CAR-T", "GLP-1", "siRNA·ASO")}}          # 건수가 적어 네 분기를 묶는다


# ---------- 신약 후보 하나하나를 개발 코드로 따라가기 ----------
SAME = re.compile(r"bio-?equivalen|bio-?availab|bio-?similar|fixed[- ]dose|generic|comparative|compar\w* (?:the )?(?:pk|pharmacokinetic)|pharmacokinetic\w* (?:similarity|comparison|comparability|equivalence)|(?:formulation|tablet|capsule|auto-?injector|pre-?filled)s? (?:vs|versus|and|compar)|drug interaction|co-?administ|relative|food[- ]effect|effect of food|(?:renal|hepatic) impair|japanese|mass balance|\bqt", re.I)          # 이미 있는 약을 견주거나 확인하는 시험
FIRST = re.compile(r"first[- ](?:in[- ]human|time)|ascending|escalat", re.I)


def each(iv):
    """시술 한 칸이 약 하나다. 약마다 코드 묶음(한 약에 코드가 둘일 수 있다). 여러 약을 한 칸에 적었으면 나눈다"""
    out = []
    for n, o in iv:
        L = [n, *o]; out += [codes(e) for w in L for e in JOIN.split(w)] if any(JOIN.search(e) and len(codes(e)) > 1 for e in L) else [codes(" | ".join(L))]
    return [g for g in out if g]


def cand(d, raw):
    """등록부 전체(1999년부터 8만여 건)에서 약의 개발 코드(LY3437943)가 처음 나온 시험을 그 약의 시작으로 본다. 7일에 한 번 새로 센다(40초).
    새 후보: 1상(1·2상 포함)에 처음 나온 약. 코드 없이 이름만 적은 약은 못 세지만(다섯에 하나쯤), 그 비중은 해마다 비슷하다
    3상에 처음 들어간 약: 앞선 1·2상 기록이 있는 것만. 첫 등록부터 3상 등록까지의 햇수도 잰다. 3상에 들어간 때로 묶어야 최근 것이 짧아 보이지 않는다.
    중국 회사는 2015년쯤부터 등록하기 시작해서 그 앞은 빨리 간 약만 보인다. 그래서 햇수는 2021년부터만 낸다
    3년 안에 2상으로 넘어간 비율: 3년을 꼬박 지켜본 후보만. 그래서 끝 분기의 값은 3년 전에 시작한 후보들 것이다"""
    x = quarters("1Q18", done(45)); R = raw.get("cand", {})
    if R.get("rule") != RULE or R.get("x") != x[-1] or (TODAY - datetime.date.fromisoformat(R["day"])).days >= 7:
        spans = ["1999-01-01,2002-12-31", "2003-01-01,2004-12-31"] + ["%d-%s" % (y, e % y) for y in range(2005, TODAY.year + 1) for e in ("01-01,%d-06-30", "07-01,%d-12-31")]
        one = lambda s: studies("AREA[StudyFirstSubmitDate]RANGE[%s] AND %s" % (s, NEW), "StudyFirstSubmitDate|Phase|LeadSponsorName|InterventionName|InterventionOtherName|BriefTitle|OfficialTitle"); L = []; where = land(raw["tr"])
        with concurrent.futures.ThreadPoolExecutor(2) as ex:
            for s in (e["protocolSection"] for L1 in ex.map(one, spans) for e in L1):
                i = s["identificationModule"]; t = i.get("briefTitle", "") + " | " + i.get("officialTitle", "")
                L.append((s["statusModule"]["studyFirstSubmitDate"], i.get("nctId") or t, phase(s), "PHASE1" in "".join(s["designModule"]["phases"]), where(s["sponsorCollaboratorsModule"]["leadSponsor"]["name"]), not SAME.search(t) or bool(FIRST.search(t)), each([(v.get("name", ""), v.get("otherNames", [])) for v in s.get("armsInterventionsModule", {}).get("interventions", [])]) or [codes(i.get("briefTitle", ""))]))
        if len(L) < 80000: raise RuntimeError("등록부에서 받은 임상이 너무 적음: %d" % len(L))
        L.sort(key=lambda e: e[:2]); seen, way, new = set(), collections.defaultdict(list), []          # way: 코드 → 그 약의 시험들(이른 것부터)
        for e in L:
            G = [g for g in e[6] if g]; fresh1 = [c for g in G if not g & seen for c in g]
            for c in set().union(*G): way[c].append(e); seen.add(c)
            if fresh1 and e[3] and e[5]: new.append((e, fresh1))
        side = lambda f: {k: [f(q, w) for q in x] for k, w in (("중국 회사", {"중국"}), ("중국 밖 회사", {"한국", "그 밖"}))}; N = collections.Counter((qof(e[0]), e[4]) for e, _ in new)
        go = {}                                          # 3상에 처음 들어간 약
        for c, W in way.items():
            b = next((e for e in W if e[2] == 3), None)
            if b and W[0][0] < b[0] and W[0][2] < 3: go.setdefault((W[0][1], b[1]), (b, (datetime.date.fromisoformat(b[0]) - datetime.date.fromisoformat(W[0][0])).days / 365.25))
        G = collections.defaultdict(list); [G[qof(b[0]), b[4]].append(y) for b, y in go.values()]
        last4 = lambda q, w: [y for i in range(4) for k in w for y in G[back(q, i), k]]
        late = lambda a, n: "%d%s" % (int(a[:4]) + n, a[4:]); M = collections.defaultdict(list)
        for e, C in new:
            if e[2] == 1: M[qof(e[0]), e[4]].append(any(b[2] > 1 and e[0] < b[0] <= late(e[0], 3) for c in C for b in way[c]))
        rate = lambda q, w: (lambda V: round(100 * sum(V) / len(V), 1) if len(V) >= 30 else None)([v for i in range(12, 16) for k in w for v in M[back(q, i), k]])
        R = {"rule": RULE, "x": x[-1], "day": str(TODAY), "v": {
            "cand": {"x": x, "v": side(lambda q, w: sum(N[q, k] for k in w))}, "p3": {"x": x, "v": side(lambda q, w: sum(len(G[q, k]) for k in w))},
            "go3": {"x": x, "v": side(lambda q, w: round(statistics.median(last4(q, w)), 1) if "중국" not in w or qkey(q) >= qkey("1Q21") else None), "n": side(lambda q, w: len(last4(q, w)))},
            "move": {"x": x, "v": {"전체": [rate(q, ("중국", "한국", "그 밖")) for q in x], **side(rate)}}}}
        if min(sum(v[-1] for v in R["v"][k]["v"].values()) for k in ("cand", "p3")) < 20: raise RuntimeError("새 후보나 3상에 들어간 약이 너무 적음")
        raw["cand"] = R                                  # 확인을 통과한 것만 남긴다. 먼저 남기면 다음 실행이 확인 없이 쓴다
    d.update(R["v"])


# ---------- 임상 한 건에 걸리는 시간, 중간에 멈추는 비율 ----------
# 멈춘 까닭(회사가 등록부에 적은 글). '안전성 문제 때문은 아님' 같은 말은 먼저 지운다
NOT = re.compile(r"(?:\bnot?\b(?! (?:meet|met|achiev|demonstrat|show|reach|support|sufficient|adequate|effective))|\bnon|unrelated|without|neither|rather than|nothing to do)[^.;,]{0,70}?(?:safety|efficacy|tolerab\w*|adverse|toxic\w*|benefit|risk)(?:(?!\bbut\b)[^.;,])*|(?:safety|efficacy|benefit|risk)[^.;,]{0,50}(?:\bnot (?:a |the |relat|affect|contribut|impact|influenc)|unrelated|\bno\b)(?:(?!\bbut\b)[^.;,])*", re.I)
HARD = r"(?:slow|\blow|poor|difficult\w*|challeng\w*|insufficient|inadequate|lack|unable|inabilit\w*|delay\w*|fail\w*|not enough|few|limited|problem|issue)"
WHY = [("효과 부족", r"futil|(?:lack\w*|loss) (?:of )?(?:\w+ ){0,3}(?:efficac|effect|clinical benefit|benefit|response|activity)|(?:insufficient|limited|inadequate|poor|modest|marginal|no|low|little|absence of) (?:[\w-]+ ){0,4}(?:efficac\w*|effect(?:iveness|s)?|activity|benefit|response|responses|difference)\b|(?:efficacy|activity|response)\w* (?:\w+ ){0,3}(?:was|were|is|are) (?:\w+ )?(?:limited|insufficient|low|modest|poor)|(?:did|does|do|was|were|has|have|is|could|would|will)(?: not|n't) (?:\w+ ){0,2}(?:meet|met|achieve\w*|demonstrate\w*|show\w*|reach\w*|support\w*|effective|(?:more )?efficacious)|fail(?:ed|ure|s)? to (?:meet|demonstrate|show|achieve|reach)|unlikely to|low probability|interim (?:futil|efficacy|analys|result|data|look)|negative (?:\w+ ){0,2}(?:result|data|outcome|top)|(?:efficacy|endpoint) (?:reasons|criteria|not)|(?:due to|because of|on) efficacy|reduced efficacy"),
       ("안전성", r"safety|toxic|adverse|\bdlts?\b|dose[- ]limiting|(?:risk|benefit)[-/: ]+(?:to[- ])?(?:risk|benefit|balance|ratio|profile|assess)|hepat|clinical hold|tolerab|side effect"),
       ("환자 모집", HARD + r"[^.;]{0,60}(?:enrol|recruit|accru|inclusion|patients|subjects|participants)|(?:enrol|recruit|accru|inclusion)\w*[^.;]{0,50}" + HARD + r"|^\W*(?:enrol|recruit|accru)\w*\W*$|(?:enrol|recruit|accru)\w* (?:rate|feasib|difficult)|not (?:\w+ )?enrol"),
       ("그 밖", r"covid|pandemic|sars-cov"),
       ("회사 사정", r"business|strateg|portfolio|priorit|commercial|fund|financ|budget|resource|bankrup|acqui(?:red|sition)|merger|econom|corporate|administrative|operational|(?:development|clinical|study|r&d) (?:plan|program|strategy|change)|(?:discontinu|terminat|stop|halt|ceas)\w* (?:of |the |all |further |its )*(?:clinical )?(?:development|program)|development (?:[\w-]+ ){0,8}(?:discontinued|ceased|stopped|terminated|halted)|no longer (?:be )?(?:pursu|develop|need)|licens|market|pipeline|sponsor|company|\bdecision\b|decided")]
WHY = [(n, re.compile(w, re.I)) for n, w in WHY]


def why(t):
    s = NOT.sub(" ", re.sub(r"\s+", " ", t)); return next((n for n, w in WHY if w.search(s)), "그 밖")


def long(d, raw):
    """1차 완료일(효과를 재는 마지막 검사가 끝난 날)이 그 분기까지 1년 안에 든 시험. 시작일부터 1차 완료일까지의 가운데 값.
    시작한 해로 묶으면 최근 것은 빨리 끝난 시험만 남아서 짧아 보인다. 그래서 끝난 때로 묶는다.
    늦게 알리는 회사가 많아 최근 분기는 절반 남짓만 들어와 있지만, 비율과 가운데 값은 거의 안 바뀐다. 그래도 네 분기를 묶는다"""
    x = quarters("1Q18", done(60)); T = {}
    def one(q):
        out = []
        for s in studies("AREA[PrimaryCompletionDate]RANGE[%s,%s] AND %s" % (*ends(q), NEW), "OverallStatus|StartDate|PrimaryCompletionDate|PrimaryCompletionDateType|EnrollmentCount|EnrollmentType|HealthyVolunteers|Condition|Phase"):
            p = s["protocolSection"]; t = p["statusModule"]; g = p.get("designModule", {}); a, b, n = t.get("startDateStruct", {}).get("date"), t["primaryCompletionDateStruct"], g.get("enrollmentInfo", {})
            if b.get("type") != "ACTUAL" or t["overallStatus"] == "WITHDRAWN" or not a: continue
            m = (datetime.date(*map(int, (b["date"] + "-15")[:10].split("-"))) - datetime.date(*map(int, (a + "-15")[:10].split("-")))).days / 30.4375
            if m < 0: continue
            n = n.get("count") if n.get("type") == "ACTUAL" else None
            out.append({"ph": phase(p), "ok": t["overallStatus"] != "TERMINATED", "m": m, "n": n, "pace": None if n is None else n / max(m, .5),
                        "hv": p.get("eligibilityModule", {}).get("healthyVolunteers", False), "onc": bool(ILLS["암"].search(" | ".join(p.get("conditionsModule", {}).get("conditions", []))))})
        return q, out
    def shut(q):
        """그 분기에 완전히 끝난 시험. 1차 완료일로 세면 아직 지켜보는 중인 시험이 '안 멈춘 것'으로 잡혔다가 나중에 멈춤으로 바뀌어 최근 비율이 낮게 나온다"""
        return q, [(phase(s["protocolSection"]), s["protocolSection"]["statusModule"]["overallStatus"] == "TERMINATED", s["protocolSection"]["statusModule"].get("whyStopped", "")) for s in
                   studies("AREA[CompletionDate]RANGE[%s,%s] AND (AREA[OverallStatus]COMPLETED OR AREA[OverallStatus]TERMINATED) AND %s" % (*ends(q), NEW), "OverallStatus|WhyStopped|CompletionDate|CompletionDateType|Phase") if s["protocolSection"]["statusModule"]["completionDateStruct"].get("type") == "ACTUAL"]
    with concurrent.futures.ThreadPoolExecutor(2) as ex: T, E = dict(ex.map(one, quarters(back(x[0], 3), x[-1]))), dict(ex.map(shut, quarters(back(x[0], 3), x[-1])))
    Y, Z = ([[t for i in range(4) for t in A[back(q, i)]] for q in x] for A in (T, E))
    if min(map(len, Y)) < 1500 or min(map(len, Z)) < 1500: raise RuntimeError("끝난 시험이 너무 적음: %s %s" % (list(map(len, Y))[-4:], list(map(len, Z))[-4:]))
    med = lambda f, k: [round(statistics.median([t[k] for t in L if t["ok"] and t[k] is not None and f(t)]), 1) for L in Y]
    d["dur"] = {"x": x, "v": {"1상(건강한 사람)": med(lambda t: t["ph"] == 1 and t["hv"], "m"), "1상(환자)": med(lambda t: t["ph"] == 1 and not t["hv"], "m"), "2상": med(lambda t: t["ph"] == 2, "m"), "3상": med(lambda t: t["ph"] == 3, "m")}}
    d["durc"] = {"x": x, "v": {"%d상 %s" % (p, "암" if c else "그 밖의 병"): med(lambda t: t["ph"] == p and t["onc"] == c, "m") for p in (2, 3) for c in (True, False)}}
    d["size"] = {"x": x, "v": {"2상": med(lambda t: t["ph"] == 2, "n"), "3상": med(lambda t: t["ph"] == 3, "n")}}
    d["pace"] = {"x": x, "v": {"2상": med(lambda t: t["ph"] == 2, "pace"), "3상": med(lambda t: t["ph"] == 3, "pace")}}          # 한 달에 참여한 사람 = 참가자 수 / 걸린 달수
    d["stop"] = {"x": x, "v": {"%d상" % p: [round(100 * sum(t[1] for t in L if t[0] == p) / sum(t[0] == p for t in L), 1) for L in Z] for p in (1, 2, 3)}}
    W = [collections.Counter(why(t[2]) for t in L if t[1] and t[2].strip()) for L in Z]
    d["why"] = {"x": x, "v": {k: [round(100 * c[k] / sum(c.values()), 1) for c in W] for k in ("회사 사정", "효과 부족", "환자 모집", "안전성", "그 밖")}, "n": [sum(c.values()) for c in W]}
    if not 15 < d["dur"]["v"]["3상"][-1] < 40 or not 5 < d["stop"]["v"]["2상"][-1] < 45: raise RuntimeError("임상 기간이나 멈춘 비율이 이상함")


# ---------- FDA 승인 (openFDA) ----------
@functools.lru_cache(None)
def drugs(search):
    out, n = [], 1
    while len(out) < n:
        j = json.loads(get("https://api.fda.gov/drug/drugsfda.json?" + urllib.parse.urlencode({"search": search, "limit": 1000, "skip": len(out)}), timeout=120))
        n = j["meta"]["results"]["total"]; out += j["results"]; time.sleep(.5)          # 열쇠 없이 쓰는 주소라 천천히
    return out


SUF = re.compile(r"-[A-Z]{4}$")                          # 바이오의약품 이름 끝에 붙는 뜻 없는 네 글자(infliximab-dyyb)
parts = lambda r: [w.strip() for p in r.get("products", []) for i in p.get("active_ingredients", []) for w in re.split(r"[;,]", i["name"].upper()) if w.strip()]          # 성분 이름
fq = lambda a: "%dQ%s" % ((int(a[4:6]) + 2) // 3, a[2:4])          # 20260930 → 3Q26
four = lambda c, q: sum(c[back(q, i)] for i in range(4))          # 최근 네 분기 합


def okay(r, kind=""):
    """처음 승인된 날과 그 서류. kind 가 있으면 그 갈래로 승인된 것만"""
    L = [(e["submission_status_date"], i, e) for i, e in enumerate(r.get("submissions", [])) if e.get("submission_type") == "ORIG" and e.get("submission_status") == "AP" and e.get("submission_status_date") and re.match(kind, e.get("submission_class_code") or "")]
    return min(L)[::2] if L else ("", None)


def fresh(since):
    """신약(update.py 의 fda 와 같은 규칙): (승인일, 성분들, 승인 서류). 같은 성분을 나눠 승인받은 것은 한 번"""
    R = {r["application_number"]: r for t in ("TYPE 1", "TYPE 1/4") for r in drugs('submissions.submission_class_code:"%s"' % t)}; out, seen = [], set()
    for no, r in sorted(R.items(), key=lambda e: (okay(e[1], r"TYPE 1(?!\d)")[0], e[0])):
        a, e = okay(r, r"TYPE 1(?!\d)"); c = frozenset(SUF.sub("", w) for w in parts(r))
        if a < since or c and c in seen: continue
        seen.add(c); out.append((a, sorted(c), e))
    if len(out) < 40: raise RuntimeError("신약 승인이 너무 적음")
    return out


# 성분 이름에서 뺄 소금 이름, 약 코드가 아닌 것, 혼자서는 어떤 약인지 모르는 말
SALT = re.compile(r"\b(?:(?:DI|MONO)?HYDROCHLORIDE|HCL|(?:DI|TRI)?SODIUM|POTASSIUM|CALCIUM|MAGNESIUM|(?:DI)?MESYLATE|MALEATE|SUCCINATE|(?:DI)?TOSYLATE|(?:DI)?PHOSPHATE|(?:HEMI)?SULFATE|ACETATE|CITRATE|TARTRATE|(?:HEMI)?FUMARATE|BESYLATE|(?:HYDRO)?BROMIDE|LACTATE|OXALATE|ADIPATE|MEGLUMINE|TROMETHAMINE|(?:MONO|DI|HEMI|SESQUI|HEMIPENTA)?HYDRATE|ANHYDROUS|CAMSYLATE|EDISYLATE|ESYLATE|XINAFOATE|MALATE|PIDOLATE|CHOLINE|LYSINE|OLAMINE|MEDOXOMIL|HYCLATE|GLUTAMATE|NITRATE|DECANOATE|CHLORIDE|KIT)\b")
MOL = re.compile(r"(?<![A-Za-z0-9])([A-Z]{1,6}[- ]?[A-Z]{0,3}\d{2,9}(?:-\d{2,4})?[A-Z]?)(?![A-Za-z0-9])")
NOTMOL = re.compile(r"^(?:NCT|CD|IL|HER|PD|PDL|CYP|COVID|SARS|PHASE|PART|DAY|WEEK|DOSE|COHORT|ARM|MG|IGG|FGF|GLP|KRAS|EGFR|TYPE|LU|GA|F|I|Y|AC|ZR|CU|TC|IN|TNF|MM|ML|OF|AND|SC|IV|QD|H|C|A|B|T|N|D|U|PH|PS|SN|G|V|WHO|NUMBER|RIF)[- ]?[A-Z]?\d+[A-Z]?$")
COMMON = {"INSULIN", "LUTETIUM", "COPPER", "GALLIUM", "ZIRCONIUM", "HUMAN", "RECOMBINANT", "ALPHA", "SODIUM", "FLUORINE", "TECHNETIUM", "INTERFERON", "PEGYLATED", "BOTULINUM", "COAGULATION", "ANTIHEMOPHILIC", "GADOLINIUM", "ESTRADIOL"}
MIX = re.compile(r"\+|&|\band\b|\bwith\b|combin|/|,|;|placebo", re.I)
plain = lambda c: re.sub(r"[- ]", "", c.upper())


def ask(q):
    """약 이름이나 코드로 찾은 시험들"""
    out = []
    for s in studies("AREA[StudyType]INTERVENTIONAL", "StartDate|Phase|LeadSponsorName|BriefTitle|OfficialTitle|InterventionName|InterventionOtherName", **{"query.intr": q}):
        s = s["protocolSection"]; i = s["identificationModule"]; iv = [[v.get("name", ""), *v.get("otherNames", [])] for v in s.get("armsInterventionsModule", {}).get("interventions", [])]
        out.append({"a": s["statusModule"].get("startDateStruct", {}).get("date", ""), "ph": set(s.get("designModule", {}).get("phases", [])), "sp": s["sponsorCollaboratorsModule"]["leadSponsor"]["name"], "iv": iv, "t": " | ".join([i.get("briefTitle", ""), i.get("officialTitle", "")] + [e for v in iv for e in v])})
    return out


def debut(n):
    """성분 이름 → 그 약을 사람에게 처음 시험한 날. 초기 시험은 개발 코드로만 올라온 것이 많다.
    그래서 이름과 코드가 나란히 적힌 시험에서 코드를 배워 한 번 더 찾는다. 여러 약을 한꺼번에 견주는 시험(약 8개 넘음)은 뺀다"""
    b = re.sub(r"\s+", " ", SALT.sub(" ", re.sub(r"^(?:FAM|ADO)-", "", re.sub(r"\(.*?\)", " ", n)))).strip(" ,-"); b = re.sub(r"[ -]+[A-Z]$", "", b) or n
    w = re.escape(next((e for e in b.split() if len(e) > 5 and e not in COMMON and not re.search(r"\d", e)), b)); me = re.compile(r"\b" + w, re.I); S = ask('"%s"' % b); c, form = collections.Counter(), {}
    for t in S:
        got = {m for v in t["iv"] if any(me.search(e) for e in v) for e in v if not MIX.search(me.sub("", e)) for m in MOL.findall(e)}
        for m in re.finditer(r"\b%s\w*(?: \w+)?\s*[(\[]\s*([^)\]]{3,40})[)\]]|([A-Za-z0-9- ]{3,16}?)\s*[(\[]\s*%s\w*\s*[)\]]" % (w, w), t["t"], re.I): got |= set(MOL.findall(m[1] or m[2] or ""))
        for k, g in {plain(g): g for g in sorted(got) if not NOTMOL.match(g.upper())}.items(): c[k] += 1; form.setdefault(k, g)
    A = [k for k, v in c.most_common(6) if v >= .25 * max(c.values())]; X = [t for t in S if me.search(t["t"])]
    if A:
        Z = ask(" OR ".join('"%s"' % e for k in A for e in sorted({form[k], form[k].replace("-", ""), form[k].replace("-", " ")})))
        for k in A:                                      # 짧은 코드는 다른 회사 약과 겹친다. 두 이름을 같이 쓴 회사의 시험만 믿는다
            H = [t for t in Z if k in plain(t["t"])]; own = {t["sp"] for t in H if me.search(t["t"])}; sure = len(k) >= 7 or sum(bool(me.search(t["t"])) for t in H) >= .3 * len(H); X += [t for t in H if sure or t["sp"] in own]
    hit = lambda t: sum(bool(me.search(" | ".join(v))) or any(k in plain("|".join(v)) for k in A) for v in t["iv"])
    return min((t["a"] for t in X if t["a"] and t["ph"] - {"NA", "PHASE4"} and (len(t["iv"]) <= 8 or hit(t) >= .25 * len(t["iv"]))), default="")


def fih(d, raw):
    """승인된 해로 묶는다. 시작한 해로 묶으면 최근 것은 빨리 끝난 약만 남아 짧아 보인다. 성분이 여럿이면 가장 늦게 나온 성분.
    1년 반보다 짧은 것은 옛날에 다른 나라에서 이미 쓰던 약이거나 등록이 빠진 것이라 뺀다"""
    x = quarters("1Q18", done(20)); L = [e for e in fresh("201604") if qkey(fq(e[0])) <= qkey(x[-1])]; R = raw.setdefault("fih", {})
    names = sorted({n for _, c, _ in L for n in c}); new = {n for a, c, _ in L if fq(a) in x[-2:] for n in c}; want = [n for n in names if n not in R or n in new]
    want += sorted((n for n in names if n not in want), key=lambda n: R[n][1])[:20]          # 등록부는 옛 시험도 가끔 고친다. 하루 20개씩 돌아가며 다시 본다
    with concurrent.futures.ThreadPoolExecutor(2) as ex:
        for n, a in zip(want, ex.map(debut, want)): R[n] = [a, str(TODAY)]
    day = lambda s: datetime.date(int(s[:4]), int(s[5:7] or 7), int(s[8:10] or 15)); G = collections.defaultdict(list)
    for a, c, _ in L:
        if c and all(R[n][0] for n in c):
            y = (datetime.date(int(a[:4]), int(a[4:6]), int(a[6:])) - day(max(R[n][0] for n in c))).days / 365.25
            if y >= 1.5: G[fq(a)].append(y)
    W = [[y for i in range(8) for y in G[back(q, i)]] for q in x]
    if min(map(len, W)) < 50: raise RuntimeError("첫 시험을 찾은 약이 너무 적음: %s" % list(map(len, W)))
    d["fih"] = {"x": x, "v": {"가운데 값": [round(statistics.median(w), 1) for w in W], "빠른 4분의 1": [round(statistics.quantiles(w, n=4)[0], 1) for w in W]}, "n": [len(w) for w in W]}


def fda2(d, raw):
    """희귀질환·우선심사 비중은 승인 수가 적어 네 분기를 묶는다. 바이오시밀러: 앞서 다른 회사가 승인받은 지 8년이 넘은 성분을 이름 끝 네 글자만 바꿔 다시 승인받은 것"""
    x = quarters("1Q18", done(20)); n, rare, fast = collections.Counter(), collections.Counter(), collections.Counter()
    for a, _, e in fresh("2017"):
        q = fq(a); n[q] += 1; rare[q] += any(z.get("code") == "Orphan" for z in e.get("submission_property_type", [])); fast[q] += e.get("review_priority") == "PRIORITY"
    d["mix"] = {"x": x, "v": {k: [round(100 * four(c, q) / four(n, q), 1) for q in x] for k, c in (("희귀질환 약", rare), ("우선심사 약", fast))}}
    first, seen, bios = {}, set(), collections.Counter(); own = lambda s: {w for w in re.findall(r"[A-Z]{5,}", s.upper()) if w not in ("PHARMA", "PHARMS", "BIOTECH", "BIOLOGICS", "LIMITED")}
    for r in sorted(drugs("application_number:BLA*"), key=lambda r: okay(r)[0]):
        a, e = okay(r); P = set(parts(r))
        if not a: continue
        core = lambda w: re.sub(r" RECOMBINANT$", "", SUF.sub("", w)); w = min(P, default="")
        if len(P) == 1 and core(w) in first and w not in seen:
            b, who = first[core(w)]
            if a >= "2015" and r["application_number"][3] in "17" and int(a[:4]) - int(b[:4]) >= 8 and not re.match("TYPE 1", e.get("submission_class_code") or "") and not own(who) & own(r.get("sponsor_name", "")) and core(w) != "DENILEUKIN DIFTITOX": bios[fq(a)] += 1          # 뒤엣것은 오래전에 거둬들인 약을 다시 만든 새 약
        for w in P: seen.add(w); first.setdefault(core(w), (a, r.get("sponsor_name", "")))
    d["bios"] = {"x": x, "v": {"바이오시밀러": [bios[q] for q in x]}}
    if sum(d["bios"]["v"]["바이오시밀러"][:4]) != 7 or not 20 < d["mix"]["v"]["희귀질환 약"][-1] < 90: raise RuntimeError("바이오시밀러나 희귀질환 약 수가 이상함: %s" % d["bios"]["v"])


def anda(d, raw):
    """복제약(ANDA) 첫 승인"""
    x = quarters("1Q18", done(20)); R = raw.setdefault("anda", {})
    for q in dict.fromkeys(stale(R, x, 1, 2)):
        a, b = (e.strftime("%Y%m%d") for e in ends(q)); R[q] = [sum(a <= okay(r)[0] <= b for r in drugs("application_number:ANDA* AND submissions.submission_status_date:[%s TO %s]" % (a, b))), str(TODAY)]
    if min(R[q][0] for q in x) < 80: raise RuntimeError("복제약 승인이 너무 적음")
    d["anda"] = {"x": x, "v": {"복제약": [R[q][0] for q in x]}}


# FDA 가 승인을 미루며 보낸 편지(CRL)의 까닭. 편지의 작은 제목을 보고, 제목이 없으면 본문 앞부분을 본다
FAC = re.compile(r"facilit|product quality|\bcmc\b|chemistry,? manufacturing|microbiology|biopharmaceutics|\bdevice\b|manufacturing|sterility|inspection|human factors", re.I)
CLI = re.compile(r"(?<!non)(?<!non-)clinical(?! pharmacology| inspection)|statistic|efficacy|effectiveness|benefit[-/ ]+risk", re.I)


def reason(t):
    H = [re.sub(r"^[\W\d]+", "", e).strip(" .:|") for e in t.split("\n")]; H = " | ".join(e for e in H if 5 < len(e) < 75 and sum(c.isupper() for c in e) > .85 * sum(c.isalpha() for c in e) and not re.search(r"\d{4}|ADMINISTRATION|COMPLETE RESPONSE|HUMAN SERVICES|FOOD", e))
    if not FAC.search(H) and not CLI.search(H):
        H = re.split(r"reasons for this action|deficienc(?:y|ies) outlined below", re.sub(r"\s+", " ", t), maxsplit=1)[-1]; H = re.split(r"PRESCRIBING INFORMATION|We reserve comment", H)[0]
        if "established in combination" in H: return "그 밖"          # 짝이 되는 약이 먼저 승인받아야 하는 경우
    return "임상 자료" if CLI.search(H) else "공장·품질" if FAC.search(H) else "그 밖"


def crl(d, raw):
    """승인되지 않은 약에 보낸 편지까지 공개한 것은 2024년 것부터다. 그 앞은 나중에 승인된 약의 편지뿐이라 건수를 못 잰다.
    오리지널 약의 특허가 남아 잠정 승인만 한 편지는 거절이 아니라 뺀다"""
    L, n = [], 1
    while len(L) < n:
        j = json.loads(get("https://api.fda.gov/transparency/crl.json?" + urllib.parse.urlencode({"limit": 100, "skip": len(L)}), timeout=120)); n = j["meta"]["results"]["total"]; L += j["results"]; time.sleep(.5)
    x = quarters("1Q24", done(30)); C = collections.defaultdict(collections.Counter); seen = set()
    for c in L:
        a, t = c.get("letter_date") or "", c.get("text") or ""; k = (a, (c.get("application_number") or [c.get("file_name") or ""])[0].split("/")[0])
        if a[6:] < "2024" or k in seen or "PROVISIONAL DETERMINATION" in t: continue
        seen.add(k); C["%dQ%s" % ((int(a[:2]) + 2) // 3, a[8:])][reason(t)] += 1
    v = {k: [C[q][k] for q in x] for k in ("공장·품질", "임상 자료", "그 밖")}; s = [sum(e) for e in zip(*v.values())]
    if min(s) < 3 or not 50 <= sum(s[:4]) <= 90: raise RuntimeError("승인을 미룬 편지 수가 이상함: %s" % s)
    d["crl"] = {"x": x, "v": v}


# ---------- AI 를 쓰는 임상시험 ----------
# EXPANSION[None] 은 대문자와 소문자를 가려서 'Artificial Intelligence' 로만 적은 시험을 놓친다. Term 은 안 가린다
ASK = 'EXPANSION[Term]("artificial intelligence" OR "artificially intelligent" OR "machine learning" OR "deep learning" OR "language model" OR "neural network" OR "computer vision" OR "generative AI" OR "ChatGPT" OR "AI")'
# 뇌의 신경망(neural network), 눈 피로(computer vision syndrome), AI 라고 밝히지 않은 챗봇은 뺀다
AIW = re.compile(r"(?i:artificial(?:ly)?[- ]intelligen|machine[- ]learning|deep[- ]learning|(?:large |small )?language models?\b|\bLLMs?\b|chat-?gpt|\bgpt-?[45]|generative ai|(?:artificial|deep|convolutional|recurrent|graph) neural net|neural network (?:model|algorithm|classifier)|computer vision(?! syndrome))|"
                 r"\bA\.?I\.?(?i:[- ](?:based|powered|assisted|driven|enabled|guided|generated|supported|aided|augmented|enhanced|derived|integrated|algorithm|model|system|tool|software|platform|chatbot|assistant|agent|technolog|analysis|diagnos|application|app\b|support|interpret|prediction|read|detect|coach|companion|intervention))")
LLM = re.compile(r"(?i:language models?\b|\bLLMs?\b|chat-?gpt|\bgpt-?[45]|generative (?:ai|artificial)|\bgemini\b|deepseek|copilot|chatbot)|\bClaude\b")


def aitr(d, raw):
    """제목·요약·열쇠말·시술 설명에 AI 가 나오는 시험(모든 의뢰자). 병원이나 대학이 한 시험이 대부분이다. 등록한 날로 센다.
    회사가 아닌 곳은 공개가 늦어 75일을 기다린다. 제약사 신약 임상은 본문과 측정 항목까지 다 뒤진다"""
    x = quarters("1Q18", done(75)); R = raw.setdefault("aitr", {})
    if R.get("rule") != ASK + AIW.pattern: R.clear(); R["rule"] = ASK + AIW.pattern          # 찾는 말을 고치면 지난 분기도 처음부터 다시 센다
    def one(q):
        w = "AREA[StudyFirstSubmitDate]RANGE[%s,%s]" % ends(q); n = json.loads(get(CT + urllib.parse.urlencode({"filter.advanced": w, "countTotal": "true", "pageSize": 1, "fields": "NCTId"}), timeout=120))["totalCount"]
        c = collections.Counter({"전체": n})
        for s in studies(w, "BriefTitle|OfficialTitle|BriefSummary|Keyword|Condition|InterventionName|InterventionOtherName|InterventionDescription|ArmGroupLabel|ArmGroupDescription|StudyType|LeadSponsorClass", 500, **{"query.term": ASK}):
            p = s["protocolSection"]; t = json.dumps([p.get(k) for k in ("identificationModule", "descriptionModule", "conditionsModule", "armsInterventionsModule")], ensure_ascii=False)
            if AIW.search(t): c["해 보는 시험" if p.get("designModule", {}).get("studyType") == "INTERVENTIONAL" else "지켜보는 연구"] += 1; c["대화형"] += bool(LLM.search(t)); c["회사"] += p["sponsorCollaboratorsModule"]["leadSponsor"].get("class") == "INDUSTRY"
        c["신약"] = sum(bool(AIW.search(json.dumps(s["protocolSection"], ensure_ascii=False))) for s in studies(w + " AND " + NEW, "BriefTitle|OfficialTitle|BriefSummary|DetailedDescription|Keyword|InterventionName|InterventionOtherName|InterventionDescription|ArmGroupLabel|ArmGroupDescription|PrimaryOutcomeMeasure|PrimaryOutcomeDescription|SecondaryOutcomeMeasure|SecondaryOutcomeDescription|EligibilityCriteria", 500, **{"query.term": ASK}))
        return q, {"day": str(TODAY), **c}
    with concurrent.futures.ThreadPoolExecutor(2) as ex: R.update(ex.map(one, dict.fromkeys(stale(R, x, "day", 3))))
    at = lambda k: [R[q].get(k, 0) for q in x]; a = [p + q for p, q in zip(at("해 보는 시험"), at("지켜보는 연구"))]
    if a[-1] < 200 or min(at("전체")) < 5000: raise RuntimeError("AI 시험이나 전체 시험 수가 너무 적음: %s" % a[-4:])
    d["aitr"] = {"x": x, "v": {k: at(k) for k in ("해 보는 시험", "지켜보는 연구")}, "part": [round(100 * p / n, 2) for p, n in zip(a, at("전체"))], "llm": at("대화형"), "co": at("회사"), "drug": at("신약")}


JOBS = [tr, cand, long, fih, fda2, anda, crl, aitr]
