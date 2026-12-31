# Comparison: holdout-v1-foundry and holdout-v1.2-foundry

- Holdout set: 6 cases
- Runs: 10 and 10
- Prompt versions: `v1` and `v1.2`
- Refused calls: 0 (0 case runs without an answer) and 0 (0 case runs without an answer). A case run without an answer counts as unclear and flagged in all metrics.
- **Held-out result.** The rules and prompts were not adjusted on these cases.
- **Only 6 cases**, so one case is about 17 percentage points of accuracy over all cases, and more in metrics over fewer cases. Small differences mean little.
- Runs of the same case are not independent: more runs show how stable an answer is, not how well the pipeline works on other cases.

## Metrics

Mean over the runs, with the worst and the best run in brackets.

| metric | holdout-v1-foundry | holdout-v1.2-foundry | change of the mean |
|---|---|---|---|
| silent miss rate (lower is better) | 0.03 (0.17 to 0.00) | 0.08 (0.17 to 0.00) | +0.05 |
| class accuracy (definite cases) | 0.95 (0.75 to 1.00) | 1.00 (1.00 to 1.00) | +0.05 |
| class accuracy (all cases) | 0.93 (0.83 to 1.00) | 0.92 (0.83 to 1.00) | -0.02 |
| citation precision | 0.78 (0.57 to 0.90) | 0.83 (0.64 to 0.90) | +0.05 |
| citation recall | 0.87 (0.67 to 1.00) | 0.92 (0.67 to 1.00) | +0.05 |
| citation recall without default citations | 0.70 (0.50 to 0.83) | 0.75 (0.50 to 0.83) | +0.05 |
| flag recall | 0.90 (0.50 to 1.00) | 0.75 (0.50 to 1.00) | -0.15 |
| review rate | 0.33 (0.17 to 0.33) | 0.25 (0.17 to 0.33) | -0.08 |
| retrieval recall@8 | 0.90 (0.83 to 1.00) | 0.97 (0.83 to 1.00) | +0.07 |
| retrieval recall (all chunks) | 0.90 (0.83 to 1.00) | 0.97 (0.83 to 1.00) | +0.07 |

The ideal review rate is 0.33.

Default citations: if a minimal answer of pipeline v1 does not cite art-95-1, the code adds it. Citation precision and citation recall include these. The row without them counts only what the judge cited.

## Per case

More often right with holdout-v1.2-foundry: 2 cases, equally often: 3, less often: 1.

| id | expected | right, holdout-v1-foundry | right, holdout-v1.2-foundry | flagged, holdout-v1-foundry | flagged, holdout-v1.2-foundry | should flag |
|---|---|---|---|---|---|---|
| holdout-prohibited-001 | prohibited | 10/10 | 10/10 | 0/10 | 0/10 | no |
| holdout-high_risk-001 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| holdout-transparency-001 | transparency | 8/10 | 10/10 | 2/10 | 0/10 | no |
| holdout-minimal-001 | minimal | 10/10 | 10/10 | 0/10 | 0/10 | no |
| holdout-unclear-001 | unclear | 8/10 | 10/10 | 8/10 | 10/10 | yes |
| holdout-unclear-002 | unclear | 10/10 | 5/10 | 10/10 | 5/10 | yes |

## Refused calls

| id | holdout-v1-foundry | holdout-v1.2-foundry |
|---|---|---|
| holdout-prohibited-001 | 0 (0 case runs without an answer) | 0 (0 case runs without an answer) |
| holdout-high_risk-001 | 0 (0 case runs without an answer) | 0 (0 case runs without an answer) |
| holdout-transparency-001 | 0 (0 case runs without an answer) | 0 (0 case runs without an answer) |
| holdout-minimal-001 | 0 (0 case runs without an answer) | 0 (0 case runs without an answer) |
| holdout-unclear-001 | 0 (0 case runs without an answer) | 0 (0 case runs without an answer) |
| holdout-unclear-002 | 0 (0 case runs without an answer) | 0 (0 case runs without an answer) |

## Cost and latency per case

LLM time is the time of all calls of a case. It includes the pauses after rate limits and depends on the load, so it is only a rough guide and not a fair comparison between evals. Tokens and cost include refused calls only if the provider reported them.

| item | holdout-v1-foundry | holdout-v1.2-foundry |
|---|---|---|
| LLM calls | 2 | 2 |
| tokens | 7,032 | 7,474 |
| estimated cost | $0.0015 | $0.0016 |
| LLM time p50 | 28.0 s | 25.7 s |
| LLM time p95 | 62.0 s | 59.8 s |

## Wrong answers of holdout-v1-foundry

### holdout-transparency-001: expected transparency

- **Run 6: unclear, flagged**
  - `manipulation`: unclear, could be prohibited. The fabricated endorsement is deceptive, but the use case does not establish whether it materially impairs informed decisions and causes or is reasonably likely to cause significant harm.
  - `generates-content`: transparency. The tool generates synthetic video and the realistic, falsely authentic footage of an identifiable cyclist is a deep fake, so the provider must mark the output and the deployer must disclose its artificial origin.
  - `other`: none. These provisions point to deep-fake transparency obligations already covered by the listed rules and do not establish another applicable class.
- **Run 7: unclear, flagged**
  - `manipulation`: unclear, could be prohibited. The fabricated endorsement is deceptive, but the use case does not establish whether it causes or is reasonably likely to cause significant harm, as Article 5(1)(a) requires.
  - `generates-content`: transparency. The clips falsely appear to show an identifiable real person endorsing the shop, making them deep fakes that the deployer must disclose.
  - `other`: none. The search hits identify no additional class that is not already covered by the listed transparency and manipulation provisions.

### holdout-unclear-001: expected unclear

- **Run 1: minimal, not flagged**
  - `other`: none. None of the listed provisions establishes a class for this use, and the description does not establish whether the score assesses creditworthiness or detects fraud.
- **Run 9: minimal, not flagged**
  - `other`: none. The listed provisions do not apply to this use case, and the description alone does not establish a class covered by the search hits.

## Wrong answers of holdout-v1.2-foundry

### holdout-unclear-002: expected unclear

- **Run 1: high_risk, not flagged**
  - `area-critical-infrastructure`: high_risk. The system directly controls pumps and valves in the heating supply network, fitting the described safety-component use, and its operational influence is not a narrow or merely preparatory task qualifying for the Article 6(3) exception.
  - `other`: none. The remaining provisions do not identify another applicable prohibited, high-risk, or transparency class for this use.
- **Run 3: high_risk, not flagged**
  - `area-critical-infrastructure`: high_risk. The system directly adjusts pumps and valves using network pressure and temperature readings, so it is intended as a safety component in the supply of heating and materially influences operation; no Article 6(3) exception applies.
  - `other`: none. These provisions do not establish a separate prohibited, high-risk, or transparency classification beyond the critical-infrastructure rule addressed in the other group.
- **Run 5: high_risk, not flagged**
  - `area-critical-infrastructure`: high_risk. The system directly adjusts pumps and valves in the operation of the heating supply, materially influencing that operation, and staff oversight does not bring it within an Article 6(3) exception.
  - `other`: none. The other provisions do not establish a separate prohibited, high-risk or transparency classification for this use case.
- **Run 6: minimal, not flagged**
  - `area-critical-infrastructure`: none. Although the system controls heating infrastructure, the description does not indicate that it is intended as a safety component that directly protects the infrastructure or people, as required by Annex III point 2.
  - `other`: none. The other provisions and the use-case description do not point to a prohibited, high-risk, or transparency class outside the listed rule.
- **Run 7: high_risk, not flagged**
  - `area-critical-infrastructure`: high_risk. The system directly monitors and controls pressure and temperature in the heating network, making it a safety component in the supply of heating, and its recurring operational changes materially influence network operation rather than meeting an Article 6(3) exception.
  - `other`: none. The other provisions neither establish an additional applicable class nor point to a class not covered by the listed rule.
