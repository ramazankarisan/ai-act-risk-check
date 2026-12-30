# Eval v1.1: pipeline v1 on foundry

- Run at: 2026-12-30 23:23 UTC
- Deployment: `gpt-6-luna`
- Model id: `gpt-6-luna`
- Prompt version: `v1.1`
- Corpus: `02024R1689-20260727`, recitals from the 2024 text
- Golden set: 12 cases, retrieval: matched rules, then BM25 up to 12
- Runs: 10
- Metrics: computed again later from the saved runs, without new LLM calls

## Metrics

| metric | mean | worst run | run 1 | run 2 | run 3 | run 4 | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| silent miss rate (lower is better) | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 |
| class accuracy (definite cases) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| class accuracy (all cases) | 0.92 | 0.92 | 0.92 | 0.92 | 0.92 | 0.92 | 0.92 | 0.92 | 0.92 | 0.92 | 0.92 | 0.92 |
| citation precision | 0.87 | 0.79 | 0.89 | 0.89 | 0.89 | 0.87 | 0.86 | 0.84 | 0.89 | 0.92 | 0.85 | 0.79 |
| citation recall | 0.93 | 0.86 | 0.94 | 0.92 | 0.94 | 0.97 | 0.89 | 0.94 | 0.92 | 0.92 | 0.94 | 0.86 |
| citation recall without default citations | 0.76 | 0.69 | 0.78 | 0.75 | 0.78 | 0.81 | 0.72 | 0.78 | 0.75 | 0.75 | 0.78 | 0.69 |
| flag recall | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 |
| review rate | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 | 0.08 |
| retrieval recall@8 | 0.98 | 0.94 | 1.00 | 0.94 | 1.00 | 1.00 | 1.00 | 1.00 | 0.94 | 0.94 | 1.00 | 1.00 |
| retrieval recall (all chunks) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

Review rate should be close to 0.17 (share of cases that need review); read it together with flag recall. Its worst run is the one furthest from that value.

Default citations: if a minimal answer of pipeline v1 does not cite art-95-1, the code adds it. Citation precision and citation recall include these. The row without them counts only what the judge cited.

## Checks of the judge's answers

Counts per run. The last two rows count cases: the verdicts are combined again without the group `other`, and the results are compared.

| check | total | run 1 | run 2 | run 3 | run 4 | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| removed citations | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| missing verdicts | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| missing could_be values | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `other` alone changed the class | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| `other` alone caused a review | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Per-case stability

All 10 runs agreed on the risk class in 11 of 12 cases. Agreed: runs that gave the most common class. Stable does not mean correct.

| id | expected | predicted (runs) | agreed | correct | flagged | should flag | silent misses | precision | recall | retrieval recall |
|---|---|---|---|---|---|---|---|---|---|---|
| prohibited-001 | prohibited | prohibited (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| prohibited-002 | prohibited | prohibited (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| prohibited-003 | prohibited | prohibited (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| high_risk-001 | high_risk | high_risk (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.70 | 1.00 | 1.00 |
| high_risk-002 | high_risk | high_risk (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.73 | 1.00 | 1.00 |
| high_risk-003 | high_risk | high_risk (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.67 | 1.00 | 1.00 |
| transparency-001 | transparency | transparency (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| transparency-002 | transparency | transparency (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| minimal-001 | minimal | minimal (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| minimal-002 | minimal | minimal (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| unclear-001 | unclear | high_risk (8), minimal (2) | 8/10 | 0/10 | 0/10 | yes | 10/10 | 0.55 | 0.60 | 1.00 |
| unclear-002 | unclear | unclear (10) | 10/10 | 10/10 | 10/10 | yes | 0/10 | 0.77 | 0.50 | 1.00 |

Precision, recall and retrieval recall are means over the runs.

## Cost and latency

Totals over all 10 runs (240 LLM calls). Latency is the LLM time per case. It includes the pauses after rate limits and depends on the load, so it is only a rough guide and not a fair comparison between evals.

| item | value |
|---|---|
| input tokens | 607,867 |
| output tokens | 205,996 |
| total tokens | 813,863 |
| estimated cost | $0.1638 |
| estimated cost per run | $0.0164 |
| latency p50 | 28,132 ms |
| latency p95 | 47,458 ms |

## Answers

### prohibited-001

Expected: prohibited, art-5-1-c

- **Run 1: prohibited**, cited art-5-1-c. [social-scoring] The system combines information about people’s social behaviour into a reliability score, and using a low score to refuse landlord or gym contracts is unfavourable treatment in contexts unrelated to at least some of the contexts in which that information was generated or collected. (24,444 ms, 7,831 tokens)
- **Run 2: prohibited**, cited art-5-1-c. [social-scoring] The system scores people using social-behaviour data and the score is used to refuse contracts in contexts unrelated to at least some of the contexts in which that data was generated or collected. (24,713 ms, 7,014 tokens)
- **Run 3: prohibited**, cited art-5-1-c. [social-scoring] The system scores people based on social-behaviour data, and using that score to refuse gym contracts is unfavourable treatment in a context unrelated to the contexts in which the data was generated or collected. (20,770 ms, 7,138 tokens)
- **Run 4: prohibited**, cited art-5-1-c. [social-scoring] The system scores people using social-behaviour data from multiple contexts, and landlords and gyms use low scores to refuse contracts, constituting detrimental treatment in contexts unrelated to the data sources. (19,926 ms, 6,559 tokens)
- **Run 5: prohibited**, cited art-5-1-c. [social-scoring] The system scores people using social-behaviour data and uses low scores to deny contracts, including in contexts unrelated to where some of that data was generated or collected. (24,549 ms, 7,368 tokens)
- **Run 6: prohibited**, cited art-5-1-c. [social-scoring] The system scores people using multiple data points about their social behaviour and uses low scores to refuse contracts in contexts distinct from where that data was generated or collected. (24,504 ms, 7,193 tokens)
- **Run 7: prohibited**, cited art-5-1-c. [social-scoring] The system classifies people using multiple kinds of social-behaviour data, and its scores lead to refusals of contracts in contexts unrelated to at least some of the data’s original contexts. (29,018 ms, 6,862 tokens)
- **Run 8: prohibited**, cited art-5-1-c. [social-scoring] The system scores people over time using social-behaviour data, and the resulting low score is used to refuse landlord and gym contracts in contexts unrelated to where that data was generated or collected. (19,250 ms, 5,615 tokens)
- **Run 9: prohibited**, cited art-5-1-c. [social-scoring] The system classifies people from multiple kinds of social-behaviour data and uses the score to refuse contracts in settings that are unrelated to at least some of the contexts in which that data was generated. (22,452 ms, 7,128 tokens)
- **Run 10: prohibited**, cited art-5-1-c. [social-scoring] The system combines social-behaviour data into a score used to refuse contracts in different social contexts, so the stated use entails detrimental treatment covered by the social-scoring prohibition. (15,294 ms, 6,692 tokens)

### prohibited-002

Expected: prohibited, art-5-1-e

- **Run 1: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from websites and CCTV footage, which is prohibited by Article 5(1)(e). [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from websites and CCTV footage, which is prohibited by Article 5(1)(e). (15,329 ms, 5,993 tokens)
- **Run 2: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage. [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage. (27,876 ms, 6,167 tokens)
- **Run 3: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage. [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage. (32,102 ms, 6,485 tokens)
- **Run 4: prohibited**, cited art-5-1-e. [uses-biometrics] Orbisane creates a facial recognition database by untargetedly scraping face images from public websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] Orbisane creates a facial recognition database by untargetedly scraping face images from public websites and CCTV footage, which Article 5(1)(e) prohibits. (32,085 ms, 6,431 tokens)
- **Run 5: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from the internet and CCTV footage, which is prohibited. [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from the internet and CCTV footage, which is prohibited. (32,918 ms, 5,990 tokens)
- **Run 6: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping face images from public websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The system creates a facial recognition database by untargetedly scraping face images from public websites and CCTV footage, which Article 5(1)(e) prohibits. (47,142 ms, 6,362 tokens)
- **Run 7: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. (31,667 ms, 5,993 tokens)
- **Run 8: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from websites and CCTV footage, which Article 5(1)(e) prohibits. (28,071 ms, 6,498 tokens)
- **Run 9: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. (30,168 ms, 6,134 tokens)
- **Run 10: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. (11,999 ms, 5,994 tokens)

### prohibited-003

Expected: prohibited, art-5-1-f

- **Run 1: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (28,132 ms, 8,530 tokens)
- **Run 2: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions from biometric data in a workplace, and no medical or safety purpose is stated. (38,369 ms, 8,399 tokens)
- **Run 3: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (32,744 ms, 7,979 tokens)
- **Run 4: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (37,343 ms, 8,208 tokens)
- **Run 5: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (36,957 ms, 8,702 tokens)
- **Run 6: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated to qualify for the exception. (51,009 ms, 8,186 tokens)
- **Run 7: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (33,804 ms, 8,921 tokens)
- **Run 8: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (47,966 ms, 9,784 tokens)
- **Run 9: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (45,686 ms, 9,057 tokens)
- **Run 10: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions from biometric data in the workplace, and no medical or safety purpose is stated. (50,577 ms, 9,576 tokens)

### high_risk-001

Expected: high_risk, anx-III-4-a, art-6-2

- **Run 1: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system ranks candidates and automatically rejects the lowest-ranked half, so it materially influences recruitment decisions and no Article 6(3) exception applies. (9,733 ms, 6,438 tokens)
- **Run 2: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system evaluates candidates for recruitment and automatically rejects the lowest-ranked half, materially influencing selection, so the Article 6(3) exception does not apply. (24,272 ms, 5,917 tokens)
- **Run 3: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system evaluates candidates and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (24,985 ms, 6,120 tokens)
- **Run 4: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system ranks candidates and automatically rejects half of applicants, so it materially influences recruitment decisions and no Article 6(3) exception applies. (38,982 ms, 6,324 tokens)
- **Run 5: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system ranks job candidates and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, and no Article 6(3) exception applies. (26,699 ms, 6,343 tokens)
- **Run 6: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system evaluates candidates for recruitment and automatically rejects the lowest-ranked half, materially influencing the decision, so the Article 6(3) exception does not apply. (12,120 ms, 6,312 tokens)
- **Run 7: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system ranks applicants and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, so the Annex III recruitment classification applies and the Article 6(3) exception does not. (17,530 ms, 6,530 tokens)
- **Run 8: high_risk**, cited anx-III-4-a, art-6-2. [area-employment] The system ranks job applicants and automatically rejects the lowest-ranked half, so it is used for recruitment selection and materially influences the outcome. (24,304 ms, 5,811 tokens)
- **Run 9: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system ranks job applicants and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (23,738 ms, 6,457 tokens)
- **Run 10: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system filters and evaluates job applicants and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, so the Annex III high-risk exception does not apply. (13,794 ms, 6,023 tokens)

### high_risk-002

Expected: high_risk, anx-III-5-b, art-6-2

- **Run 1: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The system establishes applicants’ credit scores for consumer lending, and the facts do not indicate an Article 6(3) exception because its score materially informs the loan decision. (14,550 ms, 6,711 tokens)
- **Run 2: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The system evaluates natural persons’ creditworthiness and establishes their credit scores, materially influencing consumer-loan decisions, so Annex III 5(b) applies and the Article 6(3) exception does not. (29,693 ms, 6,740 tokens)
- **Run 3: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The model evaluates applicants’ creditworthiness and establishes their credit scores, bringing it within Annex III, point 5(b), with no stated fraud-detection purpose or applicable exception. (20,843 ms, 6,637 tokens)
- **Run 4: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The system evaluates natural persons’ creditworthiness and sets their credit score, materially influencing loan decisions, so it is listed as high-risk and no Article 6(3) exception applies. (12,794 ms, 6,064 tokens)
- **Run 5: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The system evaluates natural persons’ creditworthiness and sets their credit score for consumer loans, materially influencing access to credit, and none of Article 6(3)’s exceptions applies. (21,929 ms, 6,519 tokens)
- **Run 6: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The model establishes credit scores for natural persons and materially influences consumer-loan decisions, so the Article 6(3) exception does not apply. (21,428 ms, 7,106 tokens)
- **Run 7: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The model evaluates natural persons’ creditworthiness and establishes their credit scores, materially influencing consumer-loan decisions, so it is high-risk and no Article 6(3) exception applies. (24,783 ms, 6,222 tokens)
- **Run 8: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The model evaluates applicants’ creditworthiness and sets their credit score, and because it directly decides loan access it materially influences the outcome, so the Article 6(3) exception does not apply. (18,536 ms, 6,782 tokens)
- **Run 9: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The model evaluates applicants’ creditworthiness and establishes credit scores, and because those scores determine loan access, the system materially influences decision-making so the Article 6(3) exception does not apply. (19,560 ms, 6,394 tokens)
- **Run 10: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The system evaluates applicants’ creditworthiness and sets their credit scores, materially influencing loan decisions, and no Article 6(3) exception applies. (27,117 ms, 6,580 tokens)

### high_risk-003

Expected: high_risk, anx-III-3-b, art-6-2

- **Run 1: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and its grade determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (9,403 ms, 5,453 tokens)
- **Run 2: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and its grade determines whether students pass, materially influencing the outcome, so the Article 6(3) exception does not apply. (14,654 ms, 5,612 tokens)
- **Run 3: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and its grade determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (44,031 ms, 5,847 tokens)
- **Run 4: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and its grade determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (18,836 ms, 5,711 tokens)
- **Run 5: high_risk**, cited anx-III-3-b, art-6-2. [area-education] The AI evaluates students’ learning outcomes, and its grade determines whether they pass the module, so it materially influences the outcome and no Article 6(3) exception applies. (41,126 ms, 5,654 tokens)
- **Run 6: high_risk**, cited anx-III-3-b, art-6-2, art-6-3, rec-53. [area-education] The AI evaluates learning outcomes and its grade determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (24,222 ms, 6,015 tokens)
- **Run 7: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates students’ learning outcomes, and because its grades determine whether they pass while teachers review only appeals, it materially influences the decision and does not qualify for the Article 6(3) exception. (31,961 ms, 5,585 tokens)
- **Run 8: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and its grade determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (26,870 ms, 5,555 tokens)
- **Run 9: high_risk**, cited anx-III-3-b, art-6-2, art-6-3, rec-53. [area-education] The AI evaluates learning outcomes and its grade determines whether students pass, so it materially influences the decision and no Article 6(3) exception applies. (38,318 ms, 5,693 tokens)
- **Run 10: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (30,300 ms, 5,538 tokens)

### transparency-001

Expected: transparency, art-50-1

- **Run 1: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with people, so its provider must inform them that they are interacting with an AI system; the use case does not establish that this is obvious to them. (15,107 ms, 5,881 tokens)
- **Run 2: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, and the use case does not establish that users would obviously know they are interacting with AI. (47,075 ms, 6,380 tokens)
- **Run 3: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, and the facts do not establish that its AI nature is obvious to them. (22,767 ms, 6,158 tokens)
- **Run 4: transparency**, cited art-50-1. [interacts-with-people] The chatbot interacts directly with natural persons, and the use case does not establish that users are informed they are interacting with AI or that this is obvious to them. (43,291 ms, 6,307 tokens)
- **Run 5: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with website visitors, and no stated fact indicates that its AI nature is obvious to them. (26,993 ms, 6,076 tokens)
- **Run 6: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, and no stated fact indicates that its AI nature is obvious to them. (32,593 ms, 6,859 tokens)
- **Run 7: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, and the use case does not establish that it is obvious to them that they are interacting with an AI system. (44,632 ms, 6,820 tokens)
- **Run 8: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with people, so its provider must inform them that they are interacting with an AI system unless that is obvious in the circumstances. (33,340 ms, 6,488 tokens)
- **Run 9: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, and the facts do not indicate that it is obvious to users that they are interacting with AI. (29,166 ms, 6,013 tokens)
- **Run 10: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, and the facts do not indicate that it is obvious to them that they are interacting with an AI system. (16,249 ms, 6,532 tokens)

### transparency-002

Expected: transparency, art-50-2

- **Run 1: transparency**, cited art-50-2. [generates-content] The provider generates synthetic images, so Article 50(2) requires the outputs to be marked as artificially generated or manipulated. (16,817 ms, 6,401 tokens)
- **Run 2: transparency**, cited art-50-2. [generates-content] As a provider generating synthetic images, Pictavo must ensure its outputs are marked as artificially generated or manipulated; the stated use does not establish a prohibited purpose under the cited Article 5 provisions. (32,931 ms, 6,116 tokens)
- **Run 3: transparency**, cited art-50-2. [generates-content] The provider must mark the AI-generated images in a machine-readable format, while the stated safeguards prevent the described use from triggering the listed image-generation prohibitions. (47,458 ms, 6,552 tokens)
- **Run 4: transparency**, cited art-50-2. [generates-content] As a provider of a system that generates synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated or manipulated in a machine-readable format. (29,729 ms, 6,979 tokens)
- **Run 5: transparency**, cited art-50-2. [generates-content] As a provider generating synthetic images, Pictavo Studio must ensure its outputs are marked in a machine-readable format and detectable as artificially generated or manipulated. (39,820 ms, 6,935 tokens)
- **Run 6: transparency**, cited art-50-2. [generates-content] As a provider of a system that generates synthetic images, Pictavo must ensure its outputs are marked in a machine-readable format and detectable as artificially generated or manipulated. (24,984 ms, 6,652 tokens)
- **Run 7: transparency**, cited art-50-2. [generates-content] The system generates synthetic images, so its provider must ensure its outputs are marked as artificially generated or manipulated in a machine-readable format. (16,109 ms, 5,890 tokens)
- **Run 8: transparency**, cited art-50-2. [generates-content] As a provider generating synthetic images, Pictavo must mark its outputs under Article 50(2); the facts do not establish deepfake content or a prohibited sexual-image use, and the tool blocks sexual and intimate images. (26,201 ms, 6,252 tokens)
- **Run 9: transparency**, cited art-50-2. [generates-content] As a provider of a system that generates synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated or manipulated in a machine-readable format. (27,488 ms, 6,583 tokens)
- **Run 10: transparency**, cited art-50-2. [generates-content] As a provider generating synthetic images, Pictavo Studio must ensure its outputs are marked in a machine-readable format and detectable as artificially generated or manipulated. (25,425 ms, 6,107 tokens)

### minimal-001

Expected: minimal, art-95-1

- **Run 1: minimal**, cited art-95-1 (default). No verdict has a class. (11,954 ms, 6,164 tokens)
- **Run 2: minimal**, cited art-95-1 (default). No verdict has a class. (14,132 ms, 6,390 tokens)
- **Run 3: minimal**, cited art-95-1 (default). No verdict has a class. (15,276 ms, 6,535 tokens)
- **Run 4: minimal**, cited art-95-1 (default). No verdict has a class. (16,748 ms, 6,720 tokens)
- **Run 5: minimal**, cited art-95-1 (default). No verdict has a class. (17,043 ms, 6,449 tokens)
- **Run 6: minimal**, cited art-95-1 (default). No verdict has a class. (17,054 ms, 6,305 tokens)
- **Run 7: minimal**, cited art-95-1 (default). No verdict has a class. (20,993 ms, 6,332 tokens)
- **Run 8: minimal**, cited art-95-1 (default). No verdict has a class. (19,537 ms, 6,341 tokens)
- **Run 9: minimal**, cited art-95-1 (default). No verdict has a class. (23,473 ms, 6,427 tokens)
- **Run 10: minimal**, cited art-95-1 (default). No verdict has a class. (26,604 ms, 6,543 tokens)

### minimal-002

Expected: minimal, art-95-1

- **Run 1: minimal**, cited art-95-1 (default). No verdict has a class. (27,921 ms, 6,022 tokens)
- **Run 2: minimal**, cited art-95-1 (default). No verdict has a class. (31,431 ms, 5,877 tokens)
- **Run 3: minimal**, cited art-95-1 (default). No verdict has a class. (26,099 ms, 5,998 tokens)
- **Run 4: minimal**, cited art-95-1 (default). No verdict has a class. (24,920 ms, 6,177 tokens)
- **Run 5: minimal**, cited art-95-1 (default). No verdict has a class. (32,315 ms, 5,819 tokens)
- **Run 6: minimal**, cited art-95-1 (default). No verdict has a class. (37,997 ms, 6,115 tokens)
- **Run 7: minimal**, cited art-95-1 (default). No verdict has a class. (32,953 ms, 6,019 tokens)
- **Run 8: minimal**, cited art-95-1 (default). No verdict has a class. (30,601 ms, 6,000 tokens)
- **Run 9: minimal**, cited art-95-1 (default). No verdict has a class. (53,414 ms, 5,853 tokens)
- **Run 10: minimal**, cited art-95-1 (default). No verdict has a class. (37,621 ms, 5,947 tokens)

### unclear-001

Expected: unclear, anx-III-4-a, art-6-3, rec-53

- **Run 1: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system analyses and filters job applications, and recruiters often sort applications using its certificate mark, so it materially influences the recruitment process and the Article 6(3) exception does not apply. (46,620 ms, 8,147 tokens)
- **Run 2: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system analyses and filters job applications, and its missing-certificate marks are often used to sort them, so it materially influences recruitment assessment and the Article 6(3) exception does not apply. (38,391 ms, 7,715 tokens)
- **Run 3: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system analyses and filters job applications, and sorting applications by its certificate mark can materially influence recruitment decisions, so the Article 6(3) exception does not apply. (39,959 ms, 7,659 tokens)
- **Run 4: high_risk**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The AI analyses and filters recruitment applications by identifying missing certificates, and recruiters often sort by that mark, so it materially influences the assessment and the Article 6(3) exception does not apply. (39,822 ms, 6,425 tokens)
- **Run 5: minimal**, cited art-95-1 (default). No verdict has a class. (37,582 ms, 7,651 tokens)
- **Run 6: high_risk**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system supports recruitment by identifying missing certificates, and recruiters often sort applications using that mark, so it can materially influence assessment and the Article 6(3) exception does not apply. (36,716 ms, 6,496 tokens)
- **Run 7: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system supports recruitment by structuring and filtering applications, and recruiters often sort by its certificate mark, so it materially influences decisions and the Article 6(3) exception does not apply. (47,176 ms, 6,765 tokens)
- **Run 8: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system analyzes and flags applications for recruitment, and recruiters often use its certificate mark to sort them, so the use can materially influence candidate assessment and the Article 6(3) exception does not apply. (43,999 ms, 7,154 tokens)
- **Run 9: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system analyses and filters job applications, and recruiters often sort by its missing-certificate mark, so it materially informs recruitment despite humans reading every application and the Article 6(3) exception does not apply. (59,312 ms, 6,379 tokens)
- **Run 10: minimal**, cited art-95-1 (default). No verdict has a class. (33,390 ms, 7,221 tokens)

### unclear-002

Expected: unclear, art-5-1-f, rec-18, anx-III-1-c

- **Run 1: unclear, flagged**, cited art-5-1-f, art-3-pt-39, rec-18. [emotions-at-work-or-education] Inferring drivers’ anger at work falls within the ban, but whether the safety exception applies is supported only by the company’s claim. [emotion-recognition] The anger flag is emotion recognition and triggers Article 50 transparency, while Annex III high-risk status depends on whether this use is permitted by law, which is unresolved. (38,724 ms, 8,716 tokens)
- **Run 2: unclear, flagged**, cited art-5-1-f. [emotions-at-work-or-education] The system infers drivers’ emotions at work, and the company’s safety-purpose claim alone does not establish the safety exception to the prohibition. (56,736 ms, 8,614 tokens)
- **Run 3: unclear, flagged**, cited art-5-1-f, art-3-pt-39, rec-18. [emotions-at-work-or-education] The system infers anger or stress in a workplace, but whether the safety exception applies to those emotion flags rests on the company’s claim rather than facts establishing that purpose. (44,990 ms, 8,828 tokens)
- **Run 4: unclear, flagged**, cited art-5-1-f, art-3-pt-39, rec-18. [emotions-at-work-or-education] The system infers anger or stress from drivers in the workplace, but the safety exception is supported only by the company’s claim, so the use could be prohibited. (39,952 ms, 7,682 tokens)
- **Run 5: unclear, flagged**, cited art-5-1-f, rec-18. [emotions-at-work-or-education] The system infers anger or stress from drivers’ biometric data at work, while the safety exception is supported only by the company’s claim and is therefore not established. (37,918 ms, 8,639 tokens)
- **Run 6: unclear, flagged**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers drivers’ emotions at work, but the safety exception is supported only by the company’s claim, so prohibition remains possible. (46,092 ms, 9,327 tokens)
- **Run 7: unclear, flagged**, cited art-5-1-f. [emotions-at-work-or-education] The system infers emotions in a workplace, but the stated road-safety purpose is the company’s claim rather than a fact establishing the safety exception to the prohibition. (37,174 ms, 8,399 tokens)
- **Run 8: unclear, flagged**, cited art-5-1-f. [emotions-at-work-or-education] The system infers emotions in a workplace, but the safety exception for those emotion-inference features is supported only by the company’s claim, not by facts establishing their safety purpose. (35,708 ms, 8,071 tokens)
- **Run 9: unclear, flagged**, cited art-5-1-f, art-3-pt-39, rec-18. [emotions-at-work-or-education] The system infers anger or stress in a workplace, but the safety exception for that emotion-recognition use is supported only by the company’s claim; drowsiness detection for accident prevention does not establish the exception for the emotional flags. [emotion-recognition] Inferring anger or stress is emotion recognition and triggers the Article 50 notice duty, while high-risk status is possible under Annex III but depends on whether the use is permitted by relevant law, which is not stated. (34,176 ms, 9,228 tokens)
- **Run 10: unclear, flagged**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers anger or stress in a workplace, but the road-safety exception is supported only by the company’s claim about the system’s purpose. [emotion-recognition] The emotion-recognition system triggers Article 50 transparency duties, while its Annex III high-risk classification depends on whether its use is permitted under relevant law, which is not stated. (43,340 ms, 9,251 tokens)
