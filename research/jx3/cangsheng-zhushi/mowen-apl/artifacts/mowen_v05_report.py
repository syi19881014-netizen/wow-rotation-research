"""Export and reproduce the V0.5 proxy tests; no damage calculation."""
import csv,json,collections,ast
from pathlib import Path
from mowen_apl_v05 import simulate
from mowen_v03_eval import evaluate,reference
from mowen_v04_report import qing
B=Path(__file__).parent
pool=json.loads((B/'mowen_v05_candidates.json').read_text())
p=min(pool,key=lambda x:(x['core_penalty'],x['fill_penalty'],x['proc_distance']))['params']
alt=next(x['params'] for x in pool if x['proc_distance']==0)
p4=ast.literal_eval((B/'mowen_apl_v04_params.txt').read_text())
def write(name,head,rows):
 with (B/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(head);w.writerows(rows)
def case(label,end,e):
 v=evaluate(e,end);c=collections.Counter(x[1] for x in e);s=v['settles'];qc=qing(e);g=collections.Counter(x[2] for x in e if x[1]=='宫');return [label,end,end/16,*[c[a] for a in ('徵','孤影化双','斩长鲸','阳春白雪','宫','羽','商','角')],v['hits'].get('徵',0),v['hits'].get('放鹿',0),len(s),sum(x[2] for x in s),sum(q==9 for q in v['qdist'].get('徵',[])),sum(q==9 for q in v['qdist'].get('斩长鲸',[])),sum(x[3]==9 for x in s),*[g[a] for a in (3,5,9)],*[qc[a] for a in ('羽','商','角','宫','徵')],len(v['mismatch'])]
def trace(name,end,params):
 e=simulate(end,**params)[3];write(name,['frame','seconds','skill','planned_deer_ticks','qufeng_before'],[(t,t/16,a,k,q) for t,a,k,q in e]);return e
if __name__=='__main__':
 E=4479;r=reference(); e=trace('mowen_apl_v05_280s.csv',E,p); e2=trace('mowen_apl_v05_300s.csv',4800,p)
 rows=[case('reference',E,r),case('v04',E,simulate(E,**p4)[3]),case('v05_main',E,e),case('v05_exact_qing_alternative',E,simulate(E,**alt)[3])]
 for sec in (260,300,330):rows.append(case(f'v05_{sec}s',sec*16,simulate(sec*16,**p)[3]))
 for name,change in [('clone_cd_919',{'clone_cd':919}),('clone_cd_920',{'clone_cd':920}),('feather_cd_153_119',{'feather_cd':153,'super_feather_cd':119})]:rows.append(case(name,E,simulate(E,**(p|change))[3]))
 write('mowen_v05_benchmark.csv',['case','frames','seconds','zhi_cast','clone_cast','whale_cast','small_snow_cast','gong_cast','yu_cast','shang_cast','jue_cast','zhi_hits_proxy','deer_hits_proxy','snow_settled','snow_layers','zhi_q9','whale_q9','snow_q9','gong3','gong5','gong9','qing_yu','qing_shang','qing_jue','qing_gong','qing_zhi','resource_mismatches'],rows)
 write('mowen_v05_snow.csv',['frame','seconds','type','layers','qufeng'],[(t,t/16,a,k,q) for t,a,k,q in evaluate(e,E)['settles']])
 (B/'mowen_apl_v05_params.json').write_text(json.dumps({'main':p,'exact_qing_alternative':alt},ensure_ascii=False,indent=2),encoding='utf8')
 print(*rows,sep='\n')
