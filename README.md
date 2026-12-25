# DocuMind AI

Search up to five PDFs from a local web app. Ask a question using words from the document and check the matching passage against its filename and page number.

![DocuMind finds the coding club meeting time on page 2 of a sample guide](screenshot.png)

## Features

- Extract selectable text with PyMuPDF and split it into overlapping passages that retain their page numbers.
- Rank sentences by the number of distinct query words they contain, excluding common English words. See up to three source passages.
- Remove documents or clear the conversation without reloading the page.

## Run locally on Windows

Use Python 3.12. Open PowerShell in the folder containing app.py.

```powershell
py -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python app.py
```

Open http://127.0.0.1:5000 in your browser. Choose a text PDF, click **Upload & Process PDF**, then ask about a phrase in it. No API key or model download is required for keyword search.

## Optional AI mode

This experimental path uses Sentence Transformers (all-MiniLM-L6-v2) to retrieve passages and Ollama (llama3.2:1b) to generate answers. It has not been tested end to end with live models in this build.

Install and start Ollama locally. Stop Flask with Ctrl+C, then run the following in the same PowerShell window.

```powershell
.\.venv\Scripts\python -m pip install -r requirements-ai.txt
ollama pull llama3.2:1b
$env:DOCUMIND_AI = "1"
.\.venv\Scripts\python app.py
```

The first upload may download MiniLM. To return to keyword mode, stop Flask, run `Remove-Item Env:DOCUMIND_AI` and restart Flask. Upload documents again after restarting.

## Tests

Run `.\.venv\Scripts\python -m pytest -q` from the project directory. The tests generate disposable PDFs in memory. The screenshot uses a fictional community guide.

## Known limitations

- Keyword mode returns extracts. It can miss synonyms or show a passage that shares words without answering the question.
- Image-only scans need OCR. The entire upload request must fit within 10 MiB.
- Intended for local use with trusted PDFs. Extracted content lives in server memory until removal or restart. Closing a tab does not clear it. Flask may temporarily spool large uploads to disk.
- Keep the default local Ollama endpoint for private documents. Check generated answers against the sources.

Next steps are to test live AI answers against a small set of known pages and add OCR for scans.
