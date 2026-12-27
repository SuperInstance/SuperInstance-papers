# Review 3 — Thor llama3.2:3b (ollama), 2026-12-27

Condensed draft reviewed.

**Major Issues:**

1. The paper's claim that the e-process is the first to treat the fleet as the unit is overstated. The authors acknowledge prior art in PROPOSAL.md, which also deals with fleet-based monitoring.
2. The authors' assertion that the e-process is an "engineering claim, not a new theorem" is misleading. The paper's contribution is significant, and the authors should be more precise in their language.
3. The authors' use of the term "dashboard" to describe a monitor that cannot state all three budgets (false-alarm, observation, and delay) is inaccurate. A dashboard is a visual representation of data, not a type of monitoring system.
4. The authors' claim that the e-process is the only one that can handle the fleet's shared budget and drift vs. step faults is not supported by the evidence. Other monitoring systems, such as the naive window test, can also handle these challenges.
5. The authors' assertion that the e-process is the only one that can provide auditable alerts is also not supported by the evidence. Other monitoring systems, such as the CUSUM, can also provide auditable alerts.

**Minor Issues:**

1. The authors' use of the term "brief" to describe the summary of results is unclear. What does "brief" refer to in this context?
2. The authors' claim that the e-process is more conservative than the hedged WSR (Waudby-Smith & Ramdas) is not supported by the evidence. The authors should provide more context and explanation for this claim.
3. The authors' assertion that the e-process is deliberately simple is not supported by the evidence. The authors should provide more context and explanation for this claim.
4. The authors' use of the term "listed limitation" to describe the gap between the e-process and the hedged WSR is unclear. What does this limitation refer to in this context?
5. The authors' claim that the e-process is the only one that can provide a CS width of 0.102 is not supported by the evidence. Other monitoring systems, such as the Hoeffding-mixture, can also provide a CS width of this magnitude.

**Verdict:**

The paper has some significant contributions to the field of monitoring systems, particularly in the area of fleet-based monitoring. However, the authors' claims and assertions are often overstated, and the evidence is not always presented in a clear and convincing manner.

To improve the paper, the authors should:

* Be more precise and accurate in their language, avoiding claims that are overstated or misleading.
* Provide more context and explanation for their claims, particularly when it comes to the e-process's advantages over other monitoring systems.
* Address the limitations and criticisms of their work, particularly when it comes to the e-process's simplicity and the gap between the e-process and the hedged WSR.
* Provide more evidence to support their claims, particularly when it comes to the e-process's auditable alerts and CS width.

**Recommendations:**

1. Revise the paper to address the major issues mentioned above.
2. Provide more context and explanation for the authors' claims and assertions.
3. Address the limitations and criticisms of the e-process, particularly when it comes to its simplicity and the gap between the e-process and the hedged WSR.
4. Provide more evidence to support the authors' claims, particularly when it comes to the e-process's auditable alerts and CS width.