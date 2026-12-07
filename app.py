import streamlit as st
from modules.pdf_processor import (
    extract_pdf_text,
    get_document_info,
    get_full_text,
)

# ----------------------------------
# PAGE CONFIGURATION
# ----------------------------------
st.set_page_config(
    page_title="PaperPilot",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ----------------------------------
# SESSION STATE
# ----------------------------------
if "pages" not in st.session_state:
    st.session_state.pages = None

if "document_info" not in st.session_state:
    st.session_state.document_info = None

if "filename" not in st.session_state:
    st.session_state.filename = None

# ----------------------------------
# SIDEBAR
# ----------------------------------
with st.sidebar:
    st.title("📚 PaperPilot")
    st.caption("AI Research Assistant")
    st.divider()
    st.markdown("### Navigation")
    st.radio(
        "Choose a section",
        [
            "Home",
            "Analyse Paper",
            "Ask PaperPilot",
            "Compare Papers",
            "History & Reports",
        ],
        index=1,
        disabled=True,
    )
    st.divider()
    st.caption("Version 1.0 | Day 1 Development")

# ----------------------------------
# HEADER
# ----------------------------------
st.title("📚 PaperPilot")
st.subheader("AI-Powered Research Paper Analysis Assistant")
st.write(
    "Upload academic research papers, "
    "extract their content and prepare them "
    "for intelligent AI-powered analysis."
)
st.divider()

# ----------------------------------
# PDF UPLOAD
# ----------------------------------
st.header("Upload Your Research Paper")
uploaded_file = st.file_uploader(
    "Choose an academic research paper",
    type=["pdf"],
    help="Upload a PDF file containing your research paper.",
)

if uploaded_file is not None:
    pdf_bytes = uploaded_file.getvalue()
    try:
        # Extract PDF text
        pages = extract_pdf_text(pdf_bytes)

        # Calculate document statistics
        info = get_document_info(pages)

        # Save results in session state
        st.session_state.pages = pages
        st.session_state.document_info = info
        st.session_state.filename = uploaded_file.name

        st.success("Research paper uploaded and processed successfully!")

        # ----------------------------------
        # DOCUMENT INFORMATION
        # ----------------------------------
        st.header("Document Overview")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Pages", info["total_pages"])
        col2.metric("Pages with Text", info["extracted_pages"])
        col3.metric("Total Words", f"{info['total_words']:,}")
        col4.metric("Empty Pages", info["empty_pages"])
        st.caption(f"File: {uploaded_file.name}")

        # ----------------------------------
        # TEXT EXTRACTION STATUS
        # ----------------------------------
        if info["extracted_pages"] == 0:
            st.warning(
                "No selectable text was extracted. "
                "This document may be scanned. "
                "OCR support will be considered in a future version."
            )
        elif info["empty_pages"] > 0:
            st.warning(
                "Some pages contain no extractable text. "
                "The document may contain scanned pages or images."
            )
        else:
            st.success("Text extraction completed for all pages.")

        # ----------------------------------
        # TEXT PREVIEW
        # ----------------------------------
        st.header("Extracted Text Preview")
        preview_pages = st.session_state.pages
        for page in preview_pages[:3]:
            with st.expander(f"Page {page['page_number']}"):
                if page["text"]:
                    st.text_area(
                        "Extracted content",
                        value=page["text"][:3000],
                        height=200,
                        disabled=True,
                        key=f"page_{page['page_number']}",
                    )
                else:
                    st.info("No extractable text on this page.")

        # ----------------------------------
        # DOWNLOAD EXTRACTED TEXT
        # ----------------------------------
        full_text = get_full_text(pages)
        st.download_button(
            label="Download Extracted Text",
            data=full_text,
            file_name="paperpilot_extracted_text.txt",
            mime="text/plain",
        )

    except Exception as error:
        st.error(f"PDF processing failed: {error}")

else:
    st.info("Upload a PDF document to begin.")

# ----------------------------------
# FOOTER
# ----------------------------------
st.divider()
st.caption("PaperPilot | Built with Python, Streamlit and PyMuPDF")