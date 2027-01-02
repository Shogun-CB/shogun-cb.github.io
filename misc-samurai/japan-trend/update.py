"""새 분기 붙이기: python3 update.py 자료.json  (이 폴더의 index.html 과 history.json 을 고친다)
먼저 보기만: python3 update.py 자료.json --dry
자료.json: {"q":"4Q26","url":"원문 주소","items":[["한글 이름",응답률,지난순위|null,지난응답률|null], ... 1위부터 30개],
 "ranks":[동률일 때만 30개 순위],"cat":{"처음 10위 안에 든 항목":"분류"},"desc":{"처음 10위 안에 든 항목":"한 줄 설명"},"next":"1Q27은 27년 4월 발표 예상","released":"27년 1/20"}
이미 있는 항목은 history.json 의 한글 이름과 글자까지 같아야 한다. 지난 순위로 이름이 맞는지 검사한다."""
import json,pathlib,re,sys
H=pathlib.Path(__file__).resolve().parent;page,hist=H/'index.html',H/'history.json';new=sys.argv[1];dry='--dry' in sys.argv
h=json.load(open(hist,encoding='utf-8'));n=json.load(open(new,encoding='utf-8'));t=open(page,encoding='utf-8').read()
err=[]
def nxt(q):a,y=int(q[0]),int(q[2:]);return f"{a%4+1}Q{y+(a==4):02d}"
if n['q']!=nxt(h['Q'][-1]):err.append(f"분기 순서: 마지막 {h['Q'][-1]} 다음은 {nxt(h['Q'][-1])}, 받은 것 {n['q']}")
it=n['items'];rk=n.get('ranks') or list(range(1,len(it)+1));ps=[x[1] for x in it]
if len(it)!=30:err.append(f'항목 {len(it)}개, 30개여야 함')
if ps!=sorted(ps,reverse=True):err.append('응답률이 큰 순서가 아님')
if len({x[0] for x in it})!=len(it):err.append('이름이 겹침')
last={k:(nm,p) for nm,k,p in h['D'][-1]};names={x[0] for x in h['D'][-1]}
for nm,p,pr,pp in it:
  if pr and pr<=30:
    if last.get(pr,('?',))[0]!=nm:err.append(f"{nm}: 지난 {pr}위는 '{last.get(pr,('?',))[0]}' 이었음(이름 또는 순위 확인)")
    elif abs(last[pr][1]-pp)>.051:err.append(f'{nm}: 지난 응답률 {last[pr][1]} 과 {pp} 다름')
  elif nm in names:err.append(f'{nm}: 지난 분기 30위 안에 있었는데 지난 순위가 {pr}')
h['cat'].update(n.get('cat',{}));h['desc'].update(n.get('desc',{}))
for nm,_,_,_ in it[:10]:
  if nm not in h['cat'] or nm not in h['desc']:err.append(f'{nm}: 10위 안 첫 등장, cat·desc 필요')
if err:sys.exit('멈춤\n'+'\n'.join(err))
for nm,p,pr,pp in it:
  if pr and pr>30:h['prev'].setdefault(str(len(h['Q'])-1),{})[nm]=[pr,pp]
h['Q'].append(n['q']);h['U'].append(n['url']);h['D'].append([[x[0],k,x[1]] for x,k in zip(it,rk)])
def make(h):
  top=[];N=len(h['Q'])
  for q in h['D']:
    for x in q[:10]:
      if x[0] not in top:top.append(x[0])
  T={}
  for nm in top:
    v=[]
    for i,q in enumerate(h['D']):
      z=next(([k,p] for a,k,p in q if a==nm),None);v.append(z or h['prev'].get(str(i),{}).get(nm))
    T[nm]=v
  top.sort(key=lambda a:(-sum(1 for v in T[a] if v and v[0]<=10),min(v[0] for v in T[a] if v)))
  return dict(Q=h['Q'],U=h['U'],D=[q[:10] for q in h['D']],I=[[a,h['cat'][a],T[a]] for a in top],E={a:h['desc'][a] for a in top})
X=json.dumps(make(h),ensure_ascii=False,separators=(',',':'))
def sub(p,v):
  global t
  t,k=re.subn(p,lambda m:v,t,flags=re.S);assert k==1,(p,k)
sub(r'const X=\{.*?\},N=X\.Q\.length','const X='+X+',N=X.Q.length')
q=n['q'];sub(r'<!--sub-->.*?<!--/sub-->',f"<!--sub-->라인리서치 분기 조사 · 2019년 3월 ~ 20{q[2:]}년 {int(q[0])*3}월 · {len(h['Q'])}회 전체<!--/sub-->")
sub(r'<!--next-->.*?<!--/next-->','<!--next-->'+n['next']+'<!--/next-->')
if q[0]=='4' and n.get('released'):t=t.replace('<!--rel-->',', '+n['released']+'<!--rel-->',1)
if not dry:
  page.write_text(t,encoding='utf-8');hist.write_text(json.dumps(h,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print('시험만 함' if dry else '끝',q,len(h['Q']),'회,',len(X),'자')
