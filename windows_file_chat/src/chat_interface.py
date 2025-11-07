"""
Chat Interface Module

This module provides a chat interface for interacting with documents
using retrieval-augmented generation (RAG).
"""

from typing import List, Tuple, Optional, Dict, Any
import textwrap


class ChatInterface:
    """Chat interface for document-based Q&A using RAG."""

    def __init__(
        self,
        document_retriever,
        llm_provider: str = "ollama",
        model_name: Optional[str] = None,
        max_context_length: int = 4000
    ):
        """
        Initialize the chat interface.

        Args:
            document_retriever: DocumentRetriever instance
            llm_provider: LLM provider ("ollama", "openai", "huggingface", or "simple")
            model_name: Model name (provider-specific)
            max_context_length: Maximum context length in characters
        """
        self.document_retriever = document_retriever
        self.llm_provider = llm_provider
        self.model_name = model_name
        self.max_context_length = max_context_length
        self.conversation_history = []

        self._initialize_llm()

    def _initialize_llm(self):
        """Initialize the LLM based on provider."""
        if self.llm_provider == "ollama":
            self._initialize_ollama()
        elif self.llm_provider == "openai":
            self._initialize_openai()
        elif self.llm_provider == "huggingface":
            self._initialize_huggingface()
        elif self.llm_provider == "simple":
            self._initialize_simple()
        else:
            raise ValueError(f"Unsupported LLM provider: {self.llm_provider}")

    def _initialize_ollama(self):
        """Initialize Ollama client."""
        try:
            import ollama
            self.llm_client = ollama
            self.model_name = self.model_name or "gemma2:2b"  # Default to Gemma 2B
            print(f"Using Ollama with model: {self.model_name}")
            print("Make sure Ollama is running with: ollama serve")
        except ImportError:
            raise ImportError(
                "Ollama Python package is required. Install with:\n"
                "pip install ollama"
            )

    def _initialize_openai(self):
        """Initialize OpenAI client."""
        try:
            from openai import OpenAI
            self.llm_client = OpenAI()
            self.model_name = self.model_name or "gpt-3.5-turbo"
            print(f"Using OpenAI with model: {self.model_name}")
        except ImportError:
            raise ImportError(
                "OpenAI package is required. Install with:\n"
                "pip install openai"
            )

    def _initialize_huggingface(self):
        """Initialize HuggingFace transformers."""
        try:
            from transformers import pipeline
            self.model_name = self.model_name or "google/gemma-2b-it"
            print(f"Loading HuggingFace model: {self.model_name}")
            self.llm_client = pipeline(
                "text-generation",
                model=self.model_name,
                device_map="auto"
            )
            print("Model loaded successfully!")
        except ImportError:
            raise ImportError(
                "Transformers package is required. Install with:\n"
                "pip install transformers accelerate"
            )

    def _initialize_simple(self):
        """Initialize simple template-based responses (no LLM required)."""
        self.llm_client = None
        print("Using simple template-based responses (no LLM required)")

    def _generate_response_ollama(self, prompt: str) -> str:
        """Generate response using Ollama."""
        try:
            response = self.llm_client.chat(
                model=self.model_name,
                messages=[
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ]
            )
            return response['message']['content']
        except Exception as e:
            return f"Error generating response: {e}\n\nMake sure Ollama is running with 'ollama serve' and the model is pulled with 'ollama pull {self.model_name}'"

    def _generate_response_openai(self, prompt: str) -> str:
        """Generate response using OpenAI."""
        try:
            response = self.llm_client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        'role': 'user',
                        'content': prompt
                    }
                ]
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating response: {e}"

    def _generate_response_huggingface(self, prompt: str) -> str:
        """Generate response using HuggingFace."""
        try:
            result = self.llm_client(
                prompt,
                max_new_tokens=512,
                temperature=0.7,
                do_sample=True
            )
            return result[0]['generated_text'][len(prompt):]
        except Exception as e:
            return f"Error generating response: {e}"

    def _generate_response_simple(self, prompt: str) -> str:
        """Generate simple template-based response."""
        return (
            "Based on the provided context, here is a summary:\n\n"
            "The documents contain relevant information about your query. "
            "Please note that this is a simple template-based response. "
            "For better answers, use an LLM provider like Ollama, OpenAI, or HuggingFace.\n\n"
            "To enable a full LLM, either:\n"
            "1. Install Ollama: pip install ollama (then run: ollama serve)\n"
            "2. Use OpenAI: pip install openai (requires API key)\n"
            "3. Use HuggingFace: pip install transformers accelerate"
        )

    def chat(
        self,
        query: str,
        top_k: int = 5,
        show_sources: bool = True
    ) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Chat with the documents.

        Args:
            query: User query
            top_k: Number of relevant documents to retrieve
            show_sources: Whether to show source documents

        Returns:
            Tuple of (response, sources)
        """
        # Retrieve relevant documents
        results = self.document_retriever.retrieve(query, top_k=top_k)

        if not results:
            return "No documents found. Please add files to the vector store.", []

        # Prepare context from retrieved documents
        context = self._prepare_context(results)

        # Create prompt
        prompt = self._create_prompt(query, context)

        # Generate response
        if self.llm_provider == "ollama":
            response = self._generate_response_ollama(prompt)
        elif self.llm_provider == "openai":
            response = self._generate_response_openai(prompt)
        elif self.llm_provider == "huggingface":
            response = self._generate_response_huggingface(prompt)
        else:  # simple
            response = self._generate_response_simple(prompt)

        # Prepare sources
        sources = []
        if show_sources:
            for doc, metadata, distance in results:
                sources.append({
                    'content': doc[:200] + '...' if len(doc) > 200 else doc,
                    'metadata': metadata,
                    'distance': distance
                })

        # Store in conversation history
        self.conversation_history.append({
            'query': query,
            'response': response,
            'sources': sources
        })

        return response, sources

    def _prepare_context(
        self,
        results: List[Tuple[str, Dict[str, Any], float]]
    ) -> str:
        """
        Prepare context from retrieved documents.

        Args:
            results: List of (document, metadata, distance) tuples

        Returns:
            str: Formatted context
        """
        context_parts = []

        for i, (doc, metadata, distance) in enumerate(results, 1):
            # Truncate long documents
            doc_text = doc[:1000] if len(doc) > 1000 else doc

            context_part = f"Document {i} (from {metadata.get('file_name', 'unknown')}):\n{doc_text}"
            context_parts.append(context_part)

            # Check context length
            current_length = sum(len(part) for part in context_parts)
            if current_length > self.max_context_length:
                context_parts = context_parts[:-1]  # Remove last part
                break

        return '\n\n'.join(context_parts)

    def _create_prompt(self, query: str, context: str) -> str:
        """
        Create a prompt for the LLM.

        Args:
            query: User query
            context: Retrieved context

        Returns:
            str: Formatted prompt
        """
        prompt = f"""You are a helpful assistant that answers questions based on the provided context.

Context from documents:
{context}

User question: {query}

Please provide a detailed answer based on the context above. If the context doesn't contain enough information to answer the question, say so honestly.

Answer:"""

        return prompt

    def clear_history(self):
        """Clear conversation history."""
        self.conversation_history = []

    def get_history(self) -> List[Dict[str, Any]]:
        """Get conversation history."""
        return self.conversation_history


def format_chat_response(response: str, sources: List[Dict[str, Any]], show_sources: bool = True):
    """
    Format a chat response for display.

    Args:
        response: Response text
        sources: List of source documents
        show_sources: Whether to display sources
    """
    print("\n" + "=" * 70)
    print("RESPONSE:")
    print("=" * 70)

    # Wrap long lines
    wrapped_response = textwrap.fill(response, width=70)
    print(wrapped_response)

    if show_sources and sources:
        print("\n" + "-" * 70)
        print("SOURCES:")
        print("-" * 70)

        for i, source in enumerate(sources, 1):
            print(f"\n{i}. {source['metadata'].get('file_name', 'Unknown file')}")
            print(f"   Path: {source['metadata'].get('file_path', 'Unknown')}")
            print(f"   Chunk: {source['metadata'].get('chunk_index', 0) + 1}/{source['metadata'].get('total_chunks', 1)}")
            print(f"   Distance: {source['distance']:.4f}")

            # Show preview
            preview = source['content']
            wrapped_preview = textwrap.fill(preview, width=68, initial_indent='   ', subsequent_indent='   ')
            print(f"   Preview:\n{wrapped_preview}")

    print("=" * 70 + "\n")


def main():
    """Test the chat interface."""
    print("Chat Interface Test")
    print("=" * 50)
    print("\nNote: This is a basic test. In real usage, initialize with")
    print("a document retriever and your preferred LLM provider.")


if __name__ == "__main__":
    main()
