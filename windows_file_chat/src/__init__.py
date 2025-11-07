"""
Windows File Chat Package

A lightweight application for chatting with files using EmbeddingGemma.
"""

__version__ = "1.0.0"
__author__ = "Windows File Chat"

from .windows_explorer import WindowsExplorerDetector
from .file_processor import FileProcessor, Document
from .embeddings import EmbeddingGenerator
from .vector_store import VectorStore, DocumentRetriever
from .chat_interface import ChatInterface

__all__ = [
    'WindowsExplorerDetector',
    'FileProcessor',
    'Document',
    'EmbeddingGenerator',
    'VectorStore',
    'DocumentRetriever',
    'ChatInterface',
]
