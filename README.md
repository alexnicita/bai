# Build America Index

Build America Index is a developer framework for tracking whether America is
building enough housing, energy, infrastructure, and industrial capacity where
people actually need it.

The first working artifact pulls Census Building Permits Survey data and turns
it into reproducible comparisons and account-ready X post drafts.

## Features

- Census BPS client for monthly state and CBSA housing-permit workbooks.
- Typed models for permits, X posts, sentiment, and topic summaries.
- Typer CLI for data pulls, comparisons, generated posts, and X listening.
- X API v2 client for recent search and user timelines.
- OpenAI structured-output sentiment and topic analysis wrapper.
- FastAPI server entrypoint for lightweight local service use.

## Getting Started

### Clone, Start, And Generate Test Tweets

These commands install the project, start the local FastAPI server, and generate
the sample tweet markdown from live Census BPS data.

Terminal 1:

```bash
git clone git@github.com:alexnicita/bai.git
cd bai
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
export PYTHONPATH="."
./buildamericaindex/scripts/bash/start-dev.sh
```

Terminal 2:

```bash
cd bai
source .venv/bin/activate
export PYTHONPATH="."
python -m buildamericaindex.scripts.python.generate_sample_tweets --year 2026 --month 4 --output docs/SAMPLE_TWEETS.md
python -m buildamericaindex.cli permits sample-tweets --year 2026 --month 4
```

The sample tweet command does not require OpenAI or X credentials. It downloads
public Census workbooks, parses the April 2026 permit data, and writes the
reproducible tweet examples to `docs/SAMPLE_TWEETS.md`.

### Use With Codex Or Claude Code

This repo includes `SKILL.md`, a short agent-facing guide that explains the
project structure, commands, testing standard, and implementation rules. Point
Codex, Claude Code, or another coding agent at the repo root and tell it to read
`SKILL.md` before editing.

Clone the repo and enter it:

```bash
git clone git@github.com:alexnicita/bai.git
cd bai
```

Start a terminal-based agent from the repo root:

```bash
# Codex CLI, if installed
codex

# Claude Code, if installed
claude
```

Then paste this prompt into the agent:

```text
You are working in the Build America Index repo. Read SKILL.md and README.md
first. Follow the existing package structure under buildamericaindex, keep tests
mirrored under tests/buildamericaindex, and preserve 100% coverage with:

PYTHONPATH=. pytest --cov=buildamericaindex --cov-report=term-missing --cov-fail-under=100

Do not commit or stage changes unless I explicitly ask. For data examples,
prefer reproducible public government sources and keep Census BPS sample tweet
generation working without credentials.
```

For app-based Codex usage, open this repository as the workspace, then use the
same prompt. For Claude Code, running `claude` from the repo root gives the
agent the right working directory.

### Local Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH="."
cp .env.example .env
```

Generate the housing-permits data post:

```bash
python -m buildamericaindex.cli permits post --year 2026 --month 4
```

Generate multiple government-data-backed sample tweets:

```bash
python -m buildamericaindex.scripts.python.generate_sample_tweets --year 2026 --month 4 --output docs/SAMPLE_TWEETS.md
python -m buildamericaindex.cli permits sample-tweets --year 2026 --month 4
```

Compare states:

```bash
python -m buildamericaindex.cli permits compare-states --year 2026 --month 4 --states Texas California
```

Compare CBSAs:

```bash
python -m buildamericaindex.cli permits compare-cbsas --year 2026 --month 4 --cbsas "Austin-Round Rock-San Marcos, TX" "San Francisco-Oakland-Fremont, CA"
```

Listen to X:

```bash
python -m buildamericaindex.cli listen-x --query "housing permits OR YIMBY OR zoning" --limit 25
```

## Architecture

- `buildamericaindex/government`: government datasource interfaces, Census dataset contracts, the Census BPS implementation, and clear stubs for future Census, EIA, FERC, and USDOT datasets.
- `buildamericaindex/social`: X/social datasource implementations.
- `buildamericaindex/llm`: provider-neutral LLM interface and OpenAI implementation.
- `buildamericaindex/application`: orchestration, prompts, post generation, and cron jobs.
- `buildamericaindex/objects`: Pydantic data models.
- `buildamericaindex/utils`: formatting helpers.
- `buildamericaindex/cli.py` and `buildamericaindex/server.py`: CLI and server entrypoints.
- `tests/buildamericaindex`: mirrored unit tests with mocks and fixtures; every
  Python source file under `buildamericaindex` is expected to have a
  corresponding test file.

## Tests

```bash
PYTHONPATH=. pytest --cov=buildamericaindex --cov-report=term-missing --cov-fail-under=100
```

## Extending Government Data

Government datasets should expose typed, dataset-specific methods and return
Pydantic models from `buildamericaindex/objects`.

- Census dataset contracts live in `buildamericaindex/government/census.py`.
- Census BPS is implemented in `buildamericaindex/government/bps.py`.
- Future examples are scaffolded in `government/census.py`, `government/energy.py`,
  and `government/infrastructure.py` with explicit `NotImplementedError` methods
  until their schemas and source APIs are defined.

## Environment

```bash
OPENAI_API_KEY=""
OPENAI_MODEL="gpt-5.5"
X_BEARER_TOKEN=""
BAI_USER_AGENT="BuildAmericaIndex/0.1"
```

## License And Contributions

This project is licensed under the PolyForm Noncommercial License 1.0.0.
Noncommercial use is permitted under `LICENSE.md`; commercial use requires
separate written permission from the project owner.

Contributions are accepted only under `CONTRIBUTOR_TERMS.md`, which assigns
accepted contribution rights to the Build America Index project owner.
