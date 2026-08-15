# 🔍 Serverless RAG Pipeline

A serverless document question-answering system built on AWS. Upload PDFs through a Streamlit frontend, ask questions in natural language, and get answers grounded in the source document — powered by Claude Sonnet.

## ✨ Features

- PDF upload and parsing with table-aware extraction (paragraphs and tables handled separately)
- Semantic chunking with LangChain (800-char chunks, 100-char overlap)
- FAISS vector index per document stored in S3
- Lambda-parallelized ingestion — parse, chunk, embed, and index each PDF independently
- Claude Sonnet generation with source citations and page references

## 📊 Data Flow

- **Upload** — PDF binary posted to API Gateway, written to S3
- **Ingestion** — S3 event triggers parsing and chunking, artifacts saved back to S3
- **Indexing** — Embeddings generated and FAISS index built per document
- **Query** — Artifacts fetched from S3 at query time, top-k chunks retrieved and passed to Claude

## 🛠️ Built with

- **Ingestion** — AWS Lambda, PyMuPDF, LangChain
- **Embeddings** — SentenceTransformers (`all-MiniLM-L6-v2`) / AWS Bedrock (Titan) in cloud
- **Vector search** — FAISS (IndexFlatIP)
- **Generation** — Anthropic Claude Sonnet
- **Storage** — AWS S3
- **Frontend** — Streamlit
- **Deployment** — AWS API Gateway, CodePipeline, EC2

## 🏗️ Architecture

```
Upload flow:
  Streamlit → API Gateway → upload_lambda → S3
                                             │
                                    S3 event trigger
                                             │
                                     ingestion_lambda
                                    (parse → chunk → S3)
                                             │
                                    indexing_lambda
                                    (embed → FAISS → S3)

Query flow:
  Streamlit → API Gateway → generation_lambda
                                  │
                             S3 (fetch artifacts)
                                  │
                            FAISS retrieval
                                  │
                            Claude Sonnet
```

## 🚀 Running locally

```bash
pip install -r requirements.txt
```

Download the embedding model:

```python
from sentence_transformers import SentenceTransformer
SentenceTransformer("all-MiniLM-L6-v2").save("./models/all-MiniLM-L6-v2")
```

Set your API key:

```bash
export ANTHROPIC_API_KEY=your_key_here
```

Run any stage of the pipeline independently:

```bash
python -m ingestion.parser
python -m ingestion.indexer
python -m retrieval.retriever
python -m generation.rag
```

Run the frontend:

```bash
streamlit run app.py
```

## ☁️ Deployment

Five Lambda functions sit behind API Gateway — upload, ingestion, indexing, generation, and corpus management. Ingestion and indexing are event-driven: uploading a PDF to S3 automatically triggers the full parse → chunk → embed → index pipeline with no manual intervention. The Streamlit frontend was hosted on EC2, deployed via AWS CodePipeline.

## 🧑‍💻 Author

Built by Dylan Dsouza.
