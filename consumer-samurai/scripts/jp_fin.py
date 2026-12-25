#!/usr/bin/env python3
"""일본 시계 3사 실적. 원문은 결산단신(TDnet)뿐이고 손으로 넣는 숫자는 없다.
  python3 scripts/jp_fin.py            새 결산단신·카시오 설명자료가 떴으면 받아 data/jp_raw.json 에 더하고 data/fin.json 을 다시 만든다
  python3 scripts/jp_fin.py --build    받지 않고 다시 만들기만
data/jp_raw.json 은 공시 한 건 = 한 줄(그 공시에 적힌 [전년 누계, 당기 누계], 백만 엔).
분기 값 = 누계 차이. 다음 해 공시가 전년 값을 고쳐 실으면 그 값을 쓴다. 전년비는 같은 공시 안의 전년·당기로만 낸다(기준이 바뀌어도 안 어긋난다)."""
import datetime, html, json, pathlib, re, sys, tempfile, urllib.request
from jp_parse import casio_deck, norm, period, tanshin, text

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
        full = lambda y, f: next((T.get((y, 4), {}).get(t, {}).get(f) for t in ('next', 'own') if T.get((y, 4), {}).get(t, {}).get(f) is not None), None)
        d['an'] = {f: [bn(full(y, f)) for y in years] for f in ('rev', 'op', 'ni')}
        doc = raw[c][max(raw[c])]
        if doc.get('fc') and max(raw[c])[5] != '4':
            d['an']['rev'][-1], d['an']['op'][-1] = [bn(v) for v in doc['fc']]
        d['fcq'] = max(raw[c])
        out['co'][c] = d
    K = sorted(kpi, key=lambda k: x.index(k))
    ks = x[x.index(K[0]):]
    pick = lambda f: [f(kpi.get(k, {})) for k in ks]
    w = out['co']['6952']['seg']['시계']
    out['casio'] = {'x': ks, 'units': pick(lambda r: r.get('units')), 'g': pick(lambda r: (r.get('g') or [None])[0]),
                    'metal': pick(lambda r: (r.get('g') or [None] * 3)[1]), 'plastic': pick(lambda r: (r.get('g') or [None] * 3)[2]),
                    'mix': {n: [None if not (kpi.get(k, {}).get('mix') or {}).get(n) else round(kpi[k]['mix'][n] * w[x.index(k)] / 100, 2) for k in ks] for n in ('국내', '북미', '유럽', '중국', '기타')},
                    'loc': {n: pick(lambda r: (r.get('loc') or {}).get(n)) for n in ('전체', '국내', '북미', '유럽', '중국', '기타')}}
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
    raw, kpi, new, seen = load('jp_raw.json'), load('casio_kpi.json'), [], 0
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
                kind = 't' if '決算短信' in title and '訂正' not in title else 'd' if c == '6952' and re.search('決算.{0,6}説明|説明資料', title) else ''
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
    print('새 공시:', new or '없음')


if __name__ == '__main__':
    if '--build' not in sys.argv:
        update()
    d = build()
    print(d['x'][0], '~', d['x'][-1], {CO[c]: (v['rev'][-1], v['op'][-1], v['seg']['시계'][-1]) for c, v in d['co'].items()})
