#!/usr/bin/env python3
"""엔/달러 월평균(미국 세인트루이스 연준 EXJPUS)과 구글 검색량(트렌드사무라이 서버에 이미 쌓인 값)."""
import json, pathlib, sys, urllib.parse, urllib.request

DATA = pathlib.Path(__file__).resolve().parents[1] / 'data'
SITE = 'https://trend-samurai-production.up.railway.app'
NAMES = ['g-shock', 'casio', 'seiko', 'citizen watch', 'grand seiko']


def get(u):
    with urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'curl/8.5.0'}), timeout=90) as r:
        return r.read().decode()


def put(name, new):
    p = DATA / name
    old = p.read_text(encoding='utf-8') if p.exists() else ''
    t = json.dumps(new, ensure_ascii=False, separators=(',', ':')) + '\n'
    print(name, '그대로' if t == old else '바뀜')
    if t != old:
        p.write_text(t, encoding='utf-8')


def fx():
    d = {}
    for l in get('https://fred.stlouisfed.org/graph/fredgraph.csv?id=EXJPUS&cosd=2015-04-01').splitlines()[1:]:
        a, b = l.split(',')
        if b not in ('', '.'):
            d[a[:7]] = round(float(b), 2)
    assert len(d) > 100 and all(80 < v < 250 for v in d.values())
    put('fx.json', d)


def trends():
    """같은 자로 잰 값만 쓴다(/api/joint). 아직 크기를 못 잰 검색어는 빠지고, 서버가 재면 다음 날 들어온다."""
    p = DATA / 'trends.json'
    old = json.loads(p.read_text(encoding='utf-8')) if p.exists() else {}
    out = {}
    for geo in ('WW', 'US'):
        r = json.loads(get(f'{SITE}/api/joint?geo={geo}&names=' + urllib.parse.quote('|'.join(NAMES))))
        s = {n: {k: round(v, 1) for k, v in x.items()} for n, x in r['series'].items() if len(x) > 100}
        if len(s) < len(old.get(geo, {})) or len(s) < 2:   # 줄었거나 견줄 상대가 없으면 기존 값
            s = old.get(geo, {})
        if s:
            out[geo] = s
        print(geo, list(s), '못 잰 것', r.get('missing'))
    assert out, '검색량이 하나도 없음'
    put('trends.json', out)


if __name__ == '__main__':
    bad = 0
    for f in (fx, trends):
        try:
            f()
        except Exception as e:
            bad = 1
            print(f.__name__, '실패(기존 값 유지):', e, file=sys.stderr)
    sys.exit(bad)
