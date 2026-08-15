import boto3
import json
import base64

s3 = boto3.client("s3")

BUCKET = "serverless-rag-ingestion"


def lambda_handler(event, context):
    filename = event.get("headers", {}).get("filename", "uploaded.pdf")

    if event.get("isBase64Encoded", False):
        file_content = base64.b64decode(event["body"])
    else:
        file_content = event["body"].encode()

    s3.put_object(Bucket=BUCKET, Key=f"data/{filename}", Body=file_content)

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Upload successful",
            "filename": filename,
            "s3_key": f"data/{filename}"
        })
    }
