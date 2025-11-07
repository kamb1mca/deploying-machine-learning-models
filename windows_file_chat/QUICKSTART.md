# Quick Start Guide

Get started with Windows File Chat in 5 minutes!

## Step 1: Install Python

Make sure you have Python 3.8 or higher installed:

```bash
python --version
```

If not installed, download from: https://www.python.org/downloads/

## Step 2: Quick Installation

### Option A: Using the Batch File (Easiest - Windows Only)

1. Double-click `run.bat`
2. The script will automatically:
   - Create a virtual environment
   - Install all dependencies
   - Launch the application

### Option B: Manual Installation

```bash
# Create virtual environment
python -m venv venv

# Activate it (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements-minimal.txt
pip install git+https://github.com/huggingface/transformers@v4.56.0-Embedding-Gemma-preview

# Run the application
python src/main.py
```

## Step 3: First-Time Setup

On first run, you'll need to login to HuggingFace:

```python
from huggingface_hub import login
login()
```

Get your free token from: https://huggingface.co/settings/tokens

## Step 4: Use the Application

### Basic Usage

1. **Open Windows Explorer** and navigate to a folder with files you want to chat with
2. **Run the application**: `python src/main.py`
3. **Select option 1**: "Load files from active Explorer window"
4. **Select option 3**: "Start chat"
5. **Ask questions** about your files!

### Quick Command Line

Load files and start chatting immediately:

```bash
python src/main.py --path "C:\MyDocuments"
```

## Step 5: (Optional) Install Ollama for Better Responses

For much better chat responses:

1. Download Ollama: https://ollama.com/download
2. Install and run: `ollama serve`
3. Pull a model: `ollama pull gemma2:2b`
4. Install Python package: `pip install ollama`
5. Use it: `python src/main.py --llm-provider ollama`

## Example Questions

Once files are loaded, try asking:

- "What is this project about?"
- "Summarize the main features"
- "How do I install this?"
- "What dependencies are required?"
- "Find code related to authentication"
- "What file formats are supported?"

## Troubleshooting

### "pywin32 not available"

```bash
pip install pywin32
```

### "No active Explorer window detected"

Make sure you:
1. Have a Windows Explorer window open
2. Click on the Explorer window to make it active
3. Then run the application

### Slow performance

Use a smaller embedding dimension:

```bash
python src/main.py --embedding-dim 128
```

### Out of memory

Process fewer files or use smaller chunks:

```bash
python src/main.py --chunk-size 500
```

## Next Steps

- Read the full [README.md](README.md) for advanced usage
- Try different embedding dimensions for speed vs. accuracy
- Experiment with different LLM providers
- Check out the individual modules in `src/` for customization

## Need Help?

Check the full documentation in [README.md](README.md) for:
- Detailed configuration options
- Supported file formats
- Advanced features
- Performance optimization tips
