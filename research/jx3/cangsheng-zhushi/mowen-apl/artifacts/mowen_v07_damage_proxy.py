"""V0.7 coefficient-weighted comparison, NOT the full JX3DPS engine.
Source: Nowaterisenough/JX3DPS src/class/莫问.cpp (blob 43cf4b17a502ad4ecab74f2e751440f0b00f1471),
src/class/common/damage.hpp (000666d58a47b7880e1c0bb282c49b8a6f720341),
src/core/runtime/attack_coefficient.hpp (20e0aa8f2f4012d4bbc76f4d45c0340a9a422184).
Timing approximation separately calibrated on supplied log. No equipment procs, raid buffs, integer rounding or RNG.
"""
from pathlib import Path
import csv, json, re, heapq, collections, math
from mowen_apl_v05 import simulate
from mowen_v03_eval import reference, evaluate
B=Path(__file__).parent; END=4479
# fixed, spread, channel, dot ticks, interval, pve modifier, final multiplier
D={
 '商':(95,5,470,0,0,31,1),'角':(95,5,470,0,0,31,1),
 '商DOT':(1,0,553,6,48,31,1),'角DOT':(1,0,538,6,48,31,1),
 '羽':(156,19,500,0,0,31,1),'青崖间':(10,10,1050,0,0,31,1),
 '变宫':(170,10,501,0,0,31,1),'九衢闻曲':(200,25,140,0,0,31,1),'放鹿':(10,10,1680,0,0,31,1),
 '徵':(84,8,341,0,0,31,1),'徵·凌冬':(84,8,341,0,0,543,1),
 '斩长鲸':(4,1,14999,0,0,31,1),'阳春白雪·曲':(550,40,240,0,0,31,4),
 '青莲剑·羽':(10,10,208,0,0,31,1),'青莲剑·商':(10,10,568,0,0,31,1),'青莲剑·角':(10,10,580,0,0,31,1),'青莲剑·宫':(10,10,688,0,0,31,1),
 '青莲剑·商DOT':(10,10,568,1,16,31,1),'青莲剑·角DOT':(10,10,580,4,16,31,1),'青莲剑·徵DOT':(0,0,640,8,3,31,1)}
RANKS=[477,668,935,1309,1833,2567]
# (frame, effect, live q, snapshot q, rank, multiplicity)
def replay(events,end=END):
    heap=[]; order=0; hits=[]; q=9; superend=-1; snowend=-1; snow=0; qing=False; dot=None; dot_token=0; dleft=0; dsnap=9; dh=False
    def push(t,pri,kind,v=None):
        nonlocal order;order+=1;heapq.heappush(heap,(t,pri,order,kind,v))
    def hit(t,a,rank=0,n=1,snap=None):
        if t<end: hits.append((t,a,q,q if snap is None else snap,rank,n))
    for t,a,k,expected in events:push(t,2,'cast',(a,k))
    while heap:
        t,_,_,kind,v=heapq.heappop(heap)
        if t>=end:break
        if kind=='settle':
            if t==snowend:hit(t,'阳春白雪·曲',snow);snowend=-1;snow=0
        elif kind=='pulse':
            if snowend<t:snow=1;snowend=t+20
            else:snow+=1;snowend+=20
            push(snowend,0,'settle')
        elif kind=='deer':hit(t,'放鹿');q=max(0,q-1)
        elif kind=='hit':
            a,rank,n,snap=v;hit(t,a,rank,n,snap)
        elif kind=='dot':
            if dot and v==dot_token and dleft:
                hit(t,dot+'DOT',snap=dsnap);dleft-=1
                if dleft:push(t+(34 if dh else 44),1,'dot',v)
                else:dot=None
        elif kind=='zhi_end':
            if snowend>t:snow+=8
            if v:hit(t,'青莲剑·徵DOT',n=8,snap=v)
        else:
            a,k=v;h=t<superend
            if a=='孤影化双':
                superend=t+128
                for i in range(1,9):push(t+i*16,1,'pulse')
                continue
            if a=='阳春白雪':snow=0;snowend=t+80;push(snowend,0,'settle');continue
            if a=='徵':
                hit(t,a); offsets=[8,15,22,29,36,43] if h else [10,20,29,38,47,56]
                for i,off in enumerate(offsets):push(t+off,1,'hit',('徵·凌冬',i+1,1,q))
                push(t+offsets[-1],1,'zhi_end',q if qing else None);qing=False;continue
            if a=='斩长鲸':hit(t,a);continue
            if a not in ('羽','商','角','宫'):continue
            hit(t,'变宫' if a=='宫' else a)
            if snowend>t:snow+=1
            if qing:
                hit(t,'青莲剑·'+a,n=3 if a=='羽' else 1)
                if a=='商':push(t+17,1,'hit',('青莲剑·商DOT',0,1,q))
                if a=='角':
                    for i in range(1,5):push(t+i*(11 if h else 14),1,'hit',('青莲剑·角DOT',0,1,q))
                qing=False
            if a=='羽':
                hit(t,'青崖间');q=min(9,q+1);qing=True
                if dot:
                    n=min(dleft,3 if dh else 2);hit(t,dot+'DOT',n=n,snap=dsnap);dleft-=n
                    if not dleft:dot=None
            elif a in ('商','角'):
                if dot and dot!=a:
                    hit(t,dot+'DOT',n=dleft,snap=dsnap);hit(t,a+'DOT',n=6,snap=q);dot=None;dleft=0;dot_token+=1;q=min(9,q+1)
                else:
                    dot=a;dleft=6;dsnap=q;dh=h;dot_token+=1;push(t+(34 if h else 44),1,'dot',dot_token)
            elif a=='宫':
                hit(t,'九衢闻曲')
                offsets=[5,10,16,21,26,32,37,42,48] if h else [7,14,21,28,35,43,51,59,67]
                for off in offsets[:k]:push(t+off,1,'deer')
    return hits

def raw_hits():
    result=[];snow=0
    for x in csv.DictReader(open(B/'mowen_reference_events.csv',encoding='utf-8-sig')):
        a=x['event'];m=re.search(r'阳春白雪·曲层数变为【(\d+)】',a)
        if m:snow=int(m[1])
        if x['type']!='造成伤害':continue
        t=int(x['frame']); q=int(re.search(r'师襄_鹿鸣_(\d+)层',x['buffs'])[1]) if '师襄_鹿鸣_' in x['buffs'] else 0
        n=1;rank=0
        if a=='徵':
            m=re.search(r'徵伤害提高·(\d+)',x['buffs'])
            if m:a='徵·凌冬';rank=int(m[1])
        if a=='阳春白雪·曲':rank=snow;snow=0
        if a=='青莲剑·羽':n=3 # source groups three damage hits in one log line; count convention is an assumption
        m=re.fullmatch(r'([商角])（dot）·(\d+)跳',a)
        if m:a=m[1]+'DOT';n=int(m[2])
        a=a.replace('（dot）','DOT')
        assert a in D,(a,t)
        result.append((t,a,q,q,rank,n))
    return result

def total(hits,attack=7558,crit=.288,crit_power=225,overcome=1153,strain=4212,snapshot=False,set4=False):
    # continuous expected value adapted from source, omitting common integer truncation
    out=collections.defaultdict(float); counts=collections.Counter();qsum=collections.Counter()
    for t,a,q,snap,rank,n in hits:
        q=snap if snapshot and (a.endswith('DOT')) else q
        fixed,spread,ch,ticks,interval,pve,final=D[a]
        if a=='徵·凌冬':ch=RANKS[rank-1]
        if a=='阳春白雪·曲':ch=240*rank if rank<=10 else 2400+(rank-10)*200
        coef=(ch*max(16,ticks*interval//12)/ticks/97.04/16/16) if ticks else max(ch,16)/97.04/16
        # default preset recipes, with 4pc optional; no known actual user panel
        dmg=72/1024 if a in ('商','商DOT','变宫','徵','徵·凌冬','羽') else 0
        if set4 and a in ('徵','徵·凌冬'):dmg+=102/1024
        c=min(1,crit+(.09 if a in ('商','商DOT') else .07 if a in ('变宫','徵','徵·凌冬','羽') else 0))
        power=min(1.25,crit_power/(990*3.54)+q*.02)
        strain_mult=1+strain*(1+q*.02)/(990*7.117)
        shield=6592*(1-614/1024);reduction=shield/(shield+10.912*(33*54-660));over=1+overcome/(990*10.483)
        d=(fixed+spread/2+attack*coef)*(1+dmg)*over*(1-reduction)*(1+c*(.75+power))*.8*strain_mult*(1+pve/1024)*final*n
        out[a]+=d;counts[a]+=n;qsum[a]+=q*n
    return out,counts,qsum

def main():
    p=json.loads((B/'mowen_v06_params.json').read_text());ref=reference();v=simulate(END,**p)[3];raw=raw_hits();r=replay(ref);a=replay(v)
    def save(fn,head,rows):
        with (B/fn).open('w',encoding='utf-8-sig',newline='') as f:w=csv.writer(f);w.writerow(head);w.writerows(rows)
    R,rc,rq=total(raw);P,pc,pq=total(r);A,ac,aq=total(a)
    save('mowen_v07_skill_audit.csv',['skill','raw_hits_expanded','ref_proxy_hits','v06_proxy_hits','raw_live_q_sum','ref_proxy_q_sum','v06_proxy_q_sum','reference_proxy_score','v06_proxy_score','delta_score','delta_percent'],[(k,rc[k],pc[k],ac[k],rq[k],pq[k],aq[k],round(P[k],4),round(A[k],4),round(A[k]-P[k],4),round((A[k]/P[k]-1)*100,5) if P[k] else '') for k in D])
    rows=[]
    for name,atts in [('preset_proxy',{}),('low_crit',{'crit':.15}),('high_crit',{'crit':.5}),('low_strain',{'strain':2500}),('high_strain',{'strain':6500}),('combined_low',{'crit':.15,'strain':2500}),('combined_high',{'crit':.5,'strain':6500}),('dot_snapshot_assumed',{'snapshot':True}),('four_piece_assumed',{'set4':True})]:
        x=sum(total(r,**atts)[0].values());y=sum(total(a,**atts)[0].values());rows.append([name,x,y,100*(y/x-1)])
    save('mowen_v07_sensitivity.csv',['scenario','reference_proxy_score','v06_proxy_score','relative_delta_pct'],rows)
    print('raw / ref replay / v06',sum(R.values()),sum(P.values()),sum(A.values()),'raw-reference',sum(P.values())/sum(R.values())-1,'v06-reference',sum(A.values())/sum(P.values())-1)
    print('count mismatches',[(k,rc[k],pc[k],ac[k]) for k in D if rc[k]!=pc[k] or pc[k]!=ac[k]])
    print('q mismatches',[(k,rq[k],pq[k],aq[k]) for k in D if rq[k]!=pq[k] or pq[k]!=aq[k]])
    print('damage differences',[(k,round(A[k]-P[k],2)) for k in D if abs(A[k]-P[k])>1]);print('sensitivity',rows)
    for name,h in [('reference',r),('v06',a)]:save('mowen_v07_'+name+'_hits.csv',['frame','skill','live_qufeng','snapshot_qufeng','rank','multiplicity'],h)
if __name__=='__main__':main()
