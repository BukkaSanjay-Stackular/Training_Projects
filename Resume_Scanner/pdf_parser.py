import io

import pdfplumber


def extract_text_from_pdf(uploaded_file) -> str:
    """Extract all text from a Streamlit uploaded PDF file object."""
    text_parts = []
    pdf_bytes = uploaded_file.getvalue()
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if not text:
                words = page.extract_words(
                    x_tolerance=2,
                    y_tolerance=2,
                    keep_blank_chars=False,
                    use_text_flow=True,
                )
                if words:
                    text = " ".join(word["text"] for word in words if word.get("text"))
            if text:
                text_parts.append(text)
    return "\n".join(text_parts).strip()
