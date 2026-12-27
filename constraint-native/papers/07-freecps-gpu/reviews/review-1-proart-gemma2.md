## Adversarial Review: Ensemble H

**FATAL:**

* **Overstated Claims:** The paper claims that "no Haar QR needed for spectral observables" simply because the spectral moments are in a "distribution" similar to D+GUE. This is a non-sequitur.  Without explicitly proving this relationship, the claim is overly broad and lacks substantiation.
* **Unclear Definitions:**  The paper relies on terms like "GUE genus expansion starts 1/N^2" and "prior invariant 'bias ~ 1/N, ratios->2' is mis-specified".  It is crucial to define these terms clearly and explain their implications to ensure the claims' validity.
* **Misleading Comparisons:**  While the paper mentions "bias ~ 1/N, ratios->2" being mis-specified, it fails to clarify the specific nature of this mis-specification and why a "prior invariant" approach is incorrect.  
* **Unclear Wick Enumeration:**  "Exact Wick enumeration" is claimed, yet the paper lacks the actual enumeration for all moments.  Without concrete examples, the claim lacks validity.  
* **Incomplete SNR Calculation:**  The paper claims "SNR1 needs ~3.5M trials" for a bias ~ 1/N.  Without explicit derivation, this claim cannot be taken seriously.  

**WEAK:**

* **Limited Spectral Moment Comparison:**  The paper claims that "spectral moments of H equal in distribution to D+GUE," but this is based on limited comparison.  Further evidence is needed for a stronger claim. 
* **Overly Optimistic Speedup Claims:**  The paper states "GPU complex128 full vs reduced: RTX4050 speedups 3.73x/3.13x/2.48x," but these are based on limited samples.  Larger-scale testing and benchmarking are needed.  
* **GUE Scaling Assumptions:**  The paper assumes GUE scaling for the spectral moments, but this assumes a specific model of the GUE, and not a general one. 

**MISSING:**

* **Detailed Wick Enumeration:**  The paper mentions "E[m2]=a^2+w (bias 0), E[m4]=a^4+4a^2 w+2w^2+w^2/N^2," but it is unclear how this was derived.  A full derivation of the Wick enumeration is crucial for a robust analysis.
* **Simulation Statistics:**  The paper claims "N=8,T=60k mean m6 30.431 vs exact 30.391," but the paper doesn't mention the standard deviation of these simulations.  This is crucial to understand the statistical significance of the findings.
* **SNR Calculation Method:**  The paper claims "SNR1 needs ~3.5M trials," but it is unclear how the SNR calculation was performed.  A detailed description of the calculation method is needed for a fair analysis. 

**VERDICT:**

**Reject** 

The claims in
