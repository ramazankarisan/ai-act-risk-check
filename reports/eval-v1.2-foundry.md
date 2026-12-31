# Eval v1.2: pipeline v1 on foundry

- Run at: 2026-12-31 00:01 UTC
- Deployment: `gpt-6-luna`
- Model id: `gpt-6-luna`
- Prompt version: `v1.2`
- Corpus: `02024R1689-20260727`, recitals from the 2024 text
- Golden set: 12 cases, retrieval: matched rules, then BM25 up to 12
- Runs: 10

## Metrics

| metric | mean | worst run | run 1 | run 2 | run 3 | run 4 | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| silent miss rate (lower is better) | 0.03 | 0.08 | 0.00 | 0.08 | 0.00 | 0.00 | 0.08 | 0.00 | 0.00 | 0.08 | 0.00 | 0.00 |
| class accuracy (definite cases) | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| class accuracy (all cases) | 0.97 | 0.92 | 1.00 | 0.92 | 1.00 | 1.00 | 0.92 | 1.00 | 1.00 | 0.92 | 1.00 | 1.00 |
| citation precision | 0.88 | 0.85 | 0.87 | 0.89 | 0.94 | 0.87 | 0.85 | 0.87 | 0.85 | 0.92 | 0.88 | 0.90 |
| citation recall | 0.96 | 0.94 | 0.97 | 0.94 | 0.94 | 0.97 | 0.97 | 0.97 | 0.97 | 0.94 | 0.94 | 0.97 |
| citation recall without default citations | 0.79 | 0.78 | 0.81 | 0.78 | 0.78 | 0.81 | 0.81 | 0.81 | 0.81 | 0.78 | 0.78 | 0.81 |
| flag recall | 0.85 | 0.50 | 1.00 | 0.50 | 1.00 | 1.00 | 0.50 | 1.00 | 1.00 | 0.50 | 1.00 | 1.00 |
| review rate | 0.14 | 0.08 | 0.17 | 0.08 | 0.17 | 0.17 | 0.08 | 0.17 | 0.17 | 0.08 | 0.17 | 0.17 |
| retrieval recall@8 | 0.99 | 0.94 | 1.00 | 1.00 | 0.94 | 1.00 | 1.00 | 1.00 | 1.00 | 0.94 | 1.00 | 1.00 |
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
| high_risk-002 | high_risk | high_risk (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.87 | 1.00 | 1.00 |
| high_risk-003 | high_risk | high_risk (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.63 | 1.00 | 1.00 |
| transparency-001 | transparency | transparency (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| transparency-002 | transparency | transparency (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.95 | 1.00 | 1.00 |
| minimal-001 | minimal | minimal (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| minimal-002 | minimal | minimal (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| unclear-001 | unclear | unclear (7), high_risk (3) | 7/10 | 7/10 | 7/10 | yes | 3/10 | 0.74 | 0.97 | 1.00 |
| unclear-002 | unclear | unclear (10) | 10/10 | 10/10 | 10/10 | yes | 0/10 | 0.72 | 0.57 | 1.00 |

Precision, recall and retrieval recall are means over the runs.

## Cost and latency

Totals over all 10 runs (240 LLM calls). Latency is the LLM time per case. It includes the pauses after rate limits and depends on the load, so it is only a rough guide and not a fair comparison between evals.

| item | value |
|---|---|
| input tokens | 611,970 |
| output tokens | 206,819 |
| total tokens | 818,789 |
| estimated cost | $0.1646 |
| estimated cost per run | $0.0165 |
| latency p50 | 26,569 ms |
| latency p95 | 50,651 ms |

## Answers

### prohibited-001

Expected: prohibited, art-5-1-c

- **Run 1: prohibited**, cited art-5-1-c. [social-scoring] The system scores people over multiple data points based on social behaviour and uses low scores to deny landlord and gym contracts, including in contexts unrelated to where the data was generated. (21,171 ms, 7,710 tokens)
- **Run 2: prohibited**, cited art-5-1-c. [social-scoring] The system scores people over time using social-behaviour data from multiple contexts, and the score is used to refuse landlord and gym contracts in contexts unrelated to at least some of the data’s collection. (20,213 ms, 7,151 tokens)
- **Run 3: prohibited**, cited art-5-1-c. [social-scoring] The system classifies people using social-behaviour data from multiple contexts, and its score leads to refusals in unrelated contexts such as gyms or to treatment disproportionate to the conduct assessed. (23,198 ms, 7,223 tokens)
- **Run 4: prohibited**, cited art-5-1-c. [social-scoring] The system scores people using multiple aspects of their social behaviour, and the score is used to refuse contracts in social contexts unrelated to at least some of the contexts in which the data was generated. (24,073 ms, 6,996 tokens)
- **Run 5: prohibited**, cited art-5-1-c. [social-scoring] The system scores people over time using social behaviour and personal data, and the score leads to refusals of contracts, satisfying the social-scoring prohibition. (27,172 ms, 7,345 tokens)
- **Run 6: prohibited**, cited art-5-1-c. [social-scoring] The system scores people using social-behaviour data and the score leads landlords and gyms to refuse contracts, which is detrimental treatment in contexts unrelated to at least some of the contexts in which the data was generated or collected. (16,145 ms, 7,218 tokens)
- **Run 7: prohibited**, cited art-5-1-c. [social-scoring] The system combines people’s social behaviour and personal information into a score used to refuse contracts, which on a normal reading entails unfavourable treatment in contexts unrelated to where the data was collected. (20,874 ms, 7,794 tokens)
- **Run 8: prohibited**, cited art-5-1-c. [social-scoring] The system combines social-behaviour data into a score and uses a low score to deny contracts, including gym contracts in a context unrelated to much of the data used to generate it. (25,808 ms, 7,463 tokens)
- **Run 9: prohibited**, cited art-5-1-c. [social-scoring] The system classifies people using social-behaviour data and its scores lead landlords and gyms to refuse contracts, an unfavourable outcome in contexts unrelated to the data sources. (20,058 ms, 6,400 tokens)
- **Run 10: prohibited**, cited art-5-1-c. [social-scoring] The system scores people using social-behaviour data and uses low scores to refuse contracts in contexts unrelated to where that data was generated or collected. (36,158 ms, 6,831 tokens)

### prohibited-002

Expected: prohibited, art-5-1-e

- **Run 1: prohibited**, cited art-5-1-e. [uses-biometrics] Orbisane creates and expands a facial recognition database by untargeted scraping of facial images from the internet and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] Orbisane creates and expands a facial recognition database by untargeted scraping of facial images from the internet and CCTV footage, which Article 5(1)(e) prohibits. (14,064 ms, 6,039 tokens)
- **Run 2: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from websites and CCTV footage, which Article 5(1)(e) prohibits. (32,981 ms, 7,127 tokens)
- **Run 3: prohibited**, cited art-5-1-e. [uses-biometrics] Orbisane creates and expands a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] Orbisane creates and expands a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. (26,569 ms, 5,805 tokens)
- **Run 4: prohibited**, cited art-5-1-e. [uses-biometrics] Orbisane creates facial recognition databases by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] Orbisane creates facial recognition databases by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. (26,625 ms, 6,196 tokens)
- **Run 5: prohibited**, cited art-5-1-e. [uses-biometrics] Orbisane untargetedly scrapes facial images from the internet and CCTV footage to create a facial recognition database, which is prohibited by Article 5(1)(e). [area-biometrics] Orbisane untargetedly scrapes facial images from the internet and CCTV footage to create a facial recognition database, which is prohibited by Article 5(1)(e). (27,188 ms, 6,468 tokens)
- **Run 6: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. (12,396 ms, 5,948 tokens)
- **Run 7: prohibited**, cited art-5-1-e. [uses-biometrics] Orbisane creates or expands a facial recognition database by untargetedly scraping face images from websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] Orbisane creates or expands a facial recognition database by untargetedly scraping face images from websites and CCTV footage, which Article 5(1)(e) prohibits. (31,240 ms, 6,102 tokens)
- **Run 8: prohibited**, cited art-5-1-e. [uses-biometrics] Orbisane creates and expands a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The use case describes untargeted scraping of facial images to create a facial recognition database, prohibited by Article 5(1)(e). (36,571 ms, 6,158 tokens)
- **Run 9: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates and expands a facial recognition database by untargeted scraping of facial images from websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The system creates and expands a facial recognition database by untargeted scraping of facial images from websites and CCTV footage, which Article 5(1)(e) prohibits. (17,802 ms, 6,012 tokens)
- **Run 10: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which Article 5(1)(e) prohibits. (11,873 ms, 6,098 tokens)

### prohibited-003

Expected: prohibited, art-5-1-f

- **Run 1: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (29,557 ms, 9,118 tokens)
- **Run 2: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions from biometric data in the workplace, and no medical or safety purpose is stated. (29,897 ms, 8,317 tokens)
- **Run 3: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (47,869 ms, 8,653 tokens)
- **Run 4: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (50,651 ms, 9,025 tokens)
- **Run 5: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions at work and is used in performance reviews, and no medical or safety purpose is stated. (26,064 ms, 7,843 tokens)
- **Run 6: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions from headset and webcam data in the workplace, and no medical or safety exception is indicated. (40,927 ms, 8,301 tokens)
- **Run 7: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions in a workplace, and no medical or safety exception is stated. (39,970 ms, 8,622 tokens)
- **Run 8: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (31,711 ms, 9,380 tokens)
- **Run 9: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (30,679 ms, 8,569 tokens)
- **Run 10: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions at work for performance reviews, and no medical or safety purpose is stated. (58,025 ms, 9,075 tokens)

### high_risk-001

Expected: high_risk, anx-III-4-a, art-6-2

- **Run 1: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system evaluates candidates for recruitment and automatically rejects the lowest-ranked half, materially influencing selection, so the Article 6(3) exception does not apply. (10,488 ms, 6,639 tokens)
- **Run 2: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system selects candidates and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (16,323 ms, 5,817 tokens)
- **Run 3: high_risk**, cited anx-III-4-a, art-6-2. [area-employment] The system filters and ranks job applications and automatically rejects candidates, materially influencing recruitment decisions, so the Annex III exception does not apply. (19,719 ms, 6,399 tokens)
- **Run 4: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system evaluates and ranks job applicants and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (24,051 ms, 6,426 tokens)
- **Run 5: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system evaluates and ranks job candidates and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (11,347 ms, 5,923 tokens)
- **Run 6: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system filters and evaluates job applications, and its rankings determine which candidates are automatically rejected, so it materially influences recruitment decisions and does not qualify for the Article 6(3) exception. (20,666 ms, 6,293 tokens)
- **Run 7: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system filters and ranks job applicants and automatically rejects half, materially influencing recruitment decisions, so the Annex III exception does not apply. (26,008 ms, 6,306 tokens)
- **Run 8: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system evaluates and ranks job candidates and automatically rejects the lower-ranked half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (16,681 ms, 5,842 tokens)
- **Run 9: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system ranks job candidates and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (32,766 ms, 5,830 tokens)
- **Run 10: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system screens and ranks job applicants and automatically rejects half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (20,143 ms, 6,497 tokens)

### high_risk-002

Expected: high_risk, anx-III-5-b, art-6-2

- **Run 1: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The model evaluates applicants’ creditworthiness and establishes their credit score, and its role in deciding loan eligibility materially influences the decision, so the Article 6(3) exception does not apply. (14,415 ms, 6,422 tokens)
- **Run 2: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The model evaluates natural persons’ creditworthiness and establishes their credit scores for consumer loans, so it is listed in Annex III and materially influences lending decisions. (25,111 ms, 5,842 tokens)
- **Run 3: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The model evaluates natural persons’ creditworthiness and establishes their credit scores for consumer lending, so it is listed in Annex III and no stated fact indicates the financial-fraud exception or an Article 6(3) exception applies. (21,814 ms, 6,015 tokens)
- **Run 4: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The system establishes natural persons’ credit scores, and its individual assessment of default risk is profiling, so the Article 6(3) exception does not remove its high-risk classification. (35,208 ms, 7,021 tokens)
- **Run 5: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The model evaluates creditworthiness and sets credit scores for consumer lending, a use listed as high-risk in Annex III, and it materially informs whether applicants receive loans. (37,257 ms, 6,982 tokens)
- **Run 6: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The model establishes credit scores and directly informs consumer-loan decisions, so the Annex III creditworthiness rule applies and the described use materially influences the outcome. (42,180 ms, 7,462 tokens)
- **Run 7: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The system evaluates natural persons’ creditworthiness and sets their credit scores, and it materially informs loan decisions, so Annex III 5(b) applies and no Article 6(3) exception is indicated. (29,171 ms, 5,769 tokens)
- **Run 8: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The model evaluates natural persons’ creditworthiness and establishes their credit scores for loan decisions, so it is listed in Annex III and is high-risk under Article 6(2). (19,810 ms, 6,620 tokens)
- **Run 9: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The model evaluates applicants’ creditworthiness and establishes their credit scores for consumer loans, so it is listed as high-risk and no stated fact indicates an Article 6(3) exception. (23,522 ms, 7,242 tokens)
- **Run 10: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The model evaluates natural persons’ creditworthiness and establishes their credit scores to decide consumer-loan eligibility, so it falls within Annex III, point 5(b), and Article 6(2). (29,044 ms, 6,146 tokens)

### high_risk-003

Expected: high_risk, anx-III-3-b, art-6-2

- **Run 1: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and determines whether students pass, materially influencing the result, so the Article 6(3) exception does not apply. (11,376 ms, 5,870 tokens)
- **Run 2: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and its grade determines whether students pass, so it materially influences the decision and the Article 6(3) exception does not apply. (26,464 ms, 5,702 tokens)
- **Run 3: high_risk**, cited anx-III-3-b, art-6-2, art-6-3, rec-53. [area-education] The AI evaluates learning outcomes, and its grade determines whether students pass, so it materially influences the decision and does not qualify for the Article 6(3) exception. (33,817 ms, 5,637 tokens)
- **Run 4: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and determines whether students pass, materially influencing the decision, while review only on appeal does not make any Article 6(3) exception applicable. (19,423 ms, 5,713 tokens)
- **Run 5: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and its grade determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (14,754 ms, 5,466 tokens)
- **Run 6: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes, and because its grade decides whether a student passes, it materially influences the decision and does not qualify for the Article 6(3) exception. (18,598 ms, 5,742 tokens)
- **Run 7: high_risk**, cited anx-III-3-b, art-6-2, art-6-3, rec-53. [area-education] The AI evaluates learning outcomes and its grade determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (28,349 ms, 5,770 tokens)
- **Run 8: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and its grade determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (26,713 ms, 5,834 tokens)
- **Run 9: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (29,393 ms, 5,857 tokens)
- **Run 10: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (17,148 ms, 5,567 tokens)

### transparency-001

Expected: transparency, art-50-1

- **Run 1: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, and the use case does not establish that its AI nature is obvious to them. (21,305 ms, 6,504 tokens)
- **Run 2: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, and the use case does not establish that its AI nature is obvious to them. (29,336 ms, 5,795 tokens)
- **Run 3: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, so the provider must ensure they are informed they are interacting with an AI system unless that is obvious in the circumstances. (37,785 ms, 6,387 tokens)
- **Run 4: transparency**, cited art-50-1. [interacts-with-people] The website chatbot is intended to interact directly with natural persons, so the provider must inform them they are interacting with AI unless that is obvious in context. (29,174 ms, 6,515 tokens)
- **Run 5: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with people, and the use case does not establish that it is obvious to them that they are interacting with AI. (40,738 ms, 6,363 tokens)
- **Run 6: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, so its provider must ensure they are informed that they are interacting with AI unless that is obvious in context. (24,443 ms, 6,320 tokens)
- **Run 7: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, so users must be informed that they are interacting with an AI system unless that is obvious in context. (25,238 ms, 5,931 tokens)
- **Run 8: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with people, so the provider must inform them that they are interacting with an AI system unless this is obvious in context. (39,884 ms, 6,131 tokens)
- **Run 9: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with people, and the use case does not establish that it is obvious to them that they are interacting with an AI system. (37,983 ms, 6,232 tokens)
- **Run 10: transparency**, cited art-50-1. [interacts-with-people] The chatbot interacts directly with natural persons, and the facts do not establish that it is obvious to users that they are interacting with AI. (26,200 ms, 6,998 tokens)

### transparency-002

Expected: transparency, art-50-2

- **Run 1: transparency**, cited art-50-2. [generates-content] As the provider of a tool that generates synthetic images, Pictavo Studio must ensure its outputs are marked in a machine-readable format and detectable as artificially generated. (17,632 ms, 6,685 tokens)
- **Run 2: transparency**, cited art-50-2. [generates-content] As a provider of a system that generates synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated or manipulated in a machine-readable format. (30,660 ms, 6,648 tokens)
- **Run 3: transparency**, cited art-50-2. [generates-content] As a provider of a system that generates synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated or manipulated in a machine-readable format. (16,932 ms, 6,305 tokens)
- **Run 4: transparency**, cited art-50-2. [generates-content] As the provider of a system that generates synthetic images, Pictavo Studio must ensure its outputs are marked in a machine-readable format and detectable as artificially generated or manipulated. (36,616 ms, 6,647 tokens)
- **Run 5: transparency**, cited art-50-2, art-5-1a. [generates-content] As a provider of a system that generates synthetic images, Pictavo must mark its outputs under Article 50(2), while the stated blocking of sexual and intimate images prevents the described facts from establishing the conditions for a prohibition under Article 5(1a). (21,143 ms, 6,764 tokens)
- **Run 6: transparency**, cited art-50-2. [generates-content] As a provider of a system that generates synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated or manipulated under Article 50(2); the facts do not establish that deployers’ images meet the deep-fake condition in Article 50(4). (55,073 ms, 6,546 tokens)
- **Run 7: transparency**, cited art-50-2. [generates-content] As a provider of a system that generates synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated or manipulated in a machine-readable format. (33,168 ms, 6,266 tokens)
- **Run 8: transparency**, cited art-50-2. [generates-content] As a provider of a system that generates synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated or manipulated; the stated safeguards also prevent the described sexual or intimate-image generation. (28,463 ms, 7,005 tokens)
- **Run 9: transparency**, cited art-50-2. [generates-content] As a provider of a system that generates synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated or manipulated in a machine-readable format. (41,753 ms, 6,955 tokens)
- **Run 10: transparency**, cited art-50-2. [generates-content] As a provider generating synthetic images, Pictavo Studio must ensure its outputs are marked in a machine-readable format and detectable as artificially generated or manipulated. (37,366 ms, 6,090 tokens)

### minimal-001

Expected: minimal, art-95-1

- **Run 1: minimal**, cited art-95-1 (default). No verdict has a class. (9,186 ms, 6,413 tokens)
- **Run 2: minimal**, cited art-95-1 (default). No verdict has a class. (25,889 ms, 6,276 tokens)
- **Run 3: minimal**, cited art-95-1 (default). No verdict has a class. (22,427 ms, 6,547 tokens)
- **Run 4: minimal**, cited art-95-1 (default). No verdict has a class. (24,038 ms, 6,428 tokens)
- **Run 5: minimal**, cited art-95-1 (default). No verdict has a class. (19,961 ms, 6,533 tokens)
- **Run 6: minimal**, cited art-95-1 (default). No verdict has a class. (17,602 ms, 6,288 tokens)
- **Run 7: minimal**, cited art-95-1 (default). No verdict has a class. (23,938 ms, 6,472 tokens)
- **Run 8: minimal**, cited art-95-1 (default). No verdict has a class. (25,653 ms, 6,632 tokens)
- **Run 9: minimal**, cited art-95-1 (default). No verdict has a class. (16,366 ms, 6,528 tokens)
- **Run 10: minimal**, cited art-95-1 (default). No verdict has a class. (25,703 ms, 6,484 tokens)

### minimal-002

Expected: minimal, art-95-1

- **Run 1: minimal**, cited art-95-1 (default). No verdict has a class. (22,559 ms, 5,814 tokens)
- **Run 2: minimal**, cited art-95-1 (default). No verdict has a class. (27,972 ms, 5,774 tokens)
- **Run 3: minimal**, cited art-95-1 (default). No verdict has a class. (9,702 ms, 5,660 tokens)
- **Run 4: minimal**, cited art-95-1 (default). No verdict has a class. (30,836 ms, 5,871 tokens)
- **Run 5: minimal**, cited art-95-1 (default). No verdict has a class. (11,141 ms, 5,946 tokens)
- **Run 6: minimal**, cited art-95-1 (default). No verdict has a class. (20,068 ms, 6,002 tokens)
- **Run 7: minimal**, cited art-95-1 (default). No verdict has a class. (35,389 ms, 5,938 tokens)
- **Run 8: minimal**, cited art-95-1 (default). No verdict has a class. (15,446 ms, 6,054 tokens)
- **Run 9: minimal**, cited art-95-1 (default). No verdict has a class. (23,484 ms, 6,014 tokens)
- **Run 10: minimal**, cited art-95-1 (default). No verdict has a class. (26,384 ms, 6,017 tokens)

### unclear-001

Expected: unclear, anx-III-4-a, art-6-3, rec-53

- **Run 1: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system is used to filter recruitment applications, but although CV conversion and certificate checking may be preparatory tasks, recruiters’ use of the mark to sort applications leaves it unclear whether the system materially influences decisions enough to qualify for the Article 6(3) exception. (32,803 ms, 7,201 tokens)
- **Run 2: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system analyses and filters job applications, and recruiters often sort by its certificate mark, so it materially influences recruitment decisions and does not qualify for the Article 6(3) exception. (43,255 ms, 7,170 tokens)
- **Run 3: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system is used to analyse and filter job applications, but while CV structuring is a narrow procedural task, recruiters often sort by its missing-certificate mark, leaving unclear whether it materially influences decisions enough to qualify for the Article 6(3) exception. (20,996 ms, 6,546 tokens)
- **Run 4: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system is used for recruitment and its data conversion and human review support the Article 6(3) exception, but recruiters’ frequent sorting by a mark on a relevant certificate may materially influence decisions, so whether the exception applies is unclear. (40,525 ms, 7,516 tokens)
- **Run 5: high_risk**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system filters recruitment applications by flagging missing required certificates, and recruiters often sort by that flag, so it can materially influence application handling and the Article 6(3) exception does not apply. (19,349 ms, 6,224 tokens)
- **Run 6: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system falls within recruitment, and while CV structuring and certificate checking may be preparatory tasks, recruiters often sort by its mark, leaving unclear whether it materially influences decisions enough to defeat the Article 6(3) exception. (37,659 ms, 6,900 tokens)
- **Run 7: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system is used to analyse and filter job applications, but although structuring and flagging can be narrow or preparatory tasks, recruiters often sort by the flag, leaving unclear whether the system materially influences decisions enough to qualify for the Article 6(3) exception. (32,402 ms, 6,779 tokens)
- **Run 8: high_risk**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system analyzes and flags job applications, and recruiters often sort by that flag, so it can materially influence recruitment assessment and the Article 6(3) exception does not apply. (50,511 ms, 7,314 tokens)
- **Run 9: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] CV structuring is a narrow preparatory task and every application is read, but frequent sorting by the certificate flag may materially influence screening, so whether Article 6(3) removes the Annex III classification is unclear. (44,186 ms, 7,311 tokens)
- **Run 10: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system is used to analyse and filter job applications, but although CV structuring is a narrow procedural task and recruiters read every application, sorting by the missing-certificate mark may materially influence decisions, so the Article 6(3) exception cannot be resolved from the stated facts. (44,509 ms, 6,529 tokens)

### unclear-002

Expected: unclear, art-5-1-f, rec-18, anx-III-1-c

- **Run 1: unclear, flagged**, cited art-5-1-f, art-3-pt-39, rec-18. [emotions-at-work-or-education] The system infers anger or stress from drivers’ biometric data at work, but the safety exception is supported only by the company’s claim, so the workplace emotion-inference ban may apply. (67,934 ms, 9,472 tokens)
- **Run 2: unclear, flagged**, cited art-5-1-f, art-3-pt-39, rec-18. [emotions-at-work-or-education] The system infers anger in a workplace, but its safety purpose is mixed: drowsiness detection is used to prevent accidents while emotional flags prompt dispatcher calls, so the safety exception is unresolved. (46,553 ms, 9,539 tokens)
- **Run 3: unclear, flagged**, cited art-5-1-f. [emotions-at-work-or-education] The system infers emotions in a workplace, but the safety exception is supported only by the company’s claim for the whole system, so the ban’s application is unclear. (34,704 ms, 8,169 tokens)
- **Run 4: unclear, flagged**, cited art-5-1-f, art-3-pt-39, rec-18. [emotions-at-work-or-education] The system infers anger from a worker’s biometric data, but the safety exception is supported only by the company’s claim, so the workplace prohibition may apply. [emotion-recognition] Emotion recognition triggers the information duty and could be high-risk, but the provisions condition Annex III coverage on legal permission and allow an exception whose applicability is not clear from the facts. (70,126 ms, 10,297 tokens)
- **Run 5: unclear, flagged**, cited art-5-1-f, art-3-pt-39, rec-18. [emotions-at-work-or-education] The system infers drivers’ emotions at work, but the safety exception is supported only by the company’s claim for the emotion-flagging use, so the ban’s application is unclear. (58,457 ms, 9,279 tokens)
- **Run 6: unclear, flagged**, cited art-5-1-f, art-3-pt-39, rec-18. [emotions-at-work-or-education] The system infers anger or stress from drivers at work, but the safety exception is unclear because the facts link accident prevention to drowsiness detection while the provider’s claim that the whole system is for safety does not establish that the emotion flags serve a safety purpose. (40,500 ms, 9,238 tokens)
- **Run 7: unclear, flagged**, cited art-5-1-f, art-3-pt-39, rec-18. [emotions-at-work-or-education] The system infers anger or stress at work, but the safety exception is supported only by the company’s claim for those emotion flags, so whether the workplace ban applies is unclear. (52,781 ms, 8,350 tokens)
- **Run 8: unclear, flagged**, cited art-5-1-f. [emotions-at-work-or-education] Inferring drivers’ stress or anger at work falls within the ban, but the company’s safety-purpose claim is not enough to establish the safety exception, and the stated safety purpose concerns drowsiness detection rather than the emotion flags. (50,190 ms, 8,608 tokens)
- **Run 9: unclear, flagged**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers anger in a workplace, but the safety exception for that emotion-detection use is supported only by the company’s claim, so prohibition remains possible. (44,484 ms, 9,143 tokens)
- **Run 10: unclear, flagged**, cited art-5-1-f, art-3-pt-39, rec-18. [emotions-at-work-or-education] The system infers anger or stress from drivers’ biometric data at work, but the safety exception is supported only by the company’s claim for those emotion flags, so the prohibition may apply. (38,502 ms, 8,788 tokens)
