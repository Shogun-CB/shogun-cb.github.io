"""운용자산(AUM)을 aum.json 에 모은다.
미국 증권거래위원회가 달마다 올리는 투자자문사 명단(Form ADV)에서 우리 펀드의 줄만 읽는다. 새 명단이 없으면 아무것도 안 한다.
등록한 곳은 5F(2)(c) 규제 운용자산, 신고만 하는 곳(TCI 등)은 사모펀드 총자산 합. 둘 다 빌린 돈을 빼지 않은 금액이다.
자문사 신고가 없는 회사는 재무제표에서 분기마다 받는다. 버크셔·페어팩스·아이칸은 총자산, 엔비디아·알파벳·AMD 는 비상장 지분.
2023년 말까지는 옛 신고 묶음(adv-filing-data-20111105-20241231)에서 한 번 뽑아 넣었다."""
import csv, datetime, html, io, json, os, re, sys, zipfile
import update as u

LIST = "https://www.sec.gov/data-research/sec-markets-data/information-about-registered-investment-advisers-exempt-reporting-advisers"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aum.json")
# 펀드: 자문사 번호(CRD). 13F 를 여러 자문사가 함께 내면 더한다
CRD = {"appaloosa": [281909], "tci": [269954], "pershing": [132982], "elliott": [307151], "himalaya": [157594], "tiger": [160318],
       "coatue": [157910], "viking": [132272], "hh": [292451], "baupost": [109530], "atreides": [301152], "whalerock": [140746],
       "baker": [158149], "altimeter": [160017], "thirdpoint": [137927], "greenlight": [157081], "lonepine": [156602], "sa": [333011],
       "baron": [110789, 110791], "ark": [169525], "trian": [154172], "fundsmith": [160365], "discovery": [161263], "d1": [297298],
       "peconic": [108857], "valueact": [154249], "dalal": [161471], "starboard": [156943], "glenview": [137640], "slatepath": [164751],
       "jericho": [156701], "avoro": [154091], "ra": [160174], "perceptive": [154703], "orbimed": [118608], "bvf": [156149],
       "lingotto": [324295], "oaktop": [161896], "kopernik": [168625], "cas": [170071], "venrock": [169288], "rtw": [153232],
       "dragoneer": [161443], "wt": [306967], "fenghe": [288586], "madison": [298610], "analog": [298760], "greenoaks": [165941],
       "rv": [173008], "helikon": [307662], "arbiter": [156290], "tcgx": [311718], "ecor1": [167121], "fairmount": [284844],
       "caligan": [289887], "avala": [323053], "keywise": [160593], "trivest": [160993], "commodore": [304370], "vara": [319135],
       "softbank": [286323],   # 비전펀드를 굴리는 SB 인베스트먼트 어드바이저스
       "thiel": [155462]}      # 틸이 함께 세운 파운더스펀드
# 회사: (CIK, 재무제표 항목)
PRIV = "us-gaap/EquitySecuritiesWithoutReadilyDeterminableFairValueAmount"
CORP = {"berkshire": (1067983, "us-gaap/Assets"), "fairfax": (915191, "ifrs-full/Assets"), "icahn": (813762, "us-gaap/Assets"),
        "nvidia": (1045810, PRIV), "alphabet": (1652044, PRIV), "amd": (2488, PRIV)}
MONTH = "JANUARY FEBRUARY MARCH APRIL MAY JUNE JULY AUGUST SEPTEMBER OCTOBER NOVEMBER DECEMBER".split()


def day(s):
    m, d, y = map(int, s.split()[0].split("/"))
    return datetime.date(y, m, d)


def close(d, month):
    """d 앞의 마지막 회계연도 끝을 (날짜, '4Q25')로"""
    m = MONTH.index(month) + 1 if month in MONTH else 12
    y = d.year if d.month > m else d.year - 1
    return datetime.date(y + m // 12, m % 12 + 1, 1) - datetime.timedelta(1), f"{(m + 2) // 3}Q{y % 100:02d}"


def quarter(d):
    return f"{(d.month + 2) // 3}Q{d.year % 100:02d}"


def corp(f):
    """재무제표 금액을 분기별로. 1월이나 10월에 끝나는 분기는 앞 분기로 센다"""
    cik, tag = CORP[f]
    L = json.loads(u.get(f"https://data.sec.gov/api/xbrl/companyconcept/CIK{cik:010d}/{tag}.json"))["units"]["USD"]
    g = {}
    for x in sorted(L, key=lambda x: (x["end"], x["filed"])):
        if x["end"] >= "2018-02" and x["val"] > 5e6:
            g[quarter(datetime.date.fromisoformat(x["end"]) - datetime.timedelta(40))] = round(x["val"] / 1e6, 1)
    return g


def rows(b):
    z = zipfile.ZipFile(io.BytesIO(b))
    return csv.DictReader(io.TextIOWrapper(z.open(z.infolist()[0]), "latin1"))


def read(D, files):
    """명단 여러 개를 읽어 빈 해만 채운다"""
    want = {c: f for f, L in CRD.items() for c in L}
    got = {}
    for b in files:
        for r in rows(b):
            c = int(r["Organization CRD#"] or 0)
            if c not in want:
                continue
            v = r.get("5F(2)(c)")
            v = float((v if v is not None else r["Total Gross Assets of Private Funds"]).replace(",", "").strip() or 0) / 1e6
            d = day(r["Latest ADV Filing Date"])
            e, q = close(d, r["3B"].strip().upper())
            s = r["SEC Status Effective Date"].strip()
            # 등록한 해의 첫 신고는 회계연도 말이 아니라 등록 직전 금액이다
            if s and day(s) > e:
                if want[c] in D:
                    continue
                q = quarter(day(s) - datetime.timedelta(92))
            if v > 0:
                got.setdefault(want[c], {})[c] = (v, q, (d - e).days)
    for f, g in got.items():
        q, near = next(iter(g.values()))[1], min(x[2] for x in g.values()) <= 95
        p = f"{q[:2]}{int(q[2:]) - 1:02d}"
        # 회계연도가 끝나고 석 달 안에는 새 해 금액을 아직 안 낸 채 다른 것만 고쳐 냈을 수 있다
        if near and D.get(f) and p not in D[f]:
            q = p
        if len(g) < len(CRD[f]) or q in D.get(f, {}):
            continue
        v = round(sum(x[0] for x in g.values()), 1)
        last = max(D.get(f, {}).items(), key=lambda x: x[0][2:] + x[0][0], default=(0, 0))[1]
        if near and v == last:
            continue
        D.setdefault(f, {})[q] = v


def main():
    D = json.load(open(OUT, encoding="utf-8"))
    page = html.unescape(u.get(LIST).decode("utf-8", "replace"))
    L = re.findall(r'href="([^"]+/ia\d+[^"/]*\.zip)"', page)
    new = [next((x for x in L if ("exempt" in x.rsplit("/", 1)[1]) == e), None) for e in (False, True)]
    if None in new:
        sys.exit("명단 주소를 못 찾음")
    old = json.dumps(D)
    if new != D.get("_"):
        read(D, [u.get("https://www.sec.gov" + x) for x in new])
        D["_"] = new
    for f in CORP:
        D[f] = corp(f)
    if json.dumps(D) == old:
        return print("새 자료 없음")
    json.dump(D, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("명단", *[x.rsplit("/", 1)[1] for x in new], len(D) - 1, "곳")


if __name__ == "__main__":
    main()
