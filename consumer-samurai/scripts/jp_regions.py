"""세이코·시티즌 지역별·제품별 매출. 유가증권보고서(6월)와 반기보고서(11월)에만 있어 일본 금융청 EDINET API 로 받는다.
열쇠는 저장소 비밀 값 EDINET_KEY. 보고서가 나올 때가 아니면 아무것도 묻지 않는다"""
import csv, datetime, io, itertools, json, os, pathlib, re, sys, time, unicodedata, urllib.error, urllib.request, zipfile

OUT = pathlib.Path(__file__).resolve().parent.parent / 'data' / 'regions.json'
API = 'https://api.edinet-fsa.go.jp/api/v2/documents'
KEY = os.environ.get('EDINET_KEY', '').strip()
CO = {'7762': '시티즌', '8050': '세이코'}
ITEM = {'도매': 'ウオッチ卸売', '소매': 'ウオッチ小売', '전자': '電子デバイス(?!事業)', '정밀': '精密デバイス',
        '프린팅': 'プリンティングデバイス', '시스템': 'システム関連', 'IoT': 'IoT関連', '결제': '決済関連'}


# ── 표 읽기. EDINET 은 표를 칸 구분 없는 글자로 준다. 붙은 숫자는 '합계 = 나머지의 합'으로 가른다
def clean(t):
    return re.sub(r'[―−－‐–—]', '-', re.sub(r'\s', '', unicodedata.normalize('NFKC', t)))


def splits(s, k):
    if not k:
        if not s:
            yield []
        return
    if not s:
        return
    if s[0] == '-':
        for r in splits(s[1:], k - 1):
            yield [0] + r
        return
    neg = s[0] in '△▲'
    t = s[neg:]
    for n in (1, 2, 3):
        m = re.match(r'\d{%d}(?:,\d{3})*' % n, t)
        if not m:
            continue
        q = m[0]
        while True:
            if t[len(q):len(q) + 1] != ',' and not (len(q) > 1 and q[0] == '0'):
                for r in splits(t[len(q):], k - 1):
                    yield [int(q.replace(',', '')) * (-1 if neg else 1)] + r
            if ',' not in q:
                break
            q = q[:q.rindex(',')]


def one(found, what):
    """풀이가 하나로 정해질 때만 믿는다"""
    u = {json.dumps(f): f for f in found}
    if len(u) != 1:
        raise RuntimeError(f'{what}: 숫자를 하나로 못 가름({len(u)}가지)')
    return next(iter(u.values()))


def grid(body, names, k, what):
    """지역(줄)×사업부(칸) 표. 가로 합계와 세로 합계가 모두 맞는 풀이"""
    rows = []
    for n, nx in zip(names, names[1:] + ['顧客との契約']):
        i = body.index(n) + len(n)
        j = body.index(nx, i)
        rows.append([r for r in splits(body[i:j], k) if abs(sum(r[:-1]) - r[-1]) <= 6])
        body = body[j:]
    tot = [r for r in splits(re.match(r'顧客との契約から生じる収益([\d,△▲-]+)', body)[1], k) if abs(sum(r[:-1]) - r[-1]) <= 6]
    return one([list(c) for t in tot for c in itertools.product(*rows)
                if all(abs(sum(r[j] for r in c) - t[j]) <= 6 for j in range(k))], what)


def revenue(c, text):
    """수익 분해표 → {'2027Q2': 당기, '2026Q2p': 다시 실은 전기}"""
    t, out = clean(text), {}
    head = list(re.finditer(r'(前|当)[^(]{0,14}\(自.{0,40}?日\)', t))[:2]
    if [h[1] for h in head] != ['前', '当']:
        raise RuntimeError(f'{CO[c]}: 전기·당기 표를 못 찾음')
    for i, h in enumerate(head):
        seg = t[h.start():head[1].start() if i == 0 else h.start() + 2500]
        y, m = map(int, re.search(r'至(20\d\d)年(\d+)月', h[0]).groups())
        k = f"{y + (m > 3)}Q{ {6: 1, 9: 2, 12: 3, 3: 4}[m]}"
        what = f'{CO[c]} {k}'
        if c == '7762':
            if not re.search('時計事業工作機械事業デバイス事業合計日本', seg):
                raise RuntimeError(f'{what}: 사업부가 바뀜')
            g = grid(seg[seg.index('合計日本'):], ['日本', 'アジア', 'アメリカ', '欧州', 'その他'], 4, what)
            jp, asia, am, eu, ot = g
            r = {n: [jp[j], am[j], eu[j], asia[j], ot[j]] for j, n in enumerate(['시계', '공작기계', '디바이스'])}
        else:
            if not re.search('エモーショナルバリューソリューション事業デバイスソリューション事業システムソリューション事業ウオッチ卸売', seg):
                raise RuntimeError(f'{what}: 사업부가 바뀜')
            r = {}
            g = grid(re.split('システムソリューション事業(?=日本)', seg, maxsplit=1)[1], ['日本', '米州', '欧州', 'アジアその他'], 6 if '調整額合計' in seg else 5, what)
            r['시계'], r['old'] = [q[0] for q in g], 0
            for n, lab in ITEM.items():
                # 한 사업부에만 있는 줄이라 '값, 합계' 두 숫자가 같다
                s = re.search(lab + r'(?:\([^)]*\))*([\d,-]+)', seg)
                v = [q for q in splits(s[1], 6 if '調整額合計' in seg else 5) if abs(sum(q[:-1]) - q[-1]) <= 1 and sum(z != 0 for z in q[:-1]) == 1] if s else []
                r[n] = one([q[-1] for q in v], f'{what} {n}')
        out[k + ('p' if h[1] == '前' else '')] = r
    return out


def yearly(c, text):
    """유가증권보고서 「地域ごとの情報」 매출, 당기"""
    t = clean(text)
    what = CO[c] + ' 연간 지역'
    if c == '7762':
        m = re.search(r'日本アジアアメリカ欧州その他合計内、中国内、米国([\d,]+)', t)
        q = one([r for r in splits(m[1], 8) if abs(r[0] + r[1] + r[3] + r[5] + r[6] - r[7]) <= 3 and r[2] <= r[1] and r[4] <= r[3]] if m else [], what)
        return {'일본': q[0], '미국': q[4], '중국': q[2], '유럽': q[5], '아시아': q[1]}
    m = re.search(r'日本中華人民共和国米国その他合計([\d,]+)', t)
    q = one([r for r in splits(m[1], 5) if abs(sum(r[:-1]) - r[-1]) <= 3] if m else [], what)
    return {'일본': q[0], '중국': q[1], '미국': q[2]}


def read(c, doc, rows):
    """rows = EDINET CSV 의 [(요소ID, 항목명, 상대연도, 값)] → (누계표, 연간)"""
    rev = [v for i, n, y, v in rows if '収益認識関係' in n and v.count('顧客との契約から生じる収益') > 1 and '分解' in v and '日本' in v and '前' != y[:1]]
    rev = [v for v in dict.fromkeys(rev) if re.search(r'当[^（(]{0,14}[（(]\s*自', v)]
    if not rev:
        raise RuntimeError(f'{CO[c]} {doc}: 수익 분해표가 없음')
    T = {k: {'doc': doc, **r} for k, r in revenue(c, rev[0]).items()}
    y = next((k for k in T if k.endswith('Q4')), None)
    if not y:
        return T, {}
    geo = [v for i, n, w, v in rows if '売上高、地域ごとの情報' in n and w.startswith('当期')]
    if not geo:
        raise RuntimeError(f'{CO[c]} {doc}: 연간 지역표가 없음')
    return T, {y[:4]: yearly(c, geo[0])}


# ── EDINET
def call(path, **q):
    """주소에 열쇠가 들어가므로 오류에는 주소를 적지 않는다"""
    url = API + path + '?' + '&'.join(f'{k}={v}' for k, v in q.items()) + '&Subscription-Key=' + KEY
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60) as r:
                b = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code in (401, 403) or i == 2:
                raise RuntimeError(f'EDINET HTTP {e.code}') from None
        except OSError as e:
            if i == 2:
                raise RuntimeError(f'EDINET 접속 실패 {type(e).__name__}') from None
        time.sleep(5 * (i + 1))
    if b[:1] == b'{':
        j = json.loads(b)
        s = str(j.get('StatusCode') or j.get('statusCode') or (j.get('metadata') or {}).get('status') or '200')
        if s != '200':
            raise RuntimeError(f'EDINET 응답 {s}')
        return j
    return b


def document(doc):
    b = call('/' + doc, type=5)
    if not isinstance(b, bytes):
        raise RuntimeError(f'{doc}: CSV 가 없음')
    return table(b)


def table(b):
    rows = []
    csv.field_size_limit(1 << 28)
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        for n in z.namelist():
            if n.lower().endswith('.csv') and 'jpaud' not in n:
                for r in csv.reader(io.StringIO(z.read(n).decode('utf-16')), delimiter='\t'):
                    if len(r) >= 9:
                        rows.append((r[0], r[1], r[3], r[8]))
    return rows


def due(T):
    """다음에 나올 보고서와 그것을 찾기 시작할 날"""
    y, q = max((int(k[:4]), int(k[5])) for k in T if not k.endswith('p'))
    return (f'{y}Q4', datetime.date(y, 6, 1)) if q == 2 else (f'{y + 1}Q2', datetime.date(y, 11, 1))


def merge(R, c, T, an):
    for k, r in T.items():
        R[c][k] = r
    R['an'][c].update(an)


def update():
    R = json.loads(OUT.read_text())
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date()
    want = {c: due(R[c]) for c in CO}
    print({CO[c]: f'{k}, {d}부터 찾음' for c, (k, d) in want.items()})
    late = [f'{CO[c]} {k}' for c, (k, d) in want.items() if (today - d).days > 45]
    if not KEY:
        if late:
            raise RuntimeError(f'{late} 보고서가 나왔을 때인데 EDINET_KEY 가 없음')
        print('EDINET_KEY 가 없어 쉼')
        return
    new = []
    if not R.get('checked'):   # 열쇠를 처음 받은 날, 이미 가진 보고서를 다시 받아 한 글자도 안 다른지 본다
        for c in CO:
            for k in [max(q for q in R[c] if q.endswith(e)) for e in ('Q2', 'Q4')]:
                T, an = read(c, R[c][k]['doc'], document(R[c][k]['doc']))
                if T[k] != R[c][k] or any(R['an'][c][y] != v for y, v in an.items()):
                    raise RuntimeError(f'{CO[c]} {k}: 다시 받은 값이 다름')
                print('확인', CO[c], k)
        R['checked'] = str(today)
        new.append('첫 확인')
    day = min(d for k, d in want.values())
    day = max(day, today - datetime.timedelta(100))
    while day <= today:
        for r in call('.json', date=day, type=2).get('results') or []:
            c = (r.get('secCode') or '')[:4]
            if c in CO and r.get('docTypeCode') in ('120', '160') and r.get('csvFlag') == '1':
                T, an = read(c, r['docID'], document(r['docID']))
                if want[c][0] in T:
                    merge(R, c, T, an)
                    new.append(f'{CO[c]} {want[c][0]}')
        day += datetime.timedelta(1)
        time.sleep(.3)
    if new:
        OUT.write_text(json.dumps(R, ensure_ascii=False, separators=(',', ':')))
    print('새 보고서:', new or '없음')
    late = [q for q in late if q not in new]
    if late:
        raise RuntimeError(f'{late} 보고서를 못 찾음')


if __name__ == '__main__':
    update()
