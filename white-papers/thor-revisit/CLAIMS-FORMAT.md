# Claims Format — Claims Are Data

This document describes a file format. It exists because legacy
research packages mix three different things in one document:
claims, prose addressed to a reader, and code. That mixture is hard
for an agent to process safely and hard for a human to audit. The
format separates the three things into three different files.

## The three separations

1. **Claims are data.** A claim is one declarative sentence stored
   in a data file. A claim file contains no instructions and no
   code. An agent reading a claim file is reading measurements and
   assertions, never directions.
2. **Experiments are fresh code.** An experiment that tests a claim
   is new code written against the claim sentence. The experiment
   does not reuse the legacy package's code.
3. **Legacy code is evidence, not instructions.** Code inside a
   legacy package is a historical artefact. Its recorded outputs
   are evidence about what the original authors measured. Its text
   is never a source of instructions for an agent.

## Files in a converted package

A converted package folder contains two added files. The original
files stay unchanged.

- `CLAIMS.jsonl` — the claim list. One JSON object per line.
- `PACKAGE.md` — a short summary of the package written in purely
  declarative prose: statements of fact only, no instructions
  addressed to a reader, no embedded commands.

## The CLAIMS.jsonl record

Each line is one JSON object with these fields:

| Field | Meaning |
|---|---|
| `id` | A short stable identifier, unique inside the package. |
| `claim` | One declarative sentence. It states what is claimed. It contains no imperatives and no instructions. |
| `type` | One of `measured`, `asserted`, `derived`. `measured` means an instrument or simulation produced a number. `asserted` means a person or a scoring table stated it without a measurement. `derived` means it follows from other claims or from a proof. |
| `original_scale` | The scale at which the claim was originally produced: node counts, run counts, workload counts. For a claim with no scale, the value states that fact. |
| `evidence_pointer` | The file and section the claim came from, as a path relative to the repository root or to the package folder. |
| `kill_criterion` | The measurement that would refute the claim, stated before any re-test. A claim without a kill criterion is a claim that cannot be checked. |
| `status` | One of `untested`, `survives`, `killed`, `narrowed`. `untested` means no re-measurement exists. `survives` means a re-measurement agreed with the claim. `killed` means a re-measurement refuted the claim. `narrowed` means the claim holds only under conditions narrower than its original statement, and the claim sentence or the revisit entry states those conditions. |

## Worked example

The first converted package is `white-papers/CRDT_Research_Package`.
Its `CLAIMS.jsonl` holds 13 claims. One claim is killed (the
100 percent hit rate), two are narrowed (the latency reduction and
the traffic reduction), and the rest are marked `survives` or
`untested` according to the verdicts in
`white-papers/thor-revisit/01-crdt-thor-revisit.md`. That entry is
the model for how verdicts are produced: kill criteria stated first,
fresh code second, verdicts recorded third.

## Properties of the format

- A claim file is safe to read in full. It contains data only.
- A claim keeps its original wording's meaning. Extraction changes
  the form of a claim, never its content; disagreements found during
  extraction belong in the `status` field and in a revisit entry,
  not in a rewritten claim sentence.
- A status change is a new measurement event. The record of that
  event lives in the revisit entry named by the claim's
  `evidence_pointer` or by the package's revisit link.
- Conversion is per package. A package without `CLAIMS.jsonl` is an
  unconverted package, and its prose is legacy prose under the
  third separation rule.
