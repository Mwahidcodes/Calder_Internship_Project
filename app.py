import streamlit as st
from pypdf import PdfReader
import re


def extract_text_from_pdf(uploaded_file):
    text = ""

    try:
        pdf_reader = PdfReader(uploaded_file)

        for page_num, page in enumerate(pdf_reader.pages, start=1):
            page_text = page.extract_text()

            if page_text:
                text += f"\n\n--- Page {page_num} ---\n"
                text += page_text

    except Exception as e:
        st.error(f"Error while reading PDF: {e}")

    return text


def clean_text(text):
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def split_text_into_chunks(text):
    """
    Split text into smaller meaningful excerpts.
    """
    text = text.replace("●", "\n●")
    text = re.sub(r"(\d+\.\s)", r"\n\1", text)
    text = re.sub(r"(Objective:)", r"\n\1", text)
    text = re.sub(r"(Description:)", r"\n\1", text)
    text = re.sub(r"(Requirements:)", r"\n\1", text)
    text = re.sub(r"(Mission:)", r"\n\1", text)
    text = re.sub(r"(Vision:)", r"\n\1", text)

    parts = re.split(r"\n+", text)

    chunks = []

    for part in parts:
        part = part.strip()

        if len(part) > 40:
            chunks.append(part)

    return chunks


def get_keywords(query):
    stop_words = {
        "what", "is", "are", "the", "a", "an", "of", "to", "in",
        "and", "for", "on", "with", "by", "about", "how", "why",
        "define", "explain", "tell", "me", "this", "that",
        "please", "can", "you"
    }

    words = re.findall(r"\b[a-zA-Z0-9]+\b", query.lower())
    keywords = [word for word in words if word not in stop_words and len(word) > 2]

    return keywords


def keyword_search(query, chunks):
    keywords = get_keywords(query)

    if not keywords:
        keywords = query.lower().split()

    results = []

    for chunk in chunks:
        chunk_lower = chunk.lower()
        score = 0

        for keyword in keywords:
            if keyword in chunk_lower:
                score += chunk_lower.count(keyword)

        if score > 0:
            results.append((score, chunk))

    results.sort(key=lambda x: x[0], reverse=True)

    return results, keywords


def highlight_keywords(text, keywords):
    for word in keywords:
        pattern = re.compile(re.escape(word), re.IGNORECASE)
        text = pattern.sub(f"**{word}**", text)

    return text


st.set_page_config(
    page_title="Document Question Answering System",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Document Question Answering System")
st.write("Upload a PDF document and ask questions based on its content.")

uploaded_file = st.file_uploader("Upload your PDF document", type=["pdf"])

if uploaded_file is not None:
    st.success("PDF uploaded successfully!")

    extracted_text = extract_text_from_pdf(uploaded_file)

    word_count = len(extracted_text.split())
    st.info(f"Extracted words from PDF: {word_count}")

    if word_count == 0:
        st.warning(
            "No readable text found. This PDF may be scanned/image-based. "
            "For scanned PDFs, OCR is required."
        )
    else:
        chunks = split_text_into_chunks(extracted_text)

        with st.expander("View Extracted Text"):
            st.text_area("Extracted Text", extracted_text, height=400)

        st.subheader("Ask a Question")
        user_query = st.text_input("Enter your question or keyword:")

        if user_query:
            search_results, keywords = keyword_search(user_query, chunks)

            st.write("Searched keywords:", ", ".join(keywords))

            st.subheader("Relevant Answers")

            if search_results:
                for index, (score, chunk) in enumerate(search_results[:5], start=1):
                    st.markdown(f"### Result {index}")
                    st.markdown(f"**Relevance Score:** {score}")

                    short_chunk = chunk[:700]

                    if len(chunk) > 700:
                        short_chunk += "..."

                    st.markdown(highlight_keywords(short_chunk, keywords))
                    st.divider()
            else:
                st.info("No relevant information found in the document.")
else:
    st.info("Please upload a PDF file to begin.")