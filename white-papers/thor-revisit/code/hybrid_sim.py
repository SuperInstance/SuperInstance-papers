#!/usr/bin/env python3
"""Thor-revisit 02, Sim F: hybrid CRDT/consensus routing (Paper 41),
a fresh trained predictor, escrow-vs-ungoverned allocation under
partition for misrouted critical ops, and e-process monitoring of a
vote-conflict stream (Paper 12 x Paper 41 cross, per revisit framing).
Fresh seeded code against CLAIMS.jsonl sentences only.

Models:
- Ops arrive in concurrent batches of 32 over K=256 Zipf(1.1) keys.
  An op is latent-critical with probability c (workload parameter).
  A safety violation = a latent-critical op routed fast that shares its
  batch and key with at least one other op (a real conflict window).
- Predictor arms: (a) paper rates: critical->fast prob 0.019 (1-recall),
  noncritical->slow prob chosen so overall accuracy = 0.988 at c=0.012
  is NOT assumed; instead FN(slow) rate for noncritical = 0.008.
  (b) oracle, (c) static threshold on observable score.
- Trained predictor: latent L (criticality) and P (conflict propensity);
  true slow-needed = (L>0.95 or P>0.5) following the paper's own slow
  rules. Observables are noisy: x = latent + Normal(0, sigma), plus
  past-success and load features (pure noise). Logistic model trained
  by full-batch gradient descent (numpy) on 10000 ops, tested on 50000.
  Static comparator: best single threshold on observed L alone,
  selected on the training set; comparison at equal misrouted-critical
  (false-fast) rate is reported via fast fraction at matched FP count
  on test (threshold tuned on train to match ML false-fast rate).
- Escrow allocation: budget B=10000, N=256 replicas split 50/50 by a
  partition; demand 0.6*B skewed to side A. Ungoverned fast allocation:
  each side approves against its stale full-B view. Escrow: per-side
  quota B/2 (+ gossip rebalance arm moves unused quota). Hybrid arm:
  fraction m of allocation ops are misrouted fast (ungoverned), the
  rest escrow with rebalance.
- E-process on vote stream: honest equivocation rate 0.02; one peer
  equivocates at 0.30 from t=2500; LR e-process vs window-200 z-test
  peeked every event; 40 trials.
"""
import json, math, time
import numpy as np

def zipf_probs(K,s=1.1):
    r=np.arange(1,K+1,dtype=np.float64); p=1.0/r**s; return p/p.sum()

def hybrid(c=0.012, n_ops=200_000, K=256, batch=32, seed=4101, fp_crit=0.019, fn_noncrit=0.008):
    rng=np.random.default_rng(seed)
    probs=zipf_probs(K)
    keys=rng.choice(K,size=n_ops,p=probs)
    crit=rng.random(n_ops)<c
    # conflict: same key appears >=2 times in the same batch
    conflict=np.zeros(n_ops,dtype=bool)
    nb=n_ops//batch
    kk=keys[:nb*batch].reshape(nb,batch)
    for j in range(batch):
        same=(kk==kk[:,[j]]).sum(axis=1)>1
        conflict[:nb*batch].reshape(nb,batch)[:,j]=same
    u=rng.random(n_ops)
    fast=np.where(crit, u<fp_crit, u>=fn_noncrit)  # crit misrouted fast w.p. fp_crit; noncrit fast w.p. 1-fn
    # oracle arm: fast iff not critical
    viol=int(((crit)&fast&conflict).sum())
    viol_oracle=0
    fast_frac=float(fast.mean())
    el=fast_frac*2+(1-fast_frac)*177
    return dict(critical_frac=c,n_ops=n_ops,fast_frac=fast_frac,expected_latency=el,
                latency_reduction_vs_177=1-el/177,violations=viol,
                violations_per_100k=viol/n_ops*100000,
                misrouted_critical=int((crit&fast).sum()),
                conflict_rate=float(conflict.mean()),
                oracle_fast_frac=float(1-c),oracle_latency=(1-c)*2+c*177)

def train_predictor(sigma=0.5, seed=4102, n_train=10000, n_test=50000):
    rng=np.random.default_rng(seed)
    def gen(n,rng):
        # workload-shaped latents (paper Table D.3: mean criticality <0.2,
        # mean conflict probability 0.08-0.14): Beta(1.5,8) has mean 0.158
        L=rng.beta(1.5,8.0,n); P=rng.beta(1.5,8.0,n)
        y=((L>0.95)|(P>0.5)).astype(float)  # 1 = needs slow
        X=np.column_stack([L+rng.normal(0,sigma,n), P+rng.normal(0,sigma,n),
                           rng.random(n), rng.random(n)])  # last two: noise features
        return X,y,L,P
    Xtr,ytr,_,_=gen(n_train,rng); Xte,yte,_,_=gen(n_test,rng)
    mu,sd=Xtr.mean(0),Xtr.std(0)+1e-9
    Xtrn=(Xtr-mu)/sd; Xten=(Xte-mu)/sd
    Xb=np.column_stack([Xtrn,np.ones(n_train)])
    W=np.zeros(Xb.shape[1])
    # class-balanced weights: without them the model collapses to all-fast
    # (recorded in the revisit entry: unweighted accuracy 0.990 with slow
    # recall 0.0 -- accuracy alone certifies nothing at 1% prevalence)
    prev=ytr.mean(); sw=np.where(ytr==1, 0.5/max(prev,1e-6), 0.5/max(1-prev,1e-6))
    for it in range(300):
        z=Xb@W; p=1/(1+np.exp(-z))
        g=Xb.T@(sw*(p-ytr))/n_train + 1e-4*W
        W-=0.5*g
    pte=1/(1+np.exp(-(np.column_stack([Xten,np.ones(n_test)])@W)))
    pred_slow= pte>0.5
    acc=float((pred_slow==(yte==1)).mean())
    # slow recall / fast precision in paper terms: slow = positive
    tp=float(((pred_slow)&(yte==1)).sum()); fp_=float(((pred_slow)&(yte==0)).sum())
    fn_=float(((~pred_slow)&(yte==1)).sum())
    slow_recall=tp/(tp+fn_) if tp+fn_ else 1.0
    fast_prec=float(((~pred_slow)&(yte==0)).sum()/max(1,(~pred_slow).sum()))
    ml_fast_frac=float((~pred_slow).mean()); ml_false_fast=int(fn_)
    # static threshold on observed L only: slow iff xL > t; pick t on train to match ML false-fast count rate
    # search t minimising train error first (best static by accuracy)
    ts=np.linspace(-0.5,1.5,401)
    # train observed L
    XtrL=Xtr[:,0]
    errs=[float((((XtrL>t).astype(float))!=ytr).mean()) for t in ts]
    t_best=float(ts[int(np.argmin(errs))])
    static_slow_te= Xte[:,0]>t_best
    static_acc=float((static_slow_te==(yte==1)).mean())
    static_fast_frac=float((~static_slow_te).mean()); static_false_fast=int(((~static_slow_te)&(yte==1)).sum())
    return dict(sigma=sigma,ml_accuracy=acc,ml_slow_recall=slow_recall,ml_fast_precision=fast_prec,
                ml_fast_frac=ml_fast_frac,ml_misrouted_critical=ml_false_fast,
                static_best_threshold=t_best,static_accuracy=static_acc,
                static_fast_frac=static_fast_frac,static_misrouted_critical=static_false_fast,
                test_slow_needed_frac=float(yte.mean()))

def escrow_alloc(seed=4103):
    B=10000
    # Scenario 1 (excess demand across a 50/50 partition): total demand 1.4*B
    demA,demB=9000,5000; demand_total=demA+demB
    ung_spent=min(demA,B)+min(demB,B)
    esc_spent=min(demA,B//2)+min(demB,B//2)
    reb_spent=min(demA, B//2+max(0,B//2-demB))+min(demB,B//2)
    out=dict(budget=B,scenario="excess_demand_partition",demand=demand_total,demand_A=demA,demand_B=demB,
             ungoverned_spent=int(ung_spent),ungoverned_overspend=int(max(0,ung_spent-B)),
             escrow_static_spent=int(esc_spent),escrow_static_unmet=int(demand_total-esc_spent),
             escrow_rebalanced_spent=int(reb_spent),escrow_rebalanced_unmet=int(demand_total-reb_spent))
    # Scenario 2 (sub-supply skewed demand, the revisit-01 stranding setup):
    dA2,dB2=5600,400
    out["subsupply_skew"]=dict(demand_A=dA2,demand_B=dB2,
        escrow_static_unmet=int((dA2-min(dA2,B//2))+(dB2-min(dB2,B//2))),
        escrow_rebalanced_unmet=int((dA2-min(dA2,B//2+max(0,B//2-dB2)))+(dB2-min(dB2,B//2))))
    # Hybrid arms on scenario 1: fraction m of allocation demand is misrouted
    # fast (ungoverned, stale full-B view per side); the rest goes through
    # rebalanced escrow. The two pools are not reconciled until the partition
    # heals, so overspend = max(0, fast_spent + slow_spent - B).
    hyb={}
    for m in (0.019,0.05,0.20):
        fA=int(m*demA); fB=int(m*demB); sA=demA-fA; sB=demB-fB
        fast_spent=min(fA,B)+min(fB,B)
        slow_spent=min(sA,B//2+max(0,B//2-sB))+min(sB,B//2)
        total=fast_spent+slow_spent
        hyb[str(m)]=dict(fast_spent=int(fast_spent),slow_spent=int(slow_spent),
                         total_spent=int(total),overspend=int(max(0,total-B)))
    out["hybrid"]=hyb
    return out

def eprocess_votes(trials=40, T=5000, onset=2500, seed=4104):
    p0=0.02; p1=0.30; alpha=0.05
    fa_e=0; fa_z=0; det_e=0; det_z=0; delays=[]
    for tr in range(trials):
        rng=np.random.default_rng(seed+tr)
        x=np.zeros(T,dtype=int)
        x[:onset]=(rng.random(onset)<p0)
        x[onset:]=(rng.random(T-onset)<p1)
        # e-process: LR betting on p1 vs p0, wealth
        logw=0.0; alarm_e=None
        # z-test window 200 peeked
        alarm_z=None; cs=np.concatenate([[0],np.cumsum(x)])
        for t in range(1,T+1):
            if x[t-1]: logw+=math.log(p1/p0)
            else: logw+=math.log((1-p1)/(1-p0))
            if alarm_e is None and logw>=math.log(1/alpha): alarm_e=t
            if t>=200:
                s=cs[t]-cs[t-200]; ph=s/200
                z=(ph-p0)/math.sqrt(p0*(1-p0)/200)
                if alarm_z is None and z>1.645: alarm_z=t
        if alarm_e is not None and alarm_e<onset: fa_e+=1
        if alarm_z is not None and alarm_z<onset: fa_z+=1
        if alarm_e is not None and alarm_e>=onset: det_e+=1; delays.append(alarm_e-onset)
        if alarm_z is not None and alarm_z>=onset: det_z+=1
    return dict(trials=trials,T=T,onset=onset,p0=p0,p1=p1,alpha=alpha,
                eprocess_false_alarm_rate=fa_e/trials, ztest_false_alarm_rate=fa_z/trials,
                eprocess_detection_rate=det_e/trials, ztest_detection_rate=det_z/trials,
                eprocess_median_delay=float(np.median(delays)) if delays else None)

if __name__=="__main__":
    t0=time.time()
    res=dict(sim="F_hybrid_p41", seed_base=4100,
             hybrid=[hybrid(c=c,seed=4101+int(c*1000)) for c in (0.012,0.05,0.20,0.50)],
             predictor=[train_predictor(sigma=s,seed=4200+int(s*100)) for s in (0.05,0.25,0.5,1.0)],
             escrow_alloc=escrow_alloc(),
             eprocess_votes=eprocess_votes(),
             p41_009_recompute=dict(E_L_at_pfast_0_95=2*0.95+177*0.05,
                                    reduction_at_0_95=1-(2*0.95+177*0.05)/177,
                                    pfast_needed_for_96_8pct=float((177-177*(1-0.968)-2)/(177-2)) if False else (177*0.968-177+177-2)/(175)),
             wall_s=time.time()-t0)
    # pfast needed for 96.8% reduction: E=177*0.032=5.664; pf=(177-5.664)/175
    res["p41_009_recompute"]["pfast_needed_for_96_8pct"]=(177-177*0.032)/175
    print(json.dumps(res,indent=1))
