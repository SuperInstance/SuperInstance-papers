#!/usr/bin/env python3
"""Thor-revisit 02, Sim E: consensus message counts, equivocation safety,
confidence quorum, thermal throttling, partition safety (Paper 12).
Fresh seeded code, written against the CLAIMS.jsonl sentences only.
No legacy package code is used or imported.

Models (stylised, parameters stated here and in output):
- PBFT per decision: pre-prepare (n-1) + prepare n*(n-1) + commit n*(n-1).
- Hierarchical per decision: a fanout tree over n nodes has n-1 edges;
  proposal flows down, votes up, commit down: 3*(n-1). The paper's own
  T4 construction (O(n) per level, log n levels) is also reported as
  n*ceil(log2 n) so both readings are on the record.
- Equivocation: a Byzantine proposer sends value A to a random ~half of
  honest nodes and B to the rest; Byzantine nodes (count f) vote A to the
  A-group and B to the B-group. An honest node commits a value it tallies
  at >= quorum. Vote quorum = ceil(2n/3). Confidence quorum (paper):
  summed reported confidence for the value >= 2/3 of total capacity,
  capacity 1 per node; honest report U(0.6,1.0); Byzantine report either
  1.0 (inflated) or 0.2 (low), two arms.
- Thermal: shared processor capacity 1000 msg/round; honest generate
  100/round; spam generates 10000/round. Unregulated: proportional
  share. Regulated: low-confidence traffic admitted at 1/90 the rate
  (the paper's own 90x throttle figure); arms for spam confidence low
  (honest reading) vs inflated to honest levels.
- Partition: 50/50 split, tallies are local to each side; global quorum
  rule vs local-majority rule.
"""
import json, math, time
import numpy as np

def pbft_msgs(n): return (n-1) + 2*n*(n-1)
def hier_tree_msgs(n): return 3*(n-1)
def hier_paper_msgs(n): return n*math.ceil(math.log2(n))

def messages():
    out=[]
    for n in (64,256,1024,4096):
        out.append(dict(N=n, pbft=pbft_msgs(n), hier_tree=hier_tree_msgs(n),
                        hier_paper_bound=hier_paper_msgs(n),
                        ratio_pbft_over_tree=pbft_msgs(n)/hier_tree_msgs(n),
                        ratio_pbft_over_paper=pbft_msgs(n)/hier_paper_msgs(n),
                        hier_paper_per_nlogn=hier_paper_msgs(n)/(n*math.log2(n))))
    return out

def equivocation(N=1024, trials=120, seed=1201):
    rng=np.random.default_rng(seed)
    rows=[]
    for frac in (0.0,0.10,0.20,0.30,0.33,0.40,0.50):
        f=int(round(frac*N)); h=N-f; q=math.ceil(2*N/3)
        for conf_arm in ("vote_only","conf_inflated","conf_low"):
            split=0; any_commit=0; false_commit=0
            for _ in range(trials):
                # honest split by proposer targeting (binomial around half);
                # f=0 means an honest proposer: no split, all honest vote A
                ha=h if f==0 else int(rng.binomial(h,0.5)); hb=h-ha
                # per-group tallies: group A sees honest A votes + all f byz A votes
                tA_votes=ha+f; tB_votes=hb+f
                hc_a=rng.uniform(0.6,1.0,ha).sum() if ha else 0.0
                hc_b=rng.uniform(0.6,1.0,hb).sum() if hb else 0.0
                bc = 1.0 if conf_arm=="conf_inflated" else 0.2
                tA_conf=hc_a+f*bc; tB_conf=hc_b+f*bc
                total_conf=hc_a+hc_b+f*bc  # capacity as reported sum proxy; paper uses capacity C=n nominal
                # paper: confidence quorum is 2C/3 with C = total capacity = N (1 per node nominal)
                if conf_arm=="vote_only":
                    cA=tA_votes>=q; cB=tB_votes>=q
                else:
                    cA=(tA_votes>=q) and (tA_conf>=2*N/3); cB=(tB_votes>=q) and (tB_conf>=2*N/3)
                if cA and cB: split+=1
                if cA or cB: any_commit+=1
                # false commit: a value with zero honest votes reaching quorum (byz only)
                if f>=q: false_commit+=1
            rows.append(dict(N=N,f_frac=frac,arm=conf_arm,trials=trials,
                             split_rate=split/trials, any_commit_rate=any_commit/trials,
                             false_commit_rate=false_commit/trials))
    return rows

def thermal(rounds=200, seed=1202):
    rng=np.random.default_rng(seed)
    cap=1000; honest_gen=100; spam_gen=10000
    out={}
    for arm,admit_spam in (("unregulated",1.0),("regulated_spam_lowconf",1/90),("regulated_spam_inflated",1.0)):
        honest_delivered=[]
        for _ in range(rounds):
            spam_eff=spam_gen*admit_spam
            total=honest_gen+spam_eff
            processed_honest=honest_gen*min(1.0, cap/total) if total>cap else honest_gen
            # proportional share when oversubscribed
            if total>cap: processed_honest=cap*honest_gen/total
            honest_delivered.append(processed_honest/honest_gen)
        out[arm]=dict(honest_delivery_rate=float(np.mean(honest_delivered)),
                      spam_admitted_rate=float(admit_spam))
    return out

def partition(N=1024, trials=120, seed=1203):
    rng=np.random.default_rng(seed)
    rows=[]
    for rule in ("global_quorum","local_majority"):
        split=0; commits=0
        for _ in range(trials):
            side=N//2
            q=math.ceil(2*N/3) if rule=="global_quorum" else side//2+1
            # each side tallies only its own side's votes for its own value
            cA=side>=q; cB=side>=q
            if cA and cB: split+=1
            if cA or cB: commits+=1
        rows.append(dict(N=N,rule=rule,trials=trials,split_rate=split/trials,commit_rate=commits/trials))
    return rows

def gossip_convergence(seed=1204):
    rows=[]
    for N in (64,256,1024,4096):
        for target in (0.99,1.0):
            rounds_list=[]
            for trial in range(30):
                rng=np.random.default_rng(seed+trial*17+N)
                informed=np.zeros(N,dtype=bool); informed[rng.integers(N)]=True
                r=0
                while informed.mean()<target and r<10000:
                    src=np.flatnonzero(informed)
                    dst=rng.integers(0,N,size=len(src))
                    informed[dst]=True; r+=1
                rounds_list.append(r)
            rows.append(dict(N=N,target=target,median_rounds=float(np.median(rounds_list)),
                             p90_rounds=float(np.percentile(rounds_list,90)),
                             rounds_over_log2n=float(np.median(rounds_list)/math.log2(N)),
                             rounds_over_log2n_sq=float(np.median(rounds_list)/(math.log2(N)**2))))
    return rows

def origin_chain(trials=2000, links=20, seed=1205):
    import hashlib, hmac as hmac_mod
    rng=np.random.default_rng(seed)
    key=b"thor-revisit-test-key-not-a-secret"
    def make_chain(rng):
        chain=[]; prev=b"genesis"
        for i in range(links):
            payload=f"link{i}:{rng.integers(1<<30)}".encode()
            sig=hmac_mod.new(key, prev+payload, hashlib.sha256).digest()
            chain.append((payload,sig)); prev=sig
        return chain
    def verify(chain):
        prev=b"genesis"
        for payload,sig in chain:
            expect=hmac_mod.new(key, prev+payload, hashlib.sha256).digest()
            if not hmac_mod.compare_digest(expect,sig): return False
            prev=sig
        return True
    honest_ok=0; forged_detected=0
    for _ in range(trials):
        c=make_chain(rng)
        if verify(c): honest_ok+=1
        c2=list(c); j=int(rng.integers(links)); p,s=c2[j]
        c2[j]=(p+b"-forged",s)
        if not verify(c2): forged_detected+=1
    return dict(trials=trials,links=links,honest_accept_rate=honest_ok/trials,
                forgery_detection_rate=forged_detected/trials)

if __name__=="__main__":
    t0=time.time()
    res=dict(sim="E_consensus_p12", seed_base=1200,
             messages=messages(),
             origin_chain=origin_chain(),
             equivocation=equivocation(),
             equivocation_N256=equivocation(N=256,trials=120,seed=1256),
             thermal=thermal(),
             partition=partition(),
             gossip=gossip_convergence(),
             wall_s=time.time()-t0)
    print(json.dumps(res,indent=1))
