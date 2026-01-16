#!/usr/bin/env bash
set -e
# Builds a single-file, windowed executable using PyInstaller
if ! command -v pyinstaller >/dev/null 2>&1; then
  echo "pyinstaller not found. Install it: pip install pyinstaller"
  exit 1
fi
pyinstaller --onefile --windowed --name FlappyCash main.py

echo "Build complete. Find the executable in ./dist/FlappyCash"