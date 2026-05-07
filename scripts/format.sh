#!/bin/bash
set -e

echo "Formatting code with black..."
uv run black backend/ main.py

echo "Done!"
