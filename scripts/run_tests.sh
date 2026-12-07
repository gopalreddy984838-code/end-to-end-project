#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../backend"
pytest --cov=app --cov-report=term-missing
