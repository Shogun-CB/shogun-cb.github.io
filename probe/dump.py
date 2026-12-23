import sys,os,json,re,html,time,urllib.request,subprocess
sys.path.insert(0,'tech-samurai')
import update as U
T="AMZN GOOGL META ORCL NVDA AVGO MU INTC AMD QCOM AMAT LRCX KLAC COHR LITE CIEN FN CRDO ANET SNDK WDC STX DELL PANW FTNT CRWD ZS OKTA S PLTR SNOW DDOG NOW CRM ADBE NET GEV PWR FLNC POWL VRT ETN MSFT".split()
m={v['ticker']:v['cik_str'] for v in json.loads(U.get('https://www.sec.gov/files/company_tickers.json')).values()}
os.makedirs('probe/out',exist_ok=True)
def text(b):
    b=re.sub(r'(?is)<(script|style).*?</\1>',' ',b)
    b=re.sub(r'(?i)</(p|div|tr|li|h\d|table)>|<br[^>]*>','\n',b)
    b=html.unescape(re.sub(r'<[^>]+>',' ',b)).replace('\xa0',' ').replace('\u200b','')
    b=re.sub(r'[ \t]+',' ',b); return re.sub(r'\s*\n\s*','\n',b).strip()
for t in T:
    try:
        cik=m[t]; r=json.loads(U.get('https://data.sec.gov/submissions/CIK%010d.json'%cik))['filings']['recent']
        n=0
        for i in range(len(r['form'])):
            if r['form'][i]!='8-K' or '2.02' not in r['items'][i]: continue
            acc=r['accessionNumber'][i]
            x=U.get('https://www.sec.gov/Archives/edgar/data/%d/%s/%s.txt'%(cik,acc.replace('-',''),acc)).decode('utf-8','replace')
            docs=re.findall(r'<DOCUMENT>\s*<TYPE>(EX-99[^\n]*).*?<TEXT>(.*?)</TEXT>',x,re.S)
            open('probe/out/%s_%s.txt'%(t,r['filingDate'][i]),'w').write('\n'.join('#### %s\n%s'%(a,text(b)) for a,b in docs if '<PDF>' not in b[:200]))
            time.sleep(.15); n+=1
            if n==6: break
        print(t,cik,n,flush=True)
    except Exception as e: print('ERR',t,repr(e),flush=True)
for fy,q in ((2026,1),(2026,2),(2026,3),(2026,4),(2027,1)):
    try:
        b=U.get('https://www.microsoft.com/en-us/investor/events/fy-%d/earnings-fy-%d-q%d'%(fy,fy,q)).decode('utf-8','replace'); open('probe/out/CALL_MSFT_%d_%d.txt'%(fy,q),'w').write(text(b)); print('msft',fy,q,len(b))
    except Exception as e: print('ERR msft',fy,q,repr(e))
for u in ('2026/Oct/28/2026_Q3','2026/Jul/22/2026_Q2','2026/Apr/29/2026_Q1','2026/Feb/04/2025_Q4','2025/Oct/29/2025_Q3'):
    try:
        b=U.get('https://s206.q4cdn.com/479360582/files/doc_events/%s_Earnings_Transcript.pdf'%u); f='/tmp/a.pdf'; open(f,'wb').write(b)
        subprocess.run(['pdftotext','-layout',f,'probe/out/CALL_GOOG_%s.txt'%u.split('/')[-1]],check=True); print('goog',u,len(b))
    except Exception as e: print('ERR goog',u,repr(e))
