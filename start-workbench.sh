#!/bin/sh
set -eu
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  echo 'Set up Python 3.13 and run the README install commands first.' >&2
  exit 2
fi
exec .venv/bin/python -m workbench.app "$@"
