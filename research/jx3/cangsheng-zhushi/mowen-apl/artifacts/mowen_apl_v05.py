from collections import Counter
# V0.3 candidate, calibrated on uploaded event log; proxy only.
from dataclasses import dataclass, field
# Discrete frame planning model, NOT the JX3DPS damage engine.
# 16 frames/s; observed reference intervals (normal/super) include 1-frame input delay.
@dataclass
class Charges:
    cap:int; cd:int; n:int=0; ready:int=0
    def __post_init__(self): self.n=self.cap
    def tick(self,t,cd=None):
        while self.n<self.cap and self.ready<=t:
            self.n+=1
            if self.n<self.cap:self.ready+=cd or self.cd
    def use(self,t,cd=None):
        assert self.n>0
        if self.n==self.cap:self.ready=t+(cd or self.cd)
        self.n-=1
    def reset(self):self.n=self.cap;self.ready=0
    def at(self,t):return min(self.cap,self.n+(max(0,1+(t-self.ready)//self.cd) if self.n<self.cap else 0))

def refill_forecast(t, q, dot, dotend, feather, superend, deadline, feather_cd, super_feather_cd, allow_clone=False, clone_at=0):
    # Optimistic earliest resource restoration, no future reference inputs.
    n=feather.n; ready=feather.ready; now=t
    while now<deadline and q<9:
        h=now<superend; step=18 if h else 23
        while n<2 and ready<=now:
            n+=1
            if n<2:ready+=super_feather_cd if h else feather_cd
        if allow_clone and now>=clone_at:
            n=2; allow_clone=False
        if dotend<=now:dot=''
        if dot: q+=1;dot=''
        elif n:
            if n==2:ready=now+(super_feather_cd if h else feather_cd)
            n-=1;q+=1
        else:dot='商';dotend=now+288
        now+=step
    return q

def simulate(end=4479, palace_min=6, phase2_floor=4, reserve=1, clone_lead=25, whale_q=9, feather_high=0, palace_dot=True, zhi_min=8, snow_lead=1, phase2_guard=0, align_wait=0, feather_cd=153, last_spend=100, snow_reserve_slack=0, prefer_dot_after_palace=False, phase2_window=200, finish_aware=False, strict_snow=False, terminal_align=False, clone_cd=920, snow_window=176, super_feather_cd=119, hold_snow=True, hold_snow_steps=1, wait_whale=0, palace_phase3=True, extra_forecast=180, prefer_shang_at_full=False, zhi_lock=0, zhi_near=0, forecast_mode=1, snow_guard=1, dot_priority=1, after_zhi_fill=1, near_feather=1, normal_zhi=57, super_zhi=44, normal_five=36, normal_nine=68, feather_wait=2, clone_delay=0, third_phase_floor=9, first_phase_floor=9, qing_policy=0, shang_first=0, prep_shang=0, feather_dot_wait=0, qing_palace=0, full_shang=0, clone_min_q=0, clone_qing=0, avoid_double=0):
    t=0;q=9;dot='';dotend=0;gcd=0;zready=0;cready=0;pready=0;highready=0;superend=0; snowend=0; snowst=0; snowr=[]; lastclone=-9999; lastz=-9999;last=''; qz=[];whale=0;qing=False;progress=0;f=Charges(2,feather_cd);s=Charges(2,384);events=[];lastpal=-9999;clone_n=0;zphase=0
    while t<end:
        supernow=t<superend; step=18 if supernow else 23; f.tick(t,super_feather_cd if supernow else feather_cd);s.tick(t)
        if dotend<=t:dot=''
        if snowend and snowend<=t:snowr.append(snowst);snowend=0;snowst=0
        # clone is off-GCD. opening spends both feathers; reserve both curves.
        if t>=cready and t>=highready and s.n and (clone_n==0 or q>=clone_min_q and (not clone_qing or not qing)) and (clone_n>0 or f.n==0 and t>23) and zready-t<=clone_lead and (clone_n==0 or t>=gcd-clone_delay or clone_delay==0) and end-t>=(209 if finish_aware else 128):
            events.append((t,'孤影化双',0,q));f.reset();s.use(t);highready=t+800;cready=t+clone_cd;lastclone=t;superend=t+128;clone_n+=1;zphase=0; snowend=max(t,snowend)+snow_window; snowst+=8;last='孤影化双';supernow=True;step=18
        if t<gcd:t+=1;continue
        if supernow and 0<superend-t<18:step=round(23-(superend-t)*5/18)
        # Cast snow off-GCD only if the next clone still has a charge. Never open in the active large snow.
        next_clone_can_settle = cready+snow_window<end if finish_aware else cready<end
        if t>=zready-(0 if strict_snow else snow_lead) and q>=zhi_min and not snowend and s.n and (not finish_aware or t+80<end) and not (cready-t<=clone_lead and t>=highready and next_clone_can_settle):
            future=s.n-1+(max(0,1+(cready+snow_reserve_slack-(s.ready if s.n<s.cap else t+384))//384))
            if clone_n and (future>=reserve or not next_clone_can_settle):
                s.use(t);snowend=t+80;snowst=0;events.append((t,'阳春白雪',0,q))
        # Conditions for major attacks. In a fresh clone, consume a feather before the first zhi.
        action=None;p=0
        if clone_n==0:action='羽' if f.n else None
        elif last=='孤影化双' and f.n:action='羽'
        elif t>=zready and (q>=zhi_min or end-t<80):
            # avoid leaving a ready clone unpaired if it is about to become available
            action='徵'
        elif whale and q>=whale_q and (not snowend or t>=lastclone+snow_window) and not (after_zhi_fill and snowend>t and last=='徵' and snowend-t<=step) and not (after_zhi_fill==2 and last=='徵') and (zready-t>=step or end-t<70):action='斩长鲸'
        elif t>=pready and q==9 and (not qing_palace or not qing or end-t<100) and (forecast_mode or not hold_snow or not snowend or snowend-t>step*hold_snow_steps) and (not palace_dot or dot or last=='徵' and zphase==1 or end-t<100 or palace_phase3 and zphase==3):
            # 5-tick refill block after the second zhi; otherwise 3. Final spend.
            floor=phase2_floor if zphase==2 and zready-t>=phase2_window+phase2_guard else palace_min
            if end-t<=last_spend and zready>=end:floor=0
            p=q-floor
            duration=({3:18,5:29,9:54}.get(p,round(p*5.8)+1) if supernow else {3:23,5:normal_five,9:normal_nine}.get(p,round(p*7.4)+1))
            # conservative forecast of upcoming refill actions (1 point / feather, 1 per DOT pair)
            remaining=max(0,zready-t-duration); slots=remaining//23
            predicted=min(9,q-p+min(f.n+max(0,remaining//153),slots)+(max(0,slots-min(f.n+max(0,remaining//153),slots))+bool(dot))//2)
            if forecast_mode:
                deadline=min(zready,end)
                target=zhi_min
                if zphase==3 and cready<=zready+clone_lead:
                    # allow the post-clone feather to provide the final point
                    target=third_phase_floor
                    deadline=min(end,max(deadline,cready)+18)
                if zphase==1:target=first_phase_floor
                pr=refill_forecast(t+duration,q-p,dot,dotend,f,superend,deadline,feather_cd,super_feather_cd)
                snow_ok=not snowend or snowend>=end or refill_forecast(t+duration,q-p,dot,dotend,f,superend,snowend,feather_cd,super_feather_cd)>=9
                if p>0 and (pr>=target or zready>=end) and (snow_ok or not snow_guard) and (zready-t>=duration or zready>=end):action='宫'
            elif p>0 and (predicted>=zhi_min or zready-t>=extra_forecast or zready>=end) and (zready-t>=duration or zready>=end):action='宫' 
        if action is None:
            if zhi_lock and q==9 and 0<zready-t<zhi_near and zready<end:
                t+=1;continue
            if wait_whale and whale and q==9 and snowend and 0<snowend-t<=wait_whale and zready-t>step:
                t+=1;continue
            # When this is the last feasible Zhi, prevent a filler GCD from clipping its follow-up channel.
            if terminal_align and q>=zhi_min and 0<zready-t<step and zready+58<end<=zready+288:
                t+=1;continue
            if q>=zhi_min and 0<zready-t<=align_wait and zready<end:
                t+=1;continue
            if after_zhi_fill and last=='徵' and snowend>t and snowend-t<=step:action=('角' if dot=='商' else '商')
            elif qing_policy and qing and dot=='商' and (qing_policy>=2 or q<9):action='角'
            elif qing_policy>=3 and qing and not dot and q<9:action='角'
            elif feather_dot_wait and dot=='商' and not qing and not f.n and 0<f.ready-t<=feather_dot_wait and q<9:t+=1;continue
            elif avoid_double and qing and last=='羽' and clone_n and t>=lastclone+18 and q<9:action='角' if dot!='角' else '商'
            elif qing_policy and dot=='商' and not qing and f.n and (q<9 or qing_policy>=4):action='羽'
            elif prep_shang and not dot and not qing and f.n and (q<=8 or full_shang) and (last!='宫' or prep_shang>=2) and (f.n<2 or prep_shang>=3):action='商'
            elif shang_first and not dot and not qing and (q<9 or full_shang) and (not f.n or shang_first>=2):action='商'
            elif near_feather and not f.n and 0<f.ready-t<=feather_wait and supernow and q<9:t+=1;continue
            elif dot_priority and dot and q<9 and not supernow and (not f.n==2) and (dot_priority==2 or last=='宫' or not qing):action='角' if dot=='商' else '商'
            elif prefer_dot_after_palace and last=='宫' and dot and not supernow:action='角' if dot=='商' else '商'
            elif prefer_shang_at_full and q==9 and not dot and not qing and last!='宫':action='商'
            elif f.n and (q<9 or f.n==2 or last in ('宫','孤影化双') or feather_high and not qing or end-t<35):action='羽'
            elif q==9 and whale and (not snowend or t>=lastclone+snow_window) and zready-t>=step:action='斩长鲸'
            elif dot:action='角' if dot=='商' else '商'
            else:action='商' if shang_first or last!='商' else '角'
        if action is None:t+=1;continue
        if action=='徵' and t<zready:t+=1;continue
        if action=='羽' and not f.n:t+=1;continue
        events.append((t,action,p if action=='宫' else 0,q));last=action
        if action in ('羽','商','角','宫','徵'):
            if qing:
                progress+=1; qing=False
                if progress==5:whale=min(2,whale+1);progress=0
        if action=='羽':f.use(t,super_feather_cd if supernow else feather_cd);q=min(9,q+1);qing=True
        elif action in ('商','角'):
            if dot and dot!=action:q=min(9,q+1);dot=''
            else:dot=action;dotend=t+288
        elif action=='宫':q-=p;pready=t+96;step=({3:18,5:29,9:54}.get(p,round(p*5.8)+1) if supernow else {3:23,5:normal_five,9:normal_nine}.get(p,round(p*7.4)+1))
        elif action=='徵':qz.append(q);zready=t+288;lastz=t;zphase+=1;step=super_zhi if supernow else normal_zhi
        elif action=='斩长鲸':whale-=1
        if snowend and action in ('羽','商','角','宫','徵'):snowst+=8 if action=='徵' else 1
        gcd=t+step;t+=1
    counts=Counter(e[1] for e in events);return counts,sum(e[2] for e in events),qz,events,snowr
# V0.1 calibrated decision parameters; not an independently validated game model.
V01 = dict(clone_lead=25, whale_q=8, feather_high=1, zhi_min=8)
V02 = dict(clone_lead=25, whale_q=8, feather_high=0, zhi_min=7, palace_dot=False, phase2_window=200, phase2_floor=4, palace_min=6, snow_lead=0, align_wait=1, last_spend=90, prefer_dot_after_palace=True, finish_aware=True, strict_snow=True, terminal_align=True)
def estimated_completed_deer(events,end):
    """Interpolate pulse positions over the assumed channel duration.
    This is a cutoff estimate, not the game's actual hit event stream.
    """
    lastclone=-9999; total=0
    for t,a,k,_ in events:
        if a=='孤影化双': lastclone=t
        if a=='宫':
            dur=({3:18,5:29,9:54}.get(k,round(k*5.8)+1) if t-lastclone<128 else {3:23,5:37,9:69}.get(k,round(k*7.4)+1))
            total+=sum(t+(j*(dur-1)+k-1)//k<end for j in range(1,k+1))
    return total

V03 = {'clone_lead': 16, 'whale_q': 9, 'feather_high': 1, 'zhi_min': 8, 'palace_dot': True, 'phase2_window': 160, 'phase2_floor': 4, 'palace_min': 6, 'snow_lead': 0, 'align_wait': 0, 'last_spend': 110, 'prefer_dot_after_palace': True, 'finish_aware': True, 'strict_snow': True, 'terminal_align': True, 'hold_snow': True, 'snow_window': 176, 'snow_reserve_slack': -24, 'super_feather_cd': 118, 'wait_whale': 0, 'feather_cd': 150, 'extra_forecast': 90, 'clone_cd': 900}

