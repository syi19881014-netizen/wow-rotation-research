import ast,random,collections,json,sys
from pathlib import Path
from mowen_apl_v05 import simulate
from mowen_v03_eval import evaluate,reference
from mowen_v04_report import qing
E=4479
fixed=dict(clone_cd=900,feather_cd=146,super_feather_cd=116); base=json.loads(Path('mowen_apl_v05_params.json').read_text())['main']|fixed; ref=reference(); qr=qing(ref); targets=collections.Counter(e[1] for e in ref)
def run(p):
 p=p|fixed; c,k,q,e,s=simulate(E,**p);v=evaluate(e,E);sr=v['settles'];h=v['hits'];qc=qing(e)
 core=sum(abs(c[a]-targets[a])*80 for a in ['徵','孤影化双','斩长鲸','阳春白雪','宫'])+abs(h.get('放鹿',0)-88)*15+abs(h.get('徵',0)-105)*15+abs(len(sr)-13)*80+sum(9-x for x in v['qdist'].get('斩长鲸',[])+v['qdist'].get('徵',[]))*40+sum(9-x[3] for x in sr)*40+sum(abs(x[2]-(22 if x[1]=='大' else 9)) for x in sr)*20+len(v['mismatch'])*100
 fill=sum(abs(c[a]-targets[a]) for a in ['羽','商','角'])*4
 proc=sum(abs(qc[a]-qr[a]) for a in ['羽','商','角','宫','徵'])
 return (core,fill,proc,c,qc,e,v,p)
opts={'qing_policy':[0,1,2,3,4], 'shang_first':[0,1,2], 'prep_shang':[0,1,2,3], 'feather_dot_wait':[0,1,2,3,5,8,12,18], 'qing_palace':[0,1], 'full_shang':[0,1], 'dot_priority':[0,1,2], 'prefer_dot_after_palace':[False,True], 'near_feather':[0,1], 'feather_wait':[0,2,3,5], 'prefer_shang_at_full':[False,True], 'feather_high':[0,1], 'clone_delay':[0,1,18,23], 'clone_lead':[0,16,25,32,40], 'phase2_window':[160,180,190,200,220], 'align_wait':[0,4,8,12,16,22], 'wait_whale':[0,4,8,12,16], 'third_phase_floor':[7,8,9], 'first_phase_floor':[7,8,9], 'palace_dot':[True,False], 'snow_reserve_slack':[-24,0,12,24], 'last_spend':[80,90,100,110], 'after_zhi_fill':[0,1,2]}
opts.update(clone_min_q=[0,7,8,9],clone_qing=[0,1],avoid_double=[0,1])
rng=random.Random(int(sys.argv[2]) if len(sys.argv)>2 else 51); pool=[run(base)]; seen=set()
def score(r,w=1):return r[0]+r[1]+r[2]*w
path=Path('mowen_v06_candidates.json')
if path.exists():pool.extend(run(x['params']) for x in json.loads(path.read_text()))
best=min(pool,key=lambda r:score(r,2))
for i in range(int(sys.argv[1]) if len(sys.argv)>1 else 600):
 parent=rng.choice(pool) if i%6 else pool[0];p=parent[-1].copy()
 for k in rng.sample(list(opts),rng.choice([1,2,3,4,5])):p[k]=rng.choice(opts[k])
 key=tuple(sorted(p.items()))
 if key in seen:continue
 seen.add(key);r=run(p)
 if score(r,2)<score(best,2):best=r;print(i,r[:3],dict(r[3]),dict(r[4]),flush=True)
 pool.append(r); selected=[]
 for w in [0.25,1,2,4,8,15,30]:
  for x in sorted(pool,key=lambda r:score(r,w))[:3]:
   if not any(x is y for y in selected):selected.append(x)
 pool=selected
 if best[0]==0 and best[1]==0 and best[2]==0:break
pool.sort(key=lambda r:score(r,2)); print('FINAL',len(seen),best[:3],dict(best[3]),dict(best[4]),best[-1],flush=True)
path.write_text(json.dumps([{'core_penalty':r[0],'fill_penalty':r[1],'proc_distance':r[2],'counts':dict(r[3]),'qing':dict(r[4]),'params':r[-1]} for r in pool],ensure_ascii=False,indent=2))
