def build_context(results):

    chunks = []

    for result in results:

        document = result["document"]

        source = document.metadata.get(
            "source",
            "unknown"
        )

        page = document.metadata.get(
            "page",
            "unknown"
        )

        chunks.append(
            f"""
Source: {source}
Page: {page}

{document.page_content}
"""
        )

    return "\n\n".join(chunks)


def generate_answer(client, query, retrieved_documents):
    context = build_context(retrieved_documents)
    prompt = f"""
    Enter thinking mode. You are a helpful assistant.

    Answer ONLY using the provided context.

    If the answer cannot be found in the context,
    say so explicitly.

    Context:
    {context}

    Question:
    {query}
    """

    response = client.messages.create(model="claude-sonnet-5",
        max_tokens=1000, messages=[{"role": "user", "content": prompt}])

    return response.content
