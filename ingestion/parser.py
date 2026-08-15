import fitz


def is_inside_bbox(block_bbox, table_bbox):
    bx0, by0, bx1, by1 = block_bbox
    tx0, ty0, tx1, ty1 = table_bbox

    return bx0 >= tx0 and by0 >= ty0 and bx1 <= tx1 and by1 <= ty1


def normalize_text(text):
    return " ".join(str(text).split())


def normalize_table(rows):
    normalized = []
    for row in rows:
        normalized.append([normalize_text(cell or "") for cell in row])

    return normalized


def rows_to_markdown(rows):
    if not rows:
        return ""

    header = rows[0]
    markdown = ["| " + " | ".join(header) + " |",
                "| " + " | ".join(["---"] * len(header)) + " |"]

    for row in rows[1:]:
        if len(row) < len(header):
            row += [""] * (len(header) - len(row))
        markdown.append("| " + " | ".join(row[: len(header)]) + " |")

    return "\n".join(markdown)


def parse_pdf(pdf_path):
    doc = fitz.open(pdf_path)
    parsed = []
    try:
        for page_num, page in enumerate(doc, start=1):
            page_blocks = []
            table_regions = []
            table_finder = page.find_tables()

            for table_idx, table in enumerate(table_finder.tables):
                table_regions.append(table.bbox)
                rows = normalize_table(table.extract())

                if not any(any(cell.strip() for cell in row) for row in rows):
                    continue

                page_blocks.append({
                    "source": pdf_path,
                    "page": page_num,
                    "type": "table",
                    "table_id": table_idx,
                    "bbox": table.bbox,
                    "rows": rows,
                    "content": rows_to_markdown(rows)
                })

            for block in page.get_text("blocks"):
                x0, y0, x1, y1, text, *_ = block
                text = normalize_text(text)
                if not text:
                    continue

                block_bbox = (x0, y0, x1, y1)
                inside_table = any(
                    is_inside_bbox(block_bbox, table_bbox)
                    for table_bbox in table_regions
                )

                if inside_table:
                    continue

                page_blocks.append({
                    "source": pdf_path,
                    "page": page_num,
                    "type": "paragraph",
                    "bbox": block_bbox,
                    "content": text
                })

            page_blocks.sort(key=lambda x: x["bbox"][1])
            parsed.extend(page_blocks)

        return parsed

    finally:
        doc.close()


if __name__ == "__main__":
    pdf_path = "data/national-capitals.pdf"
    blocks = parse_pdf(pdf_path)
    for block in blocks:
        print("\n" + "=" * 100)
        print(
            f"PAGE {block['page']} | "
            f"{block['type'].upper()}"
        )
        print("=" * 100)
        print(block["content"])