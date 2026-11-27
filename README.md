# Local GDPR Contract Checker

This project helps you review a text-based contract PDF for common GDPR data
processing requirements. It uses Python and Ollama, so the document analysis
runs on your computer without a paid AI API or API key.

## What it is for

Long processor agreements can be difficult to review clause by clause. This
tool gives you a first pass: it finds clauses that mention data protection,
compares them with selected GDPR passages and a checklist, then saves the
results as JSON and Markdown reports.

It can be useful when reviewing data processing agreements, checking vendor
contracts, or learning how common processor terms relate to GDPR requirements.
It is a review aid, not legal advice or a decision that a contract is compliant.
Have a qualified privacy or legal professional review important results.

## What you need

- Windows 10 or 11.
- Python 3.10 or later and pip.
- Ollama for Windows for the full RAG analysis.
- A PDF with selectable text. Scanned image PDFs need OCR before you use them.
- The GDPR article text in `data\gdpr`. The provided source-data README explains
  where the files come from.

The rules-only mode does not need Ollama or the vector index. The full analysis
also needs the Ollama models downloaded and the GDPR index built, as described
below.

## Set up the project

Open PowerShell in the project folder. Create and activate a virtual
environment, then install the project:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

The `dev` option includes pytest. To install only the runtime packages, use
`python -m pip install -e .`.

If PowerShell prevents environment activation, allow it for the current
terminal and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Prepare Ollama and the GDPR index

Install Ollama from [ollama.com](https://ollama.com/download), then download
the default embedding and language models:

```powershell
ollama pull nomic-embed-text
ollama pull llama3.2:3b
```

Ollama normally starts in the background. If it is not running, open a second
PowerShell window and run:

```powershell
ollama serve
```

Build the local search index from the text files in `data\gdpr`:

```powershell
python -m src.kb.build_index
```

Build the index again after adding or changing article files. The index builder
uses the local files; it does not download or create GDPR text.

You can change the Ollama address, model names, and number of retrieved
passages in a `.env` file. Start with `.env.example` if you want to set them
yourself. Defaults are `http://localhost:11434`, `nomic-embed-text`,
`llama3.2:3b`, and `TOP_K=4`.

## Run a contract

For a full RAG analysis, keep Ollama running and use:

```powershell
python -m src.main ".\samples\sample_incomplete_dpa.pdf"
```

To check your own PDF, replace the sample path:

```powershell
python -m src.main "C:\path\to\your-contract.pdf"
```

The program prints progress as it checks clauses. It saves a JSON report and a
readable Markdown report in `data\reports`.

To run without Ollama, use:

```powershell
python -m src.main ".\samples\sample_incomplete_dpa.pdf" --no-rag
```

This mode uses the rule filter and keyword-based checklist only. Clause
findings are marked `not_assessed`; they are not compliance verdicts and do not
include legal recommendations. The checklist explains which requirements were
not detected and gives the related article summary.

Full RAG findings include a clause-specific explanation, the GDPR obligation
identified from retrieved text, and a suggested contract change. The report
checks citations against the retrieved source IDs and marks a missing or
invalid citation as unverified. Review the cited passages and contract text
yourself; local model output can be wrong.

## Try the sample contracts

The `samples` folder contains fictional complete and incomplete examples, plus
PDF variations that each omit or weaken particular requirements. See
`samples\README.md` for the list and commands. Do not use the examples as real
contracts or with real personal data.

## Run the tests

With the project environment active, run:

```powershell
python -m pytest -q
```

The tests mock Ollama, so you do not need to start it to run the test suite.

## Evaluate labelled contracts

`data\eval\labels.json` contains placeholders for contract paths and expected
checklist results. Replace them with labels for your own evaluation documents,
build the GDPR index, and run:

```powershell
python -m src.evaluation.evaluate
```

The evaluator compares rules-only, LLM without retrieval, and RAG results. It
reports accuracy, precision, recall, and retrieval hit rate.

## If something goes wrong

- If Ollama cannot be reached, start it with `ollama serve`.
- If a model is missing, download it with `ollama pull <model-name>`.
- If the index is missing, run `python -m src.kb.build_index`.
- If no text is extracted, make sure the PDF has selectable text or run OCR on
  it first.
