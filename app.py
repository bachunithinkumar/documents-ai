"""Flask routes for the DocuMind AI document chatbot."""
import threading
import uuid
from pathlib import Path

from config import AI_MODE
from search import excerpts
from flask import Flask, jsonify, render_template, request, session

from config import SECRET_KEY, MAX_CONTENT_LENGTH, MAX_DOCUMENTS, MAX_HISTORY
from document_processor import extract_pdf, make_page_chunks, safe_filename
from embedding_engine import embed_texts
from rag_engine import clean_question, wants_summary, is_greeting, retrieve, summary_sources, ollama_answer

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
users = {}
lock = threading.RLock()


def user_state():
    if "user_id" not in session:
        session["user_id"] = str(uuid.uuid4())
    with lock:
        return users.setdefault(session["user_id"], {"documents": {}, "history": []})


@app.get("/")
def home():
    user_state()
    return render_template("index.html", ai=AI_MODE)


@app.get("/documents")
def list_documents():
    state = user_state()
    return jsonify({"documents": [
        {"id": doc_id, "filename": doc["filename"], "pages": doc["pages"],
         "characters": doc["characters"], "chunks": len(doc["chunks"])}
        for doc_id, doc in state["documents"].items()
    ]})


@app.post("/upload")
def upload():
    state = user_state()
    uploaded = request.files.get("pdf")
    if uploaded is None or not uploaded.filename:
        return jsonify({"error": "Please select a PDF file."}), 400
    filename = safe_filename(uploaded.filename)
    if Path(filename).suffix.lower() != ".pdf":
        return jsonify({"error": "Only PDF files are supported."}), 400
    if len(state["documents"]) >= MAX_DOCUMENTS:
        return jsonify({"error": "Maximum 5 PDFs. Remove a document before uploading another."}), 400
    try:
        raw = uploaded.read()
        if not raw:
            return jsonify({"error": "The PDF is empty."}), 400
        pages = extract_pdf(raw)
        if not any(page.strip() for page in pages):
            return jsonify({"error": "No selectable text found. Scanned PDFs need OCR, which this version does not include."}), 400
        chunks = make_page_chunks(pages)
        embeddings = embed_texts([chunk["text"] for chunk in chunks]) if AI_MODE else None
        doc_id = str(uuid.uuid4())
        state["documents"][doc_id] = {
            "filename": filename, "pages": len(pages), "characters": sum(map(len, pages)),
            "chunks": chunks, "embeddings": embeddings,
        }
        return jsonify({
            "success": True, "message": "PDF processed successfully!", "id": doc_id,
            "filename": filename, "pages": len(pages), "characters": sum(map(len, pages)),
            "chunks": len(chunks), "embedding_dimension": int(embeddings.shape[1]) if AI_MODE else 0,
        })
    except Exception:
        app.logger.exception("PDF processing failed")
        return jsonify({"error": "Could not process PDF. Check the file and any required model installation."}), 400


@app.delete("/documents/<doc_id>")
def delete_document(doc_id):
    state = user_state()
    if doc_id not in state["documents"]:
        return jsonify({"error": "Document not found."}), 404
    del state["documents"][doc_id]
    state["history"].clear()
    return jsonify({"success": True})


@app.post("/chat")
def chat():
    state = user_state()
    payload = request.get_json(silent=True) or {}
    question = str(payload.get("question", "")).strip()[:2000]
    if not question:
        return jsonify({"error": "Please enter a question."}), 400
    if is_greeting(question):
        answer = "Hello! Your documents are ready. What would you like to know?" if state["documents"] else "Hello! Upload a PDF to get started."
        return jsonify({"answer": answer, "results": []})
    if not state["documents"]:
        return jsonify({"answer": "Please upload a PDF first.", "results": []})
    if not AI_MODE:
        answer, sources = excerpts(question, state["documents"])
        return jsonify(answer=answer, results=sources)
    summary = wants_summary(question)
    sources = summary_sources(state["documents"]) if summary else retrieve(question, state["documents"])
    answer = ollama_answer(question, sources, state["history"], summary)
    state["history"].extend([
        {"role": "User", "message": question}, {"role": "Assistant", "message": answer}
    ])
    state["history"] = state["history"][-MAX_HISTORY:]
    return jsonify({"answer": answer, "results": sources[:6], "summary": summary})


@app.post("/clear_chat")
def clear_chat():
    user_state()["history"].clear()
    return jsonify({"success": True})


@app.errorhandler(413)
def too_large(_error):
    return jsonify({"error": "Maximum upload size is 10 MB per PDF."}), 413


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False, use_reloader=False)
