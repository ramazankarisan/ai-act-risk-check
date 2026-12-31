# AI Act Risk Check

Classifies an AI use-case description under the EU AI Act (Regulation (EU) 2024/1689) as
prohibited / high_risk / transparency / minimal / unclear, with article citations, review flags and trace IDs.
Portfolio project for production AI-engineering practice. Principle: rules calculate, the LLM judges,
a human decides. Anything unclear is flagged, not guessed.

## Commands

```bash
uv sync                                         # install deps
uv run pre-commit install                       # once per clone: commit, commit-msg, pre-push hooks
uv run pytest                                   # tests
uv run pytest --cov --cov-report=term-missing   # tests with coverage
uv run mypy                                     # type check (strict)
uv run ruff check .                             # lint
uv run ruff format .                            # format
uv run pre-commit run --all-files               # all commit-stage hooks, like CI
uv run uvicorn ai_act_check.api:app --reload    # dev server on :8000
uv run python scripts/download_ai_act.py        # fetch both AI Act HTML versions once (skips if present)
uv run python -m ai_act_check.corpus            # build data/corpus/ai_act_chunks.jsonl
uv run python -m scripts.corpus_diff            # compare 2024 text with law in force -> reports/corpus-diff.md
uv run --env-file .env python -m evals.run_eval --provider foundry --runs 3 --tag v0c  # eval baseline (needs az login)
uv run --env-file .env python -m evals.run_eval --provider foundry --pipeline v1 --runs 10 --workers 2 --tag v1.2  # eval pipeline v1; --resume continues, --prompt picks an older judge prompt (v1, v1.1)
uv run python -m evals.compare v0c-10-foundry v1-foundry  # compare two saved evals -> reports/compare-*.md; holdout evals need --golden evals/golden/holdout.yaml
uv run python -m evals.rewrite_report v1-foundry  # write a report again from its saved runs, no LLM calls
uv run --env-file .env python -m evals.run_retrieval --provider foundry --runs 3 --tag v1  # recall of rules + search, no judge
uv run --env-file .env python -m scripts.show_extraction high_risk-001  # print the extracted facts of one golden case
uv run --env-file .env python -m scripts.check_extraction  # prompt checks on the real model (not in CI)
```

## Guardrails

| Stage | Checks |
|---|---|
| pre-commit (staged files) | ruff check --fix, ruff format, whitespace/EOF, YAML/TOML, merge markers, large files (>1 MB, `data/raw/` excluded), private keys, gitleaks, `uv lock --check`, no commits on `main` |
| commit-msg | Conventional Commits (`feat:`, `fix:`, `chore:`, `ci:`, `docs:`, `test:`, `refactor:` …) |
| pre-push | mypy strict, pytest |
| CI (`ci.yml`, every PR and push to `main`) | all pre-commit hooks on all files, mypy, pytest with coverage |
| Security (`security.yml`) | pip-audit on locked deps: weekly, and when `uv.lock` changes |
| Dependabot | weekly grouped update PRs for uv deps and GitHub Actions |
| Claude Code hook | after each edit Claude makes: ruff format + ruff check --fix on that `.py` file |

Workflow: branch off `main` → small commits → push → PR → CI green → merge. `main` is protected.
Do not bypass hooks with `--no-verify`.

## Subagents

| Agent | Model | Can | Use |
|---|---|---|---|
| `locator` | haiku | read only | where is X / what calls Y / find a corpus article |
| `test-runner` | haiku | run checks only (hook-enforced, no `--fix`) | run ruff, mypy and pytest; report failures only |
| `test-writer` | sonnet | write in `tests/` only (hook-enforced) | add tests, including xfail tests for stubs |
| `convention-reviewer` | sonnet | read-only git (hook-enforced) | review the branch diff against the rules above |

Agent tool limits are enforced by PreToolUse hooks in `.claude/hooks/` (requires `jq`). They guard
against mistakes; they are not a security sandbox.

Delegation rules:
- Before opening a PR, run `convention-reviewer` on the branch and resolve BLOCKER and MAJOR findings.
- For every PR, also start a separate review subagent on Opus 5.6 (`general-purpose`, model `opus`)
  and report its findings before asking to merge.
- Before committing, run `test-runner` (or the equivalent commands) and report failures.
- Use `test-writer` for new tests. Use `locator` for multi-file lookups.

## Folder map

| Path | Purpose |
|---|---|
| `src/ai_act_check/` | Application package (core, interfaces, adapters, API) |
| `src/ai_act_check/api.py` | FastAPI app |
| `src/ai_act_check/ports.py` | `LLMClient`, `Retriever` and `Extractor` Protocols the core depends on |
| `src/ai_act_check/refusals.py` | `ask_twice`: asks the LLM once more if it refuses; after a second refusal the pipeline answers unclear with a review |
| `src/ai_act_check/adapters/` | Port implementations: BM25 retriever, Microsoft Foundry LLM client |
| `src/ai_act_check/baseline.py` | One-call baseline classifier (retrieve, prompt, validate) |
| `src/ai_act_check/facts.py` | `ExtractedFacts` and the check that every evidence quote is in the description |
| `src/ai_act_check/extractor.py` | `LLMExtractor`: facts from a description, via `LLMClient` (used by the pipeline) |
| `src/ai_act_check/rules.py` | `match_criteria`: which provisions to check for the extracted facts (used by the pipeline) |
| `src/ai_act_check/targeted_retrieval.py` | `retrieve`: chunks of the matched rules, `art-95-1` if no rule is triggered, then search hits up to 12 (used by the pipeline) |
| `src/ai_act_check/judge.py` | One LLM call per case: one verdict per matched rule, plus one for the group `other`. Keeps every prompt version |
| `src/ai_act_check/verify.py` | Checks the verdicts in code: removes citations that were not in the prompt, marks missing answers |
| `src/ai_act_check/verdicts.py` | Verdict types and `combine_verdicts`: the final decision for a case |
| `src/ai_act_check/pipeline.py` | LangGraph pipeline v1: extract, rules, retrieve, judge, verify, combine; returns a result with its trace |
| `src/ai_act_check/corpus.py` | Builds the corpus of `Chunk`s: recitals from the 2024 OJ text, articles and annexes from the consolidated text in force since 2026-07-27 |
| `src/ai_act_check/consolidated.py` | Converts EUR-Lex consolidated HTML to OJ markup, so both versions get the same chunk ids |
| `src/ai_act_check/markup.py` | Small text and HTML helpers shared by the two corpus modules |
| `scripts/` | One-off scripts: `download_ai_act.py`, `corpus_diff.py`, `show_extraction.py`, `check_extraction.py` |
| `tests/` | pytest tests |
| `data/raw/` | Downloaded source HTML, committed byte-identical (whitespace hooks skip it) |
| `data/corpus/` | Generated chunk files (`ai_act_chunks.jsonl`); rebuild with `python -m ai_act_check.corpus` |
| `data/rules/` | `criteria_map.yaml`: facts -> chunk ids to check |
| `evals/` | Golden set, `extraction_checks.yaml` (prompt checks, not golden cases), eval metrics, `run_eval.py` (runs every case N times with pipeline v0 or v1, writes `reports/eval-<tag>-<provider>.md`), `compare.py` (compares two evals), `rewrite_report.py` (writes a report again from saved runs) and `run_retrieval.py` (retrieval recall without the judge, writes `reports/retrieval-<tag>-<provider>.md`) |
| `reports/` | Eval run outputs and baselines; `reports/raw/` has every saved outcome (not in git) |
| `.github/workflows/` | CI (`ci.yml`) and dependency audit (`security.yml`) |
| `.claude/` | Claude Code settings, deny rules and hooks |
| `.claude/agents/` | Project subagents (see below) |

## Architecture rule

- The core is vendor-neutral: pydantic, pytest, LangGraph, and later OpenTelemetry.
- Cloud services sit behind small `typing.Protocol` interfaces: `LLMClient`, `Retriever`, `Extractor`.
- Azure is the first implementation, not a dependency of the core. Never import a vendor SDK in core modules.

## Rules

- **Public data only**: EUR-Lex law text, Commission guidelines, self-written synthetic cases.
  No personal or client data.
- **Code style**: simple, fully typed code with small functions and docstrings on public functions.
- **Rules node**: Claude may implement `src/ai_act_check/rules.py`; the maintainer reviews every
  change. The docstring of `match_criteria` is the spec: do not change it without asking.
- **Final decision**: Claude may implement `combine_verdicts` in `src/ai_act_check/verdicts.py`; the
  maintainer reviews every change. Its docstring is the spec: do not change it without asking.
- **Eval metrics**: Claude may implement the bodies of `evals/metrics.py`; the maintainer reviews
  every change. The docstrings are the spec: do not change them without asking.
- **Golden set**: Claude may draft golden cases, always with `review_status: draft` and a `source`
  (chunk ids or a named Commission guideline). Only the maintainer sets `accepted` or `changed`.
  Never change the label, source or status of a case that is not `draft`.
- **Holdout set**: `evals/golden/holdout.yaml` proves the pipeline on cases that nobody tuned on. Run
  it only on a finished version, and never tune rules or prompts on it. Do not open or print it in
  a session that works on rules, prompts or retrieval.
- **Criteria map**: Claude may draft rows, always with `review_status: draft` and a `source`, and
  search phrases with `search_phrase_status: draft`. Only the maintainer sets `accepted` or `changed`.
- **Tests**: pytest tests may be generated, including tests for the rules node and metrics.
  CI and hooks check them.
- **Dependencies**: ask before adding any dependency not listed in the current step, including dev tools.
- **Small PR-sized changes**: one concern per change. CI (ruff and pytest) must pass.
