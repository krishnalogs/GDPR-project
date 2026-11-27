# GDPR article text

The checker searches these local article files to find GDPR passages that may
relate to a contract clause. Keeping the text here lets the RAG analysis use
local sources instead of sending the contract to a paid AI service.

Each article is a UTF-8 plain-text file named for its article, such as
`art28.txt`. Paragraphs should be separated by blank lines. The index builder
reads the files in this folder; it does not fetch or write legal text. If you
add or edit a file, rebuild the index from the project root:

```powershell
python -m src.kb.build_index
```

Building the index requires the project dependencies, a running Ollama
service, and the configured embedding model. The default model is
`nomic-embed-text`; download it with `ollama pull nomic-embed-text` if needed.
See the main `README.md` for the full setup.

The article files were transcribed from the English text on gdpr-info.eu on
2026-11-27. Check the current official text on EUR-Lex before relying on it for
legal work.

Source pages:

- https://gdpr-info.eu/art-5-gdpr/
- https://gdpr-info.eu/art-6-gdpr/
- https://gdpr-info.eu/art-28-gdpr/
- https://gdpr-info.eu/art-29-gdpr/
- https://gdpr-info.eu/art-32-gdpr/
- https://gdpr-info.eu/art-33-gdpr/
- https://gdpr-info.eu/art-44-gdpr/
- https://gdpr-info.eu/art-45-gdpr/
- https://gdpr-info.eu/art-46-gdpr/
- https://gdpr-info.eu/art-47-gdpr/
- https://gdpr-info.eu/art-48-gdpr/
- https://gdpr-info.eu/art-49-gdpr/
