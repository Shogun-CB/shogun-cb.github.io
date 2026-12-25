#!/usr/bin/env python3
"""미국 손목시계 수입(HS 9102, 귀금속 케이스 제외) 원산지별. 미국 통계국 월별 통관 파일(키 없음)에서 새 달만 더한다. 단위 달러(일반수입액).
  python3 scripts/us_imports.py            빠진 달을 채운다
  python3 scripts/us_imports.py --test YYYYMM   저장된 달과 견주기만"""
import datetime, http.client, io, json, pathlib, sys, tempfile, time, urllib.error, urllib.request, zipfile

OUT = pathlib.Path(__file__).resolve().parents[1] / 'data/us_imports.json'
UA = 'Mozilla/5.0 (X11; Linux x86_64) official-statistics-reader'
WANT = {'JAPAN': 'JP', 'SWITZERLAND': 'CH', 'THAILAND': 'TH', 'CHINA': 'CN'}


def us_url(m):
    return f'https://www.census.gov/trade/downloads/{m[:4]}/Merch/im_m/IMDB{m[2:]}.ZIP'


class NoRange(RuntimeError):
    pass


class Remote(io.RawIOBase):
    """인터넷에 있는 ZIP 을 통째로 받지 않고(한 달 200MB) 필요한 자리만 4MB 씩 읽는다."""
    STEP = 4 << 20

    def __init__(self, url):
        self.url, self.pos, self.buf, self.at, self.got = url, 0, b'', 0, 0
        r = self.ask('bytes=0-0')
        self.size = int(r.headers['Content-Range'].split('/')[1])

    def ask(self, rng):
        err = None
        for i in range(4):
            try:
                r = urllib.request.urlopen(urllib.request.Request(self.url, headers={'User-Agent': UA, 'Range': rng}), timeout=120)
                if 'html' in (r.headers.get('Content-Type') or ''):   # 아직 없는 달은 안내 페이지를 주기도 한다
                    raise urllib.error.HTTPError(self.url, 404, '자료 없음', r.headers, None)
                if r.status != 206:   # 서버가 처음엔 통째로만 주다가 잠시 뒤 부분 받기를 받아 주는 때가 있다
                    r.close()
                    raise OSError(f'부분 받기가 안 됨({r.status})')
                r.data = r.read()
                return r
            except urllib.error.HTTPError as e:
                if e.code in (403, 404):
                    raise
                err = e
            except (urllib.error.URLError, OSError, http.client.HTTPException) as e:
                err = e
            time.sleep(10 * (i + 1))
        raise NoRange(f'{self.url} {rng} 실패: {err}')

    readable = seekable = lambda self: True

    def seek(self, n, how=0):
        self.pos = n if how == 0 else self.pos + n if how == 1 else self.size + n
        return self.pos

    def tell(self):
        return self.pos

    def readinto(self, b):
        if self.pos >= self.size:
            return 0
        if not self.at <= self.pos < self.at + len(self.buf):
            want = self.STEP if len(b) > 1024 or self.pos < self.size - (1 << 20) else 1 << 20
            self.buf, self.at = self.ask(f'bytes={self.pos}-{min(self.size, self.pos + want) - 1}').data, self.pos
            self.got += len(self.buf)
        x = self.buf[self.pos - self.at:][:len(b)]
        b[:len(x)] = x
        self.pos += len(x)
        return len(x)


def whole(url):
    """부분 받기를 끝내 안 받아 주면 통째로 받는다(한 달 130~245MB, 2분쯤)."""
    err = None
    for i in range(3):
        f = tempfile.TemporaryFile()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=120) as r:
                shutil.copyfileobj(r, f, 1 << 20)
                size = int(r.headers.get('Content-Length') or 0)
            if size and f.tell() != size:
                raise OSError(f'받다가 끊김 {f.tell():,}/{size:,}')
            return f
        except (urllib.error.URLError, OSError, http.client.HTTPException) as e:
            err = e
            f.close()
            time.sleep(15 * (i + 1))
    raise RuntimeError(f'{url} 통째 받기 실패: {err}')


def read(m, file):
    """품목 0~10, 나라 10~14, 연월 22~28, 일반수입액 178~193. 품목 순서로 서 있어 9102 를 지나면 그만 읽는다"""
    with zipfile.ZipFile(file) as z:
        name = {n.upper().split('/')[-1]: n for n in z.namelist()}
        cty = {l[:4]: l[11:].strip().upper() for l in z.read(name['COUNTRY.TXT']).decode('latin1').splitlines() if l[:4].isdigit()}
        d, n = {'W': 0}, 0
        with z.open(name['IMP_DETL.TXT']) as f:
            for ln in f:
                if ln[:4] < b'9102':
                    continue
                if ln[:4] > b'9102':
                    break
                assert ln[22:28].decode() == m, f'{m} 파일에 다른 달이 있음'
                v, k = int(ln[178:193]), WANT.get(cty.get(ln[10:14].decode()))
                d['W'] += v
                n += 1
                if k:
                    d[k] = d.get(k, 0) + v
    assert n > 100 and set(d) == {'W', *WANT.values()}, (m, n, d)
    return d


def month(m):
    try:
        src = Remote(us_url(m))
        return read(m, src)
    except NoRange:
        with whole(us_url(m)) as f:
            return read(m, f)


def main():
    old = json.loads(OUT.read_text())
    if '--test' in sys.argv:
        m = sys.argv[-1]
        k = f'{m[:4]}-{m[4:]}'
        print(k, month(m), {c: v[k] for c, v in old.items()})
        return
    y, mo = map(int, max(old['W']).split('-'))
    today, added = datetime.date.today(), []
    while True:
        y, mo = (y + 1, 1) if mo == 12 else (y, mo + 1)
        if (y, mo) >= (today.year, today.month):
            break
        try:
            d = month(f'{y}{mo:02}')
        except urllib.error.HTTPError as e:
            if e.code in (403, 404):
                break
            raise
        for c, v in d.items():
            old[c][f'{y}-{mo:02}'] = v
        added.append(f'{y}-{mo:02}')
    print('새 달', added or '없음')
    if added:
        OUT.write_text(json.dumps(old, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    main()
