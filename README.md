# DocuMind AI

DocuMind AI is a local PDF question-answering application built with Streamlit and LangChain. It extracts text from uploaded PDFs, creates semantic embeddings, stores them in a FAISS vector index, and uses an Ollama-hosted language model to answer questions grounded in the uploaded documents.

PDFs and generated data stay on the local machine. Ollama provides the chat model through a local HTTP API and does not require an API key for a standard setup.

## Features

- Upload and process multiple PDF files in one session
- Extract text from PDF pages with PyPDF2
- Split documents into overlapping chunks for better retrieval
- Generate local embeddings with `sentence-transformers/all-MiniLM-L6-v2`
- Search relevant document sections with FAISS
- Ask natural-language questions through a Streamlit interface
- Return answers with the PDF context as grounding
- Report missing Ollama servers or models with setup guidance
- Use a configurable Ollama server URL

## How It Works

```text
PDF uploads
    |
    v
Text extraction (PyPDF2)
    |
    v
Chunking (1,800 characters, 200-character overlap)
    |
    v
Embedding generation (Hugging Face sentence-transformer)
    |
    v
Local FAISS vector index
    |
    v
Similarity search + top 3 matching chunks
    |
    v
Prompt sent to Ollama (qwen3:8b)
    |
    v
Grounded answer in Streamlit
```

When processing PDFs, DocuMind replaces the existing local FAISS index at `faiss_index_groq_v2/`. When a question is submitted, the app retrieves the three most relevant chunks and includes up to 9,000 characters of context in the prompt.

## Requirements

- Python 3.10 or newer
- [Ollama](https://ollama.com/)
- Enough RAM and disk space for `qwen3:8b` and the embedding model
- Internet access for the initial package, Ollama model, and embedding-model downloads

The default model download is approximately 5 GB. Embedding and document-processing speed depend on available CPU and RAM.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/Arpitgarg07/DocuMind-AI.git
cd DocuMind-AI
```

### 2. Create a virtual environment

**Windows (PowerShell):**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

**Linux/macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

### 3. Install Python dependencies

```bash
python -m pip install -r requirements.txt
```

An alternative installer is available:

```bash
python install.py
```

The requirements installer is the recommended option because it reads the pinned project dependency list and supports standard package-manager workflows.

### 4. Install and start Ollama

Install Ollama from [ollama.com](https://ollama.com/), then pull the default model:

```bash
ollama pull qwen3:8b
```

Start Ollama as a background service or through the Ollama desktop application. Confirm the API is available:

```bash
curl http://localhost:11434/api/tags
```

## Configuration

Copy the example environment file if you need to override the Ollama server address:

```bash
cp .env.example .env
```

On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Supported setting:

| Variable | Default | Description |
| --- | --- | --- |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Base URL of the Ollama API |

Example:

```dotenv
OLLAMA_BASE_URL=http://localhost:11434
```

No API key or cloud account is required for the default configuration.

## Running the App

Activate the virtual environment, ensure Ollama is running, and start Streamlit:

```bash
python -m streamlit run app.py
```

Streamlit will print a local URL, normally `http://localhost:8501`. Open that address in a browser.

## Usage

1. Start Ollama.
2. Open the Streamlit app.
3. Use the sidebar to select one or more PDF files.
4. Click **Submit & Process**.
5. Enter a question in the text box.
6. Review the answer generated from the retrieved PDF context.

Processing is required once after uploading documents or whenever the uploaded document set changes. The generated FAISS index is reused until new PDFs are processed.

## Project Structure

```text
DocuMind-AI/
├── app.py                     # Streamlit UI and RAG implementation
├── install.py                 # Optional sequential dependency installer
├── requirements.txt           # Python dependencies
├── .env.example               # Example Ollama configuration
├── faiss_index/               # Existing local index directory
├── faiss_index_groq_v2/       # Active local index created by the app
├── streamlit.out.log          # Example Streamlit output log
├── streamlit.err.log          # Example Streamlit error log
└── README.md
```

The app is named `faiss_index_groq_v2` historically, but it uses Ollama rather than Groq.

## Important Configuration Constants

These values are defined near the top of `app.py`:

| Constant | Default | Purpose |
| --- | --- | --- |
| `VECTOR_STORE_PATH` | `faiss_index_groq_v2` | Local FAISS index location |
| `EMBEDDING_MODEL` | `sentence-transformers/all-MiniLM-L6-v2` | Local embedding model |
| `OLLAMA_MODEL` | `qwen3:8b` | Ollama chat model |
| `TEXT_CHUNK_SIZE` | `1800` | Characters per text chunk |
| `TEXT_CHUNK_OVERLAP` | `200` | Characters reused between chunks |
| `RETRIEVAL_K` | `3` | Number of chunks retrieved per question |
| `MAX_CONTEXT_CHARS` | `9000` | Maximum context characters sent to the model |
| `MAX_OUTPUT_TOKENS` | `600` | Maximum generated response tokens |

## Troubleshooting

### Ollama is not running

Start Ollama, wait for the service to become available, and refresh the Streamlit page.

```bash
ollama serve
```

On some installations, Ollama is managed by the desktop application rather than a terminal process.

### The local model is missing

```bash
ollama pull qwen3:8b
```

List installed models with:

```bash
ollama list
```

### No readable text was found

The PDF may contain scanned images instead of selectable text. DocuMind currently uses PyPDF2 text extraction and does not include OCR. OCR the document or upload a text-based PDF before processing.

### Uploading and processing works, but no answer appears

Verify that Ollama is reachable at `OLLAMA_BASE_URL`, then check its server logs. Also confirm that `qwen3:8b` is installed locally.

### Embedding model download is slow or fails

The first processed document downloads `sentence-transformers/all-MiniLM-L6-v2` to the Hugging Face cache. Use a stable internet connection and allow the download to finish before retrying.

## Privacy and Limitations

- PDF contents are sent only to the local Ollama server for answer generation.
- The FAISS index and Hugging Face model cache are stored locally.
- Documents without extractable text cannot be processed.
- Answers are limited to retrieved chunks and may omit relevant context outside the configured limits.
- The app does not support citations for individual PDF pages.
- Processing one document set replaces the single persisted FAISS index.
- `qwen3:8b` output quality and speed vary with available hardware.

## Contributing

Contributions are welcome. For a focused change:

1. Fork the repository.
2. Create a feature branch.
3. Make the smallest coherent code change.
4. Run `python -m compileall app.py install.py`.
5. Test PDF upload, processing, and question answering in Streamlit.
6. Open a pull request with setup details and validation steps.
