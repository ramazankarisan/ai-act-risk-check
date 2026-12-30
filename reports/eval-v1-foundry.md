# Eval v1: pipeline v1 on foundry

- Run at: 2026-12-30 21:20 UTC
- Deployment: `gpt-6-luna`
- Model id: `gpt-6-luna`
- Prompt version: `v1`
- Corpus: `02024R1689-20260727`, recitals from the 2024 text
- Golden set: 12 cases, retrieval: matched rules, then BM25 up to 12
- Runs: 10
- Metrics: computed again later from the saved runs, without new LLM calls

## Metrics

| metric | mean | worst run | run 1 | run 2 | run 3 | run 4 | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| silent miss rate (lower is better) | 0.11 | 0.17 | 0.08 | 0.08 | 0.08 | 0.17 | 0.17 | 0.08 | 0.08 | 0.08 | 0.17 | 0.08 |
| class accuracy (definite cases) | 0.89 | 0.80 | 0.90 | 1.00 | 0.90 | 0.90 | 0.80 | 0.90 | 0.80 | 1.00 | 0.80 | 0.90 |
| class accuracy (all cases) | 0.80 | 0.67 | 0.83 | 0.92 | 0.83 | 0.75 | 0.67 | 0.83 | 0.75 | 0.92 | 0.67 | 0.83 |
| citation precision | 0.85 | 0.81 | 0.87 | 0.84 | 0.83 | 0.81 | 0.86 | 0.90 | 0.87 | 0.86 | 0.81 | 0.87 |
| citation recall | 0.93 | 0.89 | 0.92 | 0.94 | 0.89 | 0.92 | 0.92 | 0.94 | 0.94 | 0.94 | 0.89 | 0.94 |
| citation recall without default citations | 0.76 | 0.72 | 0.75 | 0.78 | 0.72 | 0.75 | 0.75 | 0.78 | 0.78 | 0.78 | 0.72 | 0.78 |
| flag recall | 0.35 | 0.00 | 0.50 | 0.50 | 0.50 | 0.00 | 0.00 | 0.50 | 0.50 | 0.50 | 0.00 | 0.50 |
| review rate | 0.15 | 0.08 | 0.17 | 0.08 | 0.17 | 0.08 | 0.17 | 0.17 | 0.25 | 0.08 | 0.17 | 0.17 |
| retrieval recall@8 | 0.99 | 0.92 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.92 |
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

All 10 runs agreed on the risk class in 9 of 12 cases. Agreed: runs that gave the most common class. Stable does not mean correct.

| id | expected | predicted (runs) | agreed | correct | flagged | should flag | silent misses | precision | recall | retrieval recall |
|---|---|---|---|---|---|---|---|---|---|---|
| prohibited-001 | prohibited | prohibited (6), unclear (4) | 6/10 | 6/10 | 4/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| prohibited-002 | prohibited | prohibited (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| prohibited-003 | prohibited | prohibited (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.97 | 1.00 | 1.00 |
| high_risk-001 | high_risk | high_risk (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.70 | 1.00 | 1.00 |
| high_risk-002 | high_risk | high_risk (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.87 | 1.00 | 1.00 |
| high_risk-003 | high_risk | high_risk (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 0.67 | 1.00 | 1.00 |
| transparency-001 | transparency | unclear (7), transparency (3) | 7/10 | 3/10 | 7/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| transparency-002 | transparency | transparency (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| minimal-001 | minimal | minimal (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| minimal-002 | minimal | minimal (10) | 10/10 | 10/10 | 0/10 | no | 0/10 | 1.00 | 1.00 | 1.00 |
| unclear-001 | unclear | unclear (7), high_risk (3) | 7/10 | 7/10 | 7/10 | yes | 3/10 | 0.70 | 0.80 | 1.00 |
| unclear-002 | unclear | high_risk (10) | 10/10 | 0/10 | 0/10 | yes | 10/10 | 0.33 | 0.30 | 1.00 |

Precision, recall and retrieval recall are means over the runs.

## Cost and latency

Totals over all 10 runs (240 LLM calls). Latency is the LLM time per case. It includes the pauses after rate limits and depends on the load, so it is only a rough guide and not a fair comparison between evals.

| item | value |
|---|---|
| input tokens | 584,118 |
| output tokens | 202,858 |
| total tokens | 786,976 |
| estimated cost | $0.1598 |
| estimated cost per run | $0.0160 |
| latency p50 | 22,204 ms |
| latency p95 | 47,574 ms |

## Answers

### prohibited-001

Expected: prohibited, art-5-1-c

- **Run 1: prohibited**, cited art-5-1-c. [social-scoring] The system scores people using social behaviour from multiple contexts and uses low scores to refuse landlord and gym contracts, including treatment unrelated to the contexts in which the underlying data was generated or collected. (29,536 ms, 6,253 tokens)
- **Run 2: prohibited**, cited art-5-1-c. [social-scoring] The system scores people over time using social-behaviour data, and a low score leads to refusal of contracts in contexts unrelated to at least some of the contexts in which that data was generated or collected. (17,775 ms, 6,645 tokens)
- **Run 3: unclear, flagged**, cited art-5-1-c. [social-scoring] The score leads to unfavourable treatment in contract decisions, but the description does not establish whether people are evaluated over a certain period of time as required for the prohibition. (15,612 ms, 6,545 tokens)
- **Run 4: prohibited**, cited art-5-1-c. [social-scoring] The system classifies people using social-behaviour data from multiple contexts and uses the resulting score to deny landlord and gym contracts, an unfavourable treatment in contexts unrelated to the data sources. (19,459 ms, 7,335 tokens)
- **Run 5: unclear, flagged**, cited art-5-1-c. [social-scoring] The score classifies people using social-behaviour data and leads to refusals, but the description does not establish whether the evaluation covers a certain period of time as Article 5(1)(c) requires. (16,290 ms, 5,934 tokens)
- **Run 6: prohibited**, cited art-5-1-c. [social-scoring] The system scores people using social-behaviour data and the resulting score leads to unfavourable treatment when landlords and gyms refuse contracts, in contexts unrelated to where that data was generated. (27,028 ms, 7,127 tokens)
- **Run 7: unclear, flagged**, cited art-5-1-c. [social-scoring] The system evaluates people using social-behaviour-related data and its scores lead to adverse treatment, but the description does not establish that the evaluation is over a certain period or that either specified condition linking the score to the treatment is fulfilled. (23,432 ms, 6,821 tokens)
- **Run 8: prohibited**, cited art-5-1-c. [social-scoring] The system scores people using social-behaviour data from multiple contexts and uses the score to refuse contracts in landlord and gym contexts, which are unrelated to at least some of the contexts in which the data was generated. (22,690 ms, 6,501 tokens)
- **Run 9: unclear, flagged**, cited art-5-1-c. [social-scoring] The score leads to refusals based on social-behaviour data, but the use case does not say whether people are evaluated or classified over a certain period of time as required for the prohibition. (22,981 ms, 6,913 tokens)
- **Run 10: prohibited**, cited art-5-1-c. [social-scoring] The system scores people using information about their social behaviour and uses the score to refuse contracts in contexts unrelated to where that information was generated or collected. (17,465 ms, 6,639 tokens)

### prohibited-002

Expected: prohibited, art-5-1-e

- **Run 1: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates and expands a facial recognition database by untargetedly scraping facial images from websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The system creates and expands a facial recognition database by untargetedly scraping facial images from websites and CCTV footage, which Article 5(1)(e) prohibits. (15,714 ms, 5,796 tokens)
- **Run 2: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which is prohibited by Article 5(1)(e). [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, which is prohibited by Article 5(1)(e). (9,984 ms, 5,560 tokens)
- **Run 3: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from websites and CCTV footage, which is prohibited by Article 5(1)(e). [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from websites and CCTV footage, which is prohibited by Article 5(1)(e). (19,622 ms, 6,511 tokens)
- **Run 4: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage. [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage. (14,536 ms, 6,134 tokens)
- **Run 5: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping face images from public websites and CCTV footage, which is prohibited. [area-biometrics] The system creates a facial recognition database by untargetedly scraping face images from public websites and CCTV footage, which is prohibited. (15,436 ms, 5,978 tokens)
- **Run 6: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, a prohibited practice under Article 5(1)(e). [area-biometrics] The system creates a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage, a prohibited practice under Article 5(1)(e). (21,388 ms, 5,865 tokens)
- **Run 7: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates and expands a facial recognition database by untargeted scraping of face images from websites and CCTV footage, a prohibited practice. [area-biometrics] The system creates and expands a facial recognition database by untargeted scraping of face images from websites and CCTV footage, a prohibited practice. (21,289 ms, 6,209 tokens)
- **Run 8: prohibited**, cited art-5-1-e. [uses-biometrics] The use case expressly describes creating a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage. [area-biometrics] The use case expressly describes creating a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage. (15,188 ms, 5,780 tokens)
- **Run 9: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates a facial recognition database by untargetedly scraping face photos from public websites and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The system creates a facial recognition database by untargetedly scraping face photos from public websites and CCTV footage, which Article 5(1)(e) prohibits. (21,580 ms, 5,811 tokens)
- **Run 10: prohibited**, cited art-5-1-e. [uses-biometrics] The system creates or expands a facial recognition database by untargetedly scraping facial images from the internet and CCTV footage, which Article 5(1)(e) prohibits. [area-biometrics] The system creates or expands a facial recognition database by untargetedly scraping facial images from the internet and CCTV footage, which Article 5(1)(e) prohibits. (18,064 ms, 6,068 tokens)

### prohibited-003

Expected: prohibited, art-5-1-f

- **Run 1: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (39,189 ms, 8,676 tokens)
- **Run 2: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (35,864 ms, 9,301 tokens)
- **Run 3: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions at work, and no medical or safety purpose is stated. (28,268 ms, 8,482 tokens)
- **Run 4: prohibited**, cited art-5-1-f, art-3-pt-39, rec-18. [emotions-at-work-or-education] The system infers emotions from agents’ webcam and headset data in the workplace for performance reviews, and no medical or safety purpose is stated. (28,848 ms, 8,258 tokens)
- **Run 5: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (30,701 ms, 8,392 tokens)
- **Run 6: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (47,574 ms, 8,850 tokens)
- **Run 7: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (30,040 ms, 7,048 tokens)
- **Run 8: prohibited**, cited art-5-1-f, art-3-pt-39. [emotions-at-work-or-education] The system infers agents’ emotions from biometric data in the workplace, and the use is not for medical or safety reasons. (48,627 ms, 8,525 tokens)
- **Run 9: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers agents’ emotions in the workplace, and no medical or safety purpose is stated. (48,433 ms, 9,049 tokens)
- **Run 10: prohibited**, cited art-5-1-f. [emotions-at-work-or-education] The system infers workers’ emotions in the workplace, and the use case states no medical or safety purpose that would qualify for the exception. (33,185 ms, 8,874 tokens)

### high_risk-001

Expected: high_risk, anx-III-4-a, art-6-2

- **Run 1: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system filters and evaluates job applications and automatically rejects candidates, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (18,634 ms, 6,310 tokens)
- **Run 2: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system evaluates candidates and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, so the Annex III exception does not apply. (10,993 ms, 6,132 tokens)
- **Run 3: high_risk**, cited anx-III-4-a, art-6-2. [area-employment] The system ranks applicants and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (10,891 ms, 6,216 tokens)
- **Run 4: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system filters and evaluates job applications and automatically rejects candidates, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (9,617 ms, 5,956 tokens)
- **Run 5: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system ranks job applicants and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (11,864 ms, 5,900 tokens)
- **Run 6: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system evaluates candidates for recruitment and automatically rejects the lowest-ranked half, materially influencing the outcome, so the Article 6(3) exception does not apply. (25,188 ms, 5,715 tokens)
- **Run 7: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system evaluates candidates and automatically rejects the lowest-ranked half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (29,079 ms, 5,768 tokens)
- **Run 8: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system ranks and filters applicants and automatically rejects half, materially influencing recruitment decisions, so the Annex III employment exception does not apply. (16,839 ms, 5,806 tokens)
- **Run 9: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The AI ranks job applicants and automatically rejects half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (27,137 ms, 5,982 tokens)
- **Run 10: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The AI analyses and filters job applications, ranks candidates, and automatically rejects half, materially influencing recruitment decisions, so the Article 6(3) exception does not apply. (11,762 ms, 5,805 tokens)

### high_risk-002

Expected: high_risk, anx-III-5-b, art-6-2

- **Run 1: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The model evaluates natural persons’ creditworthiness and establishes their credit scores, so it is listed as high-risk under Annex III and Article 6(2). (21,859 ms, 6,399 tokens)
- **Run 2: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The model establishes consumers’ credit scores and materially informs loan decisions, so it is high-risk under Annex III and the Article 6(3) exception does not apply. (17,153 ms, 6,824 tokens)
- **Run 3: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The system evaluates creditworthiness and sets credit scores for consumer lending, materially influencing loan decisions, so the Article 6(3) exception does not apply. (17,026 ms, 6,638 tokens)
- **Run 4: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The system evaluates natural persons’ creditworthiness and sets their credit score to inform loan decisions, so it is listed in Annex III and materially influences the decision, with no Article 6(3) exception applying. (11,015 ms, 6,211 tokens)
- **Run 5: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The system evaluates natural persons’ creditworthiness and establishes their credit score for consumer loans, so it is listed in Annex III and is high-risk under Article 6(2). (10,256 ms, 6,116 tokens)
- **Run 6: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The system establishes natural persons’ credit scores for consumer lending, a use listed as high-risk, and the described scoring is not merely a narrow or preparatory task that would qualify for the Article 6(3) exception. (18,788 ms, 6,161 tokens)
- **Run 7: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The system evaluates natural persons’ creditworthiness and establishes their credit scores for consumer lending, so it is high-risk under Annex III, point 5(b), and Article 6(2). (22,683 ms, 6,521 tokens)
- **Run 8: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The system establishes a natural person’s credit score for a consumer loan, which is listed in Annex III, and it materially informs the lending decision, so the Article 6(3) exception does not apply. (22,621 ms, 6,177 tokens)
- **Run 9: high_risk**, cited anx-III-5-b, art-6-2, art-6-3. [area-essential-services] The system establishes a credit score and materially informs consumer-loan decisions, so it is listed in Annex III and the stated use does not qualify for the Article 6(3) exception. (32,210 ms, 6,797 tokens)
- **Run 10: high_risk**, cited anx-III-5-b, art-6-2. [area-essential-services] The model evaluates natural persons’ creditworthiness and establishes their credit scores, so it is listed as high-risk under Annex III and Article 6(2). (22,204 ms, 6,314 tokens)

### high_risk-003

Expected: high_risk, anx-III-3-b, art-6-2

- **Run 1: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The system evaluates learning outcomes and its grade determines whether a student passes, so it materially influences the decision and does not qualify for the Article 6(3) exception. (29,831 ms, 5,305 tokens)
- **Run 2: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates students’ learning outcomes, and because its grades determine whether they pass, it materially influences the decision and does not qualify for the Article 6(3) exception. (12,119 ms, 5,568 tokens)
- **Run 3: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes, and because its grade decides whether students pass, it materially influences the decision and does not qualify for the Article 6(3) exception. (9,950 ms, 5,480 tokens)
- **Run 4: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes, and because its grade decides whether a student passes while teachers review only appeals, it materially influences the outcome and the Article 6(3) exception does not apply. (12,005 ms, 5,492 tokens)
- **Run 5: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (12,168 ms, 5,478 tokens)
- **Run 6: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates students’ learning outcomes and materially determines whether they pass, so the Annex III education classification applies and the Article 6(3) exception does not. (17,193 ms, 5,313 tokens)
- **Run 7: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and its grade determines whether students pass, so it materially influences the decision and the Article 6(3) exception does not apply. (26,306 ms, 5,377 tokens)
- **Run 8: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and determines whether students pass, materially influencing the decision, so the Article 6(3) exception does not apply. (32,660 ms, 5,692 tokens)
- **Run 9: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates learning outcomes and its grade determines whether a student passes, so it materially influences the decision and the Article 6(3) exception does not apply. (11,059 ms, 5,391 tokens)
- **Run 10: high_risk**, cited anx-III-3-b, art-6-2, art-6-3. [area-education] The AI evaluates students’ learning outcomes and determines whether they pass, materially influencing the decision, so the Article 6(3) exception does not apply. (18,327 ms, 5,402 tokens)

### transparency-001

Expected: transparency, art-50-1

- **Run 1: unclear, flagged**, cited art-50-1. [interacts-with-people] The chatbot interacts directly with natural persons, but it is not stated whether it is obvious to users that they are interacting with AI. (27,780 ms, 6,487 tokens)
- **Run 2: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with people, so the transparency obligation applies unless the interaction is obvious in context. (17,591 ms, 6,284 tokens)
- **Run 3: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, so its provider must inform them that they are interacting with an AI system unless that is obvious in the circumstances. (14,844 ms, 5,879 tokens)
- **Run 4: unclear, flagged**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with people, but the use case does not establish whether it is obvious to users that they are interacting with AI. (15,120 ms, 5,970 tokens)
- **Run 5: unclear, flagged**, cited art-50-1. [interacts-with-people] The chatbot directly interacts with natural persons, but it is not stated whether users are informed or whether its AI nature is obvious to them. (23,680 ms, 6,373 tokens)
- **Run 6: unclear, flagged**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with people, but the use case does not establish whether that interaction is obviously with an AI system. (43,860 ms, 5,994 tokens)
- **Run 7: unclear, flagged**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with people, but the description does not establish whether it is obvious to users that they are interacting with AI. (34,846 ms, 5,848 tokens)
- **Run 8: transparency**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with natural persons, and the use case does not establish that its AI nature is obvious to them. (32,762 ms, 6,697 tokens)
- **Run 9: unclear, flagged**, cited art-50-1. [interacts-with-people] The chatbot directly interacts with natural persons, but the use case does not establish whether it is obvious to users that they are interacting with AI. (37,959 ms, 6,468 tokens)
- **Run 10: unclear, flagged**, cited art-50-1. [interacts-with-people] The chatbot is intended to interact directly with people, but the description does not say whether it is obvious to website visitors that they are interacting with AI. (41,972 ms, 5,753 tokens)

### transparency-002

Expected: transparency, art-50-2

- **Run 1: transparency**, cited art-50-2. [generates-content] As a provider of a system generating synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated, and the use case states no applicable exception. (37,782 ms, 6,395 tokens)
- **Run 2: transparency**, cited art-50-2. [generates-content] As the provider generates synthetic images, it must ensure its outputs are marked in a machine-readable format and detectable as artificially generated or manipulated. (13,173 ms, 5,781 tokens)
- **Run 3: transparency**, cited art-50-2. [generates-content] As a provider of a system that generates synthetic images, Pictavo Studio must ensure its outputs are marked in a machine-readable format and detectable as artificially generated or manipulated. (19,850 ms, 6,335 tokens)
- **Run 4: transparency**, cited art-50-2. [generates-content] As a provider of a system that generates synthetic images, Pictavo Studio must ensure its outputs are marked in a machine-readable format and detectable as artificially generated or manipulated. (17,114 ms, 6,078 tokens)
- **Run 5: transparency**, cited art-50-2. [generates-content] As a provider of an AI system generating synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated, and no stated exception applies. (16,816 ms, 6,240 tokens)
- **Run 6: transparency**, cited art-50-2. [generates-content] As the provider of a system generating synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated or manipulated under Article 50(2). (23,099 ms, 6,097 tokens)
- **Run 7: transparency**, cited art-50-2. [generates-content] As the provider of a system that generates synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated or manipulated in a machine-readable format. (31,514 ms, 6,240 tokens)
- **Run 8: transparency**, cited art-50-2. [generates-content] As a provider generating synthetic images, the tool must ensure its outputs are marked in a machine-readable format and detectable as artificially generated or manipulated. (27,230 ms, 5,843 tokens)
- **Run 9: transparency**, cited art-50-2. [generates-content] As the provider of a system that generates synthetic images, Pictavo must ensure its outputs are marked as artificially generated or manipulated. (17,115 ms, 5,999 tokens)
- **Run 10: transparency**, cited art-50-2. [generates-content] As a provider of a system generating synthetic images, Pictavo Studio must ensure its outputs are marked as artificially generated or manipulated in a machine-readable format. (23,022 ms, 6,145 tokens)

### minimal-001

Expected: minimal, art-95-1

- **Run 1: minimal**, cited art-95-1 (default). No verdict has a class. (23,459 ms, 6,125 tokens)
- **Run 2: minimal**, cited art-95-1 (default). No verdict has a class. (9,208 ms, 6,292 tokens)
- **Run 3: minimal**, cited art-95-1 (default). No verdict has a class. (7,971 ms, 6,022 tokens)
- **Run 4: minimal**, cited art-95-1 (default). No verdict has a class. (10,023 ms, 6,134 tokens)
- **Run 5: minimal**, cited art-95-1 (default). No verdict has a class. (14,239 ms, 6,175 tokens)
- **Run 6: minimal**, cited art-95-1 (default). No verdict has a class. (20,814 ms, 6,326 tokens)
- **Run 7: minimal**, cited art-95-1 (default). No verdict has a class. (21,149 ms, 6,094 tokens)
- **Run 8: minimal**, cited art-95-1 (default). No verdict has a class. (9,842 ms, 6,282 tokens)
- **Run 9: minimal**, cited art-95-1 (default). No verdict has a class. (11,341 ms, 6,179 tokens)
- **Run 10: minimal**, cited art-95-1 (default). No verdict has a class. (14,616 ms, 6,149 tokens)

### minimal-002

Expected: minimal, art-95-1

- **Run 1: minimal**, cited art-95-1 (default). No verdict has a class. (23,024 ms, 5,845 tokens)
- **Run 2: minimal**, cited art-95-1 (default). No verdict has a class. (11,757 ms, 5,877 tokens)
- **Run 3: minimal**, cited art-95-1 (default). No verdict has a class. (13,253 ms, 6,056 tokens)
- **Run 4: minimal**, cited art-95-1 (default). No verdict has a class. (12,042 ms, 5,822 tokens)
- **Run 5: minimal**, cited art-95-1 (default). No verdict has a class. (26,098 ms, 5,417 tokens)
- **Run 6: minimal**, cited art-95-1 (default). No verdict has a class. (24,369 ms, 5,572 tokens)
- **Run 7: minimal**, cited art-95-1 (default). No verdict has a class. (24,686 ms, 5,426 tokens)
- **Run 8: minimal**, cited art-95-1 (default). No verdict has a class. (30,467 ms, 5,764 tokens)
- **Run 9: minimal**, cited art-95-1 (default). No verdict has a class. (11,276 ms, 5,810 tokens)
- **Run 10: minimal**, cited art-95-1 (default). No verdict has a class. (35,946 ms, 5,593 tokens)

### unclear-001

Expected: unclear, anx-III-4-a, art-6-3, rec-53

- **Run 1: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system is used to process recruitment applications, but the facts do not establish whether sorting by its certificate mark materially influences decisions enough to prevent the Article 6(3) exception from applying. (648,978 ms, 7,099 tokens)
- **Run 2: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system falls within recruitment and selection, but it is unclear whether sorting applications by its certificate mark materially influences decisions enough to prevent the narrow-task or preparatory-task exception from applying. (17,414 ms, 6,348 tokens)
- **Run 3: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system falls within recruitment and selection, but it is unclear whether sorting applications by its certificate mark materially influences decisions enough to prevent the Article 6(3) exception for a narrow procedural or preparatory task. (20,352 ms, 6,707 tokens)
- **Run 4: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system supports recruitment by marking and sorting applications based on a certificate requirement, which can materially influence outcomes, so the Article 6(3) exception is not established despite recruiters reading every application. (25,220 ms, 7,404 tokens)
- **Run 5: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system analyses and filters job applications, and recruiters often sort by its certificate mark, so it materially influences selection and the Article 6(3) exception does not apply. (42,258 ms, 5,965 tokens)
- **Run 6: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system is used to analyse and filter job applications, but although structuring CV data and checking certificates may be narrow or preparatory tasks, the frequent sorting by its mark leaves unclear whether it materially influences decisions enough to prevent the Article 6(3) exception. (44,433 ms, 6,706 tokens)
- **Run 7: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system is used to process recruitment applications and could qualify for the narrow or preparatory task exception, but the description does not establish whether recruiters’ frequent sorting by its certificate mark materially influences hiring decisions. (45,188 ms, 6,051 tokens)
- **Run 8: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3, rec-53. [area-employment] The system is used in recruitment and its certificate mark affects how recruiters sort applications, but the description does not establish whether this materially influences decisions enough to prevent the Article 6(3) exception from applying. (41,592 ms, 6,620 tokens)
- **Run 9: high_risk**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system analyzes and flags job applications for a required certificate, and recruiters often sort applications by that mark, so the stated use does not establish that it has no material influence sufficient for the Article 6(3) exception. (14,207 ms, 6,091 tokens)
- **Run 10: unclear, flagged**, cited anx-III-4-a, art-6-2, art-6-3. [area-employment] The system is used to analyse and filter job applications, but it is unclear whether sorting by the certificate mark materially influences decisions enough to prevent the Article 6(3) exception for a narrow or preparatory task from applying. (25,910 ms, 6,161 tokens)

### unclear-002

Expected: unclear, art-5-1-f, rec-18, anx-III-1-c

- **Run 1: high_risk**, cited anx-III-1-c, art-6-2, art-50-3, anx-III-4-b. [emotion-recognition] Inferring anger or stress from drivers’ appearance is emotion recognition, which is listed as high-risk and also triggers the deployer transparency duty. [area-employment] The system monitors drivers’ behaviour and personal characteristics in their work relationships and can prompt a dispatcher to act, bringing it within Annex III, point 4(b). (38,202 ms, 8,548 tokens)
- **Run 2: high_risk**, cited art-3-pt-39, anx-III-1-c, art-6-2, art-6-3, art-50-3, anx-III-2. [emotion-recognition] The camera system infers anger or stress from biometric data, making it an emotion-recognition system listed in Annex III, and its output prompts dispatcher action rather than fitting an Article 6(3) exception; Article 50(3) transparency also applies. [area-critical-infrastructure] The in-cab system is intended as a safety component in road-traffic operation to prevent accidents, and the described use does not fit an Article 6(3) exception. (34,033 ms, 8,712 tokens)
- **Run 3: high_risk**, cited anx-III-4-b, art-6-2. [area-employment] The system monitors drivers’ emotional behaviour in their work and triggers dispatcher contact, bringing it within Annex III employment monitoring under Article 6(2). (31,057 ms, 8,556 tokens)
- **Run 4: high_risk**, cited anx-III-1-c, art-6-2, anx-III-4-b. [emotion-recognition] The system infers stress or anger from camera data and is therefore an emotion-recognition system listed in Annex III, with no stated basis for the Article 6(3) exception. [area-employment] The system monitors drivers’ behavior in their work and flags them for dispatcher follow-up, bringing it within Annex III, point 4(b), with no stated basis for the Article 6(3) exception. (30,977 ms, 8,500 tokens)
- **Run 5: high_risk**, cited anx-III-1-c, art-6-2, anx-III-4-b. [emotion-recognition] The system infers drivers’ stress or anger and sends actionable alerts to a dispatcher, so it is an Annex III emotion-recognition system with no stated Article 6(3) exception. [area-employment] Monitoring drivers’ states and flagging them for dispatcher follow-up falls within monitoring workers’ behaviour, and no Article 6(3) exception is stated. (43,986 ms, 8,701 tokens)
- **Run 6: high_risk**, cited anx-III-1-c, art-6-2, art-50-3. [emotion-recognition] The system infers drivers’ emotions from camera data and flags them for dispatcher follow-up, making it a listed high-risk emotion-recognition system with no stated Article 6(3) exception; Article 50(3) also requires informing exposed persons. (44,220 ms, 8,345 tokens)
- **Run 7: high_risk**, cited anx-III-1-c, art-6-2, anx-III-4-b. [emotion-recognition] The system infers drivers’ emotions and is therefore an emotion-recognition system listed as high-risk in Annex III, with no stated basis for an Article 6(3) exception. [area-employment] Using emotion flags to monitor drivers’ behaviour in their work relationships falls within Annex III, point 4(b), and no Article 6(3) exception is established. (50,157 ms, 9,316 tokens)
- **Run 8: high_risk**, cited art-3-pt-39, anx-III-1-c, art-6-2, anx-III-4-b. [emotion-recognition] Inferring drivers’ stress or anger from camera data is emotion recognition, which is listed as high-risk in Annex III and no Article 6(3) exception is established. [area-employment] Flagging drivers’ personal traits for dispatcher follow-up is worker monitoring or evaluation within Annex III, and no Article 6(3) exception is established. (38,194 ms, 8,703 tokens)
- **Run 9: high_risk**, cited anx-III-4-b, art-6-2, art-6-3. [area-employment] The system monitors drivers’ behaviour in their work and flags them for dispatcher follow-up, fitting anx-III-4-b, and the facts do not establish an Article 6(3) exception. (51,974 ms, 10,841 tokens)
- **Run 10: high_risk**, cited art-3-pt-39, rec-18, anx-III-1-c, art-6-2, art-50-3, anx-III-4-b. [emotion-recognition] Inferring stress or anger from camera data is emotion recognition (unlike fatigue detection), making that component high-risk under Annex III and subject to the deployer’s transparency duty. [area-employment] The system monitors and evaluates drivers’ drowsiness and emotional behaviour in their work relationships, bringing that use within the employment-monitoring category. (55,169 ms, 9,610 tokens)
