# Sample contracts

These fictional documents let you try the checker without using a real
contract. The more complete example covers several checklist topics; the
incomplete example leaves gaps so you can see how they appear in the report.
The `.txt` files are editable copies of the two main examples.

The other PDFs are variations of a base agreement. Each one leaves out or
weakens a different topic:

- `dpa01_base__compliant.pdf`
- `dpa01_base__missing_audit_rights.pdf`
- `dpa01_base__missing_documented_instructions.pdf`
- `dpa01_base__missing_subject_matter.pdf`
- `dpa01_base__mixed_missing_confidentiality_weak_documented_instructions.pdf`
- `dpa01_base__weak_assistance_obligations.pdf`
- `dpa01_base__weak_international_transfers.pdf`
- `dpa01_base__weak_security_measures.pdf`

## What you need

Install the project first by following the setup steps in the main
`README.md`. For full RAG reports, Ollama must be running, the configured
models must be downloaded, and the GDPR index must be built. Rules-only runs
use `--no-rag` and do not require Ollama or the index.

## Run a sample

From the project root, run a full analysis:

```powershell
python -m src.main samples\sample_complete_dpa.pdf
python -m src.main samples\sample_incomplete_dpa.pdf
```

To try a particular variation, substitute its filename, for example:

```powershell
python -m src.main samples\dpa01_base__missing_audit_rights.pdf
```

For a quick rules-only comparison:

```powershell
python -m src.main samples\sample_incomplete_dpa.pdf --no-rag
```

Reports are written to `data\reports`. Rules-only findings are labelled
`not_assessed`; use a full RAG run to see explanations based on retrieved GDPR
passages.

All samples are examples for testing and learning, not legal templates or
advice. Do not use them with real personal data.
