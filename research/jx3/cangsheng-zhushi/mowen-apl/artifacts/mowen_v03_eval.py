import csv,re,collections,heapq
from pathlib import Path
BASE=Path(__file__).parent

def reference():
    rows=list(csv.DictReader(open(BASE/'mowen_reference_events.csv',encoding='utf-8-sig')))
    events=[];q=9;pal=None
    for x in rows:
        a=x['event'];t=int(x['frame']);ty=x['type']
        if a.startswith('鹿鸣层数变为'):q=int(re.search(r'【(\d+)】',a)[1])
        elif a=='自身失去鹿鸣':q=0
        elif a=='自身获得鹿鸣' and q==0:q=1
        if ty=='释放技能' and a!='换行':
            if a=='宫':pal=len(events)
            events.append([t,'阳春白雪' if a=='阳春白雪曲' else a,0,q])
        if ty=='造成伤害' and a=='放鹿':events[pal][2]+=1
    return events

def evaluate(events,end=4479):
    # Event proxy calibrated to the uploaded log. No damage numbers or game engine.
    queue=[]; serial=0
    def push(t,priority,kind,value=None):
        nonlocal serial
        serial+=1;heapq.heappush(queue,(t,priority,serial,kind,value))
    for t,a,p,q in events:push(t,2,'cast',(a,p,q))
    q=9;dot='';dotend=0;superend=-1;snowend=-1;snow=0; snowkind='';settles=[]; hits=collections.Counter();qdist=collections.defaultdict(list);mismatch=[]
    while queue:
        t,_,_,k,v=heapq.heappop(queue)
        if t>=end:break
        if dotend<=t:dot=''
        if k=='settle':
            if t==snowend:
                settles.append((t,snowkind,snow,q));snowend=-1;snow=0
            continue
        if k=='pulse':
            if snowend<t:snow=1;snowend=t+20;snowkind='大'
            else:snow+=1;snowend+=20
            push(snowend,0,'settle');continue
        if k=='deer':hits['放鹿']+=1;qdist['放鹿'].append(q);q=max(0,q-1);continue
        if k=='zhi_end':
            if snowend>t:snow+=8
            hits['徵']+=6;continue
        a,p,expected=v
        if q!=expected:mismatch.append((t,a,expected,q))
        qdist[a].append(q)
        if a=='孤影化双':
            superend=t+128
            for i in range(1,9):push(t+16*i,1,'pulse')
        elif a=='阳春白雪':
            snow=0;snowend=t+80;snowkind='小';push(snowend,0,'settle')
        elif a=='徵':
            hits['徵']+=1;push(t+(43 if t<superend else 56),1,'zhi_end')
        else:
            if a in ('羽','商','角','宫') and snowend>t:snow+=1
            if a=='羽':q=min(9,q+1)
            elif a in ('商','角'):
                if dot and dot!=a:q=min(9,q+1);dot=''
                else:dot=a;dotend=t+288
            elif a=='宫':
                for i in range(1,p+1):push(t+(([5,10,16,21,26,32,37,42,48][i-1]) if t<superend else [7,14,21,28,35,43,51,59,67][i-1]),1,'deer')
    return {'settles':settles,'hits':dict(hits),'qdist':dict(qdist),'mismatch':mismatch}
if __name__=='__main__':
    r=evaluate(reference());print('reference',r['settles'],r['hits'],'mismatch',r['mismatch'][:20],len(r['mismatch']))
