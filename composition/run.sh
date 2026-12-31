#!/bin/sh
set -eu
cd "$(dirname "$0")"
DATA=${1:-./raw}
if [ "$(uname)" = Darwin ]; then
  export DYLD_LIBRARY_PATH="$(python -c 'import sklearn,os; print(os.path.dirname(sklearn.__file__))')/.dylibs:${DYLD_LIBRARY_PATH:-}"
fi
python fetch.py "$DATA"
python study.py "$DATA"
python export.py "$DATA"
python render.py
python verify.py "$DATA"
