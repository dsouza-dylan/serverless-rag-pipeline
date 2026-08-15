import boto3
import pickle

from embedder import load_model, embed_documents
from indexer import build_index, save_index


s3 = boto3.client("s3")

def lambda_handler(event, context):
    bucket = event["bucket"]
    document = event["document"]

    print(f"Bucket: {bucket}")
    print(f"Document: {document}")

    s3.download_file(bucket, f"artifacts/{document}/chunks.pkl", "/tmp/chunks.pkl")
    print("chunks.pkl downloaded.")

    with open("/tmp/chunks.pkl", "rb") as f:
        documents = pickle.load(f)

    print(f"Loaded {len(documents)} chunks.")

    model = load_model()
    embedded_documents = embed_documents(model=model, documents=documents)
    print(f"Embedded {len(embedded_documents)} chunks.")

    index, docstore, metadata = (build_index(embedded_documents))
    print(f"FAISS vectors: {index.ntotal}")

    save_index(index, docstore, metadata)
    print("Artifacts saved locally.")

    s3.upload_file("/tmp/artifacts/faiss.index", bucket, f"artifacts/{document}/faiss.index")
    s3.upload_file("/tmp/artifacts/docstore.pkl", bucket, f"artifacts/{document}/docstore.pkl")
    s3.upload_file("/tmp/artifacts/metadata.json", bucket, f"artifacts/{document}/metadata.json")
    print("Artifacts uploaded.")

    return {
        "statusCode": 200,
        "document": document,
        "chunks": len(documents),
        "vectors": index.ntotal
    }
