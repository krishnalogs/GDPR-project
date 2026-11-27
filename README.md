# GDPR-project

This project checks a contract PDF against a local copy of selected GDPR
articles. It first picks out clauses that look relevant to data protection,
then asks a local Ollama model to compare those clauses with passages found in
the GDPR text. It also checks the contract against a short checklist and
creates JSON and Markdown reports.

Everything used for the RAG analysis runs on your computer. The project does
not send contracts to a hosted AI service. The report is a starting point for
review, not legal advice.

## What the main terms mean

- **Clause:** one numbered section or paragraph in a contract.
- **Rule filter:** a quick keyword check that selects clauses about personal
  data, processors, security, transfers, and related topics.
- **RAG:** the program finds relevant GDPR paragraphs first, then gives those
  paragraphs and a contract clause to the local language model.
- **Index:** saved embeddings that let the program search the GDPR text.

## What you need

- Windows 10 or 11
- Python 3.10 or later
- [Ollama for Windows](https://ollama.com/download)
- A text-based PDF contract (scanned image-only PDFs need OCR first)

## 1. Set up Python

Open PowerShell in this project folder and run:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

The `pyproject.toml` file lists the project dependencies. The `dev` extra adds
pytest for running the tests. If you only need to run the checker, install
without the development extra:

```powershell
python -m pip install -e .
```

If PowerShell says script execution is disabled, use this command for the
current terminal, then activate the environment again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 2. Set up Ollama

Install Ollama, then download the two local models:

```powershell
ollama pull nomic-embed-text
ollama pull llama3.2:3b
```

Ollama usually starts in the background on Windows. If it is not running, open
a second PowerShell window and run:

```powershell
ollama serve
```

The project uses `http://localhost:11434`, `nomic-embed-text`,
`llama3.2:3b`, and a search size of 4 by default. To change these settings,
copy `.env.example` to `.env` once, then edit `.env`:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

## 3. Build the GDPR search index

The `data\gdpr` folder contains the article text used by the checker. Each
article is a plain-text file, with a blank line between paragraphs. Rebuild the
index whenever you change those files:

```powershell
python -m src.kb.build_index
```

The vector index is saved locally in `data\index_vectors.npy` and
`data\index_chunks.json`. These generated files are excluded from Git.

## 4. Check a contract

Replace the example path with the path to your PDF:

```powershell
python -m src.main "C:\Users\YourName\Documents\contract.pdf"
```

The program prints its progress and saves two reports in `data\reports`:

- `contract_report.json` — structured findings for other tools to read.
- `contract_report.md` — a readable summary of findings and checklist gaps.

To compare against the rule-based pass without using Ollama:

```powershell
python -m src.main "C:\Users\YourName\Documents\contract.pdf" --no-rag
```

## Try the sample contracts

The `samples` folder contains two fictional examples: one with several GDPR
topics addressed and one with obvious gaps. They are for testing only, not for
use as real agreements.

```powershell
python -m src.main samples\sample_complete_dpa.pdf --no-rag
python -m src.main samples\sample_incomplete_dpa.pdf --no-rag
```

For the full local-model analysis, first build the GDPR index and make sure
Ollama is running, then omit `--no-rag`.

## 5. Run the tests

Run the tests from the project folder:

```powershell
python -m pytest
```

The tests replace Ollama calls with test responses. They do not need Ollama to
be running.

## Optional: evaluate labelled contracts

Edit `data\eval\labels.json` with paths to your own contract PDFs, the expected
status for each checklist item (`present`, `partial`, or `missing`), and the
expected GDPR article. Then build the index and run:

```powershell
python -m src.evaluation.evaluate
```

The evaluation compares rules-only, local LLM without retrieval, and RAG. It
prints accuracy, precision, recall, and retrieval hit rate.

## Common problems

- **“Ollama is not running” or connection refused:** start Ollama and try again.
- **Model not found:** run `ollama pull nomic-embed-text` and
  `ollama pull llama3.2:3b`.
- **Index missing:** run `python -m src.kb.build_index`.
- **No text in the PDF:** use a text-based PDF or run OCR on the scanned
  document before checking it.
