#!/usr/bin/env bash
set -e
PY=python3
if [ -n "${VIRTUAL_ENV}" ]; then
  echo "Using active virtualenv"
else
  echo "No virtualenv detected — recommended to use one"
fi
${PY} main.py
