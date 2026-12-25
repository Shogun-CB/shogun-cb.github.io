#!/usr/bin/env python3
"""일본 시계 수출(재무성 무역통계, e-Stat CSV. 키 없음). 품목 × 나라 × 월, 금액 천 엔·수량 개.
  python3 scripts/jp_exports.py            올해·작년을 다시 받는다(확정·정정이 뒤늦게 온다)
  python3 scripts/jp_exports.py --all      2017년부터 모두
  python3 scripts/jp_exports.py --probe    받아서 견주기만
나라별 합이 세계 합과 한 달이라도 다르면 쓰지 않고 실패로 끝낸다(기존 값 유지)."""
import calendar, csv, html, io, json, pathlib, re, sys, time, urllib.request

OUT = pathlib.Path(__file__).resolve().parents[1] / 'data/jp_exports.json'
BASE = 'https://www.e-stat.go.jp/stat-search/files?page=1&layout=datalist&toukei=00350300&tstat=000001013141&cycle=1&metadata=1&data=1&tclass3val=0'
START = 2017
# 910x 다음 자리: 21·29 = 손목시계 기계식(자동·수동), 11·12·19 = 손목시계 전기식(쿼츠·스마트워치), 91·99 = 회중시계 등
KIND = {'mech': re.compile(r'910[12]2[19]'), 'quartz': re.compile(r'910[12]1[129]'), 'all': re.compile(r'910[12]'), 'move': re.compile(r'9108')}
MON = list(calendar.month_abbr)[1:]


def fetch(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'official-statistics-reader/1.0'}), timeout=90) as r:
                return r.read()
        except Exception:
            if i == 3:
                raise
            time.sleep(3 * (i + 1))


def listing(year=None, month=None, country=False):
    a, b = ('000001013180', '000001013181') if country else ('000001013183', '000001013184')
    u = BASE + f'&tclass1={a}&tclass2={b}' + (f'&year={year}0' if year else '')
    if month:
        u += '&month=' + ['110103', '120406', '230709', '241012'][(month - 1) // 3] + f'{month:02}'
    return fetch(u).decode('utf-8')


def files(page):
    out = []
    for b in re.findall(r'<article\b.*?</article>', page, re.S):
        i = re.search(r'file-download\?statInfId=(\d+)&(?:amp;)?fileKind=1', b)
        if i:
            out.append((re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' ', html.unescape(b))), i[1]))
    return out


def rows(fid, year, upto):
    t = fetch(f'https://www.e-stat.go.jp/stat-search/file-download?statInfId={fid}&fileKind=1').decode('utf-8-sig')
    for r in csv.DictReader(io.StringIO(t)):
        hs = r['HS'].strip("' ")
        if not hs.startswith(('9101', '9102', '9108')):
            continue
        assert r['Exp or Imp'] == '1' and int(r['Year']) == year, '방향·연도가 다름'
        n = 'Quantity1-' if r.get('Unit1', '').strip() == 'NO' else 'Quantity2-' if r.get('Unit2', '').strip() == 'NO' else None
        for m in range(1, upto + 1):
            yield hs, r.get('Country', '').strip() or 'W', f'{year}-{m:02}', int(r['Value-' + MON[m - 1]]), int(r[n + MON[m - 1]]) if n else None


def year(y, upto):
    d = {k: {} for k in KIND}

    def add(it):
        for hs, c, m, v, q in it:
            for k, p in KIND.items():
                if p.match(hs):
                    a = d[k].setdefault(c, {}).setdefault(m, [0, 0])
                    a[0] += v
                    a[1] = None if q is None or a[1] is None else a[1] + q
    w = files(listing(y, upto))
    assert len(w) == 1, (y, '세계 합계 파일 수', len(w))
    add(rows(w[0][1], y, upto))
    c = [i for t, i in files(listing(y, upto, True)) if '90-92類' in t]
    assert len(c) == 1, (y, '나라별 파일 수', len(c))
    add(rows(c[0], y, upto))
    for k in d:
        for m, (v, _) in d[k]['W'].items():
            s = sum(x.get(m, [0])[0] for n, x in d[k].items() if n != 'W')
            assert s == v, (k, m, '나라별 합 ≠ 세계', s, v)
    print(y, upto, {k: len(v) for k, v in d.items()}, flush=True)
    return d


def main():
    old = json.loads(OUT.read_text(encoding='utf-8')) if OUT.exists() else {k: {} for k in KIND}
    ym = [(int(y), int(m[-2:])) for y, m in re.findall(r'year=(\d{4})0(?:&amp;|&).*?month=(\d{8})', html.unescape(listing()))]
    Y, M = max(ym)
    if old.get('all', {}).get('W'):
        assert f'{Y}-{M:02}' >= max(old['all']['W']), '새 자료가 저장된 것보다 옛날'
    new = json.loads(json.dumps(old))
    for y in range(START if '--all' in sys.argv else Y - 1, Y + 1):
        got = year(y, M if y == Y else 12)
        for k in KIND:
            for c in list(new.setdefault(k, {})):
                for m in [m for m in new[k][c] if m[:4] == str(y)]:
                    del new[k][c][m]
            for c, s in got[k].items():
                new[k].setdefault(c, {}).update({m: v for m, v in s.items() if v[0] or c == 'W'})
    assert len(new['all']['W']) >= len(old.get('all', {}).get('W', {})), '달이 줄었음'
    print('최신', f'{Y}-{M:02}', '바뀜' if new != old else '그대로')
    if '--probe' not in sys.argv and new != old:
        OUT.write_text(json.dumps(new, separators=(',', ':'), sort_keys=True) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
