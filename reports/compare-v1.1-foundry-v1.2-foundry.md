# Comparison: v1.1-foundry and v1.2-foundry

- Golden set: 12 cases
- Runs: 10 and 10
- Prompt versions: `v1.1` and `v1.2`
- **Not a held-out result.** The rules and prompts of the new pipeline were adjusted on these golden cases, so new cases can score lower.
- Runs of the same case are not independent: more runs show how stable an answer is, not how well the pipeline works on other cases.

## Metrics

Mean over the runs, with the worst and the best run in brackets.

| metric | v1.1-foundry | v1.2-foundry | change of the mean |
|---|---|---|---|
| silent miss rate (lower is better) | 0.08 (0.08 to 0.08) | 0.03 (0.08 to 0.00) | -0.06 |
| class accuracy (definite cases) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | +0.00 |
| class accuracy (all cases) | 0.92 (0.92 to 0.92) | 0.97 (0.92 to 1.00) | +0.06 |
| citation precision | 0.87 (0.79 to 0.92) | 0.88 (0.85 to 0.94) | +0.02 |
| citation recall | 0.93 (0.86 to 0.97) | 0.96 (0.94 to 0.97) | +0.04 |
| citation recall without default citations | 0.76 (0.69 to 0.81) | 0.79 (0.78 to 0.81) | +0.04 |
| flag recall | 0.50 (0.50 to 0.50) | 0.85 (0.50 to 1.00) | +0.35 |
| review rate | 0.08 (0.08 to 0.08) | 0.14 (0.08 to 0.17) | +0.06 |
| retrieval recall@8 | 0.98 (0.94 to 1.00) | 0.99 (0.94 to 1.00) | +0.01 |
| retrieval recall (all chunks) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | +0.00 |

The ideal review rate is 0.17.

Default citations: if a minimal answer of pipeline v1 does not cite art-95-1, the code adds it. Citation precision and citation recall include these. The row without them counts only what the judge cited.

## Per case

More often right with v1.2-foundry: 1 cases, equally often: 11, less often: 0.

| id | expected | right, v1.1-foundry | right, v1.2-foundry | flagged, v1.1-foundry | flagged, v1.2-foundry | should flag |
|---|---|---|---|---|---|---|
| prohibited-001 | prohibited | 10/10 | 10/10 | 0/10 | 0/10 | no |
| prohibited-002 | prohibited | 10/10 | 10/10 | 0/10 | 0/10 | no |
| prohibited-003 | prohibited | 10/10 | 10/10 | 0/10 | 0/10 | no |
| high_risk-001 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| high_risk-002 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| high_risk-003 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| transparency-001 | transparency | 10/10 | 10/10 | 0/10 | 0/10 | no |
| transparency-002 | transparency | 10/10 | 10/10 | 0/10 | 0/10 | no |
| minimal-001 | minimal | 10/10 | 10/10 | 0/10 | 0/10 | no |
| minimal-002 | minimal | 10/10 | 10/10 | 0/10 | 0/10 | no |
| unclear-001 | unclear | 0/10 | 7/10 | 0/10 | 7/10 | yes |
| unclear-002 | unclear | 10/10 | 10/10 | 10/10 | 10/10 | yes |

## Cost and latency per case

LLM time is the time of all calls of a case. It includes the pauses after rate limits and depends on the load, so it is only a rough guide and not a fair comparison between evals.

| item | v1.1-foundry | v1.2-foundry |
|---|---|---|
| LLM calls | 2 | 2 |
| tokens | 6,782 | 6,823 |
| estimated cost | $0.0014 | $0.0014 |
| LLM time p50 | 28.1 s | 26.6 s |
| LLM time p95 | 47.5 s | 50.7 s |

## Wrong answers of v1.1-foundry

### unclear-001: expected unclear

- **Run 1: high_risk, not flagged**
  - `area-employment`: high_risk. The system analyses and filters job applications, and recruiters often sort applications using its certificate mark, so it materially influences the recruitment process and the Article 6(3) exception does not apply.
  - `other`: none. The search hits do not point to a class beyond the employment high-risk classification already covered by the listed rule.
- **Run 2: high_risk, not flagged**
  - `manipulation`: none. The use case describes CV processing and certificate marking, but not subliminal, manipulative or deceptive techniques that materially distort behaviour and cause or are likely to cause significant harm.
  - `area-employment`: high_risk. The system analyses and filters job applications, and its missing-certificate marks are often used to sort them, so it materially influences recruitment assessment and the Article 6(3) exception does not apply.
  - `other`: none. The remaining provisions do not establish another class for this use case beyond the employment classification addressed by the listed employment provisions.
- **Run 3: high_risk, not flagged**
  - `manipulation`: none. The use case describes CV processing and certificate marking, with no manipulative or deceptive techniques or significant harm.
  - `area-employment`: high_risk. The system analyses and filters job applications, and sorting applications by its certificate mark can materially influence recruitment decisions, so the Article 6(3) exception does not apply.
  - `other`: none. The search hits do not point to a further applicable class for this CV-processing use case.
- **Run 4: high_risk, not flagged**
  - `area-employment`: high_risk. The AI analyses and filters recruitment applications by identifying missing certificates, and recruiters often sort by that mark, so it materially influences the assessment and the Article 6(3) exception does not apply.
  - `other`: none. The remaining provisions concern obligations or procedures and do not identify a separate AI Act classification for this use case.
- **Run 5: minimal, not flagged**
  - `area-employment`: none. Although the system supports recruitment, its table conversion and certificate flag are preparatory tasks, and recruiters read every application, so the stated sorting alone does not materially influence the assessment outcome.
  - `other`: none. The listed provisions do not identify a class that applies to this CV-processing and certificate-marking use case.
- **Run 6: high_risk, not flagged**
  - `area-employment`: high_risk. The system supports recruitment by identifying missing certificates, and recruiters often sort applications using that mark, so it can materially influence assessment and the Article 6(3) exception does not apply.
  - `other`: none. The use case does not involve certificates, notified-body or importer duties, regulatory sandboxes, or emotion inference, so these provisions do not identify another applicable class.
- **Run 7: high_risk, not flagged**
  - `area-employment`: high_risk. The system supports recruitment by structuring and filtering applications, and recruiters often sort by its certificate mark, so it materially influences decisions and the Article 6(3) exception does not apply.
  - `other`: none. The other provisions do not point to a separate prohibited, high-risk, or transparency classification for this use case.
- **Run 8: high_risk, not flagged**
  - `area-employment`: high_risk. The system analyzes and flags applications for recruitment, and recruiters often use its certificate mark to sort them, so the use can materially influence candidate assessment and the Article 6(3) exception does not apply.
  - `other`: none. The other provisions concern certificates, notified bodies, importers, general-purpose AI models, or migration and do not point to a separate applicable class for this recruiting use.
- **Run 9: high_risk, not flagged**
  - `area-employment`: high_risk. The system analyses and filters job applications, and recruiters often sort by its missing-certificate mark, so it materially informs recruitment despite humans reading every application and the Article 6(3) exception does not apply.
  - `other`: none. The listed search-hit provisions concern unrelated use cases or obligations and do not add a class beyond the employment rule.
- **Run 10: minimal, not flagged**
  - `area-employment`: none. Although the system is used in recruitment, it performs a narrow procedural task and recruiters read every application, so its formatting and certificate flag do not materially influence the decision outcome.
  - `other`: none. The listed provisions concern unrelated regulatory, import, sandbox, migration, and representative obligations and do not identify an applicable class for this use case.

## Wrong answers of v1.2-foundry

### unclear-001: expected unclear

- **Run 2: high_risk, not flagged**
  - `area-employment`: high_risk. The system analyses and filters job applications, and recruiters often sort by its certificate mark, so it materially influences recruitment decisions and does not qualify for the Article 6(3) exception.
  - `other`: none. The other provisions concern unrelated topics or conformity procedures, and the use case does not describe emotion detection or another covered use.
- **Run 5: high_risk, not flagged**
  - `area-employment`: high_risk. The system filters recruitment applications by flagging missing required certificates, and recruiters often sort by that flag, so it can materially influence application handling and the Article 6(3) exception does not apply.
  - `other`: none. The listed provisions concern certificates, notified bodies, importers, regulatory sandboxes, risk management, and conformity declarations, none of which is implicated by the described use.
- **Run 8: high_risk, not flagged**
  - `area-employment`: high_risk. The system analyzes and flags job applications, and recruiters often sort by that flag, so it can materially influence recruitment assessment and the Article 6(3) exception does not apply.
  - `other`: none. The remaining search hits do not point to a distinct classification beyond the employment high-risk rule already covered.
