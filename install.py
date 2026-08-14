
import subprocess
import sys

# Dictionary containing all Jarvis runtime dependencies mapped to None (latest version)
# You can pin specific versions if needed (e.g., {"numpy": "1.26.4"})
jarvis_dependencies = {
    "pyttsx3": None,  # Text-to-speech engine
    "streamlit": None,  # Web app framework 
    "python-dotenv": None,  # For loading environment variables from .env files
    "langchain": None,  # LangChain framework for building LLM applications
    "langchain-community": None,  # Community LangChain integrations
    "langchain-text-splitters": None,  # Text splitting utilities
    "langchain-ollama": None,  # Local Ollama chat-model integration
    "langchain-huggingface": None,  # Local Hugging Face embeddings
    "sentence-transformers": None,  # Embedding model runtime
    "PyPDF2": None,  # PDF processing library
    "chromadb": None,  # ChromaDB for vector storage
    "faiss-cpu": None,  # FAISS for efficient similarity search
}


def install_jarvis_libraries(library_dict: dict):
    """Installs all packages specified in the dictionary sequentially."""
    total = len(library_dict)
    print(f"Beginning installation of {total} Jarvis dependencies...\n")

    for index, (package, version) in enumerate(library_dict.items(), start=1):
        package_spec = f"{package}=={version}" if version else package
        print(f"[{index}/{total}] Installing {package_spec}...")

        try:
            # Use sys.executable to target the active Python environment safely
            subprocess.check_call(
                [ "pip", "install", package_spec]
            )
            print(f"-> Successfully installed {package}\n")
        except subprocess.CalledProcessError as e:
            print(f"-> Error installing {package}: {e}\n")


if __name__ == "__main__":
    install_jarvis_libraries(jarvis_dependencies)
