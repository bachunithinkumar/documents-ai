from document_processor import split_text
from rag_engine import clean_question, wants_summary, is_greeting


def test_typo_fix():
    assert clean_question("Explain objec tive") == "explain objective"


def test_summary_detection():
    assert wants_summary("explain pdf")
    assert wants_summary("summarise the document")
    assert not wants_summary("explain objective")


def test_chunking():
    assert split_text("hello world") == ["hello world"]
    assert split_text("") == []


def test_greeting():
    assert is_greeting("Hi!")
