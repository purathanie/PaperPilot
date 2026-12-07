import fitz


def validate_pdf(pdf_bytes):
    """
    Validate whether the uploaded bytes represent
    a readable PDF document.
    """
    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    try:
        document = fitz.open(stream=pdf_bytes, filetype="pdf")

        if not document.is_pdf:
            raise ValueError("The uploaded file is not a PDF.")

        if document.needs_pass:
            raise ValueError("Password-protected PDFs are not supported.")

        if document.page_count == 0:
            raise ValueError("The PDF contains no pages.")

        document.close()
        return True

    except ValueError:
        raise
    except Exception as error:
        raise ValueError(f"Unable to read this PDF: {error}") from error


def extract_pdf_text(pdf_bytes):
    """
    Extract text from every page of a PDF.
    Returns a list of dictionaries containing
    page numbers and extracted text.
    """
    validate_pdf(pdf_bytes)

    pages = []
    document = fitz.open(stream=pdf_bytes, filetype="pdf")

    try:
        for page_number, page in enumerate(document, start=1):
            extracted_text = page.get_text("text").strip()
            pages.append(
                {
                    "page_number": page_number,
                    "text": extracted_text,
                }
            )
    finally:
        document.close()

    return pages


def get_document_info(pages):
    """
    Calculate basic document statistics.
    """
    total_pages = len(pages)
    extracted_pages = sum(1 for page in pages if page["text"].strip())
    total_words = sum(len(page["text"].split()) for page in pages)

    return {
        "total_pages": total_pages,
        "extracted_pages": extracted_pages,
        "total_words": total_words,
        "empty_pages": total_pages - extracted_pages,
    }


def get_full_text(pages):
    """
    Combine extracted text while preserving page boundaries.
    """
    return "\n\n".join(
        f"--- Page {page['page_number']} ---\n{page['text']}"
        for page in pages
        if page["text"].strip()
    )