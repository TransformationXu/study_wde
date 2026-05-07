#!/bin/bash
set -e

echo "Running ruff linting..."
uv run ruff check backend/ main.py

echo "Running ruff with fix..."
uv run ruff check --fix backend/ main.py

echo "Running black check..."
uv run black --check backend/ main.py

echo "All checks passed!"
