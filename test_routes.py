from io import BytesIO

import fitz
import pytest
import app


def sample(*pages):
    with fitz.open() as pdf:
        for text in pages:
            pdf.new_page().insert_text((60, 60), text)
        return pdf.tobytes()


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(app, "AI_MODE", False)
    return app.app.test_client()


def upload(client, raw):
    return client.post("/upload", data={"pdf": (BytesIO(raw), "guide.pdf")})


def test_search(client):
    doc = upload(client, sample("Welcome.", "The club meets on Thursday.")).json
    result = client.post("/chat", json={"question": "When does the club meet?"}).json
    assert "Thursday" in result["answer"]
    assert result["results"][0]["page"] == 2
    assert not client.post("/chat", json={"question": "parking?"}).json["results"]
    other = app.app.test_client()
    assert not other.get("/documents").json["documents"]
    assert other.delete("/documents/" + doc["id"]).status_code == 404
    assert client.delete("/documents/" + doc["id"]).status_code == 200
    assert not client.get("/documents").json["documents"]


@pytest.mark.parametrize("raw", [b"", b"garbage", sample("")])
def test_invalid_pdf(client, raw):
    assert upload(client, raw).status_code == 400
    assert not client.get("/documents").json["documents"]
