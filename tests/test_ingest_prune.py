from sovereign_ai.chroma_store import ChromaStore
from sovereign_ai.chunking import TextChunk


def test_delete_stale_chunk_ids(tmp_path):
    store = ChromaStore(tmp_path / "chroma", "t")
    chunks = [
        TextChunk("a#1", "text a", "a.md", "H"),
        TextChunk("b#1", "text b", "b.md", "H"),
    ]
    store.upsert_chunks(chunks, [[0.1, 0.2], [0.2, 0.1]])
    assert set(store.list_chunk_ids()) == {"a#1", "b#1"}
    store.delete_ids(["b#1"])
    assert store.list_chunk_ids() == ["a#1"]