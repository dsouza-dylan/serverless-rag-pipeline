import boto3
import urllib.parse
from parser import parse_pdf
import json
from chunker import chunk_blocks
import pickle

s3 = boto3.client("s3")
lambda_client = boto3.client("lambda")

def lambda_handler(event, context):
    bucket = event["Records"][0]["s3"]["bucket"]["name"]
    key = urllib.parse.unquote_plus(event["Records"][0]["s3"]["object"]["key"])

    print(f"Bucket: {bucket}")
    print(f"Key: {key}")

    pdf_key = key
    print(f"Processing: {pdf_key}")

    response = s3.get_object(Bucket=bucket, Key=pdf_key)
    pdf_bytes = response["Body"].read()
    local_file = "/tmp/document.pdf"
    with open(local_file, "wb") as f:
        f.write(pdf_bytes)

    blocks = parse_pdf(local_file)
    print(f"{pdf_key} -> {len(blocks)} blocks")

    chunks = chunk_blocks(blocks)
    print(f"{pdf_key} -> {len(chunks)} chunks")

    for chunk in chunks:
        chunk.metadata["source"] = pdf_key

    with open("/tmp/chunks.pkl", "wb") as f:
        pickle.dump(chunks, f)

    print(f"Saved {len(chunks)} chunks.")

    document_name = (pdf_key.split("/")[-1].replace(".pdf", ""))

    s3.upload_file("/tmp/chunks.pkl", bucket, f"artifacts/{document_name}/chunks.pkl")
    print("chunks.pkl uploaded.")

    lambda_client.invoke(FunctionName="indexingPipeline", InvocationType="Event", Payload=json.dumps({"bucket": bucket, "document": document_name}))

    print("indexingPipeline invoked.")
    return {
        "statusCode": 200,
        "document": document_name,
        "chunks": len(chunks)
    }
