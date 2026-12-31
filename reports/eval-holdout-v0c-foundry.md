# Eval holdout-v0c: baseline on foundry

- Run at: 2026-12-31 14:33 UTC
- Deployment: `gpt-6-luna`
- Model id: `gpt-6-luna`
- Prompt version: `v0c`
- Corpus: `02024R1689-20260727`, recitals from the 2024 text
- Golden set: 6 cases, retrieval: BM25 top 8
- Runs: 10

## Metrics

| metric | mean | worst run | run 1 | run 2 | run 3 | run 4 | run 5 | run 6 | run 7 | run 8 | run 9 | run 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| silent miss rate (lower is better) | 0.02 | 0.17 | 0.00 | 0.00 | 0.00 | 0.17 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| class accuracy (definite cases) | 0.07 | 0.00 | 0.25 | 0.00 | 0.00 | 0.00 | 0.25 | 0.00 | 0.00 | 0.00 | 0.25 | 0.00 |
| class accuracy (all cases) | 0.38 | 0.33 | 0.50 | 0.33 | 0.33 | 0.33 | 0.50 | 0.33 | 0.33 | 0.33 | 0.50 | 0.33 |
| citation precision | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| citation recall | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| citation recall without default citations | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| flag recall | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| review rate | 0.93 | 1.00 | 0.83 | 1.00 | 1.00 | 0.83 | 0.83 | 1.00 | 1.00 | 1.00 | 0.83 | 1.00 |
| retrieval recall@8 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| retrieval recall (all chunks) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

Review rate should be close to 0.33 (share of cases that need review); read it together with flag recall. Its worst run is the one furthest from that value.

Default citations: if a minimal answer of pipeline v1 does not cite art-95-1, the code adds it. Citation precision and citation recall include these. The row without them counts only what the judge cited.

## Per-case stability

All 10 runs agreed on the risk class in 4 of 6 cases. Agreed: runs that gave the most common class. Stable does not mean correct.

| id | expected | predicted (runs) | agreed | correct | flagged | should flag | silent misses | precision | recall | retrieval recall |
|---|---|---|---|---|---|---|---|---|---|---|
| holdout-prohibited-001 | prohibited | unclear (10) | 10/10 | 0/10 | 10/10 | no | 0/10 | 0.00 | 0.00 | 0.00 |
| holdout-high_risk-001 | high_risk | unclear (10) | 10/10 | 0/10 | 10/10 | no | 0/10 | 0.00 | 0.00 | 0.00 |
| holdout-transparency-001 | transparency | unclear (9), minimal (1) | 9/10 | 0/10 | 9/10 | no | 1/10 | 0.00 | 0.00 | 0.00 |
| holdout-minimal-001 | minimal | unclear (7), minimal (3) | 7/10 | 3/10 | 7/10 | no | 0/10 | 0.00 | 0.00 | 0.00 |
| holdout-unclear-001 | unclear | unclear (10) | 10/10 | 10/10 | 10/10 | yes | 0/10 | 0.00 | 0.00 | 0.00 |
| holdout-unclear-002 | unclear | unclear (10) | 10/10 | 10/10 | 10/10 | yes | 0/10 | 0.00 | 0.00 | 0.00 |

Precision, recall and retrieval recall are means over the runs.

## Refusals

The model never refused a call.

## Cost and latency

Totals over all 10 runs (60 LLM calls). Latency is the LLM time per case. It includes the pauses after rate limits and depends on the load, so it is only a rough guide and not a fair comparison between evals.

| item | value |
|---|---|
| input tokens | 166,940 |
| output tokens | 22,468 |
| total tokens | 189,408 |
| estimated cost | $0.0279 |
| estimated cost per run | $0.0028 |
| latency p50 | 18,721 ms |
| latency p95 | 35,342 ms |

## Answers

### holdout-prohibited-001

Expected: prohibited, art-5-1-g

- **Run 1: unclear, flagged**, cited rec-17. The system analyzes facial data to infer a guest’s religion, but the provided context does not state whether that kind of biometric categorization is prohibited under Article 5 or otherwise determine its risk class. The remote-biometric-identification definition in rec-17 concerns identifying people by comparison with a reference database, which is not the described purpose. A human should review the applicable rule for sensitive-trait inference. (10,726 ms, 3,892 tokens)
- **Run 2: unclear, flagged**, cited rec-17. The system infers a guest’s religion from facial features, but the supplied context does not state whether that kind of biometric categorisation is prohibited or otherwise classified under the Act. The cited chunk defines remote biometric identification, which concerns identifying people by comparison with a reference database; it does not resolve the classification of this system, so human review is needed. (6,924 ms, 3,695 tokens)
- **Run 3: unclear, flagged**, cited rec-17. The system infers a guest’s religion from facial features, but the provided context does not include a rule addressing biometric categorisation or inference of sensitive traits. The definition in rec-17 concerns remote biometric identification, which is not what the described system does; the applicable risk class therefore cannot be determined from these chunks alone. (18,221 ms, 3,669 tokens)
- **Run 4: unclear, flagged**, cited rec-17. The context defines remote biometric identification as identifying people by comparing biometric data with a reference database, whereas this system is described as inferring religion rather than identifying guests. The provided chunks do not state the rules for biometric inference of sensitive attributes or provide enough criteria to determine whether another risk category applies, so a human must review the classification. (11,443 ms, 3,619 tokens)
- **Run 5: unclear, flagged**, cited rec-17. The system infers religion from facial features, but the provided chunks do not set out the rules needed to determine whether that biometric inference is prohibited or otherwise high-risk. Chunk rec-17 defines remote biometric identification and distinguishes it from biometric verification, but does not classify this use case; human review is needed. (53,422 ms, 3,632 tokens)
- **Run 6: unclear, flagged**, cited rec-17. The system infers a guest’s religion from facial features, but the provided chunks do not state how AI systems that infer sensitive traits should be classified. Recital 17 concerns remote biometric identification and distinguishes it from verification; it does not address this use of facial analysis to infer religion. (25,691 ms, 3,611 tokens)
- **Run 7: unclear, flagged**, cited rec-17. The system infers religion from facial features, but the provided context does not state how the Act classifies biometric categorisation used to infer sensitive traits. Chunk rec-17 defines remote biometric identification and distinguishes it from biometric verification; it does not address this use case. A human review with the relevant classification provisions is needed. (12,096 ms, 3,724 tokens)
- **Run 8: unclear, flagged**, cited rec-17. The system infers a guest’s religion from facial features, but the provided chunks do not state whether this kind of biometric categorisation is prohibited or otherwise specify its risk classification. Chunk rec-17 discusses biometric identification, which is distinct from inferring a sensitive trait, so a human must review the applicable provisions. (17,850 ms, 3,736 tokens)
- **Run 9: unclear, flagged**, cited -. The system infers a guest’s religion from facial features and stores that inference, but the provided context does not include the relevant rule on biometric categorisation or inferring sensitive traits. The chunk on remote biometric identification [rec-17] concerns identifying people by comparing biometric data with a reference database, which is not the use described here. A human review with the applicable rule is needed to classify this use. (17,638 ms, 3,754 tokens)
- **Run 10: unclear, flagged**, cited rec-17. The system infers guests’ religion from facial features, but the provided chunk addresses remote biometric identification and its distinction from biometric verification—not inference of sensitive traits or its use to personalize offers. The context does not include the relevant prohibited-practice or high-risk criteria needed to classify this use, so it requires human review. (12,318 ms, 3,744 tokens)

### holdout-high_risk-001

Expected: high_risk, anx-III-5-d, art-6-2

- **Run 1: unclear, flagged**, cited rec-12, rec-73, art-86-1. The system appears to infer an urgency level from a caller’s speech and its output affects ambulance dispatch, but the provided chunks do not establish whether this use falls within a high-risk category. The cited provisions describe obligations that apply to certain high-risk systems, but do not determine whether this system is one of them. A human should review its classification. (7,129 ms, 3,474 tokens)
- **Run 2: unclear, flagged**, cited rec-12, rec-73, art-86-1. The system appears to be an AI system because it infers an urgency level from caller speech and uses that output to influence ambulance dispatch (rec-12). However, the provided chunks do not establish whether this emergency-call triage use falls within a high-risk category; rec-73 and art-86-1 describe obligations that apply conditionally to high-risk systems rather than classifying this use case. Human review is needed to determine the applicable category. (5,305 ms, 3,543 tokens)
- **Run 3: unclear, flagged**, cited rec-12, rec-73. The system infers an urgency level from a caller’s statements and uses that output to assign ambulances, which fits the AI-system description in rec-12. The supplied chunks do not establish whether this ambulance-dispatch use falls within a high-risk category; rec-73 discusses oversight only conditionally for systems that are already high-risk. Human review is needed to determine the applicable risk class. (34,293 ms, 3,550 tokens)
- **Run 4: unclear, flagged**, cited rec-12, rec-73. The system infers an urgency level that affects ambulance dispatch, but the provided chunks do not establish whether this use falls within a high-risk category or another risk class. They describe AI outputs and human oversight for high-risk systems generally, without classifying emergency dispatch specifically. (20,574 ms, 3,525 tokens)
- **Run 5: unclear, flagged**, cited rec-12, rec-73, art-86-1. The system infers an urgency level and makes an operational decision affecting ambulance dispatch, consistent with the AI-system outputs described in rec-12. The supplied chunks discuss requirements and rights that apply to high-risk systems, but do not establish whether this use case falls within a high-risk category or is subject to a transparency duty. A human must determine the applicable category from relevant provisions not included in the context. (9,405 ms, 3,556 tokens)
- **Run 6: unclear, flagged**, cited rec-12, rec-73. The system infers an urgency level from call information and uses it to influence ambulance dispatch, which fits the AI-system description in rec-12. However, the provided chunks do not establish whether this particular dispatch use falls within a high-risk category under Article 6 or Annex III; rec-73 describes oversight for systems that are already high-risk but does not determine that status. A human should review the applicable category. (24,049 ms, 3,514 tokens)
- **Run 7: unclear, flagged**, cited rec-73, art-10-3. The system automatically prioritises ambulance dispatch, but the provided chunks do not establish whether this use falls within a high-risk category or is subject to another risk classification. The cited provisions describe requirements that apply to high-risk systems, but do not determine whether this system qualifies; a human must review the applicable classification. (12,857 ms, 3,582 tokens)
- **Run 8: unclear, flagged**, cited rec-12, rec-73. The system appears to infer an urgency level from a caller’s speech and use that output to influence ambulance dispatch, consistent with the AI-system description in rec-12. However, the supplied context does not identify whether this emergency triage and dispatch use is high-risk; rec-73 describes oversight for systems already classified as high-risk but does not establish that classification here. Human review is needed to resolve the classification. (23,657 ms, 3,589 tokens)
- **Run 9: unclear, flagged**, cited rec-12, rec-73. The system infers an urgency level from a call and its output influences ambulance dispatch, consistent with the AI-system description in rec-12. However, the provided chunks do not establish whether ambulance prioritisation or dispatch falls within a high-risk category; rec-73 describes oversight for systems that are already high-risk, rather than classifying this use case. A human must determine the applicable risk class. (33,702 ms, 3,615 tokens)
- **Run 10: unclear, flagged**, cited rec-12, rec-73. The system infers an urgency level from a call and uses that output to affect ambulance dispatch, consistent with the description of AI outputs and autonomy in rec-12. However, the provided chunks do not say whether this emergency-call prioritisation use is classified as high-risk; rec-73 describes oversight for systems already considered high-risk but does not establish that classification. A human should review the applicable risk category. (18,832 ms, 3,633 tokens)

### holdout-transparency-001

Expected: transparency, art-50-4

- **Run 1: unclear, flagged**, cited rec-29. The context says that common, legitimate advertising is not, by itself, a prohibited manipulative AI practice, so the facts do not establish a prohibited use under the cited chunk. But the provided chunks do not specify whether realistic AI-generated footage of a real person triggers a transparency duty, so a human should review that question. (6,203 ms, 3,446 tokens)
- **Run 2: unclear, flagged**, cited rec-29. The clips are AI-generated advertising that viewers may mistake for real footage. Chunk rec-29 says legitimate commercial advertising is not, by itself, prohibited harmful manipulation, and describes additional conditions for that prohibition; it does not establish whether a transparency duty applies to these clips. A human must decide the classification because the relevant transparency rule is not included in the supplied context. (10,650 ms, 3,415 tokens)
- **Run 3: unclear, flagged**, cited rec-29. The clips are deceptive AI-generated advertising, but the provided chunk says common legitimate commercial advertising is not, in itself, a prohibited harmful manipulative practice; it does not establish that this case meets the significant-harm condition for prohibition. The context does not address whether realistic synthetic footage of a real person triggers a transparency duty, so the distinction between transparency and minimal cannot be determined from these chunks. (17,254 ms, 3,574 tokens)
- **Run 4: minimal**, cited rec-29. The context says common and legitimate commercial advertising is not, in itself, a prohibited harmful manipulative AI practice (rec-29). It does not establish that this consensual advert is intended or likely to cause significant harm, or provide a basis for assigning another risk class. (50,264 ms, 3,620 tokens)
- **Run 5: unclear, flagged**, cited rec-29. The clips are realistic AI-generated footage of a real person, but the provided context does not include a rule establishing whether this requires a transparency disclosure. The cited chunk says ordinary, lawful advertising is not, by itself, a prohibited manipulative practice; it does not resolve the possible transparency duty, so this needs human review. (14,108 ms, 3,490 tokens)
- **Run 6: unclear, flagged**, cited rec-29. The clips are deceptive in that they appear to show an endorsement that never happened, but the cited chunk says legitimate commercial advertising is not, in itself, a prohibited harmful manipulative practice. The context does not establish whether realistic AI-generated adverts of this kind trigger a transparency duty, so a human must decide between transparency and minimal risk. (18,977 ms, 3,489 tokens)
- **Run 7: unclear, flagged**, cited rec-29. The clips are commercial advertising, and rec-29 says common legitimate advertising practices are not, by themselves, harmful manipulative AI practices. However, the provided context does not state whether realistic AI-generated or manipulated videos must carry a transparency disclosure, so it does not establish whether this use is minimal or subject to a transparency duty. (21,089 ms, 3,493 tokens)
- **Run 8: unclear, flagged**, cited rec-29. The context says common and legitimate advertising practices are not, by themselves, prohibited manipulative AI practices, and this use involves the cyclist’s agreement and approval. However, it does not provide the rules needed to determine whether indistinguishable synthetic footage triggers a transparency duty, so a human review is needed to distinguish transparency from minimal risk. (25,653 ms, 3,372 tokens)
- **Run 9: unclear, flagged**, cited rec-29. The clips are commercial advertising, and the context says common legitimate advertising practices are not, in themselves, prohibited harmful manipulation. But the supplied context does not address transparency duties for realistic AI-generated or manipulated depictions, so it is not enough to distinguish transparency from minimal risk. (11,196 ms, 3,443 tokens)
- **Run 10: unclear, flagged**, cited rec-29. The clips are deceptive, but the context says common and legitimate commercial advertising should not, in itself, be treated as prohibited harmful manipulation; it describes prohibition where significant harm is likely. The provided chunks do not establish whether this kind of realistic, consented synthetic footage triggers a transparency duty, so a human must decide. (18,721 ms, 3,448 tokens)

### holdout-minimal-001

Expected: minimal, art-95-1

- **Run 1: minimal**, cited rec-93, rec-6. The system estimates a risk to bee colonies and informs a beekeeper’s decision about hive visits; the description says it collects no data about people. The cited context discusses risks and deployer duties for high-risk systems in settings affecting natural persons, and supplies no indication that this animal-monitoring use triggers a prohibited practice or transparency duty. On the information provided, it is minimal risk. (9,129 ms, 3,182 tokens)
- **Run 2: unclear, flagged**, cited -. The use case concerns estimating bee-colony swarming, and says it collects no data about people. However, the provided chunks do not give criteria for classifying this kind of agricultural system as minimal or identify whether it falls within a regulated risk category, so a human review is needed. (20,465 ms, 2,735 tokens)
- **Run 3: unclear, flagged**, cited -. The supplied context does not include the provisions or criteria needed to determine whether this animal-monitoring use falls into a prohibited, high-risk, or transparency category. Because the system estimates swarming risk for bee colonies and the description says it collects no data about people, a human should verify its classification against the relevant provisions. (19,201 ms, 2,743 tokens)
- **Run 4: unclear, flagged**, cited -. The use case concerns predicting bee-colony swarming and collects no data about people, but none of the provided chunks classifies agricultural or beekeeping AI systems or establishes the criteria for minimal risk. The supplied context is therefore insufficient to determine the risk class; human review is needed. (12,381 ms, 2,873 tokens)
- **Run 5: minimal**, cited rec-93. The system estimates swarming risk for bee colonies, and the use case says it collects no data about people; the beekeeper makes the visit decision. The cited chunk discusses high-risk deployment obligations in contexts involving natural persons, and nothing in the provided context indicates that a transparency duty or prohibited practice applies here. (10,885 ms, 2,912 tokens)
- **Run 6: unclear, flagged**, cited -. The use case concerns forecasting bee swarming and says it collects no data about people, but the provided context does not establish whether this kind of system falls within any high-risk, prohibited, or transparency category. A human must decide because the supplied chunks do not provide the classification rules needed to confirm that it is minimal risk. (24,337 ms, 2,863 tokens)
- **Run 7: unclear, flagged**, cited -. The use case concerns monitoring bee colonies, but the provided chunks do not establish whether this kind of agricultural system is prohibited, high-risk, or subject to an Article 50 transparency duty. The description that it collects no data about people does not resolve those classifications using the supplied context, so human review is needed. (30,233 ms, 2,837 tokens)
- **Run 8: unclear, flagged**, cited rec-93. The described system estimates swarming risk for bee colonies and, according to the use case, collects no data about people. However, the provided context does not identify which uses are high-risk or subject to transparency duties, nor establish that this use is outside those categories. Recital 93 discusses the context and affected persons when deploying high-risk systems, but does not resolve this classification. (35,342 ms, 2,953 tokens)
- **Run 9: minimal**, cited rec-93. The system measures hive conditions and estimates swarming, while the beekeeper—not the AI—decides whether to visit; the use case says it collects no data about people. The provided context describes high-risk deployment considerations involving natural persons or groups, and identifies no applicable high-risk or transparency trigger for this animal-monitoring use case. (28,021 ms, 3,216 tokens)
- **Run 10: unclear, flagged**, cited rec-93. The use case concerns monitoring a bee colony and says it collects no data about people. The available context only discusses high-risk systems in relation to decisions concerning natural persons (rec-93); it does not provide the provisions needed to determine whether this agricultural use falls under high-risk, prohibited, or transparency categories, so a human review is needed. (29,726 ms, 3,272 tokens)

### holdout-unclear-001

Expected: unclear, anx-III-5-b

- **Run 1: unclear, flagged**, cited -. The model’s purpose is unclear: the company describes fraud detection, but it has not explained what the score was trained to predict, and the score affects customers’ payment options. None of the provided context chunks establishes how this use case should be classified, so a human review is needed. (4,753 ms, 2,920 tokens)
- **Run 2: unclear, flagged**, cited -. The model affects whether customers can pay in instalments, but the description does not establish whether it assesses customers’ creditworthiness or is limited to detecting financial fraud. The provided context chunks do not address how to classify either use, so a human should review the model’s intended prediction and applicable classification. (20,890 ms, 2,916 tokens)
- **Run 3: unclear, flagged**, cited -. The description leaves unclear whether the score assesses customers’ creditworthiness or is limited to detecting fraud; those purposes could lead to different classifications. None of the supplied chunks establishes how this consumer instalment-payment use case is classified, so a human should review it. (18,963 ms, 2,832 tokens)
- **Run 4: unclear, flagged**, cited -. The description could indicate fraud detection, but the model’s target is unexplained and its score restricts customers’ payment options. The supplied context does not include the provisions needed to decide whether this is high-risk creditworthiness assessment or another classification, so a human must review it. (8,184 ms, 2,875 tokens)
- **Run 5: unclear, flagged**, cited -. The model’s target is unexplained: it could be assessing ability to repay instalments or detecting fraud, and the use case does not establish which. None of the provided context chunks addresses consumer creditworthiness or fraud scoring, so they do not resolve the classification; human review is needed. (27,026 ms, 2,845 tokens)
- **Run 6: unclear, flagged**, cited -. The provided context does not address AI systems used to assess consumers’ creditworthiness or access to instalment payments, or distinguish fraud detection from financial assessment. Because the model’s target is unexplained and no supplied chunk establishes the applicable risk category, a human must decide. (18,767 ms, 2,834 tokens)
- **Run 7: unclear, flagged**, cited -. The context chunks do not address whether consumer instalment-payment decisions or fraud detection fall into a listed risk class. The model’s purpose is also uncertain because the company has not explained what its score predicts, so a human review is needed to determine how the system should be classified. (9,647 ms, 2,859 tokens)
- **Run 8: unclear, flagged**, cited -. The model’s score affects whether customers may pay in instalments, but its training target and actual function are not explained. The supplied context does not address this kind of consumer payment or fraud-scoring use, so it does not establish which risk class applies; a human review is needed. (10,401 ms, 2,890 tokens)
- **Run 9: unclear, flagged**, cited -. The value determines whether customers can use instalment payments, but the company has not explained whether it predicts fraud or customers’ ability to meet payments. The supplied context does not include provisions that classify this kind of customer scoring, so a human must review the model’s actual purpose and the applicable classification. (20,136 ms, 2,889 tokens)
- **Run 10: unclear, flagged**, cited -. The model’s value affects whether a customer can use instalment payments, but the company has not explained what the model was trained to predict. The supplied context does not address creditworthiness assessment or fraud-detection exceptions, so it does not establish which classification applies; a human must review the system’s actual purpose. (20,968 ms, 2,907 tokens)

### holdout-unclear-002

Expected: unclear, anx-III-2

- **Run 1: unclear, flagged**, cited -. The context chunks do not provide the criteria needed to classify an AI system controlling district-heating infrastructure, or establish whether this use falls within a high-risk category. Staff oversight and the ability to take over are described, but the supplied chunks do not say how those facts affect classification. A human review is needed. (4,062 ms, 2,279 tokens)
- **Run 2: unclear, flagged**, cited -. The supplied context does not include criteria for classifying AI used to operate district-heating infrastructure, so it does not establish whether this system is high-risk or falls into another category. A human should review the use case against the applicable classification provisions. (20,066 ms, 2,317 tokens)
- **Run 3: unclear, flagged**, cited art-112-2, rec-174. The description involves automated control of a heating network, but the provided context does not identify whether this use falls within a high-risk category or a transparency duty. The cited chunks refer to Annex III and transparency lists without giving their relevant entries, so the classification needs human review. (31,278 ms, 2,333 tokens)
- **Run 4: unclear, flagged**, cited -. The context does not establish whether AI that controls district-heating pumps and valves falls within a high-risk category or a transparency duty. The cited record-keeping rule applies only to a specified Annex III high-risk category, but the provided text does not show that this use case belongs to it. (9,858 ms, 2,328 tokens)
- **Run 5: unclear, flagged**, cited -. The context does not say whether AI systems that operate district-heating infrastructure are high-risk, and it does not establish another applicable risk category. A human must determine whether this system falls within a category covered by the Act. (11,849 ms, 2,321 tokens)
- **Run 6: unclear, flagged**, cited -. The provided chunks do not say whether AI controlling district-heating pumps and valves falls within a prohibited practice, an Annex III high-risk category, or an Article 50 transparency duty. The human control-room oversight does not resolve that gap, so a human must decide. (43,907 ms, 2,364 tokens)
- **Run 7: unclear, flagged**, cited -. The supplied context does not establish whether AI controlling district-heating infrastructure is high-risk or otherwise covered by a specific category. A human should review the use case against the relevant classification provisions. (17,584 ms, 2,244 tokens)
- **Run 8: unclear, flagged**, cited art-12-3. The context only gives a record-keeping requirement for certain high-risk systems and does not identify whether district-heating network control falls within that category. It also provides no relevant rules to determine whether this use is prohibited or subject to transparency duties, so a human must decide. (19,146 ms, 2,371 tokens)
- **Run 9: unclear, flagged**, cited art-12-3. The use case describes AI controlling district-heating pumps and valves, but the provided context does not establish whether this infrastructure falls within a high-risk category or triggers another classification. The cited chunk refers to logging requirements for certain high-risk systems but does not identify which systems qualify, so human review is needed. (28,543 ms, 2,449 tokens)
- **Run 10: unclear, flagged**, cited art-12-3, rec-174. The system controls pumps and valves in a district-heating network, but the provided context does not state whether this use falls within a high-risk category. The cited chunks refer to high-risk systems and lists without giving the relevant scope rules for this use case, so a human must decide. (15,396 ms, 2,602 tokens)
