from ingestion.embedder import (load_model, embed_query)
from ingestion.indexer import load_index


DEFAULT_K = 5


def retrieve(query, k=DEFAULT_K,):
    model = load_model()
    index, docstore, _ = load_index()
    query_embedding = embed_query(model, query).reshape(1, -1)
    scores, indices = index.search(query_embedding, k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue

        results.append({
                "document": docstore[idx],
                "score": float(score)
        })

    return results


if __name__ == "__main__":
    query = "Where is Georgia?"
    results = retrieve(query=query, k=5)

    print("\nTop Results\n")
    for rank, result in enumerate(results, start=1):
        document = result["document"]
        score = result["score"]

        print("=" * 100)
        print(f"Rank #{rank}")

        print(f"Score: {score:.4f}")

        print(
            f"Chunk ID: "
            f"{document.metadata['chunk_id']}"
        )

        print(
            f"Page: "
            f"{document.metadata['page']}"
        )

        print(
            f"Content Type: "
            f"{document.metadata['content_type']}"
        )
        print("-" * 100)
        print(document.page_content[:1000])