"""
Embeddings Module

This module handles generating embeddings using Google's EmbeddingGemma model.
Supports both full embeddings and Matryoshka Representation Learning (MRL) for
flexible dimensionality.
"""

import os
from typing import List, Optional, Union
import numpy as np


class EmbeddingGenerator:
    """Generates embeddings using EmbeddingGemma model."""

    def __init__(
        self,
        model_id: str = "google/embeddinggemma-300m",
        device: Optional[str] = None,
        truncate_dim: Optional[int] = None,
        cache_folder: Optional[str] = None
    ):
        """
        Initialize the embedding generator.

        Args:
            model_id: HuggingFace model ID for EmbeddingGemma
            device: Device to run on ('cuda', 'cpu', or None for auto-detect)
            truncate_dim: Optional dimension to truncate embeddings to (128, 256, 512, or 768)
            cache_folder: Optional folder to cache the model
        """
        self.model_id = model_id
        self.truncate_dim = truncate_dim
        self.model = None
        self._device = device

        # Validate truncate_dim
        if truncate_dim is not None:
            valid_dims = [128, 256, 512, 768]
            if truncate_dim not in valid_dims:
                raise ValueError(
                    f"truncate_dim must be one of {valid_dims}, got {truncate_dim}"
                )

        self._load_model(cache_folder)

    def _load_model(self, cache_folder: Optional[str] = None):
        """Load the EmbeddingGemma model."""
        try:
            from sentence_transformers import SentenceTransformer
            import torch
        except ImportError:
            raise ImportError(
                "sentence-transformers is required. Install with:\n"
                "pip install sentence-transformers"
            )

        # Determine device
        if self._device is None:
            import torch
            self._device = "cuda" if torch.cuda.is_available() else "cpu"

        print(f"Loading EmbeddingGemma model: {self.model_id}")
        print(f"Device: {self._device}")

        # Set cache folder if provided
        if cache_folder:
            os.environ['TRANSFORMERS_CACHE'] = cache_folder

        try:
            # Load model
            if self.truncate_dim:
                self.model = SentenceTransformer(
                    self.model_id,
                    truncate_dim=self.truncate_dim,
                    device=self._device
                )
            else:
                self.model = SentenceTransformer(
                    self.model_id,
                    device=self._device
                )

            print(f"Model loaded successfully!")
            print(f"Embedding dimension: {self.get_embedding_dimension()}")

        except Exception as e:
            print(f"\nError loading model: {e}")
            print("\nMake sure you:")
            print("1. Have installed the required packages:")
            print("   pip install sentence-transformers")
            print("   pip install git+https://github.com/huggingface/transformers@v4.56.0-Embedding-Gemma-preview")
            print("\n2. Have logged in to HuggingFace:")
            print("   from huggingface_hub import login")
            print("   login()")
            raise

    def encode(
        self,
        texts: Union[str, List[str]],
        prompt_name: Optional[str] = None,
        normalize_embeddings: bool = True,
        batch_size: int = 32,
        show_progress_bar: bool = False
    ) -> np.ndarray:
        """
        Generate embeddings for texts.

        Args:
            texts: Single text or list of texts to embed
            prompt_name: Optional prompt name for task-specific embeddings
                        (e.g., "Retrieval-query", "Retrieval-document", "Classification")
            normalize_embeddings: Whether to normalize embeddings
            batch_size: Batch size for encoding
            show_progress_bar: Whether to show progress bar

        Returns:
            np.ndarray: Array of embeddings
        """
        if self.model is None:
            raise RuntimeError("Model not loaded")

        # Convert single text to list
        if isinstance(texts, str):
            texts = [texts]

        # Encode with optional prompt
        embeddings = self.model.encode(
            texts,
            prompt_name=prompt_name,
            normalize_embeddings=normalize_embeddings,
            batch_size=batch_size,
            show_progress_bar=show_progress_bar
        )

        return embeddings

    def encode_documents(
        self,
        texts: Union[str, List[str]],
        normalize_embeddings: bool = True,
        batch_size: int = 32,
        show_progress_bar: bool = False
    ) -> np.ndarray:
        """
        Generate embeddings for documents (for retrieval).

        Args:
            texts: Document texts to embed
            normalize_embeddings: Whether to normalize embeddings
            batch_size: Batch size for encoding
            show_progress_bar: Whether to show progress bar

        Returns:
            np.ndarray: Array of document embeddings
        """
        return self.encode(
            texts,
            prompt_name="Retrieval-document",
            normalize_embeddings=normalize_embeddings,
            batch_size=batch_size,
            show_progress_bar=show_progress_bar
        )

    def encode_query(
        self,
        query: str,
        normalize_embeddings: bool = True
    ) -> np.ndarray:
        """
        Generate embedding for a search query.

        Args:
            query: Query text
            normalize_embeddings: Whether to normalize embedding

        Returns:
            np.ndarray: Query embedding
        """
        return self.encode(
            query,
            prompt_name="Retrieval-query",
            normalize_embeddings=normalize_embeddings
        )

    def get_embedding_dimension(self) -> int:
        """
        Get the dimension of generated embeddings.

        Returns:
            int: Embedding dimension
        """
        if self.model is None:
            raise RuntimeError("Model not loaded")

        if self.truncate_dim:
            return self.truncate_dim

        # Get dimension from model
        return self.model.get_sentence_embedding_dimension()

    def get_available_prompts(self) -> dict:
        """
        Get available task-specific prompts.

        Returns:
            dict: Dictionary of prompt names and their prefixes
        """
        if self.model is None:
            raise RuntimeError("Model not loaded")

        if hasattr(self.model, 'prompts'):
            return dict(self.model.prompts)
        return {}

    def similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Calculate cosine similarity between two embeddings.

        Args:
            embedding1: First embedding
            embedding2: Second embedding

        Returns:
            float: Similarity score
        """
        if self.model is None:
            raise RuntimeError("Model not loaded")

        # Reshape if needed
        if len(embedding1.shape) == 1:
            embedding1 = embedding1.reshape(1, -1)
        if len(embedding2.shape) == 1:
            embedding2 = embedding2.reshape(1, -1)

        similarity = self.model.similarity(embedding1, embedding2)
        return float(similarity[0][0])


def main():
    """Test the embedding generator."""
    print("EmbeddingGemma Embedding Generator Test")
    print("=" * 50)

    try:
        # Initialize with smaller dimension for faster testing
        print("\nInitializing embedding generator...")
        generator = EmbeddingGenerator(truncate_dim=256)

        # Show available prompts
        prompts = generator.get_available_prompts()
        if prompts:
            print(f"\nAvailable prompts:")
            for name, prefix in prompts.items():
                print(f"  {name}: '{prefix}'")

        # Test with sample texts
        print("\nGenerating embeddings for sample texts...")
        texts = [
            "This is a sample document about machine learning.",
            "Python is a popular programming language.",
            "The weather is nice today."
        ]

        embeddings = generator.encode_documents(
            texts,
            show_progress_bar=True
        )

        print(f"\nGenerated embeddings:")
        print(f"  Shape: {embeddings.shape}")
        print(f"  Dimension: {generator.get_embedding_dimension()}")

        # Test similarity
        print(f"\nSimilarity between text 1 and 2: {generator.similarity(embeddings[0], embeddings[1]):.4f}")
        print(f"Similarity between text 1 and 3: {generator.similarity(embeddings[0], embeddings[2]):.4f}")

        # Test query
        print("\nTesting query encoding...")
        query = "What is machine learning?"
        query_embedding = generator.encode_query(query)
        print(f"Query embedding shape: {query_embedding.shape}")

        # Find most similar document
        similarities = [
            generator.similarity(query_embedding, doc_emb)
            for doc_emb in embeddings
        ]
        most_similar_idx = np.argmax(similarities)
        print(f"\nMost similar document to query:")
        print(f"  Document {most_similar_idx + 1}: {texts[most_similar_idx]}")
        print(f"  Similarity: {similarities[most_similar_idx]:.4f}")

    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
