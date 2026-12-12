from mowen_v07_damage_proxy import *
import bisect
p=json.loads((B/'mowen_v06_params.json').read_text());ref=reference();v=simulate(END,**p)[3];r=replay(ref);a=replay(v)
with (B/'mowen_v07_timing.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['skill','index','reference_frame','apl_frame','delta_seconds'])
 for s in ('孤影化双','徵','斩长鲸','阳春白雪'):
  x=[t for t,k,*_ in ref if s==k];y=[t for t,k,*_ in v if s==k]
  for i,(u,z) in enumerate(zip(x,y),1):w.writerow([s,i,u,z,(z-u)/16])
 for i,(u,z) in enumerate(zip([t for t,k,*_ in r if k=='阳春白雪·曲'],[t for t,k,*_ in a if k=='阳春白雪·曲']),1):w.writerow(['阳春结算',i,u,z,(z-u)/16])
obs=collections.defaultdict(list)
for x in csv.DictReader(open(B/'mowen_reference_events.csv',encoding='utf-8-sig')):
 if x['type']=='造成伤害':obs[int(x['frame'])].append(frozenset(z for z in x['buffs'].split(',') if '快照' in z))
frames=sorted(obs);tags=[collections.Counter(obs[t]).most_common(1)[0][0] for t in frames]
rr=[(h[0],sum(total([h])[0].values())) for h in r];aa=[(h[0],sum(total([h])[0].values())) for h in a]
def get(t,mode):
 i=max(0,bisect.bisect_right(frames,t)-1);j=min(i+1,len(frames)-1)
 if mode=='nearest' and abs(frames[j]-t)<abs(frames[i]-t):i=j
 return tags[i]
rows=[]
for mode in ['previous','nearest']:
 for tag in ['all','号令三军','仙王蛊鼎','寒啸千军','朝圣','圣浴明心','飘黄']:
  for percent in [0.05,0.10,0.20]:
   def score(seq):return sum(d*(1+percent*sum(tag=='all' or tag in t0 for t0 in get(t,mode))) for t,d in seq)
   x,y=score(rr),score(aa);rows.append([mode,tag,percent,x,y,(y/x-1)*100])
with (B/'mowen_v07_buff_stress.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['sampling_rule','artificial_buff_tag','hypothetical_bonus_per_tag','ref_score','apl_score','delta_percent']);w.writerows(rows)
