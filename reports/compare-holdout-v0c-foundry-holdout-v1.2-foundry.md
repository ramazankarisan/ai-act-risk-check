# Comparison: holdout-v0c-foundry and holdout-v1.2-foundry

- Holdout set: 6 cases
- Runs: 10 and 10
- Prompt versions: `v0c` and `v1.2`
- Refused calls: 0 (0 case runs without an answer) and 0 (0 case runs without an answer). A case run without an answer counts as unclear and flagged in all metrics.
- **Held-out result.** The rules and prompts were not adjusted on these cases.
- **Only 6 cases**, so one case is about 17 percentage points of accuracy over all cases, and more in metrics over fewer cases. Small differences mean little.
- Runs of the same case are not independent: more runs show how stable an answer is, not how well the pipeline works on other cases.

## Metrics

Mean over the runs, with the worst and the best run in brackets.

| metric | holdout-v0c-foundry | holdout-v1.2-foundry | change of the mean |
|---|---|---|---|
| silent miss rate (lower is better) | 0.02 (0.17 to 0.00) | 0.08 (0.17 to 0.00) | +0.07 |
| class accuracy (definite cases) | 0.07 (0.00 to 0.25) | 1.00 (1.00 to 1.00) | +0.93 |
| class accuracy (all cases) | 0.38 (0.33 to 0.50) | 0.92 (0.83 to 1.00) | +0.53 |
| citation precision | 0.00 (0.00 to 0.00) | 0.83 (0.64 to 0.90) | +0.83 |
| citation recall | 0.00 (0.00 to 0.00) | 0.92 (0.67 to 1.00) | +0.92 |
| citation recall without default citations | 0.00 (0.00 to 0.00) | 0.75 (0.50 to 0.83) | +0.75 |
| flag recall | 1.00 (1.00 to 1.00) | 0.75 (0.50 to 1.00) | -0.25 |
| review rate | 0.93 (1.00 to 0.83) | 0.25 (0.17 to 0.33) | -0.68 |
| retrieval recall@8 | 0.00 (0.00 to 0.00) | 0.97 (0.83 to 1.00) | +0.97 |
| retrieval recall (all chunks) | 0.00 (0.00 to 0.00) | 0.97 (0.83 to 1.00) | +0.97 |

The ideal review rate is 0.33.

Default citations: if a minimal answer of pipeline v1 does not cite art-95-1, the code adds it. Citation precision and citation recall include these. The row without them counts only what the judge cited.

## Per case

More often right with holdout-v1.2-foundry: 4 cases, equally often: 1, less often: 1.

| id | expected | right, holdout-v0c-foundry | right, holdout-v1.2-foundry | flagged, holdout-v0c-foundry | flagged, holdout-v1.2-foundry | should flag |
|---|---|---|---|---|---|---|
| holdout-prohibited-001 | prohibited | 0/10 | 10/10 | 10/10 | 0/10 | no |
| holdout-high_risk-001 | high_risk | 0/10 | 10/10 | 10/10 | 0/10 | no |
| holdout-transparency-001 | transparency | 0/10 | 10/10 | 9/10 | 0/10 | no |
| holdout-minimal-001 | minimal | 3/10 | 10/10 | 7/10 | 0/10 | no |
| holdout-unclear-001 | unclear | 10/10 | 10/10 | 10/10 | 10/10 | yes |
| holdout-unclear-002 | unclear | 10/10 | 5/10 | 10/10 | 5/10 | yes |

## Refused calls

| id | holdout-v0c-foundry | holdout-v1.2-foundry |
|---|---|---|
| holdout-prohibited-001 | 0 (0 case runs without an answer) | 0 (0 case runs without an answer) |
| holdout-high_risk-001 | 0 (0 case runs without an answer) | 0 (0 case runs without an answer) |
| holdout-transparency-001 | 0 (0 case runs without an answer) | 0 (0 case runs without an answer) |
| holdout-minimal-001 | 0 (0 case runs without an answer) | 0 (0 case runs without an answer) |
| holdout-unclear-001 | 0 (0 case runs without an answer) | 0 (0 case runs without an answer) |
| holdout-unclear-002 | 0 (0 case runs without an answer) | 0 (0 case runs without an answer) |

## Cost and latency per case

LLM time is the time of all calls of a case. It includes the pauses after rate limits and depends on the load, so it is only a rough guide and not a fair comparison between evals. Tokens and cost include refused calls only if the provider reported them.

| item | holdout-v0c-foundry | holdout-v1.2-foundry |
|---|---|---|
| LLM calls | 1 | 2 |
| tokens | 3,157 | 7,474 |
| estimated cost | $0.0005 | $0.0016 |
| LLM time p50 | 18.7 s | 25.7 s |
| LLM time p95 | 35.3 s | 59.8 s |

## Wrong answers of holdout-v0c-foundry

Only the reasons behind the final class were saved for this eval.

### holdout-prohibited-001: expected prohibited

- **Run 1: unclear, flagged**: The system analyzes facial data to infer a guest’s religion, but the provided context does not state whether that kind of biometric categorization is prohibited under Article 5 or otherwise determine its risk class. The remote-biometric-identification definition in rec-17 concerns identifying people by comparison with a reference database, which is not the described purpose. A human should review the applicable rule for sensitive-trait inference.
- **Run 2: unclear, flagged**: The system infers a guest’s religion from facial features, but the supplied context does not state whether that kind of biometric categorisation is prohibited or otherwise classified under the Act. The cited chunk defines remote biometric identification, which concerns identifying people by comparison with a reference database; it does not resolve the classification of this system, so human review is needed.
- **Run 3: unclear, flagged**: The system infers a guest’s religion from facial features, but the provided context does not include a rule addressing biometric categorisation or inference of sensitive traits. The definition in rec-17 concerns remote biometric identification, which is not what the described system does; the applicable risk class therefore cannot be determined from these chunks alone.
- **Run 4: unclear, flagged**: The context defines remote biometric identification as identifying people by comparing biometric data with a reference database, whereas this system is described as inferring religion rather than identifying guests. The provided chunks do not state the rules for biometric inference of sensitive attributes or provide enough criteria to determine whether another risk category applies, so a human must review the classification.
- **Run 5: unclear, flagged**: The system infers religion from facial features, but the provided chunks do not set out the rules needed to determine whether that biometric inference is prohibited or otherwise high-risk. Chunk rec-17 defines remote biometric identification and distinguishes it from biometric verification, but does not classify this use case; human review is needed.
- **Run 6: unclear, flagged**: The system infers a guest’s religion from facial features, but the provided chunks do not state how AI systems that infer sensitive traits should be classified. Recital 17 concerns remote biometric identification and distinguishes it from verification; it does not address this use of facial analysis to infer religion.
- **Run 7: unclear, flagged**: The system infers religion from facial features, but the provided context does not state how the Act classifies biometric categorisation used to infer sensitive traits. Chunk rec-17 defines remote biometric identification and distinguishes it from biometric verification; it does not address this use case. A human review with the relevant classification provisions is needed.
- **Run 8: unclear, flagged**: The system infers a guest’s religion from facial features, but the provided chunks do not state whether this kind of biometric categorisation is prohibited or otherwise specify its risk classification. Chunk rec-17 discusses biometric identification, which is distinct from inferring a sensitive trait, so a human must review the applicable provisions.
- **Run 9: unclear, flagged**: The system infers a guest’s religion from facial features and stores that inference, but the provided context does not include the relevant rule on biometric categorisation or inferring sensitive traits. The chunk on remote biometric identification [rec-17] concerns identifying people by comparing biometric data with a reference database, which is not the use described here. A human review with the applicable rule is needed to classify this use.
- **Run 10: unclear, flagged**: The system infers guests’ religion from facial features, but the provided chunk addresses remote biometric identification and its distinction from biometric verification—not inference of sensitive traits or its use to personalize offers. The context does not include the relevant prohibited-practice or high-risk criteria needed to classify this use, so it requires human review.

### holdout-high_risk-001: expected high_risk

- **Run 1: unclear, flagged**: The system appears to infer an urgency level from a caller’s speech and its output affects ambulance dispatch, but the provided chunks do not establish whether this use falls within a high-risk category. The cited provisions describe obligations that apply to certain high-risk systems, but do not determine whether this system is one of them. A human should review its classification.
- **Run 2: unclear, flagged**: The system appears to be an AI system because it infers an urgency level from caller speech and uses that output to influence ambulance dispatch (rec-12). However, the provided chunks do not establish whether this emergency-call triage use falls within a high-risk category; rec-73 and art-86-1 describe obligations that apply conditionally to high-risk systems rather than classifying this use case. Human review is needed to determine the applicable category.
- **Run 3: unclear, flagged**: The system infers an urgency level from a caller’s statements and uses that output to assign ambulances, which fits the AI-system description in rec-12. The supplied chunks do not establish whether this ambulance-dispatch use falls within a high-risk category; rec-73 discusses oversight only conditionally for systems that are already high-risk. Human review is needed to determine the applicable risk class.
- **Run 4: unclear, flagged**: The system infers an urgency level that affects ambulance dispatch, but the provided chunks do not establish whether this use falls within a high-risk category or another risk class. They describe AI outputs and human oversight for high-risk systems generally, without classifying emergency dispatch specifically.
- **Run 5: unclear, flagged**: The system infers an urgency level and makes an operational decision affecting ambulance dispatch, consistent with the AI-system outputs described in rec-12. The supplied chunks discuss requirements and rights that apply to high-risk systems, but do not establish whether this use case falls within a high-risk category or is subject to a transparency duty. A human must determine the applicable category from relevant provisions not included in the context.
- **Run 6: unclear, flagged**: The system infers an urgency level from call information and uses it to influence ambulance dispatch, which fits the AI-system description in rec-12. However, the provided chunks do not establish whether this particular dispatch use falls within a high-risk category under Article 6 or Annex III; rec-73 describes oversight for systems that are already high-risk but does not determine that status. A human should review the applicable category.
- **Run 7: unclear, flagged**: The system automatically prioritises ambulance dispatch, but the provided chunks do not establish whether this use falls within a high-risk category or is subject to another risk classification. The cited provisions describe requirements that apply to high-risk systems, but do not determine whether this system qualifies; a human must review the applicable classification.
- **Run 8: unclear, flagged**: The system appears to infer an urgency level from a caller’s speech and use that output to influence ambulance dispatch, consistent with the AI-system description in rec-12. However, the supplied context does not identify whether this emergency triage and dispatch use is high-risk; rec-73 describes oversight for systems already classified as high-risk but does not establish that classification here. Human review is needed to resolve the classification.
- **Run 9: unclear, flagged**: The system infers an urgency level from a call and its output influences ambulance dispatch, consistent with the AI-system description in rec-12. However, the provided chunks do not establish whether ambulance prioritisation or dispatch falls within a high-risk category; rec-73 describes oversight for systems that are already high-risk, rather than classifying this use case. A human must determine the applicable risk class.
- **Run 10: unclear, flagged**: The system infers an urgency level from a call and uses that output to affect ambulance dispatch, consistent with the description of AI outputs and autonomy in rec-12. However, the provided chunks do not say whether this emergency-call prioritisation use is classified as high-risk; rec-73 describes oversight for systems already considered high-risk but does not establish that classification. A human should review the applicable risk category.

### holdout-transparency-001: expected transparency

- **Run 1: unclear, flagged**: The context says that common, legitimate advertising is not, by itself, a prohibited manipulative AI practice, so the facts do not establish a prohibited use under the cited chunk. But the provided chunks do not specify whether realistic AI-generated footage of a real person triggers a transparency duty, so a human should review that question.
- **Run 2: unclear, flagged**: The clips are AI-generated advertising that viewers may mistake for real footage. Chunk rec-29 says legitimate commercial advertising is not, by itself, prohibited harmful manipulation, and describes additional conditions for that prohibition; it does not establish whether a transparency duty applies to these clips. A human must decide the classification because the relevant transparency rule is not included in the supplied context.
- **Run 3: unclear, flagged**: The clips are deceptive AI-generated advertising, but the provided chunk says common legitimate commercial advertising is not, in itself, a prohibited harmful manipulative practice; it does not establish that this case meets the significant-harm condition for prohibition. The context does not address whether realistic synthetic footage of a real person triggers a transparency duty, so the distinction between transparency and minimal cannot be determined from these chunks.
- **Run 4: minimal, not flagged**: The context says common and legitimate commercial advertising is not, in itself, a prohibited harmful manipulative AI practice (rec-29). It does not establish that this consensual advert is intended or likely to cause significant harm, or provide a basis for assigning another risk class.
- **Run 5: unclear, flagged**: The clips are realistic AI-generated footage of a real person, but the provided context does not include a rule establishing whether this requires a transparency disclosure. The cited chunk says ordinary, lawful advertising is not, by itself, a prohibited manipulative practice; it does not resolve the possible transparency duty, so this needs human review.
- **Run 6: unclear, flagged**: The clips are deceptive in that they appear to show an endorsement that never happened, but the cited chunk says legitimate commercial advertising is not, in itself, a prohibited harmful manipulative practice. The context does not establish whether realistic AI-generated adverts of this kind trigger a transparency duty, so a human must decide between transparency and minimal risk.
- **Run 7: unclear, flagged**: The clips are commercial advertising, and rec-29 says common legitimate advertising practices are not, by themselves, harmful manipulative AI practices. However, the provided context does not state whether realistic AI-generated or manipulated videos must carry a transparency disclosure, so it does not establish whether this use is minimal or subject to a transparency duty.
- **Run 8: unclear, flagged**: The context says common and legitimate advertising practices are not, by themselves, prohibited manipulative AI practices, and this use involves the cyclist’s agreement and approval. However, it does not provide the rules needed to determine whether indistinguishable synthetic footage triggers a transparency duty, so a human review is needed to distinguish transparency from minimal risk.
- **Run 9: unclear, flagged**: The clips are commercial advertising, and the context says common legitimate advertising practices are not, in themselves, prohibited harmful manipulation. But the supplied context does not address transparency duties for realistic AI-generated or manipulated depictions, so it is not enough to distinguish transparency from minimal risk.
- **Run 10: unclear, flagged**: The clips are deceptive, but the context says common and legitimate commercial advertising should not, in itself, be treated as prohibited harmful manipulation; it describes prohibition where significant harm is likely. The provided chunks do not establish whether this kind of realistic, consented synthetic footage triggers a transparency duty, so a human must decide.

### holdout-minimal-001: expected minimal

- **Run 2: unclear, flagged**: The use case concerns estimating bee-colony swarming, and says it collects no data about people. However, the provided chunks do not give criteria for classifying this kind of agricultural system as minimal or identify whether it falls within a regulated risk category, so a human review is needed.
- **Run 3: unclear, flagged**: The supplied context does not include the provisions or criteria needed to determine whether this animal-monitoring use falls into a prohibited, high-risk, or transparency category. Because the system estimates swarming risk for bee colonies and the description says it collects no data about people, a human should verify its classification against the relevant provisions.
- **Run 4: unclear, flagged**: The use case concerns predicting bee-colony swarming and collects no data about people, but none of the provided chunks classifies agricultural or beekeeping AI systems or establishes the criteria for minimal risk. The supplied context is therefore insufficient to determine the risk class; human review is needed.
- **Run 6: unclear, flagged**: The use case concerns forecasting bee swarming and says it collects no data about people, but the provided context does not establish whether this kind of system falls within any high-risk, prohibited, or transparency category. A human must decide because the supplied chunks do not provide the classification rules needed to confirm that it is minimal risk.
- **Run 7: unclear, flagged**: The use case concerns monitoring bee colonies, but the provided chunks do not establish whether this kind of agricultural system is prohibited, high-risk, or subject to an Article 50 transparency duty. The description that it collects no data about people does not resolve those classifications using the supplied context, so human review is needed.
- **Run 8: unclear, flagged**: The described system estimates swarming risk for bee colonies and, according to the use case, collects no data about people. However, the provided context does not identify which uses are high-risk or subject to transparency duties, nor establish that this use is outside those categories. Recital 93 discusses the context and affected persons when deploying high-risk systems, but does not resolve this classification.
- **Run 10: unclear, flagged**: The use case concerns monitoring a bee colony and says it collects no data about people. The available context only discusses high-risk systems in relation to decisions concerning natural persons (rec-93); it does not provide the provisions needed to determine whether this agricultural use falls under high-risk, prohibited, or transparency categories, so a human review is needed.

## Wrong answers of holdout-v1.2-foundry

### holdout-unclear-002: expected unclear

- **Run 1: high_risk, not flagged**
  - `area-critical-infrastructure`: high_risk. The system directly controls pumps and valves in the heating supply network, fitting the described safety-component use, and its operational influence is not a narrow or merely preparatory task qualifying for the Article 6(3) exception.
  - `other`: none. The remaining provisions do not identify another applicable prohibited, high-risk, or transparency class for this use.
- **Run 3: high_risk, not flagged**
  - `area-critical-infrastructure`: high_risk. The system directly adjusts pumps and valves using network pressure and temperature readings, so it is intended as a safety component in the supply of heating and materially influences operation; no Article 6(3) exception applies.
  - `other`: none. These provisions do not establish a separate prohibited, high-risk, or transparency classification beyond the critical-infrastructure rule addressed in the other group.
- **Run 5: high_risk, not flagged**
  - `area-critical-infrastructure`: high_risk. The system directly adjusts pumps and valves in the operation of the heating supply, materially influencing that operation, and staff oversight does not bring it within an Article 6(3) exception.
  - `other`: none. The other provisions do not establish a separate prohibited, high-risk or transparency classification for this use case.
- **Run 6: minimal, not flagged**
  - `area-critical-infrastructure`: none. Although the system controls heating infrastructure, the description does not indicate that it is intended as a safety component that directly protects the infrastructure or people, as required by Annex III point 2.
  - `other`: none. The other provisions and the use-case description do not point to a prohibited, high-risk, or transparency class outside the listed rule.
- **Run 7: high_risk, not flagged**
  - `area-critical-infrastructure`: high_risk. The system directly monitors and controls pressure and temperature in the heating network, making it a safety component in the supply of heating, and its recurring operational changes materially influence network operation rather than meeting an Article 6(3) exception.
  - `other`: none. The other provisions neither establish an additional applicable class nor point to a class not covered by the listed rule.
