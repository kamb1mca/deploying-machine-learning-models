"""
Vector Store Module

This module provides a vector database for storing and retrieving document embeddings
using FAISS for efficient similarity search.
"""

import os
import pickle
from typing import List, Tuple, Optional, Dict, Any
import numpy as np


class VectorStore:
    """Vector database for document embeddings using FAISS."""

    def __init__(self, embedding_dimension: int):
        """
        Initialize the vector store.

        Args:
            embedding_dimension: Dimension of embeddings
        """
        self.embedding_dimension = embedding_dimension
        self.index = None
        self.documents = []  # Store document content
        self.metadata = []   # Store document metadata

        self._initialize_index()

    def _initialize_index(self):
        """Initialize the FAISS index."""
        try:
            import faiss
        except ImportError:
            raise ImportError(
                "FAISS is required for vector storage. Install with:\n"
                "pip install faiss-cpu  # For CPU-only\n"
                "# OR\n"
                "pip install faiss-gpu  # For GPU support"
            )

        # Use L2 (Euclidean distance) index
        # For normalized embeddings, L2 distance is equivalent to cosine similarity
        self.index = faiss.IndexFlatL2(self.embedding_dimension)

        print(f"Initialized FAISS index with dimension {self.embedding_dimension}")

    def add_documents(
        self,
        embeddings: np.ndarray,
        documents: List[str],
        metadata: List[Dict[str, Any]]
    ):
        """
        Add documents and their embeddings to the vector store.

        Args:
            embeddings: Array of embeddings (shape: [n_docs, embedding_dim])
            documents: List of document texts
            metadata: List of metadata dictionaries
        """
        if self.index is None:
            raise RuntimeError("Index not initialized")

        # Validate inputs
        if len(embeddings) != len(documents) or len(embeddings) != len(metadata):
            raise ValueError("embeddings, documents, and metadata must have the same length")

        # Ensure embeddings are float32
        if embeddings.dtype != np.float32:
            embeddings = embeddings.astype(np.float32)

        # Ensure 2D array
        if len(embeddings.shape) == 1:
            embeddings = embeddings.reshape(1, -1)

        # Add to index
        self.index.add(embeddings)

        # Store documents and metadata
        self.documents.extend(documents)
        self.metadata.extend(metadata)

        print(f"Added {len(documents)} documents to vector store (total: {len(self.documents)})")

    def search(
        self,
        query_embedding: np.ndarray,
        top_k: int = 5
    ) -> List[Tuple[str, Dict[str, Any], float]]:
        """
        Search for similar documents.

        Args:
            query_embedding: Query embedding
            top_k: Number of results to return

        Returns:
            List of tuples: (document_text, metadata, distance)
        """
        if self.index is None:
            raise RuntimeError("Index not initialized")

        if len(self.documents) == 0:
            return []

        # Ensure embedding is float32 and 2D
        if query_embedding.dtype != np.float32:
            query_embedding = query_embedding.astype(np.float32)

        if len(query_embedding.shape) == 1:
            query_embedding = query_embedding.reshape(1, -1)

        # Limit top_k to number of documents
        top_k = min(top_k, len(self.documents))

        # Search
        distances, indices = self.index.search(query_embedding, top_k)

        # Prepare results
        results = []
        for i, idx in enumerate(indices[0]):
            if idx < len(self.documents):  # Safety check
                results.append((
                    self.documents[idx],
                    self.metadata[idx],
                    float(distances[0][i])
                ))

        return results

    def clear(self):
        """Clear all documents from the vector store."""
        self._initialize_index()
        self.documents = []
        self.metadata = []
        print("Vector store cleared")

    def save(self, filepath: str):
        """
        Save the vector store to disk.

        Args:
            filepath: Path to save the vector store
        """
        if self.index is None:
            raise RuntimeError("Index not initialized")

        try:
            import faiss
        except ImportError:
            raise ImportError("FAISS is required")

        # Create directory if needed
        os.makedirs(os.path.dirname(filepath) if os.path.dirname(filepath) else '.', exist_ok=True)

        # Save FAISS index
        faiss.write_index(self.index, filepath + '.faiss')

        # Save documents and metadata
        with open(filepath + '.pkl', 'wb') as f:
            pickle.dump({
                'documents': self.documents,
                'metadata': self.metadata,
                'embedding_dimension': self.embedding_dimension
            }, f)

        print(f"Vector store saved to {filepath}")

    def load(self, filepath: str):
        """
        Load the vector store from disk.

        Args:
            filepath: Path to load the vector store from
        """
        try:
            import faiss
        except ImportError:
            raise ImportError("FAISS is required")

        # Load FAISS index
        self.index = faiss.read_index(filepath + '.faiss')

        # Load documents and metadata
        with open(filepath + '.pkl', 'rb') as f:
            data = pickle.load(f)
            self.documents = data['documents']
            self.metadata = data['metadata']
            self.embedding_dimension = data['embedding_dimension']

        print(f"Vector store loaded from {filepath}")
        print(f"  Documents: {len(self.documents)}")
        print(f"  Embedding dimension: {self.embedding_dimension}")

    def get_stats(self) -> Dict[str, Any]:
        """
        Get statistics about the vector store.

        Returns:
            dict: Statistics dictionary
        """
        return {
            'num_documents': len(self.documents),
            'embedding_dimension': self.embedding_dimension,
            'index_size': self.index.ntotal if self.index else 0
        }


class DocumentRetriever:
    """High-level interface for document retrieval."""

    def __init__(self, vector_store: VectorStore, embedding_generator):
        """
        Initialize the document retriever.

        Args:
            vector_store: VectorStore instance
            embedding_generator: EmbeddingGenerator instance
        """
        self.vector_store = vector_store
        self.embedding_generator = embedding_generator

    def add_documents(self, documents: List[Any]):
        """
        Add documents to the retriever.

        Args:
            documents: List of Document objects (from file_processor)
        """
        if not documents:
            return

        # Extract texts and metadata
        texts = [doc.content for doc in documents]
        metadata = [doc.metadata for doc in documents]

        # Generate embeddings
        print(f"Generating embeddings for {len(texts)} documents...")
        embeddings = self.embedding_generator.encode_documents(
            texts,
            show_progress_bar=True
        )

        # Add to vector store
        self.vector_store.add_documents(embeddings, texts, metadata)

    def retrieve(
        self,
        query: str,
        top_k: int = 5
    ) -> List[Tuple[str, Dict[str, Any], float]]:
        """
        Retrieve relevant documents for a query.

        Args:
            query: Query string
            top_k: Number of documents to retrieve

        Returns:
            List of tuples: (document_text, metadata, distance)
        """
        # Generate query embedding
        query_embedding = self.embedding_generator.encode_query(query)

        # Search
        results = self.vector_store.search(query_embedding, top_k)

        return results

    def clear(self):
        """Clear all documents."""
        self.vector_store.clear()


def main():
    """Test the vector store."""
    print("Vector Store Test")
    print("=" * 50)

    # Create test documents
    test_docs = [
        "Python is a high-level programming language.",
        "Machine learning is a subset of artificial intelligence.",
        "FAISS is a library for efficient similarity search.",
        "Vector databases store embeddings for fast retrieval.",
        "Natural language processing helps computers understand text."
    ]

    test_metadata = [
        {'id': i, 'topic': 'tech'}
        for i in range(len(test_docs))
    ]

    # Initialize vector store
    embedding_dim = 384  # Example dimension
    vector_store = VectorStore(embedding_dim)

    # Create dummy embeddings (normally these would come from an embedding model)
    print("\nGenerating random embeddings for testing...")
    embeddings = np.random.rand(len(test_docs), embedding_dim).astype(np.float32)

    # Normalize embeddings
    norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
    embeddings = embeddings / norms

    # Add documents
    vector_store.add_documents(embeddings, test_docs, test_metadata)

    # Test search
    print("\nTesting search...")
    query_embedding = np.random.rand(1, embedding_dim).astype(np.float32)
    query_embedding = query_embedding / np.linalg.norm(query_embedding)

    results = vector_store.search(query_embedding, top_k=3)

    print(f"\nTop 3 results:")
    for i, (doc, meta, dist) in enumerate(results, 1):
        print(f"\n{i}. Document: {doc[:50]}...")
        print(f"   Metadata: {meta}")
        print(f"   Distance: {dist:.4f}")

    # Test save/load
    print("\nTesting save/load...")
    vector_store.save('test_vector_store')

    new_store = VectorStore(embedding_dim)
    new_store.load('test_vector_store')

    print(f"\nStats after loading: {new_store.get_stats()}")

    # Cleanup
    import os
    if os.path.exists('test_vector_store.faiss'):
        os.remove('test_vector_store.faiss')
    if os.path.exists('test_vector_store.pkl'):
        os.remove('test_vector_store.pkl')
    print("\nTest files cleaned up")


if __name__ == "__main__":
    main()
