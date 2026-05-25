# Troubleshooting

## Import / path errors in notebooks

Run Jupyter from the repo root, or ensure the first setup cell adds the repo to `sys.path`:

```python
import sys, os
_root = os.path.dirname(os.getcwd()) if os.path.basename(os.getcwd()) == "notebooks" else os.getcwd()
if _root not in sys.path:
    sys.path.insert(0, _root)
```

## `pylate` / ColBERT (Notebook 10)

```bash
uv sync
```

First run downloads models and can take several minutes. Clear stale error outputs after installing:

```bash
python tools/enhance_notebooks_05_26.py
```

## No LLM API key

Set one of:

```bash
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=sk-ant-...
```

Or copy `.env.example` to `.env`.

## Slow hybrid retriever in CI

The benchmark runner embeds all 36 Orion documents on each run. For local iteration, use `shared.eval.EVAL_QUERIES` (3 queries) instead of full `orion_basic.json`.

## Evaluation datasets missing

```bash
uv run python tools/create_evaluation_datasets.py
```

## FAISS / sentence-transformers on Apple Silicon

Use `uv sync` (Python 3.11+). If FAISS fails, ensure `faiss-cpu` is installed via `uv sync`.
