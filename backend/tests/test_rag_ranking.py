from app.services.bm25_service import BM25Service
from app.services.rag_service import RAGService


def test_explicit_source_and_dependency_manifest_survive_candidate_cutoff(monkeypatch):
    def chunk(path, content):
        return dict(file_path=path, content=content, start_line=1, end_line=1)

    noise = chunk("package-lock.json", "many dependencies")
    source = chunk("hooks/useWebRTC.ts", "export const useWebRTC = () => null")
    manifest = chunk("package.json", '"dependencies": {"foo": "1"}')
    service = object.__new__(RAGService)
    ranked = dict(noise, id="package-lock.json#L1-L1", score=1)
    from types import SimpleNamespace
    service.vector_service = SimpleNamespace(search=lambda *args, **kwargs: [ranked])
    monkeypatch.setattr(BM25Service, "search", lambda *args, **kwargs: [ranked])
    monkeypatch.setitem(BM25Service._chunks_map, "repo", [noise, source, manifest])
    assert service.hybrid_search("repo", "Explain useWebRTC")[0]["file_path"] == source["file_path"]
    assert service.hybrid_search("repo", "Identify dependencies")[0]["file_path"] == manifest["file_path"]
    assert service.hybrid_search("repo", "Explain package-lock.json")[0]["file_path"] == noise["file_path"]


def test_partial_answer_keeps_only_valid_claims_and_requested_gaps(monkeypatch):
    import asyncio
    import json
    from types import SimpleNamespace
    from unittest.mock import AsyncMock, Mock
    from app.services import rag_service as rag

    service = object.__new__(RAGService)
    service.hybrid_search = lambda *args: [dict(file_path="db.js", start_line=2, end_line=2,
                                                content="db.connect(uri)", language="javascript")]
    async def stream(**kwargs):
        if "Answer only this part of the question: migration." in kwargs["prompt"]:
            yield "INSUFFICIENT_EVIDENCE"
            return
        yield "The code calls db.connect(uri). [S1]\nMISSING: migration\n\n"
        yield "It uses SQL. [S9]\n\nMISSING: automatic rollback"
    monkeypatch.setattr(rag.settings, "LLM_PROVIDER", "groq")
    monkeypatch.setattr(rag.LLMProvider, "stream_completion", stream)
    db = SimpleNamespace(add=Mock(), commit=AsyncMock())
    async def run():
        return [json.loads(x[6:]) async for x in service.stream_rag_response(
            "repo", "session", "How does connection and migration work?", db)]
    events = asyncio.run(run())
    text = "".join(e["content"] for e in events if e["type"] == "token")
    assert "[db.js:L2-L2]" in text and "do not establish migration" in text
    assert "SQL" not in text and "rollback" not in text
    assert events[-1]["origin"] == "model"

    async def uncited_then_cited(prompt, system_prompt):
        if "Answer only this part of the question: migration." in prompt:
            yield "INSUFFICIENT_EVIDENCE"
        elif "failed validation" in system_prompt:
            yield "The connection uses db.connect(uri). [S1]"
        else:
            yield "An unverified first attempt."
    monkeypatch.setattr(rag.LLMProvider, "stream_completion", uncited_then_cited)
    retry_events = asyncio.run(run())
    answer = "".join(e["content"] for e in retry_events if e["type"] == "token")
    assert "first attempt" not in answer and "[db.js:L2-L2]" in answer
    assert retry_events[-1]["origin"] == "model"


def test_cited_call_uses_executable_syntax_and_exact_source_lines():
    from app.services.rag_service import cited_call
    evidence = [dict(file_path="db.js", start_line=4, end_line=7, language="javascript",
                     content="// wrong.connect(password)\nconst text = 'fake.connect(uri)'\nawait mongoose\n.connect(process.env.URI)")]
    answer = cited_call("database connection", evidence)
    assert "mongoose.connect" in answer and "process.env.URI" in answer and "[db.js:L6-L7]" in answer
    assert not cited_call("migration", evidence)
