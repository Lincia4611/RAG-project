from pathlib import Path
from pdf_pages import load_pdf_pages


def split_pages(pages, chunk_size=1000, overlap=200):
    if not 0 <= overlap < chunk_size:
        raise ValueError("overlap 必须大于等于 0，且小于 chunk_size")

    chunks = []

    for page in pages:
        text = page["text"]
        start = 0

        while start < len(text):
            end = start + chunk_size

            chunks.append({
                "text": text[start:end],
                "page": page["page"],
                "source": page["source"],
            })

            if end >= len(text):
                break

            start = end - overlap

    return chunks


if __name__ == "__main__":
    pdf_path = (
        Path(__file__).resolve().parent
        / "NIPS-2017-attention-is-all-you-need-Paper.pdf"
    )

    pages = load_pdf_pages(pdf_path)
    chunks = split_pages(pages)

    print("段落总数：", len(chunks))
    print("第一段所在 PDF 页码：", chunks[0]["page"])
    print("第一段字符数：", len(chunks[0]["text"]))
    print("第一段预览：\n", chunks[0]["text"][:200])