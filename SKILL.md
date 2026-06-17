# Build America Index Agent Skill

Use this skill when an agent is asked to work on the Build America Index repo.
It gives the agent the repo conventions, the important commands, and the
guardrails needed to extend the project without breaking the scaffold.

## Goal

Build America Index tracks whether America is building enough housing, energy,
infrastructure, and industrial capacity where people actually need it. The first
working artifact pulls Census Building Permits Survey data and turns it into
reproducible X-ready posts.

## First Steps

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
export PYTHONPATH="."
```

Run the core artifact:

```bash
python -m buildamericaindex.cli permits post --year 2026 --month 4
python -m buildamericaindex.scripts.python.generate_sample_tweets --year 2026 --month 4 --output docs/SAMPLE_TWEETS.md
```

Run tests before handing work back:

```bash
PYTHONPATH=. pytest --cov=buildamericaindex --cov-report=term-missing --cov-fail-under=100
```

## Repository Map

- `buildamericaindex/application`: orchestration, prompts, posts, sample tweets,
  and scheduled jobs.
- `buildamericaindex/cli.py`: Typer CLI entrypoint.
- `buildamericaindex/server.py`: FastAPI server entrypoint.
- `buildamericaindex/government`: government datasource interfaces and
  implementations.
- `buildamericaindex/government/bps.py`: Census BPS implementation.
- `buildamericaindex/social`: X/social datasource implementations.
- `buildamericaindex/llm`: provider-neutral LLM interface plus OpenAI
  implementation.
- `buildamericaindex/objects`: Pydantic data models.
- `buildamericaindex/scripts`: package-local Python and bash operational
  scripts.
- `tests/buildamericaindex`: mirrored tests for package code.

## Engineering Rules

- Keep Python source under `buildamericaindex`.
- Keep operational scripts under `buildamericaindex/scripts`.
- Put Pydantic models under `buildamericaindex/objects`.
- Keep provider-neutral interfaces separate from implementations, for example
  `llm/llm.py` and `llm/openai.py`.
- Add future government datasets as typed interfaces or stubs with clear
  `NotImplementedError` messages until the source schema is implemented.
- Mirror every Python source file with a corresponding test file under
  `tests/buildamericaindex`.
- Preserve 100% coverage with `pytest --cov=buildamericaindex`.
- Do not require OpenAI or X credentials for Census BPS tests or sample tweet
  generation.
- Do not commit or stage changes unless the user explicitly asks.

## Useful Commands

```bash
python -m buildamericaindex.cli permits compare-states --year 2026 --month 4 --states Texas California
python -m buildamericaindex.cli permits compare-cbsas --year 2026 --month 4 --cbsas "Austin-Round Rock-San Marcos, TX" "San Francisco-Oakland-Fremont, CA"
python -m buildamericaindex.cli listen-x --query "housing permits OR YIMBY OR zoning" --limit 25
./buildamericaindex/scripts/bash/start-dev.sh
docker build -t buildamericaindex:test .
docker run --rm buildamericaindex:test
```

## Agent Handoff Prompt

Use this prompt when pointing Codex, Claude Code, or another coding agent at the
repo:

```text
You are working in the Build America Index repo. Read SKILL.md and README.md
first. Follow the existing package structure under buildamericaindex, keep tests
mirrored under tests/buildamericaindex, and preserve 100% coverage with:

PYTHONPATH=. pytest --cov=buildamericaindex --cov-report=term-missing --cov-fail-under=100

Do not commit or stage changes unless I explicitly ask. For data examples,
prefer reproducible public government sources and keep Census BPS sample tweet
generation working without credentials.
```
