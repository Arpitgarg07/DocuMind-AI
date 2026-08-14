# DocuMind AI

Chat with one or more PDF files using Groq.

## Setup

1. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. Create a Groq API key in the [Groq console](https://console.groq.com/keys).

3. In `.env`, replace the old Google key with:

   ```env
   GROQ_API_KEY=gsk_your_groq_api_key_here
   ```

4. Run the app:

   ```powershell
   python -m streamlit run app.py
   ```

The app uses Groq for answers and downloads a local Hugging Face embedding model the first time PDFs are processed.
