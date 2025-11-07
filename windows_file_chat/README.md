# Windows File Chat

A lightweight Windows application that allows you to chat with files from the currently active Windows Explorer window using Google's **EmbeddingGemma** for embeddings and RAG (Retrieval-Augmented Generation) for intelligent question answering.

## Features

- **Windows Explorer Integration**: Automatically detects and loads files from the active Windows Explorer window
- **EmbeddingGemma**: Uses Google's state-of-the-art embedding model for semantic search
- **Multiple File Formats**: Supports text files, code, PDF, Word documents, Excel files, and more
- **Efficient Vector Search**: FAISS-based similarity search for fast retrieval
- **Flexible LLM Support**: Works with Ollama (recommended), OpenAI, HuggingFace, or simple template mode
- **Lightweight**: Optimized for on-device execution with configurable embedding dimensions (128-768)

## Architecture

```
┌─────────────────────────────────────────────────┐
│          Windows Explorer Detector              │
│  (Detects active Explorer window & files)       │
└──────────────────┬──────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────┐
│           File Processor                        │
│  (Reads & chunks files: .txt, .pdf, .docx...)   │
└──────────────────┬──────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────┐
│        EmbeddingGemma Generator                 │
│  (Generates embeddings using Google's model)    │
└──────────────────┬──────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────┐
│          FAISS Vector Store                     │
│  (Stores & retrieves similar documents)         │
└──────────────────┬──────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────┐
│           Chat Interface (RAG)                  │
│  (Answers questions using retrieved context)    │
└─────────────────────────────────────────────────┘
```

## Requirements

- **Operating System**: Windows 10/11 (for Explorer integration)
- **Python**: 3.8 or higher
- **RAM**: 2GB minimum (4GB+ recommended)
- **GPU**: Optional (CPU works fine, GPU speeds up embeddings)

## Installation

### 1. Clone or Download

```bash
cd windows_file_chat
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv
venv\Scripts\activate  # On Windows
```

### 3. Install Dependencies

#### Option A: Full Installation (with all features)

```bash
# Install base requirements
pip install -r requirements.txt

# Install transformers with EmbeddingGemma support
pip install git+https://github.com/huggingface/transformers@v4.56.0-Embedding-Gemma-preview
```

#### Option B: Minimal Installation (basic features only)

```bash
# Install minimal requirements
pip install -r requirements-minimal.txt

# Install transformers with EmbeddingGemma support
pip install git+https://github.com/huggingface/transformers@v4.56.0-Embedding-Gemma-preview
```

### 4. Login to HuggingFace

EmbeddingGemma requires authentication with HuggingFace:

```python
from huggingface_hub import login
login()
```

Or set your token as an environment variable:

```bash
set HF_TOKEN=your_token_here  # Windows
```

Get your token from: https://huggingface.co/settings/tokens

### 5. (Optional) Install Ollama for Better Responses

For better chat responses, install Ollama:

1. Download from: https://ollama.com/download
2. Install and run: `ollama serve`
3. Pull a model: `ollama pull gemma2:2b`

```bash
pip install ollama
```

## Usage

### Quick Start

1. **Open a Windows Explorer window** with the files you want to chat with
2. **Run the application**:

```bash
python src/main.py
```

3. **Select option 1** to load files from the active Explorer window
4. **Select option 3** to start chatting

### Command Line Options

```bash
# Load files from a specific path
python src/main.py --path "C:\MyDocuments" --recursive

# Use different embedding dimension (faster but less accurate)
python src/main.py --embedding-dim 128

# Use Ollama for better responses
python src/main.py --llm-provider ollama --model-name gemma2:2b

# Use OpenAI
python src/main.py --llm-provider openai --model-name gpt-3.5-turbo

# Custom chunk size
python src/main.py --chunk-size 500 --chunk-overlap 100
```

### Example Session

```
Windows File Chat Application
======================================================================

Initializing components...

✓ Windows Explorer detector initialized
✓ File processor initialized
✓ Embedding generator initialized
✓ Vector store initialized
✓ Document retriever initialized
✓ Chat interface initialized

======================================================================

Windows File Chat CLI
======================================================================

Options:
  1. Load files from active Explorer window
  2. Load files from specific path
  3. Start chat (if files are loaded)
  4. Show statistics
  5. Exit
======================================================================

Select option (1-5): 1
Load recursively? (y/n): n

Detecting active Windows Explorer window...

Loading files from: C:\MyProject

Found 15 files

Processing files...
Generated 45 document chunks
Generating embeddings for 45 documents...

✓ Successfully loaded 15 files!

Select option (1-5): 3

======================================================================
                      Interactive Chat Mode
======================================================================

Type your questions below. Commands:
  - 'quit' or 'exit': Exit chat mode
  - 'clear': Clear conversation history
  - 'stats': Show vector store statistics
======================================================================

You: What is the main purpose of this project?

Thinking...

======================================================================
RESPONSE:
======================================================================
Based on the provided documentation, this project is a machine learning
API for deploying regression models. It includes components for data
processing, model training, and serving predictions through a REST API.
The project follows best practices for ML deployment including Docker
containerization and CI/CD pipelines.

----------------------------------------------------------------------
SOURCES:
----------------------------------------------------------------------

1. README.md
   Path: C:\MyProject\README.md
   Chunk: 1/2
   Distance: 0.3421
   Preview:
   # Deploying Machine Learning Models

   This project demonstrates various approaches to deploying machine
   learning models in production environments...

2. packages/ml_api/README.md
   Path: C:\MyProject\packages\ml_api\README.md
   Chunk: 1/1
   Distance: 0.4156
   Preview:
   # ML API

   A Flask-based API for serving machine learning predictions...

======================================================================
```

## Configuration Options

### Embedding Dimensions

Choose based on your needs:

- **768**: Maximum accuracy (default in EmbeddingGemma)
- **512**: Good balance
- **256**: Recommended for most use cases (faster, less memory)
- **128**: Very fast, minimal memory (good for large document sets)

### LLM Providers

1. **simple** (default): Template-based, no LLM required
2. **ollama** (recommended): Local LLM, free, works offline
3. **openai**: High quality but requires API key
4. **huggingface**: Local models, GPU recommended

### Chunk Settings

- **chunk_size**: Size of text chunks (default: 1000 characters)
- **chunk_overlap**: Overlap between chunks (default: 200 characters)

## Supported File Types

### Text Files (Direct Read)
- Code: `.py`, `.js`, `.java`, `.cpp`, `.cs`, `.go`, `.rs`, etc.
- Config: `.json`, `.yaml`, `.xml`, `.toml`, `.ini`
- Documents: `.txt`, `.md`, `.log`
- Data: `.csv`, `.tsv`

### Binary Files (Requires Optional Packages)
- PDF: `.pdf` (requires `PyPDF2`)
- Word: `.docx`, `.doc` (requires `python-docx`)
- Excel: `.xlsx`, `.xls` (requires `openpyxl`)

## Modules

### `windows_explorer.py`
Detects and interacts with Windows Explorer windows using COM automation.

### `file_processor.py`
Reads and chunks files into manageable pieces for embedding.

### `embeddings.py`
Generates embeddings using Google's EmbeddingGemma model.

### `vector_store.py`
FAISS-based vector database for efficient similarity search.

### `chat_interface.py`
RAG-based chat interface with support for multiple LLM providers.

### `main.py`
Main application entry point with CLI interface.

## Troubleshooting

### Issue: "pywin32 not available"

**Solution**: Install pywin32 (Windows only)
```bash
pip install pywin32
```

### Issue: "Model not found" or authentication error

**Solution**: Login to HuggingFace
```python
from huggingface_hub import login
login()
```

### Issue: Slow embedding generation

**Solutions**:
- Use smaller embedding dimension: `--embedding-dim 128`
- Use GPU if available (install `torch` with CUDA support)
- Install `faiss-gpu` instead of `faiss-cpu`

### Issue: Out of memory

**Solutions**:
- Reduce embedding dimension
- Reduce chunk size: `--chunk-size 500`
- Process fewer files at once
- Use CPU instead of GPU for embeddings

### Issue: Ollama connection error

**Solution**: Make sure Ollama is running
```bash
ollama serve
```

And the model is pulled:
```bash
ollama pull gemma2:2b
```

## Performance Tips

1. **Use smaller embedding dimensions** (128 or 256) for faster processing
2. **Install on SSD** for faster file reading
3. **Use GPU** for faster embedding generation (requires CUDA-capable GPU)
4. **Limit file count** - process relevant files only
5. **Use Ollama** with smaller models (gemma2:2b) for fastest local inference

## Privacy & Security

- **All processing happens locally** on your machine
- **No data is sent to external servers** (except when using OpenAI provider)
- **Files are only read, never modified**
- **Embeddings are stored in memory** and can be cleared at any time

## License

This project uses the following open-source components:
- EmbeddingGemma: Licensed under Gemma Terms of Use
- FAISS: MIT License
- Sentence Transformers: Apache 2.0

## Acknowledgments

- **Google** for EmbeddingGemma
- **Meta** for FAISS
- **HuggingFace** for transformers and sentence-transformers
- **Ollama** for local LLM inference

## Contributing

This is a demonstration project. Feel free to fork and adapt for your needs.

## Support

For issues related to:
- **EmbeddingGemma**: https://github.com/google-deepmind/gemma
- **FAISS**: https://github.com/facebookresearch/faiss
- **Ollama**: https://github.com/ollama/ollama

## Changelog

### v1.0.0 (2025-11-07)
- Initial release
- Windows Explorer integration
- EmbeddingGemma support
- Multi-format file processing
- FAISS vector storage
- Multiple LLM provider support
- Interactive CLI
