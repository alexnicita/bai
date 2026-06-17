#!/usr/bin/env bash
set -euo pipefail

export PYTHONPATH="${PYTHONPATH:-.}"
uvicorn buildamericaindex.server:app --reload --host 0.0.0.0 --port 8000
