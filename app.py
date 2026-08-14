import os

import streamlit as st
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from PyPDF2 import PdfReader


VECTOR_STORE_PATH = "faiss_index"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
GROQ_MODEL = "openai/gpt-oss-20b"

load_dotenv(override=True)


def get_groq_api_key():
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if len(api_key) >= 2 and api_key[0] == api_key[-1] and api_key[0] in ("'", '"'):
        api_key = api_key[1:-1].strip()
    if api_key:
        os.environ["GROQ_API_KEY"] = api_key
    return api_key


def ensure_groq_api_key():
    api_key = get_groq_api_key()
    if not api_key:
        st.error("Missing GROQ_API_KEY in .env. Add a Groq API key, then rerun the app.")
        st.stop()
    if not api_key.startswith("gsk_"):
        st.error("The GROQ_API_KEY in .env does not look valid. Groq API keys start with gsk_.")
        st.stop()
    return api_key


def show_groq_api_error(error):
    message = str(error).lower()
    if "api key" in message or "authentication" in message or "unauthorized" in message:
        st.error("Groq rejected your GROQ_API_KEY. Replace it in .env with an active key, then rerun the app.")
    else:
        st.error(f"Groq request failed: {error}")
    st.stop()


@st.cache_resource
def get_embeddings():
    return HuggingFaceEmbeddings(model_name=EMBEDDING_MODEL)


def get_pdf_text(pdf_docs):
    text = ""
    for pdf in pdf_docs:
        pdf_reader = PdfReader(pdf)
        for page in pdf_reader.pages:
            text += page.extract_text() or ""
    return text


def get_text_chunks(text):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=10000, chunk_overlap=1000)
    return text_splitter.split_text(text)


def get_vector_store(text_chunks):
    vector_store = FAISS.from_texts(text_chunks, embedding=get_embeddings())
    vector_store.save_local(VECTOR_STORE_PATH)


def get_conversational_model():
    return ChatGroq(
        model=GROQ_MODEL,
        temperature=0.3,
        api_key=get_groq_api_key(),
    )


def user_input(user_question):
    try:
        vector_store = FAISS.load_local(
            VECTOR_STORE_PATH,
            get_embeddings(),
            allow_dangerous_deserialization=True,
        )
    except (FileNotFoundError, RuntimeError):
        st.warning("Upload and process at least one PDF before asking a question.")
        return

    docs = vector_store.similarity_search(user_question)
    context = "\n\n".join(doc.page_content for doc in docs)
    prompt = f"""
Answer the question using only the PDF context below. If the answer is not in the context, say so.

Context:
{context}

Question:
{user_question}

Answer:
"""

    try:
        response = get_conversational_model().invoke(prompt)
    except Exception as error:
        show_groq_api_error(error)

    st.write("Reply:", response.content)


def main():
    st.set_page_config(page_title="Chat PDF")
    ensure_groq_api_key()
    st.header("Chat with PDF using Groq")

    user_question = st.text_input("Ask a question about your PDF files")
    if user_question:
        user_input(user_question)

    with st.sidebar:
        st.title("Menu")
        pdf_docs = st.file_uploader(
            "Upload PDF files",
            accept_multiple_files=True,
            type=["pdf"],
        )
        if st.button("Submit & Process"):
            if not pdf_docs:
                st.warning("Select at least one PDF first.")
            else:
                with st.spinner("Processing PDFs..."):
                    raw_text = get_pdf_text(pdf_docs)
                    if not raw_text.strip():
                        st.warning("No readable text was found in the uploaded PDF files.")
                    else:
                        get_vector_store(get_text_chunks(raw_text))
                        st.success("PDFs processed successfully.")


if __name__ == "__main__":
    main()
