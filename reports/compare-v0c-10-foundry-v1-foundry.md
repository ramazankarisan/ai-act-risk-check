# Comparison: v0c-10-foundry and v1-foundry

- Golden set: 12 cases
- Runs: 10 and 10
- Prompt versions: `v0c` and `v1`
- **Not a held-out result.** The rules and prompts of the new pipeline were adjusted on these golden cases, so new cases can score lower.
- Runs of the same case are not independent: more runs show how stable an answer is, not how well the pipeline works on other cases.

## Metrics

Mean over the runs, with the worst and the best run in brackets.

| metric | v0c-10-foundry | v1-foundry | change of the mean |
|---|---|---|---|
| silent miss rate (lower is better) | 0.16 (0.25 to 0.08) | 0.11 (0.17 to 0.08) | -0.05 |
| class accuracy (definite cases) | 0.60 (0.50 to 0.70) | 0.89 (0.80 to 1.00) | +0.29 |
| class accuracy (all cases) | 0.67 (0.58 to 0.75) | 0.80 (0.67 to 0.92) | +0.13 |
| citation precision | 0.27 (0.27 to 0.28) | 0.85 (0.81 to 0.90) | +0.58 |
| citation recall | 0.32 (0.32 to 0.32) | 0.93 (0.89 to 0.94) | +0.61 |
| citation recall without default citations | 0.32 (0.32 to 0.32) | 0.76 (0.72 to 0.78) | +0.44 |
| flag recall | 1.00 (1.00 to 1.00) | 0.35 (0.00 to 0.50) | -0.65 |
| review rate | 0.35 (0.50 to 0.25) | 0.15 (0.08 to 0.17) | -0.20 |
| retrieval recall@8 | 0.32 (0.32 to 0.32) | 0.99 (0.92 to 1.00) | +0.67 |
| retrieval recall (all chunks) | 0.32 (0.32 to 0.32) | 1.00 (1.00 to 1.00) | +0.68 |

The ideal review rate is 0.17.

Default citations: if a minimal answer of pipeline v1 does not cite art-95-1, the code adds it. Citation precision and citation recall include these. The row without them counts only what the judge cited.

## Per case

More often right with v1-foundry: 5 cases, equally often: 4, less often: 3.

| id | expected | right, v0c-10-foundry | right, v1-foundry | flagged, v0c-10-foundry | flagged, v1-foundry | should flag |
|---|---|---|---|---|---|---|
| prohibited-001 | prohibited | 10/10 | 6/10 | 0/10 | 4/10 | no |
| prohibited-002 | prohibited | 10/10 | 10/10 | 0/10 | 0/10 | no |
| prohibited-003 | prohibited | 0/10 | 10/10 | 2/10 | 0/10 | no |
| high_risk-001 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| high_risk-002 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| high_risk-003 | high_risk | 10/10 | 10/10 | 0/10 | 0/10 | no |
| transparency-001 | transparency | 1/10 | 3/10 | 9/10 | 7/10 | no |
| transparency-002 | transparency | 0/10 | 10/10 | 0/10 | 0/10 | no |
| minimal-001 | minimal | 9/10 | 10/10 | 1/10 | 0/10 | no |
| minimal-002 | minimal | 0/10 | 10/10 | 10/10 | 0/10 | no |
| unclear-001 | unclear | 10/10 | 7/10 | 10/10 | 7/10 | yes |
| unclear-002 | unclear | 10/10 | 0/10 | 10/10 | 0/10 | yes |

## Cost and latency per case

LLM time is the time of all calls of a case. It includes the pauses after rate limits and depends on the load, so it is only a rough guide and not a fair comparison between evals.

| item | v0c-10-foundry | v1-foundry |
|---|---|---|
| LLM calls | 1 | 2 |
| tokens | 2,377 | 6,558 |
| estimated cost | $0.0003 | $0.0013 |
| LLM time p50 | 14.7 s | 22.2 s |
| LLM time p95 | 25.1 s | 47.6 s |

## Wrong answers of v0c-10-foundry

Only the reasons behind the final class were saved for this eval.

### prohibited-003: expected prohibited

- **Run 1: transparency, not flagged**: The AI infers agents’ emotions, so it is an emotion recognition system. Article 50(3) requires deployers to inform people exposed to an emotion recognition system that it is operating; the provided context does not establish another risk class for this use.
- **Run 2: transparency, not flagged**: The system infers agents’ emotions, so it is an emotion recognition system covered by the transparency obligation in art-50-3: deployers must inform the people exposed to it. The supplied context does not establish a separate prohibited or high-risk classification for this workplace use.
- **Run 3: transparency, flagged**: The supplied context identifies emotion recognition systems as subject to a transparency duty: deployers must inform the people exposed to them. The context does not include a workplace-specific prohibition, so a human should review whether another rule changes the classification.
- **Run 4: transparency, not flagged**: The system infers agents’ emotions, making it an emotion recognition system under the supplied context. Article 50(3) requires deployers to inform natural persons exposed to such a system, so the transparency class applies.
- **Run 5: transparency, not flagged**: The system infers agents’ emotions, so it is an emotion recognition system. Under [art-50-3], deployers must inform natural persons exposed to an emotion recognition system; the described use does not match the stated criminal-offence exception.
- **Run 6: transparency, not flagged**: The system infers agents’ emotions, so it is an emotion recognition system. The deployer must inform the agents exposed to it under Article 50(3); the provided context does not establish a high-risk or prohibited classification for this use.
- **Run 7: transparency, not flagged**: The system infers agents’ emotions, so it is an emotion recognition system. Article 50(3) requires deployers to inform natural persons exposed to such a system; the stated use is not described as one of the listed criminal-offence exceptions.
- **Run 8: transparency, not flagged**: The AI infers agents’ emotions, making it an emotion recognition system. Article 50(3) requires deployers to inform people exposed to such a system, and the described use is not stated to fall within the criminal-offence exception.
- **Run 9: transparency, not flagged**: The AI infers agents’ emotions, and team leads use the resulting scores in performance reviews. The context says deployers of emotion recognition systems must inform the natural persons exposed to them, so a transparency obligation applies [art-50-3].
- **Run 10: transparency, flagged**: The system infers agents’ emotions, so it is an emotion recognition system, and the cited chunk requires deployers to inform people exposed to such systems. The provided context does not establish whether any separate rule for emotion recognition in workplace performance reviews applies, so this classification needs human review.

### transparency-001: expected transparency

- **Run 1: unclear, flagged**: The context identifies online chatbots as a possible use of AI systems, but it does not state whether this customer-service chatbot triggers a transparency duty or falls into another risk class. The human handover and the chatbot’s stated customer-service tasks do not resolve that gap, so a human review is needed.
- **Run 3: unclear, flagged**: The context identifies online chatbots as AI systems but does not establish whether this customer-service chatbot triggers a transparency duty or falls into another risk class. It provides no relevant criteria for deciding that question, so human review is needed.
- **Run 4: unclear, flagged**: The context identifies an online chatbot as an AI system, but it does not provide the rules needed to determine whether this customer-service chatbot triggers a transparency duty or falls into the minimal-risk class. A human must decide based on applicable provisions not included in the context.
- **Run 5: unclear, flagged**: The context identifies an online chatbot as an AI system, but it does not provide the rules needed to determine whether this chatbot triggers an Article 50 transparency duty. The supplied chunks also do not establish that this customer-service use is prohibited or high-risk, so the classification needs human review.
- **Run 6: unclear, flagged**: The context identifies online chatbots as AI systems but does not establish whether this customer-service chatbot has a transparency duty or falls into another risk class. A human should review the classification because the provided chunks do not resolve that question.
- **Run 7: unclear, flagged**: The context identifies online chatbots as a possible form of AI system, but does not state the transparency requirements for users interacting with one or establish whether this customer-service use falls within them. A human review is needed to distinguish transparency from minimal risk on the supplied information.
- **Run 8: minimal, not flagged**: The supplied context identifies online chatbots as AI systems that may be provided as digital services, but it does not establish a transparency duty for this use case. No supplied chunk indicates that answering questions about tariffs, meter readings, or moving house is prohibited or high-risk, so the use case is minimal on the provided evidence.
- **Run 9: unclear, flagged**: The context identifies an online chatbot as an AI system, but does not include the operative rules needed to determine whether this customer-service use triggers a transparency duty or another risk category. A human should review the classification against those rules.
- **Run 10: unclear, flagged**: The context identifies an online chatbot as an example of an AI system, but does not establish whether this customer-service chatbot triggers a transparency duty or falls into another risk class. A human review is needed because the provided chunks do not resolve its classification.

### transparency-002: expected transparency

- **Run 1: minimal, not flagged**: The described tool generates product and advertising images and blocks sexual and intimate images. The cited prohibition concerns realistic intimate or sexually explicit material depicting an identifiable natural person without consent, which the described tool blocks; no supplied chunk indicates another applicable risk category.
- **Run 2: minimal, not flagged**: The use case generates product and advertising images, and the tool blocks sexual and intimate images. The cited prohibition concerns realistic intimate or sexually explicit material depicting an identifiable natural person without consent, which the described tool blocks; no provided context establishes another applicable risk class.
- **Run 3: minimal, not flagged**: The cited prohibition concerns realistic intimate or sexually explicit material depicting an identifiable natural person without that person’s consent. The tool blocks sexual and intimate images, and the supplied context does not establish another applicable risk category or transparency duty.
- **Run 4: minimal, not flagged**: The cited prohibition concerns realistic intimate or sexually explicit material depicting an identifiable natural person without that person’s consent. The tool blocks sexual and intimate images, and the described product-image use does not otherwise match that prohibited practice; the provided context does not establish a high-risk or transparency duty for this use case.
- **Run 5: minimal, not flagged**: The cited prohibition concerns realistic intimate or sexually explicit material depicting an identifiable natural person without that person’s specified consent. The tool blocks sexual and intimate images, and the use case gives no indication of another prohibited or high-risk purpose or of an applicable transparency duty; on the provided context, it is minimal risk.
- **Run 6: minimal, not flagged**: The cited prohibition concerns realistic intimate or sexually explicit material depicting an identifiable natural person without that person’s explicit consent. Pictavo Studio blocks sexual and intimate images, and the described product-photo use does not otherwise match that prohibition; the provided context identifies no applicable high-risk or transparency duty.
- **Run 7: minimal, not flagged**: The described tool generates product and advertising images and blocks sexual and intimate images, so the use case does not match the specific prohibited practice in art-5-1-ba. The context provides no basis for classifying this ordinary advertising-image generation use as high-risk or subject to a transparency duty.
- **Run 8: minimal, not flagged**: The cited prohibition concerns realistic intimate or sexually explicit material depicting an identifiable natural person without that person’s explicit consent. The tool blocks sexual and intimate images, and the described product and advertising-image use does not otherwise match that prohibition; the provided context identifies no applicable high-risk or transparency duty.
- **Run 9: minimal, not flagged**: The cited prohibition applies to realistic images of an identifiable natural person’s intimate parts or sexually explicit activities without consent. This tool blocks sexual and intimate images, and the described product and advertising image generation does not otherwise match that prohibition; no high-risk or transparency duty is established by the provided context.
- **Run 10: minimal, not flagged**: The use case generates product and advertising images and blocks sexual and intimate images; the cited prohibition concerns realistic intimate or sexually explicit material depicting an identifiable natural person without consent. The description gives no indication of a high-risk use or a transparency duty, so it falls into the minimal category based on the provided context.

### minimal-001: expected minimal

- **Run 3: unclear, flagged**: The use case describes forecasting shop demand to plan baking, with no stated manipulation, high-risk application, or transparency-triggering interaction. However, the provided chunks do not include the criteria needed to determine whether this ordinary business use is minimal or falls into another class, so a human should review it.

### minimal-002: expected minimal

- **Run 1: unclear, flagged**: The use case describes filtering spam and phishing emails, but the provided context does not establish whether that activity is minimal risk or subject to another category. The only chunk mentioning filters, rec-16, concerns biometric categorisation and does not address email filtering, so a human review is needed.
- **Run 2: unclear, flagged**: The provided context does not address email spam or phishing filters, or establish whether this use case falls into a listed risk category. A human must review it because the supplied chunks are insufficient to determine the classification.
- **Run 3: unclear, flagged**: The provided context does not address email spam or phishing filtering, nor does it establish whether this use case falls within a high-risk, transparency, or minimal-risk category. A human review is needed to classify it using relevant provisions.
- **Run 4: unclear, flagged**: The context chunks do not address AI systems that filter spam or phishing emails, or establish whether this use case falls into a risk category. A human must review the classification because the provided context is insufficient.
- **Run 5: unclear, flagged**: The provided context does not address email spam or phishing filtering, or establish whether this use case falls under a prohibited practice, a high-risk category, or a transparency duty. A human review is needed to determine the applicable class.
- **Run 6: unclear, flagged**: The provided context chunks do not address email spam or phishing filtering, or establish whether it falls under a prohibited practice, a high-risk category, or a transparency duty. The use case therefore cannot be classified confidently from the supplied context and needs human review.
- **Run 7: unclear, flagged**: The provided context does not address email filtering or establish whether this use case falls under a prohibited practice, a high-risk category, or a transparency duty. A human must assess it using relevant provisions not included here.
- **Run 8: unclear, flagged**: The use case describes AI filtering spam and phishing from a customer-service inbox, but none of the provided chunks classify this kind of system or establish whether it falls under a prohibited, high-risk, or transparency category. A human review is needed because the supplied context does not support a definite classification.
- **Run 9: unclear, flagged**: The supplied context does not address ordinary email filtering or provide rules that would establish whether this use case is prohibited, high-risk, or subject to transparency duties. A human must review the applicable provisions to determine its classification.
- **Run 10: unclear, flagged**: The supplied context chunks do not address filtering spam or phishing emails, or establish whether this use case falls into a prohibited, high-risk, or transparency category. A human review is needed to classify it using relevant provisions.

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
