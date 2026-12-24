import pymupdf

#extract_pdf_text() extracts text page by page.
def extract_pdf_text(file_path):
    extracted_pages = []

    with pymupdf.open(file_path) as doc:
        for page_number, page in enumerate(doc, start=1):
            text = page.get_text()

            extracted_pages.append(
                {
                    "page_number" : page_number,
                    "text" : text
                }
            )
    return extracted_pages

    