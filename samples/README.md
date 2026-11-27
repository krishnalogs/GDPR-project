# Sample contract documents

These are fictional, original examples created for trying the checker. They
are not real agreements, are not legal advice, and must not be used to process
real personal data.

- `sample_complete_dpa.pdf` and `.txt` contain example processor terms covering
  several GDPR checklist topics.
- `sample_incomplete_dpa.pdf` and `.txt` intentionally leave gaps, so you can
  compare the reports.

Run either PDF from the repository root:

```powershell
python -m src.main samples\sample_complete_dpa.pdf
python -m src.main samples\sample_incomplete_dpa.pdf
```

For a quick run without Ollama:

```powershell
python -m src.main samples\sample_incomplete_dpa.pdf --no-rag
```

The full RAG run needs Ollama running, its configured models downloaded, and
the GDPR index built with `python -m src.kb.build_index`.
