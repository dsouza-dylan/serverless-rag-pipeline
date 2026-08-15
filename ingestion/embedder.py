from sentence_transformers import SentenceTransformer

MODEL_PATH = "./models/all-MiniLM-L6-v2"
BATCH_SIZE = 32


def load_model(model_path=MODEL_PATH):
    return SentenceTransformer(model_path, local_files_only=True)


def embed_documents(model, documents, batch_size=BATCH_SIZE):
    if not documents:
        return []

    texts = [doc.page_content for doc in documents]
    embeddings = model.encode(
        texts,
        batch_size=batch_size,
        normalize_embeddings=True,
        show_progress_bar=True,
        convert_to_numpy=True,
    )

    return [
        {
            "document": document,
            "embedding": embedding,
        }
        for document, embedding in zip(
            documents,
            embeddings,
        )
    ]


def embed_query(model, query):
    return model.encode(
        query,
        normalize_embeddings=True,
        convert_to_numpy=True,
    )


if __name__ == "__main__":
    from ingestion.parser import parse_pdf
    from ingestion.chunker import chunk_blocks

    pdf_path = "data/resume.pdf"
    parsed_blocks = parse_pdf(pdf_path)
    documents = chunk_blocks(parsed_blocks)

    print(f"\nLoaded {len(documents)} document chunks\n")
    print(f"Loading model from: {MODEL_PATH}")

    model = load_model()
    embedded_documents = embed_documents(model=model, documents=documents)

    print(f"\nGenerated {len(embedded_documents)} embeddings\n")

    first_record = embedded_documents[0]

    print("=" * 100)
    print("METADATA")
    print("=" * 100)
    print(first_record["document"].metadata)

    print("\n" + "=" * 100)
    print("CONTENT")
    print("=" * 100)
    print(first_record["document"].page_content[:500])

    print("\n" + "=" * 100)
    print("EMBEDDING INFO")
    print("=" * 100)
    print(
        f"Embedding dimension: "
        f"{len(first_record['embedding'])}"
    )

    query_embedding = embed_query(model, "What is Dylan's experience?")

    print(
        f"\nQuery embedding dimension: "
        f"{len(query_embedding)}"
    )