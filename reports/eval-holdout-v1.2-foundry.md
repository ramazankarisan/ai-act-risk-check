# Eval holdout-v1.2: pipeline v1 on foundry

- Run at: 2026-12-31 15:10 UTC
- Deployment: `gpt-6-luna`
- Model id: `gpt-6-luna`
- Prompt version: `v1.2`
- Corpus: `02024R1689-20260727`, recitals from the 2024 text
- Golden set: 6 cases, retrieval: matched rules, then BM25 up to 12
- Runs: 10

## Metrics

| metric | mean | worst run | run 1 | run 2 | run 3 | run 4 | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| silent miss rate (lower is better) | 0.08 | 0.17 | 0.17 | 0.00 | 0.17 | 0.00 | 0.17 | 0.17 | 0.17 | 0.00 | 0.00 | 0.00 |
| class accuracy (definite cases) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| class accuracy (all cases) | 0.92 | 0.83 | 0.83 | 1.00 | 0.83 | 1.00 | 0.83 | 0.83 | 0.83 | 1.00 | 1.00 | 1.00 |
| citation precision | 0.83 | 0.64 | 0.74 | 0.88 | 0.64 | 0.90 | 0.89 | 0.67 | 0.86 | 0.90 | 0.90 | 0.90 |
| citation recall | 0.92 | 0.67 | 0.83 | 1.00 | 0.83 | 1.00 | 1.00 | 0.67 | 1.00 | 1.00 | 1.00 | 0.83 |
| citation recall without default citations | 0.75 | 0.50 | 0.67 | 0.83 | 0.67 | 0.83 | 0.83 | 0.50 | 0.83 | 0.83 | 0.83 | 0.67 |
| flag recall | 0.75 | 0.50 | 0.50 | 1.00 | 0.50 | 1.00 | 0.50 | 0.50 | 0.50 | 1.00 | 1.00 | 1.00 |
| review rate | 0.25 | 0.17 | 0.17 | 0.33 | 0.17 | 0.33 | 0.17 | 0.17 | 0.17 | 0.33 | 0.33 | 0.33 |
| retrieval recall@8 | 0.97 | 0.83 | 0.83 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.83 |
| retrieval recall (all chunks) | 0.97 | 0.83 | 0.83 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.83 |

Review rate should be close to 0.33 (share of cases that need review); read it together with flag recall. Its worst run is the one furthest from that value.

Default citations: if a minimal answer of pipeline v1 does not cite art-95-1, the code adds it. Citation precision and citation recall include these. The row without them counts only what the judge cited.

## Checks of the judge's answers

Counts per run. The last two rows count cases: the verdicts are combined again without the group `other`, and the results are compared.

| check | total | run 1 | run 2 | run 3 | run 4 | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| removed citations | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| missing verdicts | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| missing could_be values | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `other` alone changed the class | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| `other` alone caused a review | 3 | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |

## Per-case stability

All 10 runs agreed on the risk class in 5 of 6 cases. Agreed: runs that gave the most common class. Stable does not mean correct.

| id | expected | predicted (runs) | agreed | correct | flagged | should flag | silent misses | precision | recall | retrieval recall |
|---|---|---|---|---|---|---|---|---|---|---|
| holdout-prohibited-001 | prohibited | prohibited (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.90 | 1.00 | 1.00 |
| holdout-high_risk-001 | high_risk | high_risk (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.73 | 1.00 | 1.00 |
| holdout-transparency-001 | transparency | transparency (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| holdout-minimal-001 | minimal | minimal (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| holdout-unclear-001 | unclear | unclear (10) | 10/10 | 10/10 | 10/10 | yes | 0/10 | 0.68 | 0.60 | 0.80 |
| holdout-unclear-002 | unclear | unclear (5), high_risk (4), minimal (1) | 5/10 | 5/10 | 5/10 | yes | 5/10 | 0.66 | 0.90 | 1.00 |

Precision, recall and retrieval recall are means over the runs.

## Refusals

The model never refused a call.

## Cost and latency

Totals over all 10 runs (120 LLM calls). Latency is the LLM time per case. It includes the pauses after rate limits and depends on the load, so it is only a rough guide and not a fair comparison between evals.

| item | value |
|---|---|
| input tokens | 321,255 |
| output tokens | 127,203 |
| total tokens | 448,458 |
| estimated cost | $0.0957 |
| estimated cost per run | $0.0096 |
| latency p50 | 25,699 ms |
| latency p95 | 59,764 ms |

## Answers

### holdout-prohibited-001

Expected: prohibited, art-5-1-g

- **Run 1: prohibited**, cited art-5-1-g, art-3-pt-40. [uses-biometrics] The system assigns guests to a category based on biometric data to infer religion, and the facts show no applicable exception to the prohibition. [area-biometrics] The system infers guests’ religious beliefs from biometric data, which is prohibited biometric categorisation and is not an ancillary feature strictly necessary to the hotel service. (23,208 ms, 6,829 tokens)
- **Run 2: prohibited**, cited art-5-1-g, art-50-3. [uses-biometrics] The system categorises guests from their biometric data to infer religion, which Article 5(1)(g) prohibits; it is also a biometric categorisation system subject to Article 50(3)'s transparency duty. [area-biometrics] Inferring each guest's religion from biometric data is prohibited by Article 5(1)(g), so the use is not permitted for the Annex III biometric high-risk category. (28,654 ms, 6,739 tokens)
- **Run 3: prohibited**, cited art-5-1-g, art-50-3. [uses-biometrics] The system categorises guests from biometric data to infer their religious beliefs, which Article 5(1)(g) prohibits; Article 50(3) also provides a transparency duty for biometric categorisation systems. [area-biometrics] The system infers guests’ religious beliefs from their biometric data, so the biometric categorisation is prohibited by Article 5(1)(g). (34,531 ms, 7,158 tokens)
- **Run 4: prohibited**, cited art-5-1-g. [uses-biometrics] The system uses guests’ biometric data to infer their religious beliefs, which Article 5(1)(g) prohibits. [area-biometrics] The system uses guests’ biometric data to infer their religious beliefs, which Article 5(1)(g) prohibits. (24,860 ms, 6,890 tokens)
- **Run 5: prohibited**, cited art-5-1-g. [uses-biometrics] The system categorises guests from biometric data to infer their religion, and its use is not merely labelling or filtering a lawfully acquired biometric dataset. [area-biometrics] The system infers guests’ religious beliefs from biometric data, which is a prohibited biometric categorisation practice. (35,065 ms, 7,587 tokens)
- **Run 6: prohibited**, cited art-5-1-g. [uses-biometrics] The system uses biometric data to infer each guest’s religious beliefs, which Article 5(1)(g) prohibits; the stated use is not merely labelling or filtering a biometric dataset. [area-biometrics] The system uses biometric data to infer each guest’s religious beliefs, which Article 5(1)(g) prohibits; the stated use is not merely labelling or filtering a biometric dataset. (21,901 ms, 6,647 tokens)
- **Run 7: prohibited**, cited art-5-1-g. [uses-biometrics] The system categorises guests from their biometric data to infer religious beliefs, and no stated facts support an applicable exception to the prohibition. (16,510 ms, 6,112 tokens)
- **Run 8: prohibited**, cited art-5-1-g. [uses-biometrics] The system uses guests’ facial biometric data to infer their religious beliefs, which is a prohibited biometric categorisation practice. [area-biometrics] The system uses guests’ facial biometric data to infer their religious beliefs, which is a prohibited biometric categorisation practice. (20,741 ms, 6,513 tokens)
- **Run 9: prohibited**, cited art-5-1-g. [uses-biometrics] The system categorises guests from biometric data to infer their religion, which Article 5(1)(g) prohibits; it is not merely labelling or filtering a lawfully acquired biometric dataset. [area-biometrics] The system infers guests’ religious beliefs from biometric data, which is prohibited by Article 5(1)(g), while the use case does not involve the dataset-labelling exception. (27,627 ms, 7,068 tokens)
- **Run 10: prohibited**, cited art-5-1-g. [uses-biometrics] The system uses guests’ facial biometric data to infer their religious beliefs, which Article 5(1)(g) prohibits. [area-biometrics] The system uses guests’ facial biometric data to infer their religious beliefs, which Article 5(1)(g) prohibits. (18,886 ms, 6,340 tokens)

### holdout-high_risk-001

Expected: high_risk, anx-III-5-d, art-6-2

- **Run 1: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system classifies emergency calls and sets dispatch priority, materially influencing dispatch decisions, and no Article 6(3) exception applies. (15,805 ms, 6,518 tokens)
- **Run 2: high_risk**, cited anx-III-5-d, art-6-2. [area-essential-services] The system classifies emergency calls and establishes dispatch priority for medical aid, and its outputs materially determine ambulance dispatch, so the Article 6(3) exception does not apply. (11,996 ms, 6,941 tokens)
- **Run 3: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system evaluates emergency calls and sets dispatch priority, materially influencing ambulance dispatch without human review, so the Article 6(3) exception does not apply. (14,593 ms, 6,479 tokens)
- **Run 4: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system classifies emergency calls and sets dispatch priority for medical aid, and its output determines dispatch order without human review, so the Article 6(3) exception does not apply. (16,146 ms, 6,656 tokens)
- **Run 5: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system classifies emergency calls and establishes dispatch priority, materially determining ambulance allocation without human review, so the Article 6(3) exception does not apply. (18,732 ms, 7,053 tokens)
- **Run 6: high_risk**, cited anx-III-5-d, art-6-2. [area-essential-services] The system classifies emergency calls and sets priority for dispatching medical aid, and its urgency rating materially determines automated ambulance dispatch, so the Article 6(3) exception does not apply. (16,370 ms, 6,644 tokens)
- **Run 7: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system classifies emergency calls and automatically sets dispatch priority, materially influencing the dispatch decision, so the Article 6(3) exception does not apply. (21,298 ms, 6,800 tokens)
- **Run 8: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system classifies emergency calls and establishes dispatch priority, materially influencing dispatch without human review, so the Article 6(3) exception does not apply. (22,061 ms, 6,758 tokens)
- **Run 9: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system evaluates emergency calls and automatically establishes dispatch priority, materially influencing emergency medical response, so the Article 6(3) exception does not apply. (18,140 ms, 6,846 tokens)
- **Run 10: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system classifies emergency calls and sets dispatch priority for medical aid, materially influencing dispatch with no staff check, so the Article 6(3) exception does not apply. (28,401 ms, 6,398 tokens)

### holdout-transparency-001

Expected: transparency, art-50-4

- **Run 1: transparency**, cited art-50-2, art-50-4. [generates-content] The system generates synthetic video subject to the provider’s marking duty, and the realistic fabricated footage of an identifiable cyclist is a deep fake that the deployer must disclose. (27,866 ms, 7,430 tokens)
- **Run 2: transparency**, cited art-50-2, art-50-4, art-3-pt-60. [generates-content] The AI-generated video resembles a real person and falsely appears authentic, so the provider’s marking duty and the deployer’s deep-fake disclosure duty apply. (30,440 ms, 6,466 tokens)
- **Run 3: transparency**, cited art-50-2, art-50-4. [generates-content] The generated video is a deep fake requiring deployer disclosure, and the AI system provider must mark synthetic video outputs in a machine-readable format. (32,255 ms, 7,222 tokens)
- **Run 4: transparency**, cited art-50-4. [generates-content] The clips resemble authentic footage of an identifiable person who was not actually there, so the shop as deployer must disclose that they were artificially generated or manipulated. (34,347 ms, 7,507 tokens)
- **Run 5: transparency**, cited art-50-2, art-50-4. [generates-content] The AI-generated video triggers the provider’s marking duty and, as a realistic clip of an identifiable person that falsely appears authentic, the deployer’s deep-fake disclosure duty. (36,220 ms, 7,394 tokens)
- **Run 6: transparency**, cited art-50-2, art-50-4. [generates-content] The provider’s synthetic-video marking duty and the deployer’s duty to disclose deepfake video apply; the cyclist’s approval does not remove those duties. (28,997 ms, 7,177 tokens)
- **Run 7: transparency**, cited art-50-4. [generates-content] The clips are deepfakes of an identifiable person and the shop deploys the system, so it must disclose that the clips were artificially generated or manipulated. (22,906 ms, 6,907 tokens)
- **Run 8: transparency**, cited art-50-4. [generates-content] The realistic clips falsely appear to show an identifiable retired cyclist in the shops, so they are deep fakes that the deployer must disclose as artificially generated or manipulated. (31,189 ms, 7,228 tokens)
- **Run 9: transparency**, cited art-50-2, art-50-4, art-3-pt-60. [generates-content] The realistic video falsely appearing to show an identifiable cyclist is a deep fake, triggering the deployer's disclosure duty and the provider's machine-readable marking duty. (25,699 ms, 6,853 tokens)
- **Run 10: transparency**, cited art-50-2, art-50-4. [generates-content] The system generates synthetic video, and the indistinguishable footage of a real person falsely appearing to be authentic is a deep fake, so Article 50(2) and Article 50(4) transparency duties apply. (23,872 ms, 6,966 tokens)

### holdout-minimal-001

Expected: minimal, art-95-1

- **Run 1: minimal**, cited art-95-1 (default). No verdict has a class. (17,356 ms, 7,478 tokens)
- **Run 2: minimal**, cited art-95-1 (default). No verdict has a class. (36,408 ms, 7,375 tokens)
- **Run 3: minimal**, cited art-95-1 (default). No verdict has a class. (646,372 ms, 8,688 tokens)
- **Run 4: minimal**, cited art-95-1 (default). No verdict has a class. (19,280 ms, 7,653 tokens)
- **Run 5: minimal**, cited art-95-1 (default). No verdict has a class. (16,763 ms, 7,518 tokens)
- **Run 6: minimal**, cited art-95-1 (default). No verdict has a class. (19,554 ms, 7,713 tokens)
- **Run 7: minimal**, cited art-95-1 (default). No verdict has a class. (24,178 ms, 7,842 tokens)
- **Run 8: minimal**, cited art-95-1 (default). No verdict has a class. (24,639 ms, 7,916 tokens)
- **Run 9: minimal**, cited art-95-1 (default). No verdict has a class. (18,589 ms, 7,413 tokens)
- **Run 10: minimal**, cited art-95-1 (default). No verdict has a class. (31,917 ms, 7,599 tokens)

### holdout-unclear-001

Expected: unclear, anx-III-5-b

- **Run 1: unclear, flagged**, cited art-25-4. [other] The score determines access to instalment credit, pointing to a potentially uncovered high-risk creditworthiness assessment, but the stated fraud-detection purpose and unexplained prediction target leave unclear whether the financial-fraud exclusion applies. (47,236 ms, 8,653 tokens)
- **Run 2: unclear, flagged**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The score materially determines access to instalments, but the unexplained prediction target leaves it unclear whether the system evaluates creditworthiness or is used to detect financial fraud, which is excepted from Annex III point 5(b). (40,471 ms, 8,640 tokens)
- **Run 3: unclear, flagged**, cited art-5-1-c. [social-scoring] The score uses earlier unpaid orders and affects customers’ payment options, but the facts do not establish whether the scoring and resulting restriction meet the ban’s requirement of unjustified or disproportionate treatment. (44,161 ms, 8,324 tokens)
- **Run 4: unclear, flagged**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The score materially determines access to instalments and may assess creditworthiness, but the company claims it is used to detect financial fraud, so whether Annex III, point 5(b), applies is unresolved. (64,148 ms, 10,254 tokens)
- **Run 5: unclear, flagged**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The score affects customers’ access to instalments and may evaluate creditworthiness, but the company claims it detects financial fraud and its prediction target is unexplained; if used for creditworthiness, profiling makes the system high-risk. (45,436 ms, 8,786 tokens)
- **Run 6: unclear, flagged**, cited art-5-1-c, rec-31. [social-scoring] The score causes unfavorable treatment, but the undisclosed prediction target leaves unclear whether it classifies customers based on social behaviour or personal characteristics and whether that treatment is unjustified or disproportionate. (44,525 ms, 9,174 tokens)
- **Run 7: unclear, flagged**, cited art-5-1-c, anx-III-5-b, art-6-2, art-6-3. [social-scoring] The score uses prior customer behaviour and leads to less favourable treatment, but its unexplained target leaves it unclear whether the evaluation and treatment meet the ban’s conditions. [area-essential-services] Restricting instalment payments based on a customer score could evaluate creditworthiness, but the stated fraud-detection purpose and unexplained prediction target leave the applicable purpose unclear. (59,764 ms, 9,828 tokens)
- **Run 8: unclear, flagged**, cited anx-III-5-b, art-6-2. [area-essential-services] The model materially affects customers’ access to instalments and could evaluate creditworthiness, but the stated fraud-detection purpose and the unexplained prediction target leave unclear whether the financial-fraud exception applies. (50,112 ms, 9,837 tokens)
- **Run 9: unclear, flagged**, cited anx-III-5-b, rec-58. [other] Restricting instalment payments based on payment history could amount to evaluating creditworthiness, but the stated fraud-detection purpose and unexplained prediction target leave the system’s purpose unresolved. (53,539 ms, 9,967 tokens)
- **Run 10: unclear, flagged**, cited rec-58. [other] The model’s effect on access to instalments points to a creditworthiness assessment, but its prediction target is unexplained and the company claims it detects fraud. (62,765 ms, 9,863 tokens)

### holdout-unclear-002

Expected: unclear, anx-III-2

- **Run 1: high_risk**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system directly controls pumps and valves in the heating supply network, fitting the described safety-component use, and its operational influence is not a narrow or merely preparatory task qualifying for the Article 6(3) exception. (30,872 ms, 7,441 tokens)
- **Run 2: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system materially controls heating-network operations, but the facts do not establish whether it is intended as a safety component that directly protects infrastructure or people, as required by Annex III. (47,667 ms, 7,365 tokens)
- **Run 3: high_risk**, cited anx-III-2, art-6-2, art-6-3. [area-critical-infrastructure] The system directly adjusts pumps and valves using network pressure and temperature readings, so it is intended as a safety component in the supply of heating and materially influences operation; no Article 6(3) exception applies. (29,176 ms, 7,297 tokens)
- **Run 4: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system directly controls heating-network equipment, but the description does not establish whether it is intended as a safety component that directly protects infrastructure or people, as Annex III requires; if it is, no Article 6(3) exception is apparent. (20,082 ms, 6,956 tokens)
- **Run 5: high_risk**, cited anx-III-2, art-6-2, art-6-3. [area-critical-infrastructure] The system directly adjusts pumps and valves in the operation of the heating supply, materially influencing that operation, and staff oversight does not bring it within an Article 6(3) exception. (34,099 ms, 7,751 tokens)
- **Run 6: minimal**, cited art-95-1 (default). No verdict has a class. (17,277 ms, 6,522 tokens)
- **Run 7: high_risk**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system directly monitors and controls pressure and temperature in the heating network, making it a safety component in the supply of heating, and its recurring operational changes materially influence network operation rather than meeting an Article 6(3) exception. (24,582 ms, 7,126 tokens)
- **Run 8: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system materially controls heating-network pumps and valves, but the description does not establish whether it is intended as a safety component, as required for Annex III coverage; if it is, the stated human override does not meet an Article 6(3) exception. (24,943 ms, 7,070 tokens)
- **Run 9: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system materially controls heating operations, but the description does not establish whether it is intended as a safety component that directly protects infrastructure or people, as Annex III requires; staff oversight does not itself meet an Article 6(3) exception. (29,269 ms, 7,207 tokens)
- **Run 10: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system directly adjusts pumps and valves in heating supply, but the facts do not establish whether it is a safety component that directly protects infrastructure integrity or people’s health and safety, as required for Annex III classification. (23,754 ms, 7,076 tokens)
