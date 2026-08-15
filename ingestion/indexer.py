import json
import pickle
from pathlib import Path
import faiss
import numpy as np


ARTIFACT_DIR = Path("./artifacts")
FAISS_INDEX_PATH = ARTIFACT_DIR / "faiss.index"
DOCSTORE_PATH = ARTIFACT_DIR / "docstore.pkl"
METADATA_PATH = ARTIFACT_DIR / "metadata.json"


def build_index(embedded_documents):
    if not embedded_documents:
        raise ValueError("No embedded documents provided.")

    embeddings = np.vstack([record["embedding"] for record in embedded_documents]).astype("float32")
    embedding_dim = embeddings.shape[1]

    index = faiss.IndexFlatIP(embedding_dim)
    index.add(embeddings)
    docstore = [record["document"] for record in embedded_documents]

    metadata = {"embedding_dimension": embedding_dim, "vector_count": len(docstore)}

    return index, docstore, metadata


def save_index(index, docstore, metadata):
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

    faiss.write_index(index, str(FAISS_INDEX_PATH))

    with open(DOCSTORE_PATH, "wb") as f:
        pickle.dump(docstore, f)

    with open(METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=4)

    print(
        f"Saved index artifacts to "
        f"{ARTIFACT_DIR.resolve()}"
    )


def load_index():
    index = faiss.read_index(str(FAISS_INDEX_PATH))

    with open(DOCSTORE_PATH, "rb") as f:
        docstore = pickle.load(f)

    with open(METADATA_PATH, "r", encoding="utf-8") as f:
        metadata = json.load(f)

    if index.ntotal != len(docstore):
        raise ValueError(
            "FAISS/docstore mismatch. "
            f"Index={index.ntotal}, "
            f"Docstore={len(docstore)}"
        )

    if index.ntotal != metadata["vector_count"]:
        raise ValueError(
            "FAISS/metadata mismatch. "
            f"Index={index.ntotal}, "
            f"Metadata={metadata['vector_count']}"
        )

    print(f"Loaded {index.ntotal} vectors.")

    return index, docstore, metadata


if __name__ == "__main__":
    from ingestion.parser import parse_pdf
    from ingestion.chunker import chunk_blocks
    from ingestion.embedder import (load_model, embed_documents)

    pdf_path = "data/national-capitals.pdf"
    parsed_blocks = parse_pdf(pdf_path)
    documents = chunk_blocks(parsed_blocks)
    model = load_model()

    embedded_documents = embed_documents(model=model, documents=documents)
    index, docstore, metadata = build_index(embedded_documents)

    save_index(index, docstore, metadata)
    loaded_index, loaded_docstore, loaded_metadata = (load_index())

    print("\nIndex Summary")
    print("-" * 80)
    print(f"Vectors     : {loaded_index.ntotal}")
    print(f"Documents   : {len(loaded_docstore)}")
    print(
        f"Dimensions  : "
        f"{loaded_metadata['embedding_dimension']}"
    )

    print("\nFirst Document")
    print("-" * 80)
    print(loaded_docstore[0].metadata)