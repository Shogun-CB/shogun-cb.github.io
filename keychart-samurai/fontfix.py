# 페이지에 쓴 모든 글자를 담은 42dot Sans를 넣음. 빠진 글자가 있으면 멈춤
import re,sys,io,base64
from fontTools.ttLib import TTFont
from fontTools import subset
p=sys.argv[1]; s=open(p).read(); base=sys.argv[2]+'/42dot-sans-%s-%d-normal.woff2'   # npm pack @fontsource/42dot-sans 를 푼 files 폴더
strip=re.sub(r'url\(["\']?data:font[^)]*\)','',s); used={ord(c) for c in strip if ord(c)>=32}|set(range(32,127))
faces=list(re.finditer(r'@font-face\s*\{.*?\}',s,re.S)); old=set()
for m in faces:
    b=re.search(r'base64,([A-Za-z0-9+/=]+)',m[0]); f=TTFont(io.BytesIO(base64.b64decode(b[1]))); cm=set(f.getBestCmap())
    print('기존',re.sub(r'url\([^)]*\)','',m[0])[:150],len(cm),'빠진 한글:',''.join(chr(c) for c in sorted(used-cm) if 0xac00<=c<=0xd7a3))
css='';left=None
for w in (500,700,800):
    got=set()
    for part in ('korean','latin'):
        f=TTFont(base%(part,w)); cm=set(f.getBestCmap()); u=(used&cm)-got
        if not u: continue
        got|=u; o=subset.Options(); o.flavor='woff2'; o.layout_features=['*']; sb=subset.Subsetter(o); sb.populate(unicodes=u); sb.subset(f); f.flavor='woff2'; b=io.BytesIO(); f.save(b)
        r=','.join(f'U+{c:X}' for c in sorted(u))
        css+=f'@font-face{{font-family:"42dot Sans";font-weight:{w};font-style:normal;font-display:block;src:url(data:font/woff2;base64,{base64.b64encode(b.getvalue()).decode()}) format("woff2");unicode-range:{r}}}\n'
    left=sorted(used-got)
print('폰트에 없는 글자',''.join(chr(c) for c in left))
assert not [c for c in left if 0xac00<=c<=0xd7a3]
if faces: a=faces[0].start(); s=''.join(x for x in [s[:a],css,re.sub(r'@font-face\s*\{.*?\}','',s[a:],flags=re.S)])
assert faces or s.count('<style>');
if not faces: s=s.replace('<style>','<style>'+css,1)
open(p,'w').write(s); print(len(s))
