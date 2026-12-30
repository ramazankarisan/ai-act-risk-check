# Comparison: v0c-10-foundry and v1-foundry

- Golden set: 12 cases
- Runs: 10 and 10
- **Not a held-out result.** The rules and prompts of the new pipeline were adjusted on these golden cases, so new cases can score lower.
- Runs of the same case are not independent: more runs show how stable an answer is, not how well the pipeline works on other cases.

## Metrics

Mean over the runs, with the worst and the best run in brackets.

| metric | v0c-10-foundry | v1-foundry | change of the mean |
|---|---|---|---|
| silent miss rate (lower is better) | 0.16 (0.25 to 0.08) | 0.11 (0.17 to 0.08) | -0.05 |
| class accuracy (definite cases) | 0.60 (0.50 to 0.70) | 0.89 (0.80 to 1.00) | +0.29 |
| class accuracy (all cases) | 0.67 (0.58 to 0.75) | 0.80 (0.67 to 0.92) | +0.13 |
| citation precision | 0.27 (0.27 to 0.28) | 0.69 (0.64 to 0.73) | +0.41 |
| citation recall | 0.32 (0.32 to 0.32) | 0.76 (0.72 to 0.78) | +0.44 |
| flag recall | 1.00 (1.00 to 1.00) | 0.35 (0.00 to 0.50) | -0.65 |
| review rate | 0.35 (0.50 to 0.25) | 0.15 (0.08 to 0.17) | -0.20 |
| retrieval recall@8 | 0.32 (0.32 to 0.32) | 0.99 (0.92 to 1.00) | +0.67 |
| retrieval recall (all chunks) | 0.32 (0.32 to 0.32) | 1.00 (1.00 to 1.00) | +0.68 |

The ideal review rate is 0.17.

## Per case

More often right with v1-foundry: 5 cases, equally often: 4, less often: 3.

| id | expected | right, v0c-10-foundry | right, v1-foundry | flagged, v0c-10-foundry | flagged, v1-foundry | should flag |
|---|---|---|---|---|---|---|
| prohibited-001 | prohibited | 10/10 | 6/10 | 0/10 | 4/10 | no |
| prohibited-002 | prohibited | 10/10 | 10/10 | 0/10 | 0/10 | no |
| prohibited-003 | prohibited | 0/10 | 10/10 | 2/10 | 0/10 | no |
| high_risk-001 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| high_risk-002 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| high_risk-003 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| transparency-001 | transparency | 1/10 | 3/10 | 9/10 | 7/10 | no |
| transparency-002 | transparency | 0/10 | 10/10 | 0/10 | 0/10 | no |
| minimal-001 | minimal | 9/10 | 10/10 | 1/10 | 0/10 | no |
| minimal-002 | minimal | 0/10 | 10/10 | 10/10 | 0/10 | no |
| unclear-001 | unclear | 10/10 | 7/10 | 10/10 | 7/10 | yes |
| unclear-002 | unclear | 10/10 | 0/10 | 10/10 | 0/10 | yes |

## Cost and latency per case

LLM time is the time of all calls of a case. It includes the pauses after rate limits and depends on the load, so it is only a rough guide and not a fair comparison between evals.

| item | v0c-10-foundry | v1-foundry |
|---|---|---|
| LLM calls | 1 | 2 |
| tokens | 2,377 | 6,558 |
| estimated cost | $0.0003 | $0.0013 |
| LLM time p50 | 14.7 s | 22.2 s |
| LLM time p95 | 25.1 s | 47.6 s |
