"""바이오사무라이에 더할 임상·승인 자료. bio-samurai/update.py 에 그대로 옮겨 붙일 수 있게 같은 모양으로 썼다

tr    새로 등록된 제약사 신약 임상을 약 종류, 병, 회사 국적으로 나눈 것 (미국 국립보건원 ClinicalTrials.gov)
long  임상 한 건에 걸린 달수, 참가자 수, 중간에 멈춘 비율과 까닭 (ClinicalTrials.gov)
fih   사람에게 처음 시험한 날부터 FDA 승인까지 걸린 햇수 (openFDA + ClinicalTrials.gov)
aitr  AI 를 쓰는 임상시험 수와 비중 (ClinicalTrials.gov)
fda2  바이오시밀러 승인, 희귀질환·우선심사 비중, 새 쓰임새 승인, 복제약 승인 (openFDA)
crl   FDA 가 승인을 미룬 편지와 까닭 (openFDA)"""
import collections, concurrent.futures, datetime, json, os, re, statistics, sys, time, urllib.error, urllib.parse

from kit import *

# ---------- kit.py 와 똑같은 도우미 (옮길 때는 빼고 from kit import * 로 바꾸면 된다) ----------


def qof(day):
    """2026-09 이나 2026-09-30 → 3Q26"""
    return "%dQ%s" % ((int(day[5:7]) + 2) // 3, day[2:4])


# ---------- 여기부터 새것 ----------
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
RULE = 2                                                 # 아래 말 찾기 규칙을 고치면 1 올린다. 그러면 처음부터 다시 받는다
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
firm = lambda s: re.sub(r"[^a-z0-9]", "", re.sub(r"\b(?:co|ltd|inc|llc|corp|corporation|limited|company|group|holdings?|plc|the)\b", "", s.lower()))


def pull(q):
    """한 분기에 새로 등록된 제약사 신약 시험을 가볍게"""
    a, b = ends(q); out = []
    for s in studies("AREA[StudyFirstSubmitDate]RANGE[%s,%s] AND %s" % (a, b, NEW), "NCTId|BriefTitle|OfficialTitle|BriefSummary|Keyword|Condition|ConditionMeshTerm|InterventionName|InterventionOtherName|InterventionDescription|Phase|LeadSponsorName|LocationCountry", 500):
        p = s["protocolSection"]; i, c = p["identificationModule"], p.get("conditionsModule", {}); iv = [(e.get("name", ""), e.get("otherNames", []), e.get("description", "")) for e in p.get("armsInterventionsModule", {}).get("interventions", [])]
        out.append({"id": i["nctId"], "n": " | ".join(x for n, o, _ in iv for x in [n, *o]), "t": i.get("briefTitle", "") + " | " + i.get("officialTitle", ""), "d": " | ".join(e[2] for e in iv), "k": " | ".join(c.get("keywords", [])), "s": p.get("descriptionModule", {}).get("briefSummary", ""),
                    "c": " | ".join(c.get("conditions", []) + [m["term"] for m in s.get("derivedSection", {}).get("conditionBrowseModule", {}).get("meshes", [])]), "iv": iv, "ph": phase(p), "sp": p["sponsorCollaboratorsModule"]["leadSponsor"]["name"],
                    "co": {l.get("country") for l in p.get("contactsLocationsModule", {}).get("locations", [])} - {None, "Hong Kong", "Taiwan", "Macau"}})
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


def sort_out(T, R):
    """시험마다 종류·병(has)과 중국 회사인지(cn)를 단다. 배운 약 코드와 중국 회사 이름은 R 에 쌓는다"""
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
    S = collections.defaultdict(lambda: [0, 0])          # 회사: 병원이 적힌 시험, 그중 중국에서만
    for t in A:
        if t["co"]: e = S[firm(t["sp"])]; e[0] += 1; e[1] += t["co"] == {"China"}
    old = set(R["cn"]); R["cn"] = sorted({f for f in old if S.get(f, [0, 0])[0] < 3 or S[f][1] >= .4 * S[f][0]} | {f for f, (a, b) in S.items() if b >= .5 * a})
    C, K = set(R["cn"]), {k: set(v) for k, v in R["code"].items()}
    for t in A:
        t["cn"] = firm(t["sp"]) in C or bool(PLACE.search(t["sp"])); has = {k for k in KIND if k in t["h"] or t["code"] & K.get(k, set())}
        if "CAR-T" in has: has.discard("유전자치료")
        ill = NOTILL.sub(" ", t["c"]); t["has"] = has | {k for k, w in ILLS.items() if w.search(ill if k in ("비만·당뇨", "심장·혈관") else t["c"])}


def tr(d, raw):
    """등록한 날로 센다(update.py 의 ct 와 같은 조건, 같은 기다림). 한 시험이 두 종류에 들 수 있다(이중항체 ADC).
    중국 회사: 병원이 적힌 시험의 절반 이상을 중국에서만 하는 회사. 병원은 등록 뒤에 더해지기도 하지만 회사 국적은 안 바뀌어서 최근 분기도 바로 셀 수 있다"""
    x = quarters("1Q18", done(45)); R = raw.get("tr", {})
    if R.get("rule") != RULE: R = raw["tr"] = {"rule": RULE, "code": {}, "cn": [], "q": {}}
    Q = R["q"]; want = sorted(set(stale(Q, x, "day", 3)), key=qkey)
    with concurrent.futures.ThreadPoolExecutor(2) as ex: T = dict(ex.map(pull, want))
    sort_out(T, R)
    for q, L in T.items():
        N = collections.Counter({"전체": len(L)})
        for t in L:
            for k in t["has"] | {"%d상" % t["ph"]}: N[k] += 1; N["중국 " + k] += t["cn"]
            N["중국"] += t["cn"]
        Q[q] = {"day": str(TODAY), **N}
    at = lambda k: [Q[q].get(k, 0) for q in x]
    if min(at("전체")) < 400 or min(at("전체")[-4:]) < 700: raise RuntimeError("임상 건수가 너무 적음")
    if min(sum(at(k)[-4:]) for k in KIND) < 5: raise RuntimeError("약 종류 하나가 거의 0: %s" % {k: at(k)[-4:] for k in KIND})
    pc = lambda a, b: round(100 * a / b, 1) if b >= 20 else None; s4 = lambda v: [sum(v[i - 3:i + 1]) if i > 2 else None for i in range(len(v))]
    d["kind"] = {"x": x, "v": {k: at(k) for k in KIND}}
    d["ill"] = {"x": x, "v": {k: at(k) for k in ILLS}}
    d["cn"] = {"x": x, "v": {"전체": [pc(a, b) for a, b in zip(at("중국"), at("전체"))], **{"%d상" % p: [pc(a, b) for a, b in zip(at("중국 %d상" % p), at("%d상" % p))] for p in (1, 2, 3)}}, "n": at("중국")}
    d["cnk"] = {"x": x[3:], "v": {k: [pc(a, b) for a, b in list(zip(s4(at("중국 " + k)), s4(at(k))))[3:]] for k in ("ADC", "이중항체", "CAR-T", "GLP-1", "siRNA·ASO")}}          # 건수가 적어 네 분기를 묶는다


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
        for s in studies("AREA[PrimaryCompletionDate]RANGE[%s,%s] AND %s" % (*ends(q), NEW), "OverallStatus|WhyStopped|StartDate|PrimaryCompletionDate|PrimaryCompletionDateType|EnrollmentCount|EnrollmentType|HealthyVolunteers|Condition|Phase"):
            p = s["protocolSection"]; t = p["statusModule"]; g = p.get("designModule", {}); a, b, n = t.get("startDateStruct", {}).get("date"), t["primaryCompletionDateStruct"], g.get("enrollmentInfo", {})
            if b.get("type") != "ACTUAL" or t["overallStatus"] == "WITHDRAWN" or not a: continue
            m = (datetime.date(*map(int, (b["date"] + "-15")[:10].split("-"))) - datetime.date(*map(int, (a + "-15")[:10].split("-")))).days / 30.4375
            if m < 0: continue
            out.append({"ph": phase(p), "ok": t["overallStatus"] != "TERMINATED", "why": t.get("whyStopped", ""), "m": m, "n": n.get("count") if n.get("type") == "ACTUAL" else None,
                        "hv": p.get("eligibilityModule", {}).get("healthyVolunteers", False), "onc": bool(ILLS["암"].search(" | ".join(p.get("conditionsModule", {}).get("conditions", []))))})
        return q, out
    with concurrent.futures.ThreadPoolExecutor(2) as ex: T = dict(ex.map(one, quarters(back(x[0], 3), x[-1])))
    Y = [[t for i in range(4) for t in T[back(q, i)]] for q in x]
    if min(map(len, Y)) < 1500: raise RuntimeError("끝난 시험이 너무 적음: %s" % list(map(len, Y))[-4:])
    med = lambda f, k: [round(statistics.median([t[k] for t in L if t["ok"] and t[k] is not None and f(t)]), 1) for L in Y]
    d["dur"] = {"x": x, "v": {"1상(건강한 사람)": med(lambda t: t["ph"] == 1 and t["hv"], "m"), "1상(환자)": med(lambda t: t["ph"] == 1 and not t["hv"], "m"), "2상": med(lambda t: t["ph"] == 2, "m"), "3상": med(lambda t: t["ph"] == 3, "m")}}
    d["durc"] = {"x": x, "v": {"%d상 %s" % (p, "암" if c else "그 밖의 병"): med(lambda t: t["ph"] == p and t["onc"] == c, "m") for p in (2, 3) for c in (True, False)}}
    d["size"] = {"x": x, "v": {"2상": med(lambda t: t["ph"] == 2, "n"), "3상": med(lambda t: t["ph"] == 3, "n")}}
    d["stop"] = {"x": x, "v": {"%d상" % p: [round(100 * sum(not t["ok"] for t in L if t["ph"] == p) / sum(t["ph"] == p for t in L), 1) for L in Y] for p in (1, 2, 3)}}
    W = [collections.Counter(why(t["why"]) for t in L if not t["ok"] and t["why"].strip()) for L in Y]
    d["why"] = {"x": x, "v": {k: [round(100 * c[k] / sum(c.values()), 1) for c in W] for k in ("회사 사정", "효과 부족", "환자 모집", "안전성", "그 밖")}, "n": [sum(c.values()) for c in W]}
    if not 15 < d["dur"]["v"]["3상"][-1] < 40 or not 5 < d["stop"]["v"]["2상"][-1] < 45: raise RuntimeError("임상 기간이나 멈춘 비율이 이상함")


JOBS = [tr, long]
