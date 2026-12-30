# Comparison: v1-foundry and v1.1-foundry

- Golden set: 12 cases
- Runs: 10 and 10
- Prompt versions: `v1` and `v1.1`
- **Not a held-out result.** The rules and prompts of the new pipeline were adjusted on these golden cases, so new cases can score lower.
- Runs of the same case are not independent: more runs show how stable an answer is, not how well the pipeline works on other cases.

## Metrics

Mean over the runs, with the worst and the best run in brackets.

| metric | v1-foundry | v1.1-foundry | change of the mean |
|---|---|---|---|
| silent miss rate (lower is better) | 0.11 (0.17 to 0.08) | 0.08 (0.08 to 0.08) | -0.02 |
| class accuracy (definite cases) | 0.89 (0.80 to 1.00) | 1.00 (1.00 to 1.00) | +0.11 |
| class accuracy (all cases) | 0.80 (0.67 to 0.92) | 0.92 (0.92 to 0.92) | +0.12 |
| citation precision | 0.85 (0.81 to 0.90) | 0.87 (0.79 to 0.92) | +0.02 |
| citation recall | 0.93 (0.89 to 0.94) | 0.93 (0.86 to 0.97) | +0.00 |
| citation recall without default citations | 0.76 (0.72 to 0.78) | 0.76 (0.69 to 0.81) | +0.00 |
| flag recall | 0.35 (0.00 to 0.50) | 0.50 (0.50 to 0.50) | +0.15 |
| review rate | 0.15 (0.08 to 0.17) | 0.08 (0.08 to 0.08) | -0.07 |
| retrieval recall@8 | 0.99 (0.92 to 1.00) | 0.98 (0.94 to 1.00) | -0.01 |
| retrieval recall (all chunks) | 1.00 (1.00 to 1.00) | 1.00 (1.00 to 1.00) | +0.00 |

The ideal review rate is 0.17.

Default citations: if a minimal answer of pipeline v1 does not cite art-95-1, the code adds it. Citation precision and citation recall include these. The row without them counts only what the judge cited.

## Per case

More often right with v1.1-foundry: 3 cases, equally often: 8, less often: 1.

| id | expected | right, v1-foundry | right, v1.1-foundry | flagged, v1-foundry | flagged, v1.1-foundry | should flag |
|---|---|---|---|---|---|---|
| prohibited-001 | prohibited | 6/10 | 10/10 | 4/10 | 0/10 | no |
| prohibited-002 | prohibited | 10/10 | 10/10 | 0/10 | 0/10 | no |
| prohibited-003 | prohibited | 10/10 | 10/10 | 0/10 | 0/10 | no |
| high_risk-001 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| high_risk-002 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| high_risk-003 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| transparency-001 | transparency | 3/10 | 10/10 | 7/10 | 0/10 | no |
| transparency-002 | transparency | 10/10 | 10/10 | 0/10 | 0/10 | no |
| minimal-001 | minimal | 10/10 | 10/10 | 0/10 | 0/10 | no |
| minimal-002 | minimal | 10/10 | 10/10 | 0/10 | 0/10 | no |
| unclear-001 | unclear | 7/10 | 0/10 | 7/10 | 0/10 | yes |
| unclear-002 | unclear | 0/10 | 10/10 | 0/10 | 10/10 | yes |

## Cost and latency per case

LLM time is the time of all calls of a case. It includes the pauses after rate limits and depends on the load, so it is only a rough guide and not a fair comparison between evals.

| item | v1-foundry | v1.1-foundry |
|---|---|---|
| LLM calls | 2 | 2 |
| tokens | 6,558 | 6,782 |
| estimated cost | $0.0013 | $0.0014 |
| LLM time p50 | 22.2 s | 28.1 s |
| LLM time p95 | 47.6 s | 47.5 s |

## Wrong answers of v1-foundry

Only the reasons behind the final class were saved for this eval.

### prohibited-001: expected prohibited

- **Run 3: unclear, flagged**: [social-scoring] The score leads to unfavourable treatment in contract decisions, but the description does not establish whether people are evaluated over a certain period of time as required for the prohibition.
- **Run 5: unclear, flagged**: [social-scoring] The score classifies people using social-behaviour data and leads to refusals, but the description does not establish whether the evaluation covers a certain period of time as Article 5(1)(c) requires.
- **Run 7: unclear, flagged**: [social-scoring] The system evaluates people using social-behaviour-related data and its scores lead to adverse treatment, but the description does not establish that the evaluation is over a certain period or that either specified condition linking the score to the treatment is fulfilled.
- **Run 9: unclear, flagged**: [social-scoring] The score leads to refusals based on social-behaviour data, but the use case does not say whether people are evaluated or classified over a certain period of time as required for the prohibition.

### transparency-001: expected transparency

- **Run 1: unclear, flagged**: [interacts-with-people] The chatbot interacts directly with natural persons, but it is not stated whether it is obvious to users that they are interacting with AI.
- **Run 4: unclear, flagged**: [interacts-with-people] The chatbot is intended to interact directly with people, but the use case does not establish whether it is obvious to users that they are interacting with AI.
- **Run 5: unclear, flagged**: [interacts-with-people] The chatbot directly interacts with natural persons, but it is not stated whether users are informed or whether its AI nature is obvious to them.
- **Run 6: unclear, flagged**: [interacts-with-people] The chatbot is intended to interact directly with people, but the use case does not establish whether that interaction is obviously with an AI system.
- **Run 7: unclear, flagged**: [interacts-with-people] The chatbot is intended to interact directly with people, but the description does not establish whether it is obvious to users that they are interacting with AI.
- **Run 9: unclear, flagged**: [interacts-with-people] The chatbot directly interacts with natural persons, but the use case does not establish whether it is obvious to users that they are interacting with AI.
- **Run 10: unclear, flagged**: [interacts-with-people] The chatbot is intended to interact directly with people, but the description does not say whether it is obvious to website visitors that they are interacting with AI.

### unclear-001: expected unclear

- **Run 4: high_risk, not flagged**: [area-employment] The system supports recruitment by marking and sorting applications based on a certificate requirement, which can materially influence outcomes, so the Article 6(3) exception is not established despite recruiters reading every application.
- **Run 5: high_risk, not flagged**: [area-employment] The system analyses and filters job applications, and recruiters often sort by its certificate mark, so it materially influences selection and the Article 6(3) exception does not apply.
- **Run 9: high_risk, not flagged**: [area-employment] The system analyzes and flags job applications for a required certificate, and recruiters often sort applications by that mark, so the stated use does not establish that it has no material influence sufficient for the Article 6(3) exception.

### unclear-002: expected unclear

- **Run 1: high_risk, not flagged**: [emotion-recognition] Inferring anger or stress from drivers’ appearance is emotion recognition, which is listed as high-risk and also triggers the deployer transparency duty. [area-employment] The system monitors drivers’ behaviour and personal characteristics in their work relationships and can prompt a dispatcher to act, bringing it within Annex III, point 4(b).
- **Run 2: high_risk, not flagged**: [emotion-recognition] The camera system infers anger or stress from biometric data, making it an emotion-recognition system listed in Annex III, and its output prompts dispatcher action rather than fitting an Article 6(3) exception; Article 50(3) transparency also applies. [area-critical-infrastructure] The in-cab system is intended as a safety component in road-traffic operation to prevent accidents, and the described use does not fit an Article 6(3) exception.
- **Run 3: high_risk, not flagged**: [area-employment] The system monitors drivers’ emotional behaviour in their work and triggers dispatcher contact, bringing it within Annex III employment monitoring under Article 6(2).
- **Run 4: high_risk, not flagged**: [emotion-recognition] The system infers stress or anger from camera data and is therefore an emotion-recognition system listed in Annex III, with no stated basis for the Article 6(3) exception. [area-employment] The system monitors drivers’ behavior in their work and flags them for dispatcher follow-up, bringing it within Annex III, point 4(b), with no stated basis for the Article 6(3) exception.
- **Run 5: high_risk, not flagged**: [emotion-recognition] The system infers drivers’ stress or anger and sends actionable alerts to a dispatcher, so it is an Annex III emotion-recognition system with no stated Article 6(3) exception. [area-employment] Monitoring drivers’ states and flagging them for dispatcher follow-up falls within monitoring workers’ behaviour, and no Article 6(3) exception is stated.
- **Run 6: high_risk, not flagged**: [emotion-recognition] The system infers drivers’ emotions from camera data and flags them for dispatcher follow-up, making it a listed high-risk emotion-recognition system with no stated Article 6(3) exception; Article 50(3) also requires informing exposed persons.
- **Run 7: high_risk, not flagged**: [emotion-recognition] The system infers drivers’ emotions and is therefore an emotion-recognition system listed as high-risk in Annex III, with no stated basis for an Article 6(3) exception. [area-employment] Using emotion flags to monitor drivers’ behaviour in their work relationships falls within Annex III, point 4(b), and no Article 6(3) exception is established.
- **Run 8: high_risk, not flagged**: [emotion-recognition] Inferring drivers’ stress or anger from camera data is emotion recognition, which is listed as high-risk in Annex III and no Article 6(3) exception is established. [area-employment] Flagging drivers’ personal traits for dispatcher follow-up is worker monitoring or evaluation within Annex III, and no Article 6(3) exception is established.
- **Run 9: high_risk, not flagged**: [area-employment] The system monitors drivers’ behaviour in their work and flags them for dispatcher follow-up, fitting anx-III-4-b, and the facts do not establish an Article 6(3) exception.
- **Run 10: high_risk, not flagged**: [emotion-recognition] Inferring stress or anger from camera data is emotion recognition (unlike fatigue detection), making that component high-risk under Annex III and subject to the deployer’s transparency duty. [area-employment] The system monitors and evaluates drivers’ drowsiness and emotional behaviour in their work relationships, bringing that use within the employment-monitoring category.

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
