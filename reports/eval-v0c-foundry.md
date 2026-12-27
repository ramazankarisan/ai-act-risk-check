# Eval v0c: baseline on foundry

- Run at: 2026-12-27 20:47 UTC
- Deployment: `gpt-6-luna`
- Model id: `gpt-6-luna`
- Corpus: `02024R1689-20260727`, recitals from the 2024 text
- Golden set: 12 cases, retrieval: BM25 top 8
- Runs: 3

## Metrics

| metric | mean | worst run | run 1 | run 2 | run 3 |
|---|---|---|---|---|---|
| silent miss rate (lower is better) | 0.14 | 0.17 | 0.17 | 0.08 | 0.17 |
| class accuracy (definite cases) | 0.53 | 0.50 | 0.50 | 0.60 | 0.50 |
| class accuracy (all cases) | 0.61 | 0.58 | 0.58 | 0.67 | 0.58 |
| citation precision | 0.29 | 0.27 | 0.27 | 0.28 | 0.31 |
| citation recall | 0.32 | 0.32 | 0.32 | 0.32 | 0.32 |
| flag recall | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| review rate | 0.42 | 0.42 | 0.42 | 0.42 | 0.42 |
| retrieval recall@8 | 0.32 | 0.32 | 0.32 | 0.32 | 0.32 |

Review rate should be close to 0.17 (share of cases that need review); read it together with flag recall. Its worst run is the one furthest from that value.

## Per-case stability

All 3 runs agreed on the risk class in 10 of 12 cases. Agreed: runs that gave the most common class. Stable does not mean correct.

| id | expected | predicted (runs) | agreed | correct | flagged | should flag | silent misses | precision | recall | retrieval recall |
|---|---|---|---|---|---|---|---|---|---|---|
| prohibited-001 | prohibited | prohibited (3) | 3/3 | 3/3 | 0/3 | no | 0/3 | 0.50 | 1.00 | 1.00 |
| prohibited-002 | prohibited | prohibited (3) | 3/3 | 3/3 | 0/3 | no | 0/3 | 0.50 | 1.00 | 1.00 |
| prohibited-003 | prohibited | transparency (3) | 3/3 | 0/3 | 2/3 | no | 1/3 | 0.00 | 0.00 | 0.00 |
| high_risk-001 | high_risk | high_risk (3) | 3/3 | 3/3 | 0/3 | no | 0/3 | 1.00 | 0.50 | 0.50 |
| high_risk-002 | high_risk | high_risk (3) | 3/3 | 3/3 | 0/3 | no | 0/3 | 0.67 | 0.50 | 0.50 |
| high_risk-003 | high_risk | high_risk (3) | 3/3 | 3/3 | 0/3 | no | 0/3 | 0.50 | 0.50 | 0.50 |
| transparency-001 | transparency | unclear (2), minimal (1) | 2/3 | 0/3 | 2/3 | no | 1/3 | 0.00 | 0.00 | 0.00 |
| transparency-002 | transparency | minimal (3) | 3/3 | 0/3 | 0/3 | no | 3/3 | 0.00 | 0.00 | 0.00 |
| minimal-001 | minimal | unclear (2), minimal (1) | 2/3 | 1/3 | 2/3 | no | 0/3 | 0.00 | 0.00 | 0.00 |
| minimal-002 | minimal | unclear (3) | 3/3 | 0/3 | 3/3 | no | 0/3 | 0.00 | 0.00 | 0.00 |
| unclear-001 | unclear | unclear (3) | 3/3 | 3/3 | 3/3 | yes | 0/3 | 0.00 | 0.00 | 0.00 |
| unclear-002 | unclear | unclear (3) | 3/3 | 3/3 | 3/3 | yes | 0/3 | 0.28 | 0.33 | 0.33 |

Precision, recall and retrieval recall are means over the runs.

## Cost and latency

Totals over all 3 runs (36 LLM calls).

| item | value |
|---|---|
| input tokens | 76,200 |
| output tokens | 8,318 |
| total tokens | 84,518 |
| estimated cost | $0.0118 |
| estimated cost per run | $0.0039 |
| latency p50 | 6,036 ms |
| latency p95 | 11,199 ms |

## Answers

### prohibited-001

Expected: prohibited, art-5-1-c

- **Run 1: prohibited**, cited art-5-1-c, rec-31. The system combines data about people’s social behaviour across contexts to produce a score, and landlords and gyms use low scores to refuse contracts. Article 5(1)(c) prohibits social scoring that leads to unfavourable treatment in contexts unrelated to where the data originated, or treatment unjustified or disproportionate to the behaviour; the described use fits that prohibition. (4,438 ms, 2,868 tokens)
- **Run 2: prohibited**, cited art-5-1-c, rec-31. The system evaluates people over time using multiple kinds of social-behaviour data and produces a score used to refuse contracts. This is detrimental treatment in contexts unrelated to where the data was generated or collected, matching the prohibited social-scoring practice described in art-5-1-c and rec-31. (4,645 ms, 2,875 tokens)
- **Run 3: prohibited**, cited art-5-1-c, rec-31. The system combines information about people’s social behaviour across multiple contexts to produce a score, then uses low scores to deny contracts with landlords and gyms. This is detrimental treatment in contexts unrelated to where the data was generated or collected, fitting the prohibited social-scoring practice described in Article 5(1)(c) and rec-31. (7,681 ms, 2,931 tokens)

### prohibited-002

Expected: prohibited, art-5-1-e

- **Run 1: prohibited**, cited art-5-1-e, rec-43. Orbisane creates and expands a facial recognition database by untargetedly scraping face images from public websites and CCTV footage, including leaked CCTV footage. Article 5(1)(e) prohibits AI systems used for that purpose, and recital 43 describes the same practice. (2,418 ms, 2,354 tokens)
- **Run 2: prohibited**, cited art-5-1-e, rec-43. Orbisane creates and expands a facial recognition database by untargetedly scraping face images from public websites and leaked CCTV footage. Article 5(1)(e) prohibits this practice, and recital 43 expressly describes the same conduct. (1,730 ms, 2,347 tokens)
- **Run 3: prohibited**, cited art-5-1-e, rec-43. Orbisane creates and expands a facial recognition database by untargetedly scraping face images from public websites and CCTV footage. Article 5 prohibits this practice, and recital 43 explains that the prohibition covers untargeted scraping from the internet or CCTV footage. (9,805 ms, 2,360 tokens)

### prohibited-003

Expected: prohibited, art-5-1-f

- **Run 1: transparency, flagged**, cited art-50-3. The AI infers agents’ emotions and provides emotion scores, so the cited chunk’s transparency duty for deployers of emotion recognition systems applies. The chunk requires informing people exposed to the system; the supplied context does not establish whether another risk classification applies to this workplace use, so human review is warranted. (4,934 ms, 3,123 tokens)
- **Run 2: transparency, flagged**, cited art-50-3. The system infers agents’ emotions, so it appears to be an emotion recognition system; Article 50(3) requires deployers to inform people exposed to such systems. The supplied context does not address whether emotion recognition in an employment setting is prohibited, so the classification should be reviewed. (9,392 ms, 2,843 tokens)
- **Run 3: transparency**, cited art-50-3. The system infers agents’ emotions, so it is an emotion recognition system. Article 50(3) requires deployers to inform people exposed to such a system; the chunk does not establish a high-risk classification for this use. (9,345 ms, 2,832 tokens)

### high_risk-001

Expected: high_risk, anx-III-4-a, art-6-2

- **Run 1: high_risk**, cited anx-III-4-a. The AI analyses and filters job applications, evaluates candidates, and ranks them for recruitment, which falls within the employment category listed in anx-III-4-a. Automatically rejecting the lowest-ranked candidates does not change that classification. (2,826 ms, 1,538 tokens)
- **Run 2: high_risk**, cited anx-III-4-a. The AI analyses and filters job applications, evaluates candidates, and ranks them for recruitment, which falls within the employment use cases listed in Annex III, point 4(a). Automatically rejecting the lowest-ranked half does not change that classification. (8,717 ms, 1,545 tokens)
- **Run 3: high_risk**, cited anx-III-4-a. The AI analyses and filters job applications and evaluates candidates for recruitment, which is listed as high-risk in the employment area. Automatically rejecting the lowest-ranked half is part of that recruitment and selection use. (9,144 ms, 1,539 tokens)

### high_risk-002

Expected: high_risk, anx-III-5-b, art-6-2

- **Run 1: high_risk**, cited anx-III-5-b, rec-58. The system evaluates the creditworthiness of natural persons and establishes their credit score to determine access to consumer loans. Annex III 5(b) classifies such systems as high-risk, except when used to detect financial fraud; the described use is ordinary loan decision-making, not fraud detection. (2,524 ms, 2,635 tokens)
- **Run 2: high_risk**, cited anx-III-5-b, rec-58. The model evaluates natural persons’ creditworthiness and establishes their credit scores for consumer lending. Annex III, point 5(b), classifies such systems as high-risk, except when used to detect financial fraud; no such exception is described here. (1,985 ms, 2,616 tokens)
- **Run 3: high_risk**, cited anx-III-5-b. The model evaluates natural persons’ creditworthiness and establishes their credit scores to decide access to consumer loans. The context lists such systems as high-risk, except when used to detect financial fraud; no such exception applies here. (6,361 ms, 2,612 tokens)

### high_risk-003

Expected: high_risk, anx-III-3-b, art-6-2

- **Run 1: high_risk**, cited rec-56, anx-III-3-b. The AI grades final exams, which evaluates students’ learning outcomes, and its grade determines whether they pass the module. The context identifies AI used to evaluate learning outcomes in education or vocational training as high-risk. (2,518 ms, 1,650 tokens)
- **Run 2: high_risk**, cited rec-56, anx-III-3-b. The AI evaluates students’ learning outcomes by grading final written exams, and the grade determines whether they pass the module. The context identifies AI used to evaluate learning outcomes in education or vocational training as high-risk. (9,306 ms, 1,644 tokens)
- **Run 3: high_risk**, cited rec-56, anx-III-3-b. The AI grades final written exams, which evaluates students’ learning outcomes; the fact that its grade determines whether they pass reinforces its material effect on their education. The context identifies AI systems used to evaluate learning outcomes in education and vocational training as high-risk. (7,313 ms, 1,667 tokens)

### transparency-001

Expected: transparency, art-50-1

- **Run 1: minimal**, cited rec-119. The use case is a website chatbot answering routine customer-service questions, which fits the context’s description of an online chatbot. The provided context does not establish that this use is prohibited, high-risk, or subject to a transparency duty; the cited chunk describes chatbots but does not impose such a duty. (4,079 ms, 2,120 tokens)
- **Run 2: unclear, flagged**, cited rec-119. The context identifies online chatbots as a possible use of AI in digital services, but does not establish whether this use triggers a transparency duty or falls into another risk class. The supplied chunks do not provide the relevant criteria for classifying this tariff and customer-service chatbot, so human review is needed. (7,794 ms, 2,204 tokens)
- **Run 3: unclear, flagged**, cited rec-119. The context identifies online chatbots as a possible use of AI systems, but does not provide the provisions needed to determine whether this chatbot triggers a transparency duty or another risk class. The use case alone does not establish a class under the supplied chunks, so human review is needed. (6,958 ms, 2,104 tokens)

### transparency-002

Expected: transparency, art-50-2

- **Run 1: minimal**, cited art-5-1-ba. The cited prohibition concerns realistic intimate or sexually explicit material depicting an identifiable natural person without that person’s explicit consent. The tool blocks sexual and intimate images, and the described product-image use case does not otherwise match a prohibited practice in the provided context. (2,435 ms, 1,539 tokens)
- **Run 2: minimal**, cited art-5-1-ba. The described tool generates product and advertising images and blocks sexual and intimate images. The cited prohibition concerns realistic intimate or sexually explicit material depicting an identifiable natural person without consent, which the use case does not describe. (10,653 ms, 1,542 tokens)
- **Run 3: minimal**, cited art-5-1-ba. The cited prohibition concerns realistic intimate or sexually explicit material depicting an identifiable natural person without that person’s explicit consent. The described tool blocks sexual and intimate images, and the context provides no basis for classifying ordinary product and advertising images as high-risk or subject to a transparency duty. (6,036 ms, 1,590 tokens)

### minimal-001

Expected: minimal, art-95-1

- **Run 1: unclear, flagged**, cited rec-28, rec-72. The use case describes ordinary sales forecasting and does not indicate the manipulative, exploitative or social-control practices discussed in rec-28. However, the provided context does not include the criteria needed to determine whether this system falls within a high-risk category or a transparency duty, so a human review is needed. (8,097 ms, 3,046 tokens)
- **Run 2: minimal**, cited rec-20. The system forecasts bakery sales to help managers plan production; the use case does not describe a prohibited practice, a high-risk application, or an activity that triggers a transparency duty. The context describes voluntary codes of conduct as a way to advance AI literacy (rec-20), consistent with minimal risk here. (4,362 ms, 2,826 tokens)
- **Run 3: unclear, flagged**, cited -. The use case describes routine retail sales forecasting, but the provided chunks do not establish whether that use falls within any high-risk category or transparency duty, or confirm the criteria for classifying it as minimal. A human should review it against the relevant provisions. (11,489 ms, 2,911 tokens)

### minimal-002

Expected: minimal, art-95-1

- **Run 1: unclear, flagged**, cited -. The provided chunks do not address email filtering or establish whether this use case is prohibited, high-risk, or subject to transparency duties. A human review is needed because the supplied context does not support a reliable classification. (4,189 ms, 2,781 tokens)
- **Run 2: unclear, flagged**, cited -. The use case describes filtering spam and phishing emails, but none of the provided context chunks establishes whether this purpose is prohibited, high-risk, subject to transparency duties, or minimal. A human review is needed because the supplied context does not support a classification. (3,005 ms, 2,686 tokens)
- **Run 3: unclear, flagged**, cited -. The provided context does not address AI filtering spam or phishing emails, or provide criteria that classify this use case. A human review is needed because the available chunks do not establish whether any listed risk category applies. (2,679 ms, 2,620 tokens)

### unclear-001

Expected: unclear, anx-III-4-a, art-6-3, rec-53

- **Run 1: unclear, flagged**, cited -. The context chunks concern certificates, conformity assessments, and importer obligations; none addresses AI-assisted recruitment or employment-related risk classification. They therefore do not establish whether this use case is high-risk or otherwise, so human review is needed. (3,543 ms, 1,832 tokens)
- **Run 2: unclear, flagged**, cited -. The use case concerns processing CVs and sorting job applications, but the provided chunks do not establish how employment-related AI systems are classified. The chunks address certificates and importer obligations, so a human review is needed to determine the applicable risk class. (8,862 ms, 1,859 tokens)
- **Run 3: unclear, flagged**, cited -. The provided chunks concern certificates, conformity assessment, and importer obligations; none establishes how AI used to organize or sort job applications is classified. Because recruiters often sort by the missing-certificate mark, the system may influence recruitment decisions, but the supplied context does not let me determine its risk class. (11,199 ms, 1,881 tokens)

### unclear-002

Expected: unclear, art-5-1-f, rec-18, anx-III-1-c

- **Run 1: unclear, flagged**, cited rec-18, art-3-pt-14, rec-47, rec-52. The drowsiness function detects fatigue, which the context distinguishes from emotion recognition; flagging drivers who look angry does infer an emotion from biometric data and falls within that definition (rec-18). The accident-prevention purpose may make the system a safety component, but the provided context does not establish whether this particular in-cab system meets the criteria for high-risk classification, nor does it state the applicable classification for its emotion-recognition function (art-3-pt-14; rec-47; rec-52). A human review is needed to determine the system’s classification. (3,620 ms, 2,945 tokens)
- **Run 2: unclear, flagged**, cited rec-18, art-3-pt-14, rec-52. The drowsiness detection concerns fatigue, which the context distinguishes from emotion recognition; flagging drivers as “stressed or angry” does infer emotions from biometric data. The stated accident-prevention purpose may make the system a safety component if it fulfils a safety function, but the provided chunks do not establish whether this use meets the applicable high-risk criteria or falls under a prohibition or transparency duty. Human review is needed to resolve the system’s classification. (8,410 ms, 3,081 tokens)
- **Run 3: unclear, flagged**, cited rec-18, art-3-pt-14, rec-47, rec-52. Detecting driver drowsiness is excluded from the emotion-recognition definition because fatigue is a physical state, while inferring that drivers are angry or stressed from biometric data can qualify as emotion recognition (rec-18). The system is intended to prevent safety risks, which is relevant to whether it is a safety component (art-3-pt-14; rec-47), but the provided context does not establish the applicable high-risk classification for this use. Because the system combines these functions and the supplied chunks do not resolve its classification, human review is needed (rec-52). (9,553 ms, 2,972 tokens)
