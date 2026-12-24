import json,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from update import get
out={}
CIK={"PANW":1327567,"CRWD":1535527,"FTNT":1262039,"ZS":1713683,"S":1583708,"OKTA":1660134}
for s,c in CIK.items():
    q={"limit":5000,"compareFilters":[{"compareType":"EQUAL","fieldName":"symbolCode","fieldValue":s}]}
    try:
        r=json.loads(get("https://api.finra.org/data/group/otcMarket/name/consolidatedShortInterest",json.dumps(q).encode(),{"Content-Type":"application/json","Accept":"application/json"}))
        r.sort(key=lambda a:a["settlementDate"]); o=[]
        for a,b in zip(r,r[1:]):
            if b["stockSplitFlag"] or abs(b["previousShortPositionQuantity"]/a["currentShortPositionQuantity"]-1)>.3: o.append((a["settlementDate"],a["currentShortPositionQuantity"],b["settlementDate"],b["previousShortPositionQuantity"],b["currentShortPositionQuantity"],b["stockSplitFlag"]))
        out[s]=[len(r),r[0]["settlementDate"],r[-1]["settlementDate"],o]
    except Exception as e: out[s]=repr(e)[:200]
    for tax,tag in (("dei","EntityCommonStockSharesOutstanding"),("us-gaap","WeightedAverageNumberOfSharesOutstandingBasic"),("us-gaap","CommonStockSharesOutstanding")):
        try:
            j=json.loads(get("https://data.sec.gov/api/xbrl/companyconcept/CIK%010d/%s/%s.json"%(c,tax,tag),tries=1))["units"]["shares"]; out[s+tag]=[(x.get("start"),x["end"],x["val"],x["filed"]) for x in j][-5:]
        except Exception as e: out[s+tag]=repr(e)[:100]
json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"probe.json"),"w"))
