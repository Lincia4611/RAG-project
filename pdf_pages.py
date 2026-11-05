from pathlib import Path
from pypdf import PdfReader


def load_pdf_pages(pdf_path):
    reader = PdfReader(pdf_path)
    pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if text.strip():
            pages.append({
                "text": text,
                "page": page_number,
                "source": Path(pdf_path).name,
            })

    return pages


if __name__ == "__main__":
    # 从当前脚本所在文件夹寻找论文
    pdf_path = (
        Path(__file__).resolve().parent
        / "NIPS-2017-attention-is-all-you-need-Paper.pdf"
    )

    pages = load_pdf_pages(pdf_path)

    print("成功提取文字的页数：", len(pages))

    if pages:
        print("第一条记录的 PDF 页码：", pages[0]["page"])
        print("文字预览：\n", pages[0]["text"][:300])