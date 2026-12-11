#!/usr/bin/env sh
set -eu
if [ -x .venv/bin/feature-builder ]; then
  exec .venv/bin/feature-builder doctor
fi
exec feature-builder doctor
