# List commands
_default:
    just --list --unsorted --justfile {{ justfile() }}

# Set up .venv
sync:
    uv sync

# Run one version of the app: `just serve remix`
serve version="remix":
    .venv/bin/python {{ version }}/manage.py migrate
    .venv/bin/python {{ version }}/manage.py loaddata demo.json
    .venv/bin/python {{ version }}/manage.py runserver

# The same tests against both versions, at the same time
test *ARGS:
    #!/usr/bin/env bash
    just test-one stock {{ ARGS }} & stock=$!
    just test-one remix {{ ARGS }} & remix=$!
    failed=0
    wait $stock || failed=1
    wait $remix || failed=1
    exit $failed

# The tests against one version: `just test-one remix`
test-one version *ARGS:
    mkdir -p .cache
    PYTHONPATH={{ version }} .venv/bin/python -m pytest -p no:cacheprovider --basetemp=.cache/pytest-{{ version }}-{{ env_var_or_default('ENVIRONMENT', 'development') }} {{ ARGS }}

# One version with dj-bebop, built from the checkouts next to this one: `just test-bebop stock`
test-bebop version *ARGS:
    uv pip install --quiet --no-deps --reinstall --target .cache/bebop ../dj-mint ../dj-fresco ../dj-encore ../dj-bebop
    ENVIRONMENT=bebop PYTHONPATH={{ version }}:.cache/bebop .venv/bin/python -m pytest -p no:cacheprovider --basetemp=.cache/pytest-{{ version }}-bebop {{ ARGS }}

# What the remix changes
diff:
    -git diff --no-index --stat stock remix

# Lint
lint:
    .venv/bin/ruff check stock remix tests
    .venv/bin/ruff format --check stock remix tests

# Format
fmt:
    .venv/bin/ruff check --fix stock remix tests
    .venv/bin/ruff format stock remix tests

# Lint and test: run before you commit
check: lint test
