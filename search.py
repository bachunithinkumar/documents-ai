"""Find matching excerpts without downloading a model."""
import re

STOP = set("a an the for from is of to it this how where what does do can you me tell about when which who why are in on and with please my pdf document".split())


def excerpts(question, documents):
    terms = set(re.findall(r"\w+", question.casefold())) - STOP
    hits = []
    for doc in documents.values():
        for chunk in doc["chunks"]:
            sentences = re.split(r"(?<=[.!?])\s+", chunk["text"])
            for sentence in sentences:
                score = len(terms.intersection(re.findall(r"\w+", sentence.casefold())))
                if score:
                    hits.append((score, sentence, dict(chunk, filename=doc["filename"])))
    if not hits:
        return "No matching words found. Try a term from the PDF.", []
    hits.sort(key=lambda hit: -hit[0])
    sources = []
    for score, sentence, source in hits:
        if source not in sources:
            sources.append(source)
        if len(sources) == 3:
            break
    return hits[0][1], sources
