# GDPR Contract Checker

This project helps review a text-based contract PDF for common GDPR data
processing terms. It runs locally on Windows and uses Ollama for its language
model and embeddings.

## What this project does and why

Reading a long processor agreement to find privacy terms takes time. This
checker helps by:

1. Extracting text from a contract PDF and splitting it into clauses.
2. Using a rule-based filter to select clauses that mention data protection.
3. Searching the local GDPR article index for relevant passages.
4. Asking a local language model to assess selected clauses against those
   passages.
5. Comparing the contract with a checklist and writing JSON and Markdown
   reports.

The report points out clauses and possible checklist gaps for a person to
review. It is not legal advice and does not determine legal compliance.

## Where it can be used

- Initial review of controller-processor agreements and data processing
  addenda.
- Procurement or vendor reviews where a processor handles personal data.
- Privacy and security teams looking for clauses about security, breaches,
  subprocessors, audits, deletion, or international transfers.
- Training and prototyping with fictional contracts.

Do not treat an automated result as a substitute for review by a qualified
privacy or legal professional. The included sample contracts are fictional and
must not be used for real services or personal data.

## Prerequisites

- Windows 10 or 11.
- Python 3.10 or later and pip.
- [Ollama for Windows](https://ollama.com/download).
- A text-based PDF contract. Image-only scanned PDFs need OCR before use.

The GDPR article text is in `data\gdpr`. The checker also needs its local
vector index, which you build in the setup steps below.

## Install

Open PowerShell in the project folder:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

The `dev` extra installs pytest for running the tests. To install only the
packages needed to run the checker, use `python -m pip install -e .` instead.

If PowerShell blocks environment activation, allow it for the current terminal
and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Prepare Ollama and the GDPR index

Download the default models:

```powershell
ollama pull nomic-embed-text
ollama pull llama3.2:3b
```

Ollama usually runs in the background after installation. If it is not
running, start it in a second PowerShell window:

```powershell
ollama serve
```

Build the searchable index from the article text:

```powershell
python -m src.kb.build_index
```

Run this again if you add or edit article files in `data\gdpr`. Model names,
the Ollama address, and the number of retrieved passages can be changed in
`.env`; defaults are `llama3.2:3b`, `nomic-embed-text`,
`http://localhost:11434`, and `4`.

## Run the checker

The basic command is:

```powershell
python -m src.main "C:\path\to\your-contract.pdf"
```

For a first run, try the included fictional example:

```powershell
python -m src.main samples\sample_incomplete_dpa.pdf
```

The full analysis needs Ollama running and the GDPR index built. The checker
prints progress and saves a JSON report and a Markdown report under
`data\reports`.

To run without Ollama, use the rule-based filter and simple checklist matching:

```powershell
python -m src.main samples\sample_incomplete_dpa.pdf --no-rag
```

`--no-rag` does not retrieve GDPR passages or ask the language model to assess
clauses. Its checklist results are keyword-based and should be treated as a
quick baseline, not a compliance conclusion.

The `samples` folder also contains a fictional example with more checklist
topics covered: `samples\sample_complete_dpa.pdf`. Both samples have editable
`.txt` versions.

## Run the tests

From the project folder, run:

```powershell
python -m pytest -q
```

The tests mock Ollama calls, so Ollama does not need to be running for the test
suite.

## Optional: evaluate labelled contracts

Replace the placeholders in `data\eval\labels.json` with paths to your own
contract PDFs, the expected status for each checklist item (`present`,
`partial`, or `missing`), and the expected article. Build the index first, then
run:

```powershell
python -m src.evaluation.evaluate
```

The evaluator compares rule-only, local LLM without retrieval, and RAG modes.
It prints accuracy, precision, recall, and retrieval hit rate.

## Common problems

- **Ollama connection refused:** start Ollama with `ollama serve`.
- **Model not found:** pull the configured model with `ollama pull <model-name>`.
- **Index not found:** run `python -m src.kb.build_index`.
- **No text extracted from a PDF:** check that it contains selectable text or
  run OCR on the scanned pages first.
