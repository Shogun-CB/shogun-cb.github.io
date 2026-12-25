#!/usr/bin/env python3
"""카시오·시티즌 미국 법인이 배로 받은 월별 선적 건수(임포트예티). 트렌드사무라이 저장소에 매달 올라오는 csv 를 옮겨 온다."""
import csv, io
from misc import get, put

SRC = 'https://raw.githubusercontent.com/CBturbomax/Trend-Samurai/main/seed/other/importyeti/'

d = {}
for k in ('casio', 'citizen'):
    r = {x['month']: int(x['shipments']) for x in csv.DictReader(io.StringIO(get(SRC + k + '.csv')))}
    assert len(r) >= 107 and min(r) == '2018-01' and all(0 <= v < 1000 for v in r.values()), k
    d[k] = r
put('shipments.json', d)
