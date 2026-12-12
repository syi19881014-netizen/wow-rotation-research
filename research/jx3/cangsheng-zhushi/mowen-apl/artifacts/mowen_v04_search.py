import random,csv,collections
from mowen_apl_v04 import simulate,V02,V03
from mowen_v03_eval import evaluate,reference
E=4479
ref=evaluate(reference()); print('replay calibration:',ref['settles'],ref['hits'],len(ref['mismatch']),flush=True)
rng=random.Random(42)
base=V02|dict(whale_q=9,zhi_min=9,hold_snow=True,snow_window=176)
def run(p):
 c,k,q,e,s=simulate(E,**p);v=evaluate(e,E); sr=v['settles']; h=v['hits']; w=v['qdist'].get('斩长鲸',[]);z=v['qdist'].get('徵',[])
 targets={'徵':15,'孤影化双':5,'斩长鲸':8,'宫':24,'羽':41,'阳春白雪':8,'商':43,'角':42}
 score=sum(abs(c[a]-n)*(15 if a in ('徵','孤影化双','斩长鲸','阳春白雪') else 2) for a,n in targets.items())+abs(h.get('放鹿',0)-88)*2+abs(h.get('徵',0)-105)*4+abs(len(sr)-13)*15+sum(9-x for x in w+z)*10+sum(9-x[3] for x in sr)*10+sum(abs(x[2]-(22 if x[1]=="大" else 9)) for x in sr)*4+len(v['mismatch'])*.2
 return score,c,k,q,e,v,p
import ast
base=V03|dict(forecast_mode=1,third_phase_floor=8,first_phase_floor=8)
best=run(base);print('base',best[:4],best[5]['settles'],flush=True)
opts={'clone_cd':[900,911,919,920],'clone_lead':[0,16,25,32,40,48],'phase2_window':[160,180,190,200,210,220],'palace_dot':[True,False],'align_wait':[0,1,4,8,12,16,22],'prefer_dot_after_palace':[True,False],'hold_snow_steps':[0,1,2,3,4],'feather_cd':[150,151,152,153],'super_feather_cd':[116,117,118,119],'snow_reserve_slack':[-24,0,12,24],'last_spend':[80,90,100,110],'wait_whale':[0,4,8,16],'feather_high':[0,1],'zhi_min':[8,9],'palace_phase3':[True,False],'extra_forecast':[90,110,130,150,180],'prefer_shang_at_full':[True,False],'zhi_lock':[0,1],'zhi_near':[8,12,16,23]}
opts.pop("clone_cd");opts.pop("feather_cd");opts.pop("super_feather_cd");opts.update(forecast_mode=[0,1],snow_guard=[0,1],third_phase_floor=[7,8,9],first_phase_floor=[7,8,9],dot_priority=[0,1,2],after_zhi_fill=[0,1,2],near_feather=[0,1],clone_delay=[0,1,18,23]);
for i in range(3500):
 p=(best[-1] if i%4 else base).copy()
 for key in rng.sample(list(opts),rng.choice([1,2,3,4,5])):p[key]=rng.choice(opts[key])
 r=run(p)
 if r[0]<best[0]:best=r;print('best',i,r[0],dict(r[1]),r[5]['hits'],r[5]['settles'],flush=True)
score,c,k,q,e,v,p=best
print('FINAL',score,dict(c),k,q,v,p,flush=True)
with open('/mnt/data/mowen_apl_v04_params.txt','w') as f:f.write(repr(p))
with open('/mnt/data/mowen_apl_v04_280s.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['frame','seconds','skill','planned_deer_ticks','qufeng_before']);w.writerows((t,t/16,a,n,q) for t,a,n,q in e)
with open('/mnt/data/mowen_apl_v04_snow.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['frame','seconds','type','layers','qufeng']);w.writerows((t,t/16,a,n,q) for t,a,n,q in v['settles'])
