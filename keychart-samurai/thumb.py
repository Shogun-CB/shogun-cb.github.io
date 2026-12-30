"""목록에 쓰는 작은 사진: img/이름.jpg(약 46KB) -> img/s/이름.webp(높이 240, 약 11KB). 첫 화면이 사진을 많이 받아 느려지지 않게 한다.
새 회사 사진은 워크플로가 저절로 만든다. 아직 없거나 큰 사진이 바뀐 회사는 build.py 가 큰 사진을 그대로 쓴다(img/s/src.json 의 지문으로 가린다).
"""
import hashlib
import json
import sys
from pathlib import Path

H = Path(__file__).parent
S = H / "img/s"


def main():
    S.mkdir(exist_ok=True)
    f = S / "src.json"
    done = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    use = {c["img"] for c in json.loads((H / "companies.json").read_text(encoding="utf-8"))}
    now = {n: hashlib.md5((H / f"img/{n}.jpg").read_bytes()).hexdigest()[:12] for n in sorted(use) if (H / f"img/{n}.jpg").exists()}
    todo = [n for n, h in now.items() if done.get(n) != h or not (S / f"{n}.webp").exists()]
    if not todo:
        return print("작은 사진: 새로 만들 것 없음")
    try:
        from PIL import Image, ImageOps
    except ImportError:
        sys.exit("Pillow 가 없음: pip install pillow")
    for n in todo:
        im = ImageOps.exif_transpose(Image.open(H / f"img/{n}.jpg")).convert("RGB")
        if im.height > 240:
            im = im.resize((round(im.width * 240 / im.height), 240), Image.LANCZOS)
        im.save(S / f"{n}.webp", quality=80, method=6)
    for p in [*S.glob("*.jpg"), *S.glob("*.webp")]:    # 이제 안 쓰는 것
        if p.suffix != ".webp" or p.stem not in now:
            p.unlink()
    f.write_text(json.dumps(now, ensure_ascii=False, indent=0), encoding="utf-8")
    print("작은 사진", len(todo), "장")


main()
