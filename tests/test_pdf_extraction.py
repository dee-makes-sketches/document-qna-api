import pymupdf
import pytest
from app.services.pdf_extraction import extract_pdf_text

@pytest.mark.asyncio
async def test_extract_pdf_text(tmp_path):
    pdf_path = tmp_path / "sample.pdf"

    # Create a PDF with two pages
    with pymupdf.open() as doc:
        page1 = doc.new_page()
        page1.insert_text((50, 50), "Hello from page one")

        page2 = doc.new_page()
        page2.insert_text((50, 50), "Hello from page two")

        doc.save(pdf_path)

    result = await extract_pdf_text(str(pdf_path))

    assert len(result) == 2
    assert result[0]["page_number"] == 1
    assert "Hello from page one" in result[0]["text"]
    assert result[1]["page_number"] == 2
    assert "Hello from page two" in result[1]["text"]