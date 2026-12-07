import fitz
import pytest
from modules.pdf_processor import (
    validate_pdf,
    extract_pdf_text,
    get_document_info,
    get_full_text,
)


def create_test_pdf():
    document = fitz.open()
    page = document.new_page()
    page.insert_text((72, 72), "PaperPilot is an AI research assistant.")
    pdf_bytes = document.tobytes()
    document.close()
    return pdf_bytes


def test_valid_pdf():
    pdf_bytes = create_test_pdf()
    assert validate_pdf(pdf_bytes) is True


def test_empty_pdf():
    with pytest.raises(ValueError):
        validate_pdf(b"")


def test_invalid_pdf():
    with pytest.raises(ValueError):
        validate_pdf(b"This is not a PDF")


def test_extract_pdf_text():
    pdf_bytes = create_test_pdf()
    pages = extract_pdf_text(pdf_bytes)
    assert len(pages) == 1
    assert pages[0]["page_number"] == 1
    assert "PaperPilot" in pages[0]["text"]


def test_document_info():
    pdf_bytes = create_test_pdf()
    pages = extract_pdf_text(pdf_bytes)
    info = get_document_info(pages)
    assert info["total_pages"] == 1
    assert info["extracted_pages"] == 1
    assert info["total_words"] > 0


def test_full_text():
    pdf_bytes = create_test_pdf()
    pages = extract_pdf_text(pdf_bytes)
    full_text = get_full_text(pages)
    assert "PaperPilot" in full_text
    assert "Page 1" in full_text