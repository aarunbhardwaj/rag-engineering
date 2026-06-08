# Contributing

Thanks for helping improve the RAG Engineering tutorial series.

## Development setup

Requires [uv](https://docs.astral.sh/uv/).

```bash
uv sync --all-groups
cp .env.example .env   # add API keys for LLM notebooks
uv run python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab')"
```

## Notebook conventions

- Use the Orion Analytics corpus via `from shared.corpus import DOCUMENTS`
- Use `from shared.eval import EVAL_QUERIES` for comparable retrieval metrics
- Add a **Production notes** section before the takeaway when extending notebooks
- Clear error outputs before committing (`uv run jupyter nbconvert --clear-output` or `tools/enhance_notebooks_05_26.py`)

## Running tests

```bash
uv run python tools/create_evaluation_datasets.py
uv run pytest tests/ -q
```

## Benchmark runner

```bash
uv run python tools/benchmark-runner/benchmark_runner/cli.py evaluate --dataset orion_basic
```

## Pull requests

1. Keep notebook diffs focused — one topic per PR when possible
2. Ensure CI passes (`uv sync --all-groups` then `uv run pytest`)
3. Update `notebooks/README.md` if you add or renumber notebooks
