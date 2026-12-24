"""받은 파일 하나를 고친 규칙으로 다시 읽고, 매출은 있는데 영업이익이 없는 회사의 줄을 적는다"""
import gzip, json, re, sys, zipfile
sys.path.insert(0, "bio-samurai")
import korea
d, q = sys.argv[1:]; path = "%s/%s.zip" % (d, q); O = korea.read(path); out = open("probe/look_%s.txt" % q, "w")
old = json.load(gzip.open("probe/%s.json.gz" % q, "rt"))["O"]; n = 0
for c, e in O.items():
    for k, S in e[2].items():
        a = old.get(c, [0, 0, {}])[2].get(k, {})
        for f in "ro":
            if a.get(f) != S.get(f): n += 1; print("바뀜", c, e[1], k, f, a.get(f), S.get(f), file=out)
miss = {(c, k) for c, e in O.items() for k, S in e[2].items() if "r" in S and "o" not in S and (e[0] in korea.PHARM or c in set(korea.MED.values()) | set(korea.DRUG.values()))} | {("382150", "c")}
print("달라진 칸", n, "영업이익 없는 곳", sorted(miss), file=out); z = zipfile.ZipFile(path)
for i in z.infolist():
    m = i.filename
    try: m = m.encode("cp437").decode("cp949")
    except UnicodeError: pass
    if not re.search(r"_0[23]_(?:포괄)?손익계산서_(?:연결_)?\d{8}\.txt$", m): continue
    k = "c" if "_연결_" in m else "s"
    for l in z.read(i).decode("cp949", "replace").split("\n")[1:]:
        c = [a.strip() for a in l.split("\t")]
        if len(c) > 12 and (c[1][1:-1], k) in miss: print(k, m[-30:], c[1], c[2], c[10], "|", c[11], "|", c[12:], file=out)
with gzip.open("probe/%s.json.gz" % q, "wt", encoding="utf-8") as f: json.dump({"name": open("%s/%s.txt" % (d, q)).read().strip(), "O": O}, f, ensure_ascii=False, separators=(",", ":"))
