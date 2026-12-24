"""받은 파일 하나에서 회사마다 매출·영업이익 줄만 뽑아 남긴다 (다시 받지 않고도 정리 규칙을 고칠 수 있게)"""
import gzip, json, sys
sys.path.insert(0, "bio-samurai")
import korea
d, q = sys.argv[1:]; O = korea.read("%s/%s.zip" % (d, q))
with gzip.open("probe/%s.json.gz" % q, "wt", encoding="utf-8") as f: json.dump({"name": open("%s/%s.txt" % (d, q)).read().strip(), "O": O}, f, ensure_ascii=False, separators=(",", ":"))
print(q, len(O))
