import argparse
import sys

from sovereign_ai.chunking import chunk_markdown_file, iter_markdown_paths
from sovereign_ai.chroma_store import ChromaStore
from sovereign_ai.config_loaders import load_rag_config
from sovereign_ai.ollama_boundary import make_ollama_client
from sovereign_ai.ingest.manifest import write_ingest_manifest
from sovereign_ai.paths import repo_root


def run_ingest(*, reset: bool = False, prune: bool = False) -> int:
    root = repo_root()
    rag = load_rag_config(root)
    chunk_size = int(rag.get("chunk_size", 512))
    chunk_overlap = int(rag.get("chunk_overlap", 64))
    collection = str(rag.get("collection", "default"))
    raw_dir = root / "data" / "raw"
    paths = iter_markdown_paths(raw_dir)
    if not paths:
        print(f"No .md files under {raw_dir}", file=sys.stderr)
        return 1

    all_chunks = []
    file_chunk_counts: dict[str, int] = {}
    for p in paths:
        chunks = chunk_markdown_file(p, root, chunk_size, chunk_overlap)
        rel = p.relative_to(root).as_posix()
        file_chunk_counts[rel] = len(chunks)
        all_chunks.extend(chunks)
    if not all_chunks:
        print("No chunks produced.", file=sys.stderr)
        return 1

    store = ChromaStore(root / "storage" / "chroma", collection)
    if reset:
        store.reset()

    client = make_ollama_client(root)

    batch_size = 8
    for i in range(0, len(all_chunks), batch_size):
        batch = all_chunks[i : i + batch_size]
        embeddings = [client.embed(c.text) for c in batch]
        store.upsert_chunks(batch, embeddings)
        print(f"Indexed {min(i + batch_size, len(all_chunks))}/{len(all_chunks)} chunks")

    if prune and not reset:
        keep = {c.chunk_id for c in all_chunks}
        existing = set(store.list_chunk_ids())
        stale = sorted(existing - keep)
        removed = store.delete_ids(stale)
        if removed:
            print(f"Pruned {removed} stale chunk(s) (no longer in data/raw).")

    manifest_out = write_ingest_manifest(
        root,
        collection=collection,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        file_chunk_counts=file_chunk_counts,
        raw_paths=paths,
    )
    print(f"Done. Collection={collection!r}, chunks={len(all_chunks)}")
    print(f"Manifest: {manifest_out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ingest data/raw markdown into Chroma")
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Clear the Chroma collection before ingest",
    )
    parser.add_argument(
        "--prune",
        action="store_true",
        help="After upsert, delete Chroma ids for removed/ changed files (sovereign corpus sync)",
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Print storage/ingest_manifest.json (no Ollama, no Chroma writes)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="With --status, print manifest JSON",
    )
    args = parser.parse_args(argv)
    if args.status:
        from sovereign_ai.ingest.manifest import run_ingest_status

        return run_ingest_status(json_output=args.json)
    return run_ingest(reset=args.reset, prune=args.prune)
