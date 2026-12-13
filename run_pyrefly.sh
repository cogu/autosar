#!/usr/bin/env bash
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
pyrefly_cmd="pyrefly"
extra_args=()

if [ -x "$script_dir/.venv/bin/pyrefly" ]; then
    pyrefly_cmd="$script_dir/.venv/bin/pyrefly"
fi
if [ -x "$script_dir/.venv/bin/python" ]; then
    extra_args+=(--python-interpreter-path "$script_dir/.venv/bin/python")
fi

has_path=0
for arg in "$@"; do
    if [[ "$arg" != -* ]]; then
        has_path=1
        break
    fi
done

if [ "$has_path" -eq 1 ]; then
    "$pyrefly_cmd" check "${extra_args[@]}" "$@"
else
    "$pyrefly_cmd" check "${extra_args[@]}" src tests examples dev_utils "$@"
fi
