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
