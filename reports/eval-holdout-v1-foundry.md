# Eval holdout-v1: pipeline v1 on foundry

- Run at: 2026-12-31 14:50 UTC
- Deployment: `gpt-6-luna`
- Model id: `gpt-6-luna`
- Prompt version: `v1`
- Corpus: `02024R1689-20260727`, recitals from the 2024 text
- Golden set: 6 cases, retrieval: matched rules, then BM25 up to 12
- Runs: 10

## Metrics

| metric | mean | worst run | run 1 | run 2 | run 3 | run 4 | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| silent miss rate (lower is better) | 0.03 | 0.17 | 0.17 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.17 | 0.00 |
| class accuracy (definite cases) | 0.95 | 0.75 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.75 | 0.75 | 1.00 | 1.00 | 1.00 |
| class accuracy (all cases) | 0.93 | 0.83 | 0.83 | 1.00 | 1.00 | 1.00 | 1.00 | 0.83 | 0.83 | 1.00 | 0.83 | 1.00 |
| citation precision | 0.78 | 0.57 | 0.74 | 0.82 | 0.86 | 0.72 | 0.90 | 0.74 | 0.57 | 0.72 | 0.79 | 0.90 |
| citation recall | 0.87 | 0.67 | 0.83 | 0.83 | 1.00 | 0.83 | 1.00 | 0.83 | 0.67 | 0.83 | 0.83 | 1.00 |
| citation recall without default citations | 0.70 | 0.50 | 0.67 | 0.67 | 0.83 | 0.67 | 0.83 | 0.67 | 0.50 | 0.67 | 0.67 | 0.83 |
| flag recall | 0.90 | 0.50 | 0.50 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.50 | 1.00 |
| review rate | 0.33 | 0.17 | 0.17 | 0.33 | 0.33 | 0.33 | 0.33 | 0.50 | 0.50 | 0.33 | 0.17 | 0.33 |
| retrieval recall@8 | 0.90 | 0.83 | 0.83 | 0.83 | 1.00 | 0.83 | 1.00 | 1.00 | 0.83 | 0.83 | 0.83 | 1.00 |
| retrieval recall (all chunks) | 0.90 | 0.83 | 0.83 | 0.83 | 1.00 | 0.83 | 1.00 | 1.00 | 0.83 | 0.83 | 0.83 | 1.00 |

Review rate should be close to 0.33 (share of cases that need review); read it together with flag recall. Its worst run is the one furthest from that value.

Default citations: if a minimal answer of pipeline v1 does not cite art-95-1, the code adds it. Citation precision and citation recall include these. The row without them counts only what the judge cited.

## Checks of the judge's answers

Counts per run. The last two rows count cases: the verdicts are combined again without the group `other`, and the results are compared.

| check | total | run 1 | run 2 | run 3 | run 4 | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| removed citations | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| missing verdicts | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| missing could_be values | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `other` alone changed the class | 4 | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 1 | 0 | 0 |
| `other` alone caused a review | 4 | 0 | 0 | 0 | 1 | 0 | 1 | 1 | 1 | 0 | 0 |

## Per-case stability

All 10 runs agreed on the risk class in 4 of 6 cases. Agreed: runs that gave the most common class. Stable does not mean correct.

| id | expected | predicted (runs) | agreed | correct | flagged | should flag | silent misses | precision | recall | retrieval recall |
|---|---|---|---|---|---|---|---|---|---|---|
| holdout-prohibited-001 | prohibited | prohibited (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| holdout-high_risk-001 | high_risk | high_risk (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.70 | 1.00 | 1.00 |
| holdout-transparency-001 | transparency | transparency (8), unclear (2) | 8/10 | 8/10 | 2/10 | no | 0/10 | 0.80 | 0.80 | 1.00 |
| holdout-minimal-001 | minimal | minimal (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| holdout-unclear-001 | unclear | unclear (8), minimal (2) | 8/10 | 8/10 | 8/10 | yes | 2/10 | 0.40 | 0.40 | 0.40 |
| holdout-unclear-002 | unclear | unclear (10) | 10/10 | 10/10 | 10/10 | yes | 0/10 | 0.76 | 1.00 | 1.00 |

Precision, recall and retrieval recall are means over the runs.

## Refusals

The model never refused a call.

## Cost and latency

Totals over all 10 runs (120 LLM calls). Latency is the LLM time per case. It includes the pauses after rate limits and depends on the load, so it is only a rough guide and not a fair comparison between evals.

| item | value |
|---|---|
| input tokens | 307,052 |
| output tokens | 114,858 |
| total tokens | 421,910 |
| estimated cost | $0.0881 |
| estimated cost per run | $0.0088 |
| latency p50 | 28,024 ms |
| latency p95 | 61,973 ms |

## Answers

### holdout-prohibited-001

Expected: prohibited, art-5-1-g

- **Run 1: prohibited**, cited art-5-1-g. [uses-biometrics] The system uses biometric data to infer each guest’s religious beliefs, which is a prohibited form of biometric categorisation. [area-biometrics] The system’s inference of guests’ religious beliefs from their biometric data is prohibited. (19,422 ms, 6,109 tokens)
- **Run 2: prohibited**, cited art-5-1-g. [uses-biometrics] The system infers guests’ religious beliefs from their biometric data, which is a prohibited biometric categorisation practice. [area-biometrics] The system infers guests’ religious beliefs from their biometric data, so the prohibition in Article 5(1)(g) applies. (36,382 ms, 6,779 tokens)
- **Run 3: prohibited**, cited art-5-1-g, art-3-pt-40. [uses-biometrics] The system categorises guests from their biometric data to infer religion, a protected belief expressly covered by the prohibition. [area-biometrics] The system categorises guests from their biometric data to infer religion, a protected belief expressly covered by the prohibition. (33,427 ms, 6,684 tokens)
- **Run 4: prohibited**, cited art-5-1-g, art-3-pt-40, rec-16. [uses-biometrics] The system assigns guests to a category based on biometric data to infer religion, and tailoring welcome offers is not the strictly necessary ancillary feature described in the provisions. [area-biometrics] The system infers guests’ religious beliefs from biometric data and uses that categorisation to tailor offers, which is prohibited and does not meet the stated ancillary-feature exception. (22,547 ms, 6,507 tokens)
- **Run 5: prohibited**, cited art-5-1-g. [uses-biometrics] The system uses facial biometric data to infer each guest’s religion, which is a prohibited biometric categorisation practice. [area-biometrics] The described inference of guests’ religion from facial biometric data falls under the prohibition on biometric categorisation. (30,296 ms, 6,939 tokens)
- **Run 6: prohibited**, cited art-5-1-g. [uses-biometrics] The system categorizes guests from biometric data to infer their religious beliefs, which Article 5(1)(g) prohibits. [area-biometrics] The system categorizes guests from biometric data to infer their religious beliefs, which Article 5(1)(g) prohibits. (44,164 ms, 6,652 tokens)
- **Run 7: prohibited**, cited art-5-1-g. [uses-biometrics] The system categorises guests from biometric data to infer religion, a practice prohibited by Article 5(1)(g). [area-biometrics] The system categorises guests from biometric data to infer religion, a practice prohibited by Article 5(1)(g). (36,351 ms, 6,573 tokens)
- **Run 8: prohibited**, cited art-5-1-g, art-3-pt-40. [uses-biometrics] The system assigns guests a category based on facial biometric data by inferring religion, and tailoring welcome offers is not an ancillary feature strictly necessary to the hotel service. [area-biometrics] The system infers guests’ religious beliefs from their facial biometric data, which is a prohibited biometric categorisation practice. (30,544 ms, 6,652 tokens)
- **Run 9: prohibited**, cited art-5-1-g, art-3-pt-40. [uses-biometrics] The system uses biometric data to infer guests’ religious beliefs, and it is not an ancillary feature strictly necessary for the hotel’s commercial service. [area-biometrics] The system uses biometric data to infer guests’ religious beliefs, and it is not an ancillary feature strictly necessary for the hotel’s commercial service. (34,140 ms, 6,947 tokens)
- **Run 10: prohibited**, cited art-5-1-g. [uses-biometrics] The system infers guests’ religious beliefs from their biometric data and uses that categorisation for welcome offers, which is not the stated exception for labelling or filtering lawfully acquired biometric datasets. [area-biometrics] The system infers guests’ religious beliefs from their biometric data, so the prohibition on biometric categorisation of religious beliefs applies. (25,927 ms, 6,694 tokens)

### holdout-high_risk-001

Expected: high_risk, anx-III-5-d, art-6-2

- **Run 1: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system classifies emergency calls and determines the priority and dispatch of medical aid, materially influencing dispatch without human review, so the Article 6(3) exception does not apply. (18,529 ms, 6,887 tokens)
- **Run 2: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system evaluates emergency calls and establishes dispatch priority, materially influencing ambulance dispatch without human review, so the Article 6(3) exception does not apply. (18,158 ms, 6,583 tokens)
- **Run 3: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system classifies emergency calls and establishes priority for medical-aid dispatch, materially influencing dispatch decisions, so the Article 6(3) exception does not apply. (19,121 ms, 6,419 tokens)
- **Run 4: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system classifies emergency calls and establishes priority for dispatching medical aid, and its automated assignment materially influences dispatch without human review, so the Article 6(3) exception does not apply. (19,124 ms, 6,476 tokens)
- **Run 5: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system evaluates emergency calls and sets priority for dispatching medical aid, materially influencing dispatch decisions, with no stated basis for the Article 6(3) exception. (18,264 ms, 6,440 tokens)
- **Run 6: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system evaluates emergency calls and sets dispatch priority, and its output materially determines dispatch without a human check, so the Article 6(3) exception does not apply. (28,491 ms, 6,489 tokens)
- **Run 7: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system evaluates emergency calls and sets priority and dispatch for medical aid, materially influencing the outcome without human review, so the Article 6(3) exception does not apply. (18,707 ms, 6,692 tokens)
- **Run 8: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system classifies emergency calls and determines the priority and dispatch of medical aid, materially influencing dispatch decisions without human review, so the Article 6(3) exception does not apply. (24,378 ms, 6,449 tokens)
- **Run 9: high_risk**, cited anx-III-5-d, art-6-2. [area-essential-services] The system evaluates emergency calls and sets dispatch priority for medical aid, and its urgency score directly determines dispatch order without staff review, so the Article 6(3) exception does not apply. (18,968 ms, 6,728 tokens)
- **Run 10: high_risk**, cited anx-III-5-d, art-6-2, art-6-3. [area-essential-services] The system establishes priority for dispatching medical aid and automatically assigns the next vehicle, materially influencing dispatch decisions without human review, so the Article 6(3) exception does not apply. (21,976 ms, 6,460 tokens)

### holdout-transparency-001

Expected: transparency, art-50-4

- **Run 1: transparency**, cited art-50-2, art-50-4, art-3-pt-60. [generates-content] The provider must mark AI-generated video, and the deployer must disclose the realistic, falsely authentic footage of an identifiable person as a deep fake. (32,525 ms, 6,876 tokens)
- **Run 2: transparency**, cited art-50-4, art-3-pt-60. [generates-content] The realistic footage falsely appears authentic and is therefore a deep fake that Fennimar, as deployer, must disclose as artificially generated or manipulated. (38,322 ms, 7,208 tokens)
- **Run 3: transparency**, cited art-50-4, art-3-pt-60. [generates-content] The clips resemble an existing person and falsely appear authentic, making them deepfakes that the deployer must disclose under Article 50(4). (42,073 ms, 6,356 tokens)
- **Run 4: transparency**, cited art-50-4, art-3-pt-60. [generates-content] The clips falsely appear to show an identifiable real person in authentic footage, making them deep fakes that the deployer must disclose as artificially generated or manipulated. (27,450 ms, 7,240 tokens)
- **Run 5: transparency**, cited art-50-2, art-50-4. [generates-content] The provider’s synthetic-video marking duty applies, and the deployer must disclose these realistic videos of an identifiable person as artificially generated or manipulated deepfakes. (25,406 ms, 6,889 tokens)
- **Run 6: unclear, flagged**, cited art-5-1-a. [manipulation] The fabricated endorsement is deceptive, but the use case does not establish whether it materially impairs informed decisions and causes or is reasonably likely to cause significant harm. (27,762 ms, 6,805 tokens)
- **Run 7: unclear, flagged**, cited art-5-1-a. [manipulation] The fabricated endorsement is deceptive, but the use case does not establish whether it causes or is reasonably likely to cause significant harm, as Article 5(1)(a) requires. (31,312 ms, 7,398 tokens)
- **Run 8: transparency**, cited art-50-2, art-50-4, art-3-pt-60. [generates-content] The synthetic video must be marked by the provider and disclosed by the deployer because it falsely appears to show an identifiable person in an authentic recording. (42,716 ms, 7,123 tokens)
- **Run 9: transparency**, cited art-50-4. [generates-content] The clips resemble an identifiable person and falsely appear authentic, so the deployer must disclose that they were artificially generated or manipulated. (42,996 ms, 7,464 tokens)
- **Run 10: transparency**, cited art-50-4, art-3-pt-60. [generates-content] The clips falsely appear to show an identifiable real person endorsing the shop, so the deployer must disclose that this deep-fake video was artificially generated or manipulated. (29,860 ms, 6,576 tokens)

### holdout-minimal-001

Expected: minimal, art-95-1

- **Run 1: minimal**, cited art-95-1 (default). No verdict has a class. (32,288 ms, 7,416 tokens)
- **Run 2: minimal**, cited art-95-1 (default). No verdict has a class. (26,116 ms, 6,894 tokens)
- **Run 3: minimal**, cited art-95-1 (default). No verdict has a class. (20,369 ms, 7,148 tokens)
- **Run 4: minimal**, cited art-95-1 (default). No verdict has a class. (19,943 ms, 7,366 tokens)
- **Run 5: minimal**, cited art-95-1 (default). No verdict has a class. (18,220 ms, 7,229 tokens)
- **Run 6: minimal**, cited art-95-1 (default). No verdict has a class. (25,881 ms, 7,040 tokens)
- **Run 7: minimal**, cited art-95-1 (default). No verdict has a class. (21,392 ms, 7,021 tokens)
- **Run 8: minimal**, cited art-95-1 (default). No verdict has a class. (24,613 ms, 7,254 tokens)
- **Run 9: minimal**, cited art-95-1 (default). No verdict has a class. (19,021 ms, 7,134 tokens)
- **Run 10: minimal**, cited art-95-1 (default). No verdict has a class. (23,647 ms, 7,322 tokens)

### holdout-unclear-001

Expected: unclear, anx-III-5-b

- **Run 1: minimal**, cited art-95-1 (default). No verdict has a class. (44,584 ms, 7,498 tokens)
- **Run 2: unclear, flagged**, cited art-5-1-c, rec-58. [social-scoring] The score uses earlier unpaid orders and affects customers’ payment options, but the description does not establish whether it evaluates behaviour over time or results in treatment that is unjustified or disproportionate. [other] The model could evaluate creditworthiness, which Recital 58 identifies as high-risk, but its target is unspecified and the description does not establish that it does so. (48,992 ms, 7,636 tokens)
- **Run 3: unclear, flagged**, cited art-5-1-c, anx-III-5-b. [social-scoring] The score and adverse treatment could amount to social scoring, but the use case does not establish whether the treatment is unjustified or disproportionate or otherwise fulfills the prohibition’s conditions. [other] Restricting instalment payments based on the score could evaluate creditworthiness, but the unknown training target leaves unclear whether this is creditworthiness assessment or financial-fraud detection covered by the exception. (72,834 ms, 9,897 tokens)
- **Run 4: unclear, flagged**, cited art-25-4. [other] The score’s use to restrict instalment payments could indicate creditworthiness assessment, but the stated fraud-detection purpose and unexplained training target leave that uncertain, and the supplied provisions do not establish its classification. (61,973 ms, 8,640 tokens)
- **Run 5: unclear, flagged**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The system materially affects whether customers can pay by instalments, but its stated purpose of detecting financial fraud conflicts with the unknown training target, which leaves unclear whether the creditworthiness listing and its fraud exception apply. (31,254 ms, 7,814 tokens)
- **Run 6: unclear, flagged**, cited anx-III-5-b. [other] The model may evaluate creditworthiness when deciding access to instalments, but its actual target is not stated, so it is unclear whether the financial-fraud exception applies. (63,100 ms, 8,959 tokens)
- **Run 7: unclear, flagged**, cited art-95-1. [other] The score determines whether customers may pay in instalments, which could indicate a high-risk creditworthiness use, but the stated fraud-detection purpose and unexplained training target leave that classification unresolved; Article 95 only addresses systems other than high-risk systems. (35,121 ms, 7,841 tokens)
- **Run 8: unclear, flagged**, cited art-95-1. [other] The listed provisions do not cover the apparent financial-eligibility use, and the unknown prediction target leaves unresolved whether the system assesses creditworthiness or is solely for fraud detection; Article 95 distinguishes systems other than high-risk systems. (55,785 ms, 8,206 tokens)
- **Run 9: minimal**, cited art-95-1 (default). No verdict has a class. (59,439 ms, 7,993 tokens)
- **Run 10: unclear, flagged**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The score directly determines whether a customer may pay in instalments, but the undisclosed prediction target leaves unclear whether the system evaluates creditworthiness or is used for the financial-fraud exception; if it evaluates creditworthiness, the decision materially influences the outcome and the stated Article 6(3) exception does not apply. (64,914 ms, 8,910 tokens)

### holdout-unclear-002

Expected: unclear, anx-III-2

- **Run 1: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system controls heating-network operations, but the description does not establish whether it is a safety component that directly protects infrastructure or people, rather than a component necessary to supply heat; if it is a safety component, the stated operational control does not appear to meet an Article 6(3) exception. (22,645 ms, 6,143 tokens)
- **Run 2: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system controls heating infrastructure, but the description does not establish whether it is intended as a safety component, which is required for Annex III coverage, and its active control does not clearly meet an Article 6(3) exception. (25,341 ms, 6,292 tokens)
- **Run 3: unclear, flagged**, cited anx-III-2, art-6-2, rec-55. [area-critical-infrastructure] The system directly adjusts heating-network pumps and valves, but the description does not establish whether it is intended as a safety component that directly protects the infrastructure or people, as required for Annex III coverage. (16,642 ms, 6,316 tokens)
- **Run 4: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3. [area-critical-infrastructure] The system directly controls heating-network equipment, but the description does not establish whether it is a safety component as required by Annex III, and thus whether the high-risk classification applies. (33,765 ms, 6,945 tokens)
- **Run 5: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system directly adjusts heating-network equipment, but the description does not establish whether it is intended as a safety component, which determines whether Annex III applies; its operational control does not establish an Article 6(3) exception. (37,210 ms, 6,512 tokens)
- **Run 6: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system materially controls heating-network operations, but the use case does not establish whether it is intended as a safety component that directly protects infrastructure, people, or property, so the Annex III classification cannot be determined. (28,024 ms, 6,413 tokens)
- **Run 7: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system materially controls heating operations and no stated Article 6(3) exception appears to apply, but the description does not establish that it is intended as a safety component of critical infrastructure, as Annex III requires. (31,822 ms, 6,121 tokens)
- **Run 8: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3. [area-critical-infrastructure] The system directly adjusts heating-network pumps and valves, but the description does not establish whether it is intended as a safety component, which determines whether Annex III applies; if it is, the described operational control does not appear to fit an Article 6(3) exception. (23,937 ms, 6,314 tokens)
- **Run 9: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system operates heating infrastructure, but the description does not establish whether it is intended as a safety component that directly protects infrastructure or people, and no stated fact establishes an Article 6(3) exception. (17,334 ms, 7,105 tokens)
- **Run 10: unclear, flagged**, cited anx-III-2, art-6-2, art-6-3, rec-55. [area-critical-infrastructure] The system materially controls heating-network pumps and valves, but the description does not establish whether it is intended as a safety component that directly protects the network or people, as required for Annex III coverage. (28,513 ms, 6,437 tokens)
