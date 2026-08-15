import boto3
import json

s3 = boto3.resource("s3")
BUCKET = "serverless-rag-ingestion"


def list_corpus():
    bucket = s3.Bucket(BUCKET)
    documents = []

    for obj in bucket.objects.filter(Prefix="data/"):
        if obj.key.endswith(".pdf"):
            documents.append(obj.key.replace("data/", ""))

    return {
        "statusCode": 200,
        "body": json.dumps({
            "documents": sorted(documents)
        })
    }


def clear_corpus():
    bucket = s3.Bucket(BUCKET)
    deleted = 0
    for obj in bucket.objects.filter(Prefix="data/"):
        print(f"Deleting {obj.key}")
        obj.delete()
        deleted += 1

    for obj in bucket.objects.filter(Prefix="artifacts/"):
        print(f"Deleting {obj.key}")
        obj.delete()
        deleted += 1

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Corpus cleared",
            "deleted_files": deleted
        })
    }


def lambda_handler(event, context):

    method = (
        event.get("requestContext", {})
        .get("http", {})
        .get("method")
    )

    if method == "GET":
        return list_corpus()

    if method == "POST":
        return clear_corpus()

    return {
        "statusCode": 400,
        "body": json.dumps({
            "message": "Unsupported method"
        })
    }
