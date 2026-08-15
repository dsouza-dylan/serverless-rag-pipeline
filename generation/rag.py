import os

from anthropic import Anthropic

from retrieval.retriever import retrieve
from generation.generator import generate_answer


def main():

    client = Anthropic(
        api_key=os.environ["ANTHROPIC_API_KEY"]
    )

    query = "What is the difference between the populations of the countries containing Lisbon and Warsaw?"

    results = retrieve(
        query=query,
        k=5
    )

    answer = generate_answer(
        client=client,
        query=query,
        retrieved_documents=results
    )

    print("\nANSWER\n")
    print(answer)


if __name__ == "__main__":
    main()
