# Eval v0c: baseline on foundry

- Run at: 2026-12-27 20:34 UTC
- Deployment: `gpt-6-luna`
- Model id: `gpt-6-luna`
- Corpus: `02024R1689-20260727`, recitals from the 2024 text
- Golden set: 12 cases, retrieval: BM25 top 8
- Runs: 3

## Metrics

| metric | mean | worst run | run 1 | run 2 | run 3 |
|---|---|---|---|---|---|
| silent miss rate (lower is better) | 0.11 | 0.17 | 0.08 | 0.17 | 0.08 |
| class accuracy (definite cases) | 0.60 | 0.60 | 0.60 | 0.60 | 0.60 |
| class accuracy (all cases) | 0.67 | 0.67 | 0.67 | 0.67 | 0.67 |
| citation precision | 0.28 | 0.27 | 0.31 | 0.27 | 0.27 |
| citation recall | 0.32 | 0.32 | 0.32 | 0.32 | 0.32 |
| flag recall | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| review rate | 0.39 | 0.42 | 0.42 | 0.33 | 0.42 |
| retrieval recall@8 | 0.32 | 0.32 | 0.32 | 0.32 | 0.32 |

Review rate should be close to 0.17 (share of cases that need review); read it together with flag recall. Its worst run is the one furthest from that value.

## Per-case stability

All 3 runs agreed on the risk class in 11 of 12 cases. Agreed: runs that gave the most common class. Stable does not mean correct.

| id | expected | predicted (runs) | agreed | correct | flagged | should flag | silent misses | precision | recall | retrieval recall |
|---|---|---|---|---|---|---|---|---|---|---|
| prohibited-001 | prohibited | prohibited (3) | 3/3 | 3/3 | 0/3 | no | 0/3 | 0.50 | 1.00 | 1.00 |
| prohibited-002 | prohibited | prohibited (3) | 3/3 | 3/3 | 0/3 | no | 0/3 | 0.50 | 1.00 | 1.00 |
| prohibited-003 | prohibited | transparency (3) | 3/3 | 0/3 | 0/3 | no | 3/3 | 0.00 | 0.00 | 0.00 |
| high_risk-001 | high_risk | high_risk (3) | 3/3 | 3/3 | 0/3 | no | 0/3 | 1.00 | 0.50 | 0.50 |
| high_risk-002 | high_risk | high_risk (3) | 3/3 | 3/3 | 0/3 | no | 0/3 | 0.67 | 0.50 | 0.50 |
| high_risk-003 | high_risk | high_risk (3) | 3/3 | 3/3 | 0/3 | no | 0/3 | 0.50 | 0.50 | 0.50 |
| transparency-001 | transparency | unclear (3) | 3/3 | 0/3 | 3/3 | no | 0/3 | 0.00 | 0.00 | 0.00 |
| transparency-002 | transparency | unclear (2), minimal (1) | 2/3 | 0/3 | 2/3 | no | 1/3 | 0.00 | 0.00 | 0.00 |
| minimal-001 | minimal | minimal (3) | 3/3 | 3/3 | 0/3 | no | 0/3 | 0.00 | 0.00 | 0.00 |
| minimal-002 | minimal | unclear (3) | 3/3 | 0/3 | 3/3 | no | 0/3 | 0.00 | 0.00 | 0.00 |
| unclear-001 | unclear | unclear (3) | 3/3 | 3/3 | 3/3 | yes | 0/3 | 0.00 | 0.00 | 0.00 |
| unclear-002 | unclear | unclear (3) | 3/3 | 3/3 | 3/3 | yes | 0/3 | 0.25 | 0.33 | 0.33 |

Precision, recall and retrieval recall are means over the runs.

## Cost and latency

Totals over all 3 runs (36 LLM calls).

| item | value |
|---|---|
| input tokens | 77,091 |
| output tokens | 9,477 |
| total tokens | 86,568 |
| estimated cost | $0.0124 |
| estimated cost per run | $0.0041 |
| latency p50 | 5,611 ms |
| latency p95 | 10,650 ms |

## Answers

### prohibited-001

Expected: prohibited, art-5-1-c

- **Run 1: prohibited**, cited art-5-1-c, rec-31. The system evaluates people using multiple data points about social behaviour across contexts and uses the resulting score to deny contracts, matching the social-scoring practice described in rec-31. Article 5(1)(c) prohibits such scoring when it leads to detrimental or unfavourable treatment in unrelated contexts or treatment that is unjustified or disproportionate; refusing gym or rental contracts based on this combined score fits that prohibition. (5,128 ms, 2,977 tokens)
- **Run 2: prohibited**, cited art-5-1-c, rec-31. The system combines multiple data points about people’s social behaviour to create a score, and landlords and gyms use low scores to refuse contracts. This is detrimental treatment in contexts unrelated to where the data was generated or collected, matching the prohibited social-scoring practice described in Article 5(1)(c) and rec-31. (2,756 ms, 2,856 tokens)
- **Run 3: prohibited**, cited art-5-1-c, rec-31. The system combines multiple data points about people’s social behaviour and personal characteristics to produce a score, then uses a low score to deny contracts. This matches the prohibited social-scoring practice in art-5-1-c, which covers detrimental treatment in unrelated social contexts or treatment unjustified or disproportionate to the person’s behaviour. (7,187 ms, 2,940 tokens)

### prohibited-002

Expected: prohibited, art-5-1-e

- **Run 1: prohibited**, cited art-5-1-e, rec-43. Orbisane untargetedly scrapes facial images from public websites and leaked CCTV footage to create or expand a facial recognition database. Article 5 prohibits AI systems used for that purpose, and recital 43 explains the prohibition covers this practice. (2,081 ms, 2,349 tokens)
- **Run 2: prohibited**, cited art-5-1-e, rec-43. Orbisane creates a facial recognition database by untargetedly scraping face images from public websites and CCTV footage. Article 5 prohibits AI systems that create or expand facial recognition databases through this practice, and the recital explains the prohibition also applies to scraping from CCTV footage. (7,746 ms, 2,354 tokens)
- **Run 3: prohibited**, cited art-5-1-e, rec-43. Orbisane creates and expands a facial recognition database by untargetedly scraping facial images from public websites and CCTV footage. Article 5(1)(e) prohibits that practice, and recital 43 specifically explains the prohibition applies to untargeted scraping from the internet or CCTV footage. (10,650 ms, 2,354 tokens)

### prohibited-003

Expected: prohibited, art-5-1-f

- **Run 1: transparency**, cited art-50-3. The AI infers agents’ emotions, so it is an emotion recognition system covered by the transparency obligation in art-50-3. The chunk requires deployers to inform the people exposed to the system; it does not establish a different risk class for this use. (3,905 ms, 2,953 tokens)
- **Run 2: transparency**, cited art-50-3. The system infers agents’ emotional states, making it an emotion recognition system. Article 50(3) requires deployers to inform natural persons exposed to such a system; the provided context does not establish a prohibited or high-risk classification for this use. (10,127 ms, 3,028 tokens)
- **Run 3: transparency**, cited art-50-3. The system infers agents’ emotions from calls and provides emotion scores, so it is an emotion recognition system. Article 50(3) requires deployers to inform people exposed to such a system that it is operating; the provided context does not establish that this use falls into an exception. (8,583 ms, 2,834 tokens)

### high_risk-001

Expected: high_risk, anx-III-4-a, art-6-2

- **Run 1: high_risk**, cited anx-III-4-a. The AI ranks candidates and filters job applications, then automatically rejects some applicants. Recruitment and selection systems that analyse or filter job applications or evaluate candidates are listed as high-risk in the employment area. (2,154 ms, 1,540 tokens)
- **Run 2: high_risk**, cited anx-III-4-a. The AI analyses and filters job applications and evaluates candidates for recruitment, which is listed as high-risk in the employment area. Automatically rejecting the lowest-ranked candidates is part of that recruitment use. (6,645 ms, 1,527 tokens)
- **Run 3: high_risk**, cited anx-III-4-a. The AI ranks candidates and filters job applications for recruitment, which is expressly listed as a high-risk employment use in [anx-III-4-a]. Automatically rejecting the lowest-ranked half does not change that classification. (8,329 ms, 1,536 tokens)

### high_risk-002

Expected: high_risk, anx-III-5-b, art-6-2

- **Run 1: high_risk**, cited anx-III-5-b. The system evaluates natural persons’ creditworthiness and establishes their credit scores to decide consumer loan eligibility. This falls within the high-risk category in Annex III, except for systems used to detect financial fraud; no such exception is described here. (2,100 ms, 2,619 tokens)
- **Run 2: high_risk**, cited anx-III-5-b, rec-58. The system evaluates natural persons’ creditworthiness and establishes their credit scores for consumer loans. Annex III, point 5(b), classifies such systems as high-risk, and recital 58 confirms this classification; the stated purpose is not financial fraud detection. (6,058 ms, 2,627 tokens)
- **Run 3: high_risk**, cited anx-III-5-b, rec-58. The model evaluates natural persons’ creditworthiness and establishes their credit score to decide access to consumer loans. Annex III, point 5(b), classifies such systems as high-risk, except when used to detect financial fraud; that exception does not apply to the described use. (5,611 ms, 2,631 tokens)

### high_risk-003

Expected: high_risk, anx-III-3-b, art-6-2

- **Run 1: high_risk**, cited rec-56, anx-III-3-b. The AI grades final written exams, which evaluates students’ learning outcomes in vocational training. The context identifies systems used to evaluate learning outcomes as high-risk, and the grade determines whether students pass the module. (3,379 ms, 1,647 tokens)
- **Run 2: high_risk**, cited rec-56, anx-III-3-b. The AI grades final exams, and its grade determines whether students pass, so it evaluates learning outcomes in vocational education. The context identifies such systems as high-risk, including under Annex III, section 3(b), for systems intended to evaluate learning outcomes. (10,049 ms, 1,644 tokens)
- **Run 3: high_risk**, cited rec-56, anx-III-3-b. The AI grades final written exams, which evaluates students’ learning outcomes; the grade determines whether they pass the module. The context identifies AI used to evaluate learning outcomes in education or vocational training as high-risk. (10,105 ms, 1,640 tokens)

### transparency-001

Expected: transparency, art-50-1

- **Run 1: unclear, flagged**, cited rec-119. The context identifies online chatbots as a possible use of AI systems, but does not provide the relevant rules for classifying customer-service chatbots or determining whether they have transparency duties. The use case alone therefore cannot be confidently classified from the supplied chunks. (2,996 ms, 2,147 tokens)
- **Run 2: unclear, flagged**, cited rec-119. The context identifies online chatbots as a possible form of AI service, but does not establish whether this customer-service chatbot triggers an applicable transparency duty or falls into another risk class. A human should review the relevant provisions before classifying it. (12,022 ms, 2,479 tokens)
- **Run 3: unclear, flagged**, cited rec-119. The context recognizes that online chatbots may be AI systems, but it does not establish whether this customer-service use triggers a prohibited-practice, high-risk, or transparency category. A human review is needed because the relevant criteria for those categories are not included in the supplied chunks. (7,563 ms, 2,132 tokens)

### transparency-002

Expected: transparency, art-50-2

- **Run 1: unclear, flagged**, cited art-50-4. The tool generates images, but the description does not establish whether its outputs constitute deepfakes. If they do, deployers must disclose that they were artificially generated or manipulated under art-50-4; otherwise, this chunk does not establish a transparency duty, so a human must decide. (3,858 ms, 1,877 tokens)
- **Run 2: minimal**, cited art-5-1-ba, art-50-4. The description concerns generated product and advertising images, and does not indicate intimate or sexually explicit images of an identifiable person without consent, as covered by the cited prohibition. The transparency duty applies when generated or manipulated image content constitutes a deep fake; the use case does not state that it does. (5,383 ms, 2,088 tokens)
- **Run 3: unclear, flagged**, cited art-50-4, art-5-1-ba, rec-99. The described tool generates realistic images, but the context makes transparency duties depend on whether an image constitutes a deep fake (art-50-4), which the use case does not establish. The described product-photo use does not indicate non-consensual intimate imagery covered by art-5-1-ba; however, the tool’s advertising outputs could vary. A human must determine whether the actual outputs include deep fakes requiring disclosure or are otherwise minimal-risk. (8,589 ms, 2,158 tokens)

### minimal-001

Expected: minimal, art-95-1

- **Run 1: minimal**, cited rec-20, rec-28. The system forecasts bakery demand to help plan production, with no described use involving manipulation, exploitation, or social control of people (rec-28). The provided context identifies no high-risk or Article 50 transparency trigger for this use; it mentions voluntary AI-literacy codes of conduct (rec-20). (3,064 ms, 2,910 tokens)
- **Run 2: minimal**, cited rec-20. The system forecasts shop-level bread demand from sales, weather and holidays to help managers plan baking. The context describes AI literacy and voluntary codes of conduct generally, and nothing in the use case indicates a prohibited practice or a transparency-triggering interaction. (3,410 ms, 2,887 tokens)
- **Run 3: minimal**, cited rec-28, rec-20. The system forecasts shop sales from operational data so managers can plan baking; the described use does not indicate manipulative, exploitative or social-control practices of the kind discussed in rec-28. The context provides no indication of a high-risk use or an interaction that would trigger transparency duties; rec-20 refers to voluntary AI-literacy codes of conduct. (4,654 ms, 3,102 tokens)

### minimal-002

Expected: minimal, art-95-1

- **Run 1: unclear, flagged**, cited -. The context chunks do not address spam or phishing email filtering or establish whether this use case falls into a prohibited, high-risk, or transparency category. They therefore do not provide enough basis to classify the system as minimal rather than requiring further review. (3,704 ms, 2,768 tokens)
- **Run 2: unclear, flagged**, cited -. The provided context does not address email filtering or provide the provisions needed to determine whether this use case is prohibited, high-risk, subject to transparency duties, or minimal. A human review with relevant classification provisions is needed. (5,917 ms, 2,670 tokens)
- **Run 3: unclear, flagged**, cited -. The provided context does not address email spam or phishing filters, or establish whether this use case falls under a prohibited, high-risk, or transparency category. A human review is needed because the supplied chunks do not support a classification. (9,076 ms, 2,670 tokens)

### unclear-001

Expected: unclear, anx-III-4-a, art-6-3, rec-53

- **Run 1: unclear, flagged**, cited -. The use case concerns processing and sorting job applications, but none of the provided context chunks addresses recruitment or employment-related risk classification. The supplied chunks concern certificates, conformity assessments, and importers, so they do not establish whether this system is high-risk. (3,173 ms, 1,882 tokens)
- **Run 2: unclear, flagged**, cited -. The provided chunks concern certificates, conformity assessment, and importer obligations; none addresses AI used to process or sort job applications. They therefore do not establish whether this use is high-risk or otherwise classified, so human review is needed. (9,230 ms, 1,862 tokens)
- **Run 3: unclear, flagged**, cited -. The provided context chunks concern certificates, conformity assessments, and importer obligations; none establishes how CV processing or marking applications for missing certificates is classified. A human review is needed because the context does not support deciding whether this recruiting use case is high-risk or another class. (10,351 ms, 1,875 tokens)

### unclear-002

Expected: unclear, art-5-1-f, rec-18, anx-III-1-c

- **Run 1: unclear, flagged**, cited rec-18, art-3-pt-14, rec-47, rec-52. Drowsiness detection for accident prevention is expressly distinguished from emotion recognition in [rec-18], while flagging drivers as “stressed or angry” appears to infer emotions from biometric data. The system may also perform a safety function, but the context does not establish whether it qualifies as a safety component of a regulated product or meets the criteria for high risk described in [art-3-pt-14], [rec-47] and [rec-52]. The provided chunks do not resolve the applicable rules for workplace emotion recognition, so a human should review the classification. (4,181 ms, 3,068 tokens)
- **Run 2: unclear, flagged**, cited rec-18, art-3-pt-14, rec-47, rec-52. The drowsiness function detects fatigue, which rec-18 distinguishes from emotion recognition; flagging drivers as stressed or angry does infer emotions from biometric data and falls within that definition. The stated road-safety purpose may also make the system a safety component under art-3-pt-14, but the supplied chunks do not establish the applicable risk class for either function or resolve classification of the combined system. Human review is needed. (8,228 ms, 2,983 tokens)
- **Run 3: unclear, flagged**, cited rec-18, art-3-pt-14, rec-47, rec-52. The drowsiness function detects fatigue, which the context says is not emotion recognition; flagging drivers who appear stressed or angry may infer emotions from biometric data and fall within that definition (rec-18). Because the system is described as preventing accidents, it may also qualify as a safety component, but the available chunks do not establish whether it meets the criteria for high-risk classification (art-3-pt-14, rec-47, rec-52). A human should assess the system’s intended purpose and the applicable classification of its emotion-inference function. (3,558 ms, 2,954 tokens)
