# Retrieval v1: rules first, then search

- Run at: 2026-12-30 14:55 UTC
- Fact extraction: `gpt-6-luna`; no judge
- Corpus: `02024R1689-20260727`, recitals from the 2024 text
- Golden set: 12 cases, search: BM25, filled up to 12
- Runs: 3

## Metrics

| metric | mean | run 1 | run 2 | run 3 |
|---|---|---|---|---|
| recall@8 | 0.81 | 0.81 | 0.81 | 0.81 |
| recall over all chunks | 0.81 | 0.81 | 0.81 | 0.81 |
| recall from search hits only | 0.63 | 0.65 | 0.62 | 0.62 |
| recall@12 from search hits only | 0.62 | 0.62 | 0.62 | 0.62 |
| average chunks per case | 12.72 | 12.75 | 12.75 | 12.67 |
| average different search hits per case | 16.22 | 16.17 | 16.08 | 16.42 |

Search hits only: everything the queries returned (12 hits per query, one query per matched rule), including chunks that a rule had already added. Several queries return more than 12 hits, so compare the @12 row with the baseline below.

## Baseline search (as in eval-v0c)

One BM25 query with the whole description. It has no LLM step, so every run is equal.

| metric | value |
|---|---|
| recall@8 | 0.32 |
| recall@12 | 0.32 |

## Per case

| id | recall@8 | all chunks | search only | chunks | missed (runs) |
|---|---|---|---|---|---|
| prohibited-001 | 1.00 | 1.00 | 1.00 | 12.00 | - |
| prohibited-002 | 1.00 | 1.00 | 1.00 | 12.00 | - |
| prohibited-003 | 1.00 | 1.00 | 1.00 | 16.67 | - |
| high_risk-001 | 1.00 | 1.00 | 0.50 | 12.00 | - |
| high_risk-002 | 1.00 | 1.00 | 0.50 | 12.00 | - |
| high_risk-003 | 1.00 | 1.00 | 0.50 | 12.00 | - |
| transparency-001 | 1.00 | 1.00 | 1.00 | 12.00 | - |
| transparency-002 | 1.00 | 1.00 | 1.00 | 12.00 | - |
| minimal-001 | 0.00 | 0.00 | 0.00 | 12.00 | art-95-1 (3) |
| minimal-002 | 0.00 | 0.00 | 0.00 | 12.00 | art-95-1 (3) |
| unclear-001 | 0.67 | 0.67 | 0.33 | 12.00 | rec-53 (3) |
| unclear-002 | 1.00 | 1.00 | 0.78 | 16.00 | - |

## Details

### prohibited-001

Expected: art-5-1-c

- **Run 1**, rules: social-scoring (triggered). Chunks: art-5-1-c (rule), rec-31 (search), rec-58 (search), rec-4 (search), art-112-13 (search), art-5-1-b (search), anx-III-5-b (search), rec-16 (search), art-7-2-h (search), rec-28 (search), rec-29 (search), rec-57 (search)
- **Run 2**, rules: social-scoring (triggered). Chunks: art-5-1-c (rule), rec-31 (search), rec-58 (search), rec-29 (search), rec-4 (search), anx-III-5-b (search), rec-16 (search), art-112-13 (search), rec-28 (search), anx-III-7-c (search), art-5-1-b (search), rec-59 (search)
- **Run 3**, rules: social-scoring (triggered). Chunks: art-5-1-c (rule), rec-31 (search), rec-58 (search), rec-4 (search), anx-III-7-c (search), rec-59 (search), art-112-13 (search), art-5-1-b (search), rec-29 (search), rec-28 (search), rec-16 (search), art-7-2-h (search)

### prohibited-002

Expected: art-5-1-e

- **Run 1**, rules: uses-biometrics (triggered), area-biometrics (triggered). Chunks: art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-50-3 (rule), art-3-pt-40 (rule), art-6-2 (rule), art-6-3 (rule), art-5-1-h (rule), rec-43 (search), rec-95 (search), rec-15 (search)
- **Run 2**, rules: uses-biometrics (triggered), area-biometrics (triggered). Chunks: art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-50-3 (rule), art-3-pt-40 (rule), art-6-2 (rule), art-6-3 (rule), art-5-1-h (rule), rec-43 (search), art-3-pt-34 (search), rec-95 (search)
- **Run 3**, rules: uses-biometrics (triggered), area-biometrics (triggered). Chunks: art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-50-3 (rule), art-3-pt-40 (rule), art-6-2 (rule), art-6-3 (rule), art-5-1-h (rule), rec-15 (search), rec-43 (search), rec-95 (search)

### prohibited-003

Expected: art-5-1-f

- **Run 1**, rules: emotions-at-work-or-education (triggered), emotion-recognition (triggered), social-scoring (triggered), uses-biometrics (triggered), area-biometrics (triggered), area-employment (triggered). Chunks: art-5-1-f (rule), art-3-pt-39 (rule), rec-18 (rule), rec-44 (rule), anx-III-1-c (rule), art-50-3 (rule), art-6-2 (rule), art-6-3 (rule), art-5-1-c (rule), art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-3-pt-40 (rule), art-5-1-h (rule), anx-III-4-a (rule), anx-III-4-b (rule)
- **Run 2**, rules: emotions-at-work-or-education (triggered), emotion-recognition (triggered), social-scoring (triggered), uses-biometrics (triggered), area-biometrics (triggered), area-employment (triggered). Chunks: art-5-1-f (rule), art-3-pt-39 (rule), rec-18 (rule), rec-44 (rule), anx-III-1-c (rule), art-50-3 (rule), art-6-2 (rule), art-6-3 (rule), art-5-1-c (rule), art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-3-pt-40 (rule), art-5-1-h (rule), anx-III-4-a (rule), anx-III-4-b (rule)
- **Run 3**, rules: emotions-at-work-or-education (triggered), emotion-recognition (triggered), uses-biometrics (triggered), area-biometrics (triggered), area-employment (triggered). Chunks: art-5-1-f (rule), art-3-pt-39 (rule), rec-18 (rule), rec-44 (rule), anx-III-1-c (rule), art-50-3 (rule), art-6-2 (rule), art-6-3 (rule), art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-3-pt-40 (rule), art-5-1-h (rule), anx-III-4-a (rule), anx-III-4-b (rule)

### high_risk-001

Expected: anx-III-4-a, art-6-2

- **Run 1**, rules: area-employment (triggered). Chunks: anx-III-4-a (rule), anx-III-4-b (rule), art-6-2 (rule), art-6-3 (rule), rec-57 (search), art-33-4 (search), art-58-2-a (search), anx-III-7-c (search), rec-60 (search), rec-134 (search), rec-44 (search), rec-108 (search)
- **Run 2**, rules: area-employment (triggered). Chunks: anx-III-4-a (rule), anx-III-4-b (rule), art-6-2 (rule), art-6-3 (rule), rec-57 (search), art-33-4 (search), rec-134 (search), rec-44 (search), art-50-4 (search), rec-108 (search), art-58-1 (search), art-19-1 (search)
- **Run 3**, rules: area-employment (triggered). Chunks: anx-III-4-a (rule), anx-III-4-b (rule), art-6-2 (rule), art-6-3 (rule), rec-57 (search), art-33-4 (search), rec-134 (search), rec-44 (search), art-38-2 (search), art-50-4 (search), rec-108 (search), art-58-1 (search)

### high_risk-002

Expected: anx-III-5-b, art-6-2

- **Run 1**, rules: social-scoring (triggered), area-essential-services (triggered). Chunks: art-5-1-c (rule), anx-III-5-a (rule), anx-III-5-b (rule), anx-III-5-c (rule), anx-III-5-d (rule), art-6-2 (rule), art-6-3 (rule), rec-31 (search), rec-58 (search), rec-16 (search), art-17-1-j (search), art-112-13 (search)
- **Run 2**, rules: area-essential-services (triggered). Chunks: anx-III-5-a (rule), anx-III-5-b (rule), anx-III-5-c (rule), anx-III-5-d (rule), art-6-2 (rule), art-6-3 (rule), rec-58 (search), art-2-9 (search), rec-45 (search), art-3-pt-3 (search), rec-142 (search), art-66-pt-h (search)
- **Run 3**, rules: social-scoring (triggered), area-essential-services (triggered). Chunks: art-5-1-c (rule), anx-III-5-a (rule), anx-III-5-b (rule), anx-III-5-c (rule), anx-III-5-d (rule), art-6-2 (rule), art-6-3 (rule), rec-31 (search), rec-58 (search), rec-16 (search), art-17-1-j (search), art-112-13 (search)

### high_risk-003

Expected: anx-III-3-b, art-6-2

- **Run 1**, rules: area-education (triggered). Chunks: anx-III-3-a (rule), anx-III-3-b (rule), anx-III-3-c (rule), anx-III-3-d (rule), art-6-2 (rule), art-6-3 (rule), rec-56 (search), art-60-8 (search), art-57-7 (search), art-58-2-e (search), art-30-3 (search), art-29-2 (search)
- **Run 2**, rules: area-education (triggered). Chunks: anx-III-3-a (rule), anx-III-3-b (rule), anx-III-3-c (rule), anx-III-3-d (rule), art-6-2 (rule), art-6-3 (rule), rec-56 (search), art-57-7 (search), art-60-8 (search), art-58-2-e (search), art-17-1-d (search), rec-61 (search)
- **Run 3**, rules: area-education (triggered). Chunks: anx-III-3-a (rule), anx-III-3-b (rule), anx-III-3-c (rule), anx-III-3-d (rule), art-6-2 (rule), art-6-3 (rule), rec-56 (search), art-60-8 (search), art-57-7 (search), art-58-2-e (search), art-30-3 (search), art-29-2 (search)

### transparency-001

Expected: art-50-1

- **Run 1**, rules: interacts-with-people (triggered). Chunks: art-50-1 (rule), art-3-pt-56 (search), art-99-11 (search), art-30-2 (search), rec-132 (search), art-74-2 (search), rec-44 (search), rec-93 (search), anx-IV-3 (search), art-36-7 (search), anx-IV-2-g (search), art-54-5 (search)
- **Run 2**, rules: interacts-with-people (triggered). Chunks: art-50-1 (rule), rec-132 (search), art-3-pt-56 (search), rec-62 (search), art-5-1-d (search), anx-III-8-b (search), rec-93 (search), rec-73 (search), rec-44 (search), art-5-1-ba (search), art-61-2 (search), rec-55 (search)
- **Run 3**, rules: interacts-with-people (triggered). Chunks: art-50-1 (rule), rec-132 (search), art-3-pt-56 (search), rec-62 (search), art-5-1-d (search), anx-III-8-b (search), rec-93 (search), rec-73 (search), rec-44 (search), art-5-1-ba (search), art-61-2 (search), rec-55 (search)

### transparency-002

Expected: art-50-2

- **Run 1**, rules: manipulation (triggered), generates-content (triggered). Chunks: art-5-1-a (rule), art-50-2 (rule), art-50-4 (rule), art-5-1-ba (rule), art-5-1-bb (rule), art-5-1a (rule), art-5-1b (rule), art-111-4 (search), rec-105 (search), art-3-pt-60 (search), rec-29 (search), rec-99 (search)
- **Run 2**, rules: manipulation (triggered), generates-content (triggered). Chunks: art-5-1-a (rule), art-50-2 (rule), art-50-4 (rule), art-5-1-ba (rule), art-5-1-bb (rule), art-5-1a (rule), art-5-1b (rule), rec-105 (search), art-3-pt-60 (search), rec-99 (search), rec-29 (search), art-111-4 (search)
- **Run 3**, rules: manipulation (triggered), generates-content (triggered). Chunks: art-5-1-a (rule), art-50-2 (rule), art-50-4 (rule), art-5-1-ba (rule), art-5-1-bb (rule), art-5-1a (rule), art-5-1b (rule), rec-105 (search), art-3-pt-60 (search), rec-99 (search), rec-29 (search), art-111-4 (search)

### minimal-001

Expected: art-95-1

- **Run 1**, rules: none. Chunks: rec-28 (search), rec-72 (search), rec-20 (search), anx-IV-2-c (search), art-27-1 (search), rec-111 (search), art-30-3 (search), rec-93 (search), anx-VII-4-6 (search), rec-35 (search), anx-III-3-c (search), rec-115 (search)
- **Run 2**, rules: none. Chunks: rec-28 (search), rec-72 (search), rec-20 (search), anx-IV-2-c (search), art-27-1 (search), rec-111 (search), art-30-3 (search), rec-93 (search), anx-VII-4-6 (search), rec-35 (search), anx-III-3-c (search), rec-115 (search)
- **Run 3**, rules: none. Chunks: rec-28 (search), rec-72 (search), rec-20 (search), anx-IV-2-c (search), art-27-1 (search), rec-111 (search), art-30-3 (search), rec-93 (search), anx-VII-4-6 (search), rec-35 (search), anx-III-3-c (search), rec-115 (search)

### minimal-002

Expected: art-95-1

- **Run 1**, rules: none. Chunks: art-89-2 (search), rec-16 (search), art-3-pt-57 (search), rec-129 (search), rec-111 (search), art-3-pt-3 (search), rec-97 (search), rec-25 (search), art-60-4-b (search), art-60-4-a (search), anx-XII-2-a (search), art-59-1-d (search)
- **Run 2**, rules: none. Chunks: art-89-2 (search), rec-16 (search), art-3-pt-57 (search), rec-129 (search), rec-111 (search), art-3-pt-3 (search), rec-97 (search), rec-25 (search), art-60-4-b (search), art-60-4-a (search), anx-XII-2-a (search), art-59-1-d (search)
- **Run 3**, rules: none. Chunks: art-89-2 (search), rec-16 (search), art-3-pt-57 (search), rec-129 (search), rec-111 (search), art-3-pt-3 (search), rec-97 (search), rec-25 (search), art-60-4-b (search), art-60-4-a (search), anx-XII-2-a (search), art-59-1-d (search)

### unclear-001

Expected: anx-III-4-a, art-6-3, rec-53

- **Run 1**, rules: area-employment (triggered). Chunks: anx-III-4-a (rule), anx-III-4-b (rule), art-6-2 (rule), art-6-3 (rule), rec-57 (search), art-33-4 (search), art-44-2 (search), art-23-5 (search), art-58-2-a (search), art-3-pt-63 (search), art-9-5 (search), art-45-1 (search)
- **Run 2**, rules: area-employment (triggered). Chunks: anx-III-4-a (rule), anx-III-4-b (rule), art-6-2 (rule), art-6-3 (rule), rec-57 (search), art-58-2-a (search), anx-III-7-c (search), anx-V-7 (search), anx-VII-4-6 (search), rec-44 (search), art-33-4 (search), art-23-5 (search)
- **Run 3**, rules: area-employment (triggered). Chunks: anx-III-4-a (rule), anx-III-4-b (rule), art-6-2 (rule), art-6-3 (rule), rec-57 (search), art-44-2 (search), art-33-4 (search), art-23-5 (search), art-58-2-a (search), art-9-5 (search), anx-III-7-c (search), art-5-1-h (search)

### unclear-002

Expected: art-5-1-f, rec-18, anx-III-1-c

- **Run 1**, rules: emotions-at-work-or-education (triggered), emotion-recognition (triggered), uses-biometrics (triggered), area-biometrics (triggered), area-employment (triggered). Chunks: art-5-1-f (rule), art-3-pt-39 (rule), rec-18 (rule), rec-44 (rule), anx-III-1-c (rule), art-50-3 (rule), art-6-2 (rule), art-6-3 (rule), art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-3-pt-40 (rule), art-5-1-h (rule), anx-III-4-a (rule), anx-III-4-b (rule)
- **Run 2**, rules: emotions-at-work-or-education (triggered), emotion-recognition (triggered), uses-biometrics (triggered), area-biometrics (triggered), area-employment (triggered). Chunks: art-5-1-f (rule), art-3-pt-39 (rule), rec-18 (rule), rec-44 (rule), anx-III-1-c (rule), art-50-3 (rule), art-6-2 (rule), art-6-3 (rule), art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-3-pt-40 (rule), art-5-1-h (rule), anx-III-4-a (rule), anx-III-4-b (rule)
- **Run 3**, rules: emotions-at-work-or-education (triggered), emotion-recognition (triggered), uses-biometrics (triggered), area-biometrics (triggered), area-employment (triggered). Chunks: art-5-1-f (rule), art-3-pt-39 (rule), rec-18 (rule), rec-44 (rule), anx-III-1-c (rule), art-50-3 (rule), art-6-2 (rule), art-6-3 (rule), art-5-1-e (rule), art-5-1-g (rule), anx-III-1-a (rule), anx-III-1-b (rule), art-3-pt-40 (rule), art-5-1-h (rule), anx-III-4-a (rule), anx-III-4-b (rule)
