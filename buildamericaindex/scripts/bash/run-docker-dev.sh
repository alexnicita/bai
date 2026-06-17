#!/usr/bin/env bash
set -euo pipefail

docker run --rm -it --env-file .env -v "$(pwd)":/app buildamericaindex:latest bash

