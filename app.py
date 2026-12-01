import os

import streamlit as st
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_ollama import ChatOllama
from langchain_text_splitters import RecursiveCharacterTextSplitter
from PyPDF2 import PdfReader


load_dotenv(override=True)


VECTOR_STORE_PATH = "faiss_index_groq_v2"
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
OLLAMA_MODEL = "qwen3:8b"
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
TEXT_CHUNK_SIZE = 1800
TEXT_CHUNK_OVERLAP = 200
RETRIEVAL_K = 3
MAX_CONTEXT_CHARS = 9000
MAX_OUTPUT_TOKENS = 600


def show_ollama_error(error):
    message = str(error).lower()
    if "connection refused" in message or "connect" in message:
        st.error("Ollama is not running. Start Ollama, then run: ollama pull qwen3:8b")
    elif "not found" in message and OLLAMA_MODEL in message:
        st.error("The local model is missing. Run: ollama pull qwen3:8b")
    else:
        st.error(f"Ollama request failed: {error}")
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
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=TEXT_CHUNK_SIZE,
        chunk_overlap=TEXT_CHUNK_OVERLAP,
    )
    return text_splitter.split_text(text)


def get_vector_store(text_chunks):
    vector_store = FAISS.from_texts(text_chunks, embedding=get_embeddings())
    vector_store.save_local(VECTOR_STORE_PATH)


def get_conversational_model():
    return ChatOllama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=0.3,
        num_predict=MAX_OUTPUT_TOKENS,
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

    docs = vector_store.similarity_search(user_question, k=RETRIEVAL_K)
    context = "\n\n".join(doc.page_content for doc in docs)[:MAX_CONTEXT_CHARS]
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
        show_ollama_error(error)

    st.write("Reply:", response.content)


def main():
    st.set_page_config(page_title="Chat PDF")
    st.header("Chat with PDF using Ollama")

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
