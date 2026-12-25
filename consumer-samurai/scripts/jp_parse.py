"""일본 결산단신·설명자료 PDF 글자에서 숫자를 뽑는다. 단위는 원문 그대로 백만 엔, 기간은 회계연도 누계."""
import re, subprocess, unicodedata

NUM = re.compile(r'(△\s*|-(?=\d))?(\d[\d,]*)')


def num(t):
    return [(-1 if a else 1) * int(b.replace(',', '')) for a, b in NUM.findall(t)]


def text(pdf):
    return subprocess.run(['pdftotext', '-layout', str(pdf), '-'], check=True, capture_output=True).stdout.decode('utf-8', 'replace')


def norm(t):
    return unicodedata.normalize('NFKC', t).replace('―', '-').replace('－', '-')


def two(t):
    """[전년 누계, 당기 누계]. 표의 줄이면 숫자가 딱 둘이다."""
    if re.search(r'[年銭億%.]', t):
        return None
    n = [x for x in num(re.sub(r'※\s*\d', '', t)) if abs(x) >= 10]
    return n if len(n) == 2 else None


def row(L, pat):
    for i, t in enumerate(L):
        if re.match(pat, re.sub(r'\s', '', t)):
            n = two(t) or (two(L[i + 1]) if i + 1 < len(L) and not re.search(r'利益|損失', L[i + 1]) else None)
            if n:
                return n
    return None


def period(t):
    """표지에서 (결산 연도, 분기). 2027年3月期 第2四半期 → (2027, 2)"""
    s = re.sub(r'\s', '', t[:4000])
    m = re.search(r'(20\d\d|平成(\d+)|令和(\d+))年3月期(?:第([1-4])四半期|.{0,3}?決算短信)', s)
    if not m:
        return None
    y = int(m[1]) if m[1].isdigit() else 1988 + int(m[2]) if m[2] else 2018 + int(m[3])
    return y, int(m[4] or 4)


def tanshin(raw):
    """연결 손익과 부문별 매출·이익. 식이 맞는 줄(부문합 + 조정 = 연결)만 쓴다."""
    t = norm(raw)
    L = t.split('\n')
    r = {'rev': row(L, r'売上高(?!営業|総)'), 'gp': row(L, r'売上総利益(?!率)'),
         'op': row(L, r'営業利益(又は営業損失\(△\)|又は営業損失)?[△\d]'),
         'ni': row(L, r'親会社株主に帰属する(四半期|中間|当期)?純(利益|損失)')}
    segs = []
    for i, s in enumerate(L):
        if not re.search(r'外部顧客(への|に対する)', s):
            continue
        rv = pr = None
        for j in range(i, min(i + 3, len(L))):
            n = num(re.sub(r'\(\d+\)', '', L[j].replace('外部顧客への', '').replace('売上高', '')))
            if len(n) >= 5:
                rv = n
                break
        if not rv:
            continue
        for j in range(i + 3, min(i + 26, len(L))):
            m = num(re.sub(r'\(注\)?.*?\d|\(\d+\)', '', L[j]))
            if '年' in L[j] or '資産' in L[j] or len(m) < 5 or m[-1] in (-m[-2], rv[-1]) or abs(m[-1]) > rv[-1] * .4:
                continue
            if abs(m[-3] + m[-2] - m[-1]) < 3 or abs(sum(m[:-3]) - m[-3]) < 5:
                pr = m
                break
        segs.append([rv, pr])
    r['seg'] = segs[-2:]
    s = re.sub(r'\s', '', t)
    m = re.search(r'国内売上高[はが]([\d,]+)億円.{0,30}?海外売上高[はが]([\d,]+)億円', s)
    r['dom'] = m and [int(x.replace(',', '')) for x in m.groups()]
    # 회사 전망(통기): 표지의 「통기」 줄 = 매출, 전년비, 영업이익, …
    r['fc'] = None
    k = next((i for i, x in enumerate(L) if re.search(r'業績予想', x) and re.search(r'年3月期の?連結業績予想', re.sub(r'\s', '', x))), None)
    if k:
        for x in L[k:k + 14]:
            if re.match(r'\s*通\s*期', x):
                n = [int(v.replace(',', '')) for v in re.findall(r'(?<![\d.])(\d{1,3}(?:,\d{3})+)(?![\d.])', x)]
                if len(n) >= 3:
                    r['fc'] = n[:2]
                break
    return r


REG = {'국내': '国内', '북미': '北米', '유럽': '欧州', '중국': '中国', '기타': 'その他'}


def casio_deck(raw):
    """카시오 설명자료: 시계 매출 지역 비중, 현지통화 증감률, 지샥 비중·판매 개수(만 개)."""
    s = re.sub(r'\s', '', norm(raw)).replace('〜', '~')
    r = {'mix': {}, 'loc': {}}
    for k, j in REG.items():
        m = re.search(j + r':?(\d{1,2})%', s)
        if m:
            r['mix'][k] = int(m[1])
    if not 97 <= sum(r['mix'].values()) <= 103:
        r['mix'] = {}
    sign = lambda x: int(x.replace('+', ''))
    for k, j in {'전체': '全体', **REG}.items():
        m = re.search(j + r':(?:[1-4]Q)?([+-]\d+)%', s)
        if m:
            r['loc'][k] = sign(m[1])
    m = re.search(r'G-SHOCK比率.{0,14}?約?(\d+)%.{0,8}?メタル約?(\d+)%.{0,3}?プラ(?:スチック)?約?(\d+)%', s)
    r['g'] = m and [int(x) for x in m.groups()]
    m = re.search(r'G-SHOCK売上個数(?:\(BABY-G含\))?約(\d+)万個', s)
    r['units'] = m and int(m[1])
    m = re.search(r'インド・アセアン:?(?:約)?(\d+)%', s)
    r['ia'] = m and int(m[1])
    r.update(casio_edu(norm(raw)))
    return r


def casio_edu(t):
    """교육·악기 사업의 그 분기 실적(억 엔, %). [전년, 당기]. 분기 열은 3Q·4Q 표에서 상반기 열 뒤에 온다"""
    L, r = t.split('\n'), {}
    for k, name in (('edu', 'EdTech'), ('snd', 'サウンド')):
        i = next((i for i, x in enumerate(L) if re.search(r'■\s*' + name, x)), None)
        if i is None:
            continue
        B = L[i:i + 13]
        q = re.search(r'第([1-4])四半期', ''.join(B[:5]))
        if not q:
            continue
        cut = lambda x: re.split(r'売上高\s*:|営業利益率\s*:|営業利益\s*:|【', x)[0]
        a = next((num(x[x.index('売上高'):]) for x in map(cut, B[2:]) if re.match(r'\s*売上高\s+\d', x)), [])
        b = next((re.findall(r'-?\d+(?:\.\d+)?', x.split('営業利益')[1]) for x in map(cut, B[2:]) if re.match(r'\s*営業利益率?\s+[-\d]', x)), [])
        j = 0 if q[1] in '12' else 1 if q[1] == '4' or len(a) == 4 else 2
        if len(a) > j + 1 and len(b) > j + 1:
            r[k] = [a[j], a[j + 1], float(b[j]), float(b[j + 1])]
    return r


AREA = {'국내': '国内', '북미': '北米', '유럽': '欧州', '아시아·기타': 'アジア・'}


def casio_ref(raw):
    """카시오 결산 참고자료(반기마다). 지역별 누계 매출(백만 엔)과 1Q부터의 국내·해외 분기 매출"""
    t = norm(raw)
    L = t.split('\n')
    r = {}
    i = next(i for i, x in enumerate(L) if re.search('地域別売上高', x))
    for k, j in AREA.items():
        x = next(x for x in L[i:] if re.match(r'\s*' + j, x) and re.search(r'\d,\d{3}', x))
        r[k] = num(x.split('金額')[-1])[-1]
    a = next(x for x in L if re.match(r'\s*国内\s+[\d,\s]+$', x))
    b = next(x for x in L if re.match(r'\s*海外\s+[\d,\s]+$', x))
    r['qd'], r['qo'] = num(a), num(b)
    return r
