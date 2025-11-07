"""
File Processor Module

This module handles reading and chunking files for embedding generation.
Supports various file formats including text, code, PDF, and Office documents.
"""

import os
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import mimetypes


class Document:
    """Represents a document chunk with metadata."""

    def __init__(self, content: str, metadata: Dict[str, str]):
        """
        Initialize a document.

        Args:
            content: The text content
            metadata: Dictionary containing file path, chunk index, etc.
        """
        self.content = content
        self.metadata = metadata

    def __repr__(self):
        return f"Document(content_length={len(self.content)}, metadata={self.metadata})"


class FileProcessor:
    """Processes files and converts them to text chunks for embedding."""

    # Text-based file extensions that can be read directly
    TEXT_EXTENSIONS = {
        '.txt', '.md', '.py', '.java', '.cpp', '.c', '.h', '.hpp',
        '.js', '.ts', '.jsx', '.tsx', '.html', '.css', '.scss',
        '.json', '.xml', '.yaml', '.yml', '.toml', '.ini', '.cfg',
        '.sh', '.bash', '.ps1', '.bat', '.cmd',
        '.r', '.R', '.sql', '.go', '.rs', '.rb', '.php',
        '.cs', '.vb', '.swift', '.kt', '.scala', '.lua',
        '.log', '.csv', '.tsv'
    }

    # Binary file extensions that require special handling
    BINARY_EXTENSIONS = {
        '.pdf', '.docx', '.doc', '.xlsx', '.xls', '.pptx', '.ppt'
    }

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200):
        """
        Initialize the file processor.

        Args:
            chunk_size: Maximum size of each text chunk in characters
            chunk_overlap: Number of characters to overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        # Try to import optional libraries for binary formats
        self.has_pdf = False
        self.has_docx = False
        self.has_xlsx = False

        try:
            import PyPDF2
            self.has_pdf = True
        except ImportError:
            pass

        try:
            import docx
            self.has_docx = True
        except ImportError:
            pass

        try:
            import openpyxl
            self.has_xlsx = True
        except ImportError:
            pass

    def process_files(self, file_paths: List[str]) -> List[Document]:
        """
        Process multiple files and return document chunks.

        Args:
            file_paths: List of file paths to process

        Returns:
            List[Document]: List of document chunks with metadata
        """
        documents = []

        for file_path in file_paths:
            try:
                file_docs = self.process_file(file_path)
                documents.extend(file_docs)
            except Exception as e:
                print(f"Warning: Could not process {file_path}: {e}")
                continue

        return documents

    def process_file(self, file_path: str) -> List[Document]:
        """
        Process a single file and return document chunks.

        Args:
            file_path: Path to the file

        Returns:
            List[Document]: List of document chunks
        """
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        if not path.is_file():
            raise ValueError(f"Not a file: {file_path}")

        # Get file extension
        extension = path.suffix.lower()

        # Read file content based on type
        if extension in self.TEXT_EXTENSIONS:
            content = self._read_text_file(file_path)
        elif extension == '.pdf':
            content = self._read_pdf(file_path)
        elif extension in ['.docx', '.doc']:
            content = self._read_docx(file_path)
        elif extension in ['.xlsx', '.xls']:
            content = self._read_xlsx(file_path)
        else:
            # Try to read as text anyway
            try:
                content = self._read_text_file(file_path)
            except Exception:
                print(f"Unsupported file type: {extension}")
                return []

        if not content or not content.strip():
            return []

        # Chunk the content
        chunks = self._chunk_text(content)

        # Create documents with metadata
        documents = []
        for i, chunk in enumerate(chunks):
            metadata = {
                'file_path': str(path.absolute()),
                'file_name': path.name,
                'chunk_index': i,
                'total_chunks': len(chunks),
                'file_type': extension
            }
            documents.append(Document(chunk, metadata))

        return documents

    def _read_text_file(self, file_path: str) -> str:
        """Read a text file with automatic encoding detection."""
        encodings = ['utf-8', 'utf-16', 'latin-1', 'cp1252']

        for encoding in encodings:
            try:
                with open(file_path, 'r', encoding=encoding) as f:
                    return f.read()
            except (UnicodeDecodeError, UnicodeError):
                continue

        raise ValueError(f"Could not decode file with any supported encoding: {file_path}")

    def _read_pdf(self, file_path: str) -> str:
        """Read a PDF file and extract text."""
        if not self.has_pdf:
            raise ImportError(
                "PyPDF2 is required to read PDF files. "
                "Install it with: pip install PyPDF2"
            )

        import PyPDF2

        text = []
        with open(file_path, 'rb') as f:
            pdf_reader = PyPDF2.PdfReader(f)
            for page in pdf_reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)

        return '\n\n'.join(text)

    def _read_docx(self, file_path: str) -> str:
        """Read a Word document and extract text."""
        if not self.has_docx:
            raise ImportError(
                "python-docx is required to read Word files. "
                "Install it with: pip install python-docx"
            )

        import docx

        doc = docx.Document(file_path)
        text = []

        for paragraph in doc.paragraphs:
            if paragraph.text:
                text.append(paragraph.text)

        return '\n\n'.join(text)

    def _read_xlsx(self, file_path: str) -> str:
        """Read an Excel file and extract text."""
        if not self.has_xlsx:
            raise ImportError(
                "openpyxl is required to read Excel files. "
                "Install it with: pip install openpyxl"
            )

        import openpyxl

        workbook = openpyxl.load_workbook(file_path, data_only=True)
        text = []

        for sheet_name in workbook.sheetnames:
            sheet = workbook[sheet_name]
            text.append(f"Sheet: {sheet_name}")

            for row in sheet.iter_rows(values_only=True):
                row_text = '\t'.join([str(cell) if cell is not None else '' for cell in row])
                if row_text.strip():
                    text.append(row_text)

            text.append('')  # Empty line between sheets

        return '\n'.join(text)

    def _chunk_text(self, text: str) -> List[str]:
        """
        Split text into chunks with overlap.

        Args:
            text: Text to chunk

        Returns:
            List[str]: List of text chunks
        """
        if len(text) <= self.chunk_size:
            return [text]

        chunks = []
        start = 0

        while start < len(text):
            # Get chunk
            end = start + self.chunk_size
            chunk = text[start:end]

            # Try to break at sentence boundary if possible
            if end < len(text):
                # Look for sentence endings near the chunk boundary
                sentence_ends = ['. ', '.\n', '! ', '!\n', '? ', '?\n']
                last_sentence = -1

                for ending in sentence_ends:
                    pos = chunk.rfind(ending)
                    if pos > len(chunk) // 2:  # Only if in second half of chunk
                        last_sentence = max(last_sentence, pos + len(ending))

                if last_sentence > 0:
                    chunk = chunk[:last_sentence]
                    end = start + last_sentence

            chunks.append(chunk.strip())

            # Move to next chunk with overlap
            start = end - self.chunk_overlap

            # Avoid infinite loop
            if start <= chunks[-1] if chunks else True:
                start = end

        return chunks


def main():
    """Test the file processor."""
    processor = FileProcessor(chunk_size=500, chunk_overlap=50)

    # Test with current Python file
    current_file = __file__
    print(f"Processing file: {current_file}")
    print("=" * 50)

    documents = processor.process_file(current_file)

    print(f"\nGenerated {len(documents)} chunks:")
    for i, doc in enumerate(documents[:3], 1):
        print(f"\nChunk {i}:")
        print(f"  Length: {len(doc.content)} characters")
        print(f"  Metadata: {doc.metadata}")
        print(f"  Preview: {doc.content[:100]}...")


if __name__ == "__main__":
    main()
