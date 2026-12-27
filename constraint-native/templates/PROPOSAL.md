# Proposal template — fill every section before running experiments

## Question
One paragraph. What is unknown, and why does it matter?

## Prior art
Cited, with what each source does and does not establish. Negative space:
what question is nobody asking that this paper asks?

## Hypothesis
Falsifiable, quantitative where possible. State the predicted direction
and rough magnitude before measuring.

## Experiment design
- System / simulation / dataset, and why it is a fair test.
- Baselines, including the strongest boring alternative.
- Metrics, budgets held equal (compute, bytes, samples, wall time).
- Seeds and repetitions; variance reported, not hidden.
- Ablations: which component carries the effect?

## Falsification criteria
What result would make us abandon or narrow the claim? Stated in advance.

## Artefacts
Crates (name + registry version), experiment package path, checksum,
one-command rerun, expected runtime and hardware.

## Risks / limitations known in advance
Synthetic vs real, scale, distribution shift, where it should lose.

## Review log
Round, reviewer (model/seat), date, verdict, link to comments + response.
Minimum three rounds, different models.
