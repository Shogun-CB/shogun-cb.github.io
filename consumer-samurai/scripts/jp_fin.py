#!/usr/bin/env python3
"""일본 시계 3사 실적. 원문은 결산단신(TDnet)뿐이고 손으로 넣는 숫자는 없다.
  python3 scripts/jp_fin.py            새 결산단신·카시오 설명자료가 떴으면 받아 data/jp_raw.json 에 더하고 data/fin.json 을 다시 만든다
  python3 scripts/jp_fin.py --build    받지 않고 다시 만들기만
data/jp_raw.json 은 공시 한 건 = 한 줄(그 공시에 적힌 [전년 누계, 당기 누계], 백만 엔).
분기 값 = 누계 차이. 다음 해 공시가 전년 값을 고쳐 실으면 그 값을 쓴다. 전년비는 같은 공시 안의 전년·당기로만 낸다(기준이 바뀌어도 안 어긋난다)."""
import datetime, html, json, pathlib, re, sys, tempfile, urllib.request
from jp_parse import AREA, casio_deck, casio_ref, norm, period, tanshin, text

DATA = pathlib.Path(__file__).resolve().parents[1] / 'data'
CO = {'7762': '시티즌', '8050': '세이코', '6952': '카시오'}
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) consumer-samurai'}
FIRST = (2018, 4)   # 1Q18
# 사업부 이름. 공시의 열 수가 해마다 달라 같은 뜻끼리 묶는다(번호 = 공시 열 순서)
SEG = {'7762': [('시계', [0]), ('공작기계', [1]), ('디바이스', [2, 3, 4])],
       '8050': [('시계', [0]), ('전자부품', [1]), ('시스템', [2]), ('기타', ['o'])],
       '6952': [('시계', [0]), ('전자사전·계산기·악기 등', [1]), ('기타', [2, 3])]}


def load(n):
    return json.loads((DATA / n).read_text(encoding='utf-8'))


def save(n, d):
    (DATA / n).write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')


def segs(c, side, k):
    """공시 한쪽(전년 0·당기 1)의 사업부별 매출(k=0)·이익(k=1). 뒤쪽 합계·조정 열은 뗀다"""
    row = side[k]
    if not row:
        return None
    if c == '8050':                       # 시계·전자·시스템·계·기타·합계·(조정)·연결
        d = {0: row[0], 1: row[1], 2: row[2], 'o': row[4]}
    else:
        n = len(row) - (2 if k == 0 else 3)
        d = {i: row[i] for i in range(n)}
    return {name: sum(d.get(i, 0) for i in ix) for name, ix in SEG[c]}


def table(c, docs):
    """cum[(연도, 분기)] = {'own': 당기 누계, 'prev': 같은 공시의 전년 누계, 'next': 다음 해 공시가 다시 실은 값}"""
    out = {}
    for key, r in docs.items():
        y, q = int(key[:4]), int(key[5])
        for side, tag, at in ((1, 'own', (y, q)), (0, 'prev', (y, q)), (0, 'next', (y - 1, q))):
            v = {f: r[f][side] for f in ('rev', 'gp', 'op', 'ni') if r.get(f)}
            if len(r['seg']) == 2:
                for k, p in ((0, 's'), (1, 'p')):
                    for n, x in (segs(c, r['seg'][side], k) or {}).items():
                        v[p + n] = x
            if side and r.get('dom'):
                v['dom'], v['ovs'] = [x * 100 for x in r['dom']]
            out.setdefault(at, {})[tag] = v
    return out


def quarter(T, y, q, f, tags):
    for tag in tags:
        a = T.get((y, q), {}).get(tag, {}).get(f)
        b = 0 if q == 1 else T.get((y, q - 1), {}).get(tag, {}).get(f)
        if a is not None and b is not None:
            return a - b
    g = lambda q: 0 if q == 0 else next((T.get((y, q), {}).get(t, {}).get(f) for t in tags if T.get((y, q), {}).get(t, {}).get(f) is not None), None)
    a, b = g(q), g(q - 1)
    return None if a is None or b is None else a - b


def yoy(a, b):
    return round((a / b - 1) * 100, 2) if a is not None and b else None


yoy_ = yoy   # build() 안에서는 yoy 가 표 이름이다


def halves(T, f, first, last):
    """누계표 {'2027Q2': 줄, '2026Q2p': 다음 해가 다시 실은 전년 줄} → 회계 반기 [금액], [YoY]. f(줄) = 값. YoY 는 같은 보고서의 전년 값으로"""
    v, g = [], []
    def h(y, n, tag):
        a, b = T.get(f'{y}Q2{tag}'), T.get(f'{y}Q4{tag}')
        a, b = a and f(a), b and f(b)
        return a if n == 1 else None if a is None or b is None else b - a
    for y in range(first, last + 1):
        for n in (1, 2):
            own, re_, pre = h(y, n, ''), h(y, n, 'p'), h(y - 1, n, 'p')
            v.append(re_ if re_ is not None else own)
            g.append(yoy(own, pre if pre is not None else h(y - 1, n, '')))
    return [None if q is None else round(q / 1000, 3) for q in v], g


def regions(w, x):
    """지역별·제품별 매출. 시티즌·세이코는 보고서의 수익 분해표(반기), 카시오는 참고자료(반기)와 설명자료(분기)"""
    R, ref, kpi = load('regions.json'), load('casio_ref.json'), load('casio_kpi.json')
    both = {**R['7762'], **R['8050']}
    end = max(int(k[:4]) for k in both)
    # 1H26 = 2026년 4~9월, 2H26 = 2026년 10월~2027년 3월. a, b 는 회계연도
    H = lambda a, b: [f'{n}H{y % 100 - 1}' for y in range(a, b + 1) for n in (1, 2)]
    cut = lambda d, n: {k: [q[:n] for q in v] for k, v in d.items()}
    done = lambda T, y: 2 if any(k[:6] == f'{y}Q4' for k in T) else 1
    out = {'h': H(2022, end)[:2 * (end - 2022) + done(both, end)]}
    n = len(out['h'])
    for c, names in (('7762', ['일본', '미주', '유럽', '아시아', '그 밖']), ('8050', ['일본', '미주', '유럽', '아시아·기타'])):
        T = R[c]
        if c == '8050':   # 2022년도는 옛 사업부 기준이라 다음 해 보고서가 새 기준으로 다시 실은 값만 쓴다
            T = {k: v for k, v in T.items() if not v['old']}
        d = out[c] = {'reg': {}, 'item': {}}
        for s in (['시계', '공작기계', '디바이스'] if c == '7762' else ['시계']):
            d['reg'][s] = cut({m: halves(T, lambda r, i=i: r[s][i], 2022, end) for i, m in enumerate(names) if m != '그 밖'}, n)
        if c == '8050':
            d['item'] = cut({m: halves(R[c], lambda r: r[m], 2022, end) for m in ('도매', '소매', '전자', '정밀', '프린팅', '시스템', 'IoT', '결제')}, n)
        ys = sorted(R['an'][c])
        d['ay'] = [f'FY{int(y) % 100}' for y in ys]
        d['an'] = {m: [round(R['an'][c][y][m] / 1000, 2) if m in R['an'][c][y] else None for y in ys] for m in R['an'][c][ys[-1]]}
    # 카시오: 전사 지역(반기), 국내·해외(분기), 교육·악기(분기)
    e = max(int(k[:4]) for k in ref)
    m = 2 * (e - 2018) + done(ref, e)
    q = out['6952'] = {'h': H(2018, e)[:m], 'reg': cut({a: halves(ref, lambda r: r[a], 2018, e) for a in AREA}, m)}
    lab = lambda y, k: f'{k + 1}Q{(y - 1) % 100}' if k < 4 else f'1Q{y % 100}'
    seen = {}
    for key in sorted(ref):
        y = int(key[:4])
        for f in ('qd', 'qo'):
            r = ref[key][f]
            for i, at in enumerate(((y - 1, 1), (y - 1, 2), None, (y - 1, 3), (y - 1, 4), None, (y, 1), (y, 2), None, (y, 3), (y, 4))):
                if at and i < len(r):
                    seen.setdefault(f, {})[lab(*at)] = r[i]
    q['q'] = [k for k in x if k in seen['qd']]
    before = lambda k: f'{k[:2]}{int(k[2:]) - 1}'
    for f, nm in (('qd', '일본'), ('qo', '해외')):
        q[nm] = [round(seen[f][k] / 1000, 3) for k in q['q']], [yoy(seen[f][k], seen[f].get(before(k))) for k in q['q']]
    T, val, op = R['6952'], {'EdTech': {}, '사운드': {}}, {'EdTech': {}, '사운드': {}}
    grow = {'EdTech': {}, '사운드': {}}
    for f, tag in (('EdTech', 'edu'), ('사운드', 'snd')):
        for tg in ('', 'p'):
            for y in range(2022, 2025):
                for k in range(1, 5):
                    a, b = T.get(f'{y}Q{k}{tg}'), T.get(f'{y}Q{k - 1}{tg}') if k > 1 else {f: 0}
                    if a and b:
                        val[f][lab(y, k)] = (a[f] - b[f]) / 1000
        for k in x:
            r = kpi.get(k, {}).get(tag)
            if not r:
                continue
            p = before(k)
            for z, i in ((p, 0), (k, 1)):
                val[f].setdefault(z, r[i] / 10)
                op[f][z] = r[2 + i] * (r[i] / 1000 if tag == 'edu' else .1)
            grow[f][k] = yoy(r[1], r[0])
        for k in val[f]:
            if val[f].get(before(k)) and k not in grow[f]:
                grow[f][k] = yoy(val[f][k], val[f][before(k)])
    for k, r in load('casio_hist.json').items():   # 2Q21 전: 옛 사업 매출에 구성비를 곱한 값
        for f, v in zip(val, r.get('em', ())):
            val[f].setdefault(k, v / 10)
        for f, v in zip(op, r.get('op', ())):
            op[f].setdefault(k, v / 10)
    for f in val:
        for k in x:
            if k in val[f] and val[f].get(before(k)) and grow[f].get(k) is None:
                grow[f][k] = yoy(val[f][k], val[f][before(k)])
    q['e'] = list(x)
    rd = lambda d, f, n=2: [round(d[f][k], n) if d[f].get(k) is not None else None for k in q['e']]
    q['rev'], q['revY'], q['op'] = ({f: rd(d, f) for f in val} for d in (val, grow, op))
    # 3사 시계 지역별(반기). 카시오는 분기 비중을 두 분기씩 더한다
    cm = w['mix']
    def two_q(names):
        o = []
        for h in out['h']:
            y, n = int(h[2:]) + 1, int(h[0])
            ks = [f'2Q{y - 1}', f'3Q{y - 1}'] if n == 1 else [f'4Q{y - 1}', f'1Q{y}']
            v = [cm[a][w['x'].index(k)] if k in w['x'] else None for k in ks for a in names]
            o.append(None if None in v else round(sum(v), 2))
        return o
    out['cw'] = {}
    for a, names in (('일본', ['국내']), ('미주', ['북미']), ('유럽', ['유럽']), ('아시아·기타', ['중국', '기타'])):
        v = two_q(names)
        out['cw'][a] = [v, [yoy(v[i], v[i - 2]) if i > 1 else None for i in range(len(v))]]
    return out


def build():
    raw, old, kpi = load('jp_raw.json'), load('casio_old.json'), load('casio_kpi.json')
    last = max((int(k[:4]), int(k[5])) for d in raw.values() for k in d)
    Q, (y, q) = [], FIRST
    while (y, q) <= last:
        Q.append((y, q))
        y, q = (y + 1, 1) if q == 4 else (y, q + 1)
    lab = lambda y, q: (f'{q + 1}Q{(y - 1) % 100}' if q < 4 else f'1Q{y % 100}')
    x = [lab(*k) for k in Q]
    bn = lambda v: None if v is None else round(v / 1000, 3)
    out = {'x': x, 'co': {}, 'fy': [], 'names': CO}
    years = list(range(2018, last[0] + 1))
    out['fy'] = [f'FY{y % 100}' for y in years]
    for c in CO:
        T = table(c, raw[c])
        fs = ['rev', 'gp', 'op', 'ni', *[p + n for p in 'sp' for n, _ in SEG[c]]] + (['dom', 'ovs'] if c == '8050' else [])
        val = {f: [quarter(T, y, q, f, ('next', 'own')) for y, q in Q] for f in fs}
        yoy = {}
        for f in ('rev', 's시계', 'dom', 'ovs'):
            yoy[f] = []
            for y, q in Q:
                a = quarter(T, y, q, f, ('own', 'next'))
                b = quarter(T, y, q, f, ('prev',)) if f in ('rev', 's시계') and T.get((y, q), {}).get('prev', {}).get(f) else quarter(T, y - 1, q, f, ('own', 'next'))
                yoy[f].append(round((a / b - 1) * 100, 2) if a is not None and b else None)
        d = {f: [bn(v) for v in val[f]] for f in ('rev', 'gp', 'op', 'ni')}
        d['revY'] = yoy['rev']
        s, p = ({n: [bn(v) for v in val[k + n]] for n, _ in SEG[c]} for k in 'sp')
        if c == '6952':   # 시계가 따로 공시되기 전(1Q18~1Q20): 회사 설명자료의 시계 매출(억 엔)과 이익률
            for i, k in enumerate(x):
                if k in old:
                    r, m, g = old[k]
                    s['시계'][i], p['시계'][i], yoy['s시계'][i] = r / 10, round(r * m / 1000, 2), g
                    n2 = SEG[c][1][0]
                    cons, conp = bn(quarter(T, *Q[i], 's시계', ('next', 'own'))), bn(quarter(T, *Q[i], 'p시계', ('next', 'own')))
                    oth, otp = (sum(bn(quarter(T, *Q[i], z + n, ('next', 'own'))) for n in (n2, '기타')) for z in 'sp')
                    s[n2][i], p[n2][i], s['기타'][i], p['기타'][i] = round(cons - r / 10, 3), round(conp - p['시계'][i], 3), round(oth, 3), round(otp, 3)
            for i in range(x.index('2Q20'), x.index('2Q21')):   # 첫해는 전년 기준이 설명자료뿐이다
                b = old.get(x[i - 4], [None])[0] if i >= 4 else None
                if b:
                    yoy['s시계'][i] = round((s['시계'][i] * 10 / b - 1) * 100, 2)
            if '1Q21' in x and yoy['s시계'][x.index('1Q21')] is None:
                yoy['s시계'][x.index('1Q21')] = round((s['시계'][x.index('1Q21')] * 10 / old['1Q20'][0] - 1) * 100, 2)
        d.update(seg=s, segop=p, wY=yoy['s시계'])
        if c == '8050':
            d.update(dom=[bn(v) for v in val['dom']], ovs=[bn(v) for v in val['ovs']], domY=yoy['dom'], ovsY=yoy['ovs'])
            h = load('seiko_hist.json')   # 1Q18 앞: 일본·해외 매출만 결산단신에 있다
            d['dx'] = [*h['dom'], *x]
            for f in ('dom', 'ovs'):
                v = list(h[f].values())
                d[f + 'L'] = [v + d[f], [None if i < 4 else yoy_(v[i], v[i - 4]) for i in range(len(v))] + yoy[f]]
        full = lambda y, f: next((T.get((y, 4), {}).get(t, {}).get(f) for t in ('next', 'own') if T.get((y, 4), {}).get(t, {}).get(f) is not None), None)
        d['an'] = {f: [bn(full(y, f)) for y in years] for f in ('rev', 'op', 'ni')}
        doc = raw[c][max(raw[c])]
        if doc.get('fc') and max(raw[c])[5] != '4':
            d['an']['rev'][-1], d['an']['op'][-1] = [bn(v) for v in doc['fc']]
        d['fcq'] = max(raw[c])
        out['co'][c] = d
    # 카시오 세부: 2Q22부터는 설명자료의 비중, 그 전은 설명자료 그래프에서 옮긴 값(casio_hist.json)
    hist = load('casio_hist.json')
    ks = x[x.index('2Q18'):]
    w = out['co']['6952']['seg']['시계']
    wk = dict(zip(x, w))
    def g3(k, i):   # i: 0 지샥 전체, 1 메탈, 2 플라스틱 → (매출 bil JPY, 비중 %)
        if (kpi.get(k) or {}).get('g'):
            p = kpi[k]['g'][i]
            return round(p * wk[k] / 100, 3), p
        if k in hist and 'gs' in hist[k]:
            v = hist[k]['gs']
            assert abs(sum(v) / 10 - wk[k]) < .25, (k, v, wk[k])
            a = v[0] + v[1] if i == 0 else v[i - 1]
            return a / 10, round(a / sum(v) * 100, 1)
        return None, None
    def mx(k, n):
        r = (kpi.get(k) or {}).get('mix') or hist.get(k, {}).get('mix') or {}
        return round(r[n] * wk[k] / 100, 2) if r.get(n) else None
    both = lambda k, f: (kpi.get(k) or {}).get(f) or hist.get(k, {}).get(f)
    G = {n: [g3(k, i) for k in ks] for i, n in enumerate(('g', 'metal', 'plastic'))}
    out['casio'] = {'x': ks, 'units': [both(k, 'units') for k in ks], 'ia': [(kpi.get(k) or {}).get('ia') for k in ks],
                    **{n: [z[1] for z in v] for n, v in G.items()}, **{n + 'V': [z[0] for z in v] for n, v in G.items()},
                    'mix': {n: [mx(k, n) for k in ks] for n in ('국내', '북미', '유럽', '중국', '기타')},
                    'loc': {n: [(both(k, 'loc') or {}).get(n) for k in ks] for n in ('국내', '북미', '유럽', '중국', '기타')}}
    out['reg'] = regions(out['casio'], x)
    # 검산: 사업부 합 = 연결 매출(반올림·본사 조정 1% 안)
    for c, d in out['co'].items():
        for i, k in enumerate(x):
            t = sum(v[i] or 0 for v in d['seg'].values())
            assert d['rev'][i] and abs(t - d['rev'][i]) < d['rev'][i] * .02 + .2, (c, k, t, d['rev'][i])
            assert d['op'][i] is not None and d['gp'][i] is not None, (c, k)
    save('fin.json', out)
    return out


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return r.read()


def when(day):
    """공시 날짜로 (결산 연도, 분기). 표지 글자를 못 읽을 때만 쓴다"""
    y, m = int(day[:4]), int(day[4:6])
    return (y, 4) if 4 <= m <= 6 else (y + 1, 1) if 7 <= m <= 8 else (y + 1, 2) if 9 <= m <= 11 else (y + (m == 12), 3)


def update(days=12):
    """TDnet 목록은 최근 한 달치만 있다. 매일 돌면서 최근 며칠을 다시 훑는다"""
    raw, kpi, ref, new, seen = load('jp_raw.json'), load('casio_kpi.json'), load('casio_ref.json'), [], 0
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    for back in range(days):
        day = (today - datetime.timedelta(back)).strftime('%Y%m%d')
        for page in range(1, 40):
            try:
                t = get(f'https://www.release.tdnet.info/inbs/I_list_{page:03d}_{day}.html').decode('utf-8', 'replace')
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    break
                raise
            seen += 1
            for tr in re.findall(r'<tr.*?</tr>', t, re.S):
                code = re.search(r'kjCode[^>]*>\s*(\w{4})', tr)
                a = re.search(r'href="(\w+\.pdf)"[^>]*>(.*?)</a>', tr, re.S)
                if not code or code[1] not in CO or not a:
                    continue
                c, title = code[1], norm(html.unescape(re.sub('<[^>]+>', '', a[2])))
                kind = 't' if '決算短信' in title and '訂正' not in title else 'd' if c == '6952' and re.search('決算.{0,6}説明|説明資料|参考資料|決算概要', title) else ''
                if not kind:
                    continue
                with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
                    f.write(get('https://www.release.tdnet.info/inbs/' + a[1]))
                    f.flush()
                    body = text(f.name)
                if kind == 't':
                    y, q = period(norm(body)) or when(day)
                    r = tanshin(body)
                    if not all(r[k] for k in ('rev', 'gp', 'op', 'ni')) or len(r['seg']) < 2 or not all(s[1] for s in r['seg']):
                        raise RuntimeError(f'{CO[c]} {y}Q{q} 결산단신을 다 못 읽음: {a[1]}')
                    if raw[c].get(f'{y}Q{q}', {}).get('doc') != a[1][:-4]:
                        raw[c][f'{y}Q{q}'] = {'doc': a[1][:-4], **r}
                        new.append(f'{CO[c]} {y}Q{q}')
                elif '地域別売上高' in (z := re.sub(r'\s', '', norm(body))) and '決算参考資料' in z:
                    y, q = period(norm(body)) or when(day)
                    r = {'doc': a[1][:-4], **casio_ref(body)}
                    if ref.get(f'{y}Q{q}') != r:
                        ref[f'{y}Q{q}'] = r
                        new.append(f'카시오 참고자료 {y}Q{q}')
                else:
                    r = casio_deck(body)
                    if not r['mix'] and not r['g']:
                        continue
                    y, q = when(day)
                    k = f'{q + 1}Q{(y - 1) % 100}' if q < 4 else f'1Q{y % 100}'
                    if kpi.get(k) != r:
                        kpi[k] = r
                        new.append('카시오 설명자료 ' + k)
    if not seen:
        raise RuntimeError('TDnet 목록을 하나도 못 받음')
    if new:
        save('jp_raw.json', raw)
        save('casio_kpi.json', kpi)
        save('casio_ref.json', ref)
    print('새 공시:', new or '없음')


if __name__ == '__main__':
    if '--build' not in sys.argv:
        update()
    d = build()
    print(d['x'][0], '~', d['x'][-1], {CO[c]: (v['rev'][-1], v['op'][-1], v['seg']['시계'][-1]) for c, v in d['co'].items()})
