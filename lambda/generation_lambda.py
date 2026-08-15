import json
import boto3

from pathlib import Path

from generator import generate_answer
from retriever import retrieve


s3 = boto3.client("s3")
BUCKET = "serverless-rag-ingestion"
Path("/tmp/artifacts").mkdir(parents=True, exist_ok=True)


def lambda_handler(event, context):
    if "body" in event:
        body = json.loads(event["body"])
        query = body["query"]
        document = body["document"]
    else:
        query = event["query"]
        document = event["document"]

    print(
        f"Downloading artifacts for document: "
        f"{document}"
    )

    s3.download_file(BUCKET, f"artifacts/{document}/faiss.index", "/tmp/artifacts/faiss.index")
    s3.download_file(BUCKET, f"artifacts/{document}/docstore.pkl", "/tmp/artifacts/docstore.pkl")
    s3.download_file(BUCKET, f"artifacts/{document}/metadata.json", "/tmp/artifacts/metadata.json")
    print("Artifacts downloaded.")

    results = retrieve(query=query, k=15)
    answer = generate_answer(query=query, retrieved_documents=results)

    return {
        "statusCode": 200,
        "body": json.dumps({
            "document": document,
            "answer": answer,
            "sources": results
        })
    }
