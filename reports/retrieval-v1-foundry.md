# Retrieval v1: rules first, then search

- Run at: 2026-12-30 15:19 UTC
- Fact extraction: `gpt-6-luna`; no judge
- Corpus: `02024R1689-20260727`, recitals from the 2024 text
- Golden set: 12 cases, search: BM25, filled up to 12
- Runs: 3

## Metrics

| metric | mean | run 1 | run 2 | run 3 |
|---|---|---|---|---|
| recall@8 | 0.98 | 1.00 | 0.94 | 1.00 |
| recall over all chunks | 1.00 | 1.00 | 1.00 | 1.00 |
| recall from rule chunks only | 0.83 | 0.83 | 0.83 | 0.83 |
| search alone, all raw hits | 0.64 | 0.65 | 0.62 | 0.65 |
| search alone, recall@8 | 0.54 | 0.54 | 0.54 | 0.54 |
| search alone, recall@12 | 0.62 | 0.62 | 0.62 | 0.62 |
| average chunks per case | 12.83 | 12.83 | 12.75 | 12.92 |
| average different search hits per case | 16.28 | 16.33 | 16.33 | 16.17 |

How to read these numbers:

- **Not a held-out result.** The criteria map, the extractor prompt and the default chunk were adjusted on these golden cases. New cases can score lower.
- **Recall does not count extra chunks as errors.** A wrong match lowers it only if it pushes an expected chunk past the first 8, or if it is triggered and so removes the default chunk.
- **Search alone** is what the queries returned: 12 hits per query, one query per matched rule, or the whole description if no rule matched. It includes chunks that a rule had already added. Several queries return more than 12 hits, so compare the @8 and @12 rows with the baseline below.
- Search alone still depends on the rules: they choose the search phrases, which use the wording of their own provisions.

## Baseline search (as in eval-v0c)

One BM25 query with the whole description. It has no LLM step, so every run is equal.

| metric | value |
|---|---|
| recall@8 | 0.32 |
| recall@12 | 0.32 |

## Per case

| id | recall@8 | all chunks | search alone (raw) | chunks |
|---|---|---|---|---|
| prohibited-001 | 1.00 | 1.00 | 1.00 | 12.00 |
| prohibited-002 | 1.00 | 1.00 | 1.00 | 12.00 |
| prohibited-003 | 1.00 | 1.00 | 1.00 | 18.00 |
| high_risk-001 | 1.00 | 1.00 | 0.50 | 12.00 |
| high_risk-002 | 1.00 | 1.00 | 0.50 | 12.00 |
| high_risk-003 | 1.00 | 1.00 | 0.50 | 12.00 |
| transparency-001 | 1.00 | 1.00 | 1.00 | 12.00 |
| transparency-002 | 1.00 | 1.00 | 1.00 | 12.00 |
| minimal-001 | 1.00 | 1.00 | 0.00 | 12.00 |
| minimal-002 | 1.00 | 1.00 | 0.00 | 12.00 |
| unclear-001 | 1.00 | 1.00 | 0.33 | 12.00 |
| unclear-002 | 0.78 | 1.00 | 0.89 | 16.00 |

## Missing expected articles

| id | expected article | not retrieved (runs) | retrieved after the first 8 |
|---|---|---|---|
| unclear-002 | art-5-1-f | 0/3 | 1/3 |
| unclear-002 | rec-18 | 0/3 | 1/3 |

## Details

### prohibited-001

Expected: art-5-1-c

- **Run 1**, rules: social-scoring (triggered). Chunks: art-5-1-c (rule), rec-31 (search), rec-58 (search), rec-4 (search), anx-III-7-c (search), rec-59 (search), art-112-13 (search), art-5-1-b (search), rec-29 (search), rec-28 (search), rec-16 (search), art-7-2-h (search)
- **Run 2**, rules: social-scoring (triggered). Chunks: art-5-1-c (rule), rec-31 (search), rec-58 (search), rec-4 (search), anx-III-7-c (search), rec-59 (search), art-112-13 (search), rec-29 (search), rec-56 (search), art-5-1-b (search), rec-28 (search), art-99-7-c (search)
- **Run 3**, rules: social-scoring (triggered). Chunks: art-5-1-c (rule), rec-31 (search), rec-58 (search), art-5-1-b (search), anx-III-7-c (search), rec-4 (search), rec-16 (search), art-112-13 (search), rec-59 (search), art-7-2-h (search), anx-III-5-b (search), rec-29 (search)

### prohibited-002

Expected: art-5-1-e

- **Run 1**, rules: uses-biometrics (triggered), area-biometrics (triggered). Chunks: art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-50-3 (rule), art-3-pt-40 (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), art-5-1-h (rule), rec-43 (search), rec-15 (search)
- **Run 2**, rules: uses-biometrics (triggered), area-biometrics (triggered). Chunks: art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-50-3 (rule), art-3-pt-40 (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), art-5-1-h (rule), rec-43 (search), rec-15 (search)
- **Run 3**, rules: uses-biometrics (triggered), area-biometrics (triggered). Chunks: art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-50-3 (rule), art-3-pt-40 (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), art-5-1-h (rule), rec-95 (search), rec-43 (search)

### prohibited-003

Expected: art-5-1-f

- **Run 1**, rules: emotions-at-work-or-education (triggered), emotion-recognition (triggered), social-scoring (triggered), uses-biometrics (triggered), area-biometrics (triggered), area-employment (triggered). Chunks: art-5-1-f (rule), art-3-pt-39 (rule), rec-18 (rule), rec-44 (rule), anx-III-1-c (rule), art-50-3 (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), art-5-1-c (rule), art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-3-pt-40 (rule), art-5-1-h (rule), anx-III-4-a (rule), anx-III-4-b (rule)
- **Run 2**, rules: emotions-at-work-or-education (triggered), emotion-recognition (triggered), social-scoring (triggered), uses-biometrics (triggered), area-biometrics (triggered), area-employment (triggered). Chunks: art-5-1-f (rule), art-3-pt-39 (rule), rec-18 (rule), rec-44 (rule), anx-III-1-c (rule), art-50-3 (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), art-5-1-c (rule), art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-3-pt-40 (rule), art-5-1-h (rule), anx-III-4-a (rule), anx-III-4-b (rule)
- **Run 3**, rules: emotions-at-work-or-education (triggered), emotion-recognition (triggered), social-scoring (triggered), uses-biometrics (triggered), area-biometrics (triggered), area-employment (triggered). Chunks: art-5-1-f (rule), art-3-pt-39 (rule), rec-18 (rule), rec-44 (rule), anx-III-1-c (rule), art-50-3 (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), art-5-1-c (rule), art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-3-pt-40 (rule), art-5-1-h (rule), anx-III-4-a (rule), anx-III-4-b (rule)

### high_risk-001

Expected: anx-III-4-a, art-6-2

- **Run 1**, rules: area-employment (triggered). Chunks: anx-III-4-a (rule), anx-III-4-b (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), rec-57 (search), art-33-4 (search), art-28-1 (search), art-38-2 (search), rec-34 (search), rec-134 (search), art-18-2 (search)
- **Run 2**, rules: area-employment (triggered). Chunks: anx-III-4-a (rule), anx-III-4-b (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), rec-57 (search), art-33-4 (search), art-58-2-a (search), anx-III-7-c (search), rec-60 (search), rec-134 (search), rec-44 (search)
- **Run 3**, rules: area-employment (triggered). Chunks: anx-III-4-a (rule), anx-III-4-b (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), rec-57 (search), art-33-4 (search), art-58-2-a (search), anx-III-7-c (search), rec-60 (search), rec-134 (search), rec-44 (search)

### high_risk-002

Expected: anx-III-5-b, art-6-2

- **Run 1**, rules: area-essential-services (triggered). Chunks: anx-III-5-a (rule), anx-III-5-b (rule), anx-III-5-c (rule), anx-III-5-d (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), rec-58 (search), art-17-1-j (search), art-3-pt-3 (search), rec-96 (search), art-3-pt-10 (search)
- **Run 2**, rules: area-essential-services (triggered). Chunks: anx-III-5-a (rule), anx-III-5-b (rule), anx-III-5-c (rule), anx-III-5-d (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), rec-58 (search), art-17-1-j (search), art-3-pt-3 (search), rec-96 (search), rec-31 (search)
- **Run 3**, rules: area-essential-services (triggered). Chunks: anx-III-5-a (rule), anx-III-5-b (rule), anx-III-5-c (rule), anx-III-5-d (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), rec-58 (search), art-58-2-a (search), art-17-1-j (search), art-3-pt-3 (search), rec-96 (search)

### high_risk-003

Expected: anx-III-3-b, art-6-2

- **Run 1**, rules: area-education (triggered). Chunks: anx-III-3-a (rule), anx-III-3-b (rule), anx-III-3-c (rule), anx-III-3-d (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), rec-56 (search), art-57-7 (search), art-58-2-e (search), art-67-8 (search), art-60-8 (search)
- **Run 2**, rules: area-education (triggered). Chunks: anx-III-3-a (rule), anx-III-3-b (rule), anx-III-3-c (rule), anx-III-3-d (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), rec-56 (search), art-57-7 (search), art-60-8 (search), art-67-8 (search), art-17-1-d (search)
- **Run 3**, rules: area-education (triggered). Chunks: anx-III-3-a (rule), anx-III-3-b (rule), anx-III-3-c (rule), anx-III-3-d (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), rec-56 (search), art-57-7 (search), art-60-8 (search), art-67-8 (search), art-58-2-e (search)

### transparency-001

Expected: art-50-1

- **Run 1**, rules: interacts-with-people (triggered). Chunks: art-50-1 (rule), art-67-9 (search), art-3-pt-56 (search), art-99-11 (search), art-30-2 (search), rec-132 (search), art-74-2 (search), rec-44 (search), rec-93 (search), art-54-5 (search), art-36-7 (search), art-53-1-d (search)
- **Run 2**, rules: interacts-with-people (triggered). Chunks: art-50-1 (rule), rec-132 (search), art-67-9 (search), art-71-5 (search), art-3-pt-56 (search), art-30-2 (search), anx-IV-2-b (search), art-26-2 (search), rec-62 (search), rec-58 (search), art-50-5 (search), rec-93 (search)
- **Run 3**, rules: interacts-with-people (triggered). Chunks: art-50-1 (rule), rec-132 (search), art-57-17 (search), art-3-pt-56 (search), art-30-2 (search), rec-62 (search), rec-93 (search), art-5-1-d (search), rec-73 (search), rec-44 (search), anx-III-8-b (search), rec-55 (search)

### transparency-002

Expected: art-50-2

- **Run 1**, rules: manipulation (triggered), generates-content (triggered). Chunks: art-5-1-a (rule), art-50-2 (rule), art-50-4 (rule), art-5-1-ba (rule), art-5-1-bb (rule), art-5-1a (rule), art-5-1b (rule), rec-105 (search), rec-99 (search), art-111-4 (search), rec-29 (search), art-3-pt-60 (search)
- **Run 2**, rules: manipulation (triggered), generates-content (triggered). Chunks: art-5-1-a (rule), art-50-2 (rule), art-50-4 (rule), art-5-1-ba (rule), art-5-1-bb (rule), art-5-1a (rule), art-5-1b (rule), rec-105 (search), art-3-pt-60 (search), rec-99 (search), rec-29 (search), art-111-4 (search)
- **Run 3**, rules: manipulation (triggered), generates-content (triggered). Chunks: art-5-1-a (rule), art-50-2 (rule), art-50-4 (rule), art-5-1-ba (rule), art-5-1-bb (rule), art-5-1a (rule), art-5-1b (rule), rec-105 (search), art-3-pt-60 (search), rec-29 (search), rec-99 (search), art-111-4 (search)

### minimal-001

Expected: art-95-1

- **Run 1**, rules: none. Chunks: art-95-1 (default), rec-28 (search), rec-72 (search), rec-20 (search), anx-IV-2-c (search), art-27-1 (search), rec-111 (search), art-30-3 (search), rec-93 (search), anx-VII-4-6 (search), rec-35 (search), anx-III-3-c (search)
- **Run 2**, rules: none. Chunks: art-95-1 (default), rec-28 (search), rec-72 (search), rec-20 (search), anx-IV-2-c (search), art-27-1 (search), rec-111 (search), art-30-3 (search), rec-93 (search), anx-VII-4-6 (search), rec-35 (search), anx-III-3-c (search)
- **Run 3**, rules: none. Chunks: art-95-1 (default), rec-28 (search), rec-72 (search), rec-20 (search), anx-IV-2-c (search), art-27-1 (search), rec-111 (search), art-30-3 (search), rec-93 (search), anx-VII-4-6 (search), rec-35 (search), anx-III-3-c (search)

### minimal-002

Expected: art-95-1

- **Run 1**, rules: none. Chunks: art-95-1 (default), art-89-2 (search), rec-16 (search), art-3-pt-57 (search), rec-129 (search), rec-111 (search), art-3-pt-3 (search), rec-97 (search), rec-25 (search), art-60-4-b (search), art-60-4-a (search), anx-XII-2-a (search)
- **Run 2**, rules: none. Chunks: art-95-1 (default), art-89-2 (search), rec-16 (search), art-3-pt-57 (search), rec-129 (search), rec-111 (search), art-3-pt-3 (search), rec-97 (search), rec-25 (search), art-60-4-b (search), art-60-4-a (search), anx-XII-2-a (search)
- **Run 3**, rules: none. Chunks: art-95-1 (default), art-89-2 (search), rec-16 (search), art-3-pt-57 (search), rec-129 (search), rec-111 (search), art-3-pt-3 (search), rec-97 (search), rec-25 (search), art-60-4-b (search), art-60-4-a (search), anx-XII-2-a (search)

### unclear-001

Expected: anx-III-4-a, art-6-3, rec-53

- **Run 1**, rules: area-employment (triggered). Chunks: anx-III-4-a (rule), anx-III-4-b (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), rec-57 (search), art-44-2 (search), art-33-4 (search), art-23-5 (search), art-58-2-a (search), art-9-5 (search), anx-III-7-c (search)
- **Run 2**, rules: area-employment (triggered). Chunks: anx-III-4-a (rule), anx-III-4-b (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), rec-57 (search), art-44-2 (search), art-33-4 (search), art-23-5 (search), art-58-2-a (search), art-9-5 (search), anx-III-7-c (search)
- **Run 3**, rules: area-employment (triggered). Chunks: anx-III-4-a (rule), anx-III-4-b (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), rec-57 (search), art-44-2 (search), art-33-4 (search), art-23-5 (search), anx-VIII-A-8 (search), rec-44 (search), art-9-5 (search)

### unclear-002

Expected: art-5-1-f, rec-18, anx-III-1-c

- **Run 1**, rules: emotions-at-work-or-education (triggered), emotion-recognition (triggered), uses-biometrics (triggered), area-employment (triggered). Chunks: art-5-1-f (rule), art-3-pt-39 (rule), rec-18 (rule), rec-44 (rule), anx-III-1-c (rule), art-50-3 (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-3-pt-40 (rule), anx-III-4-a (rule), anx-III-4-b (rule)
- **Run 2**, rules: emotions-at-work-or-education (possible), emotion-recognition (triggered), uses-biometrics (triggered), area-biometrics (triggered). Chunks: anx-III-1-c (rule), art-50-3 (rule), art-3-pt-39 (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-3-pt-40 (rule), art-5-1-h (rule), art-5-1-f (rule), rec-18 (rule), rec-44 (rule)
- **Run 3**, rules: emotions-at-work-or-education (triggered), emotion-recognition (triggered), uses-biometrics (triggered), area-biometrics (triggered), area-employment (triggered). Chunks: art-5-1-f (rule), art-3-pt-39 (rule), rec-18 (rule), rec-44 (rule), anx-III-1-c (rule), art-50-3 (rule), art-6-2 (rule), art-6-3 (rule), rec-53 (rule), art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-3-pt-40 (rule), art-5-1-h (rule), anx-III-4-a (rule), anx-III-4-b (rule)
