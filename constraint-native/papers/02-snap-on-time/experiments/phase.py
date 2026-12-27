#!/usr/bin/env python3
"""Review-driven (round 1) phase diagram: dwell x amplitude, snap vs fixed,
plus random-sampling baseline. 15 seeds/cell, paired."""
import json, random, statistics
import sim

def bursty(rng, dwell_mean, amp):
    x=[0.0]*sim.T; jumps=[]; level=rng.gauss(0,amp); t=0
    while t<sim.T:
        dwell=max(5,int(rng.expovariate(1/dwell_mean)))
        for i in range(t,min(sim.T,t+dwell)): x[i]=level
        t+=dwell
        if t<sim.T:
            new=rng.gauss(0,amp); jumps.append((t,abs(new-level))); level=new
    return x,jumps

def random_run(x, rng):
    # random sampling baseline: N uniform random action times
    times=sorted(rng.sample(range(sim.T), sim.N)); xhat=x[0]; se=0.0; ti=0
    for t in range(sim.T):
        while ti<len(times) and times[ti]<=t: xhat=x[times[ti]]; ti+=1
        se+=(x[t]-xhat)**2
    return se/sim.T

out={"phase":{},"random_baseline":{}}
for dwell in (50,100,200,400,800):
    for amp in (0.5,1.0,2.0):
        ratios=[]; 
        for seed in range(15):
            x,j=bursty(random.Random(1000+seed),dwell,amp)
            f=sim.run(x,j,"fixed",random.Random(5000+seed))["mse"]
            s=sim.run(x,j,"snap_level",random.Random(5000+seed))["mse"]
            ratios.append(s/f)
        out["phase"][f"dwell{dwell}_amp{amp}"]=round(statistics.mean(ratios),3)
        print(f"dwell={dwell} amp={amp}: snap/fixed MSE ratio {statistics.mean(ratios):.3f}")
for regime in ("bursty","uniform","smooth"):
    vals=[]
    for seed in range(15):
        x,j=sim.signal(regime,random.Random(1000+seed))
        vals.append(random_run(x,random.Random(7000+seed)))
    out["random_baseline"][regime]=round(statistics.mean(vals),4)
    print(f"random {regime}: MSE {statistics.mean(vals):.4f}")
json.dump(out,open("phase.json","w"),indent=1)
