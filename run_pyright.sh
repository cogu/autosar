#!/usr/bin/env bash
script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
pyright_cmd="pyright"
extra_args=()

if [ -x "$script_dir/.venv/bin/pyright" ]; then
    pyright_cmd="$script_dir/.venv/bin/pyright"
fi
if [ -x "$script_dir/.venv/bin/python" ]; then
    extra_args+=(--pythonpath "$script_dir/.venv/bin/python")
fi

has_path=0
for arg in "$@"; do
    if [[ "$arg" != -* ]]; then
        has_path=1
        break
    fi
done

if [ "$has_path" -eq 1 ]; then
    "$pyright_cmd" "${extra_args[@]}" "$@"
else
    "$pyright_cmd" "${extra_args[@]}" src tests examples dev_utils "$@"
fi
