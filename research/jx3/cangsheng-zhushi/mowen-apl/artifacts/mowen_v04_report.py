"""Reproduce policy results and audit the Qinglian trigger distribution.
Proxy model only. No combat damage computation."""
from pathlib import Path
import argparse, ast, csv, collections
from mowen_apl_v04 import simulate
from mowen_v03_eval import evaluate, reference
BASE=Path(__file__).parent
PARAMS=ast.literal_eval((BASE/'mowen_apl_v04_params.txt').read_text())
def qing(events):
    active=False; counts=collections.Counter()
    for t,a,k,q in events:
        if a in ('羽','商','角','宫','徵'):
            if active: counts[a]+=1; active=False
            if a=='羽':active=True
    return counts

def run(seconds):
    end=round(seconds*16);c,k,q,e,_=simulate(end,**PARAMS);v=evaluate(e,end)
    return c,e,v

def write(name,head,rows):
    with (BASE/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(head);w.writerows(rows)

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--seconds',type=float,default=4479/16);ap.add_argument('--export',action='store_true');args=ap.parse_args()
    c,e,v=run(args.seconds);print(dict(c),v['hits'],v['settles'], 'qing',dict(qing(e)), 'resource mismatches',v['mismatch'])
    if args.export:
        ref=reference();cv,ev,vv=run(4479/16);rv=evaluate(ref,4479)
        write('mowen_v04_qinglian.csv',['trigger_skill','reference','v04'],[(s,qing(ref)[s],qing(ev)[s]) for s in ('羽','商','角','宫','徵')])
        write('mowen_apl_v04_300s.csv',['frame','seconds','skill','planned_deer_ticks','qufeng_before'],[(t,t/16,a,p,q) for t,a,p,q in run(300)[1]])
        rows=[]
        for sec in [260,4479/16,280,300,330]:
            c,e,v=run(sec);sr=v['settles'];rows.append([sec,round(sec*16),*[c[a] for a in ('徵','孤影化双','斩长鲸','阳春白雪','宫','羽','商','角')],v['hits'].get('徵',0),v['hits'].get('放鹿',0),len(sr),sum(x[2] for x in sr),sum(q==9 for q in v['qdist'].get('徵',[])),sum(q==9 for q in v['qdist'].get('斩长鲸',[])),sum(x[3]==9 for x in sr),len(v['mismatch'])])
        write('mowen_v04_benchmark.csv',['seconds','frames','zhi','clone','whale','small_snow_cast','gong','yu','shang','jue','zhi_hits_proxy','deer_hits_proxy','snow_settled','snow_layers','zhi_q9','whale_q9','snow_q9','resource_mismatches'],rows)
