from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

CHUNK_SIZE = 800
CHUNK_OVERLAP = 100

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
)


def build_metadata(block, block_idx, chunk_idx, content_type):
    return {
        "chunk_id": (
            f"{block['source']}:"
            f"p{block['page']}:"
            f"b{block_idx}:"
            f"c{chunk_idx}"
        ),
        "source": block["source"],
        "page": block["page"],
        "content_type": content_type,
        "parent_block_idx": block_idx,
        "chunk_index": chunk_idx,
    }


def chunk_paragraph(block, block_idx):
    chunks = text_splitter.split_text(block["content"])

    return [
        Document(
            page_content=chunk,
            metadata=build_metadata(
                block=block,
                block_idx=block_idx,
                chunk_idx=chunk_idx,
                content_type="paragraph",
            ),
        )
        for chunk_idx, chunk in enumerate(chunks)
    ]


def split_table_rows(rows):
    if not rows:
        return []

    header = rows[0]
    separator = ["---"] * len(header)
    header_md = (
        "| " + " | ".join(header) + " |\n"
        "| " + " | ".join(separator) + " |"
    )

    data_rows = rows[1:]
    chunks = []
    current_chunk = header_md

    for row in data_rows:

        row = row + [""] * (len(header) - len(row))
        row = row[: len(header)]
        row_md = "| " + " | ".join(row) + " |"

        candidate = current_chunk + "\n" + row_md
        if len(candidate) <= CHUNK_SIZE:
            current_chunk = candidate
        
        else:
            chunks.append(current_chunk)
            current_chunk = header_md + "\n" + row_md

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def chunk_table(block, block_idx):
    rows = block.get("rows", [])
    markdown = block["content"]
    if len(markdown) <= CHUNK_SIZE:

        return [
            Document(
                page_content=markdown,
                metadata=build_metadata(
                    block=block,
                    block_idx=block_idx,
                    chunk_idx=0,
                    content_type="table",
                ),
            )
        ]

    table_chunks = split_table_rows(rows)

    return [
        Document(
            page_content=chunk,
            metadata=build_metadata(
                block=block,
                block_idx=block_idx,
                chunk_idx=chunk_idx,
                content_type="table",
            ),
        )
        for chunk_idx, chunk in enumerate(table_chunks)
    ]


def chunk_blocks(parsed_blocks):
    chunks = []
    for block_idx, block in enumerate(parsed_blocks):
        block_type = block["type"]
        if block_type == "paragraph":
            chunks.extend(
                chunk_paragraph(block, block_idx)
            )

        elif block_type == "table":
            chunks.extend(
                chunk_table(block, block_idx)
            )

    return chunks


if __name__ == "__main__":
    from ingestion.parser import parse_pdf

    pdf_path = "data/national-capitals.pdf"
    parsed_blocks = parse_pdf(pdf_path)
    chunks = chunk_blocks(parsed_blocks)

    print(f"\nGenerated {len(chunks)} chunks\n")
    for chunk in chunks[:100]:
        print("\n" + "=" * 100)
        print(chunk.metadata)
        print("-" * 100)
        print(chunk.page_content)