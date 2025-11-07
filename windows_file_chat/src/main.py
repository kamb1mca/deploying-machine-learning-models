"""
Windows File Chat Application

A lightweight Windows application that allows you to chat with files
from the currently active Windows Explorer window using EmbeddingGemma
for embeddings and RAG for question answering.
"""

import os
import sys
from pathlib import Path
from typing import Optional
import argparse
import time

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from windows_explorer import WindowsExplorerDetector
from file_processor import FileProcessor
from embeddings import EmbeddingGenerator
from vector_store import VectorStore, DocumentRetriever
from chat_interface import ChatInterface, format_chat_response


class WindowsFileChatApp:
    """Main application class."""

    def __init__(
        self,
        embedding_dim: int = 256,
        llm_provider: str = "simple",
        model_name: Optional[str] = None,
        chunk_size: int = 1000,
        chunk_overlap: int = 200
    ):
        """
        Initialize the application.

        Args:
            embedding_dim: Embedding dimension (128, 256, 512, or 768)
            llm_provider: LLM provider ("ollama", "openai", "huggingface", or "simple")
            model_name: Model name for LLM (provider-specific)
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
        """
        print("\n" + "=" * 70)
        print(" Windows File Chat Application".center(70))
        print(" Powered by EmbeddingGemma".center(70))
        print("=" * 70 + "\n")

        # Initialize components
        print("Initializing components...\n")

        # Windows Explorer detector (only on Windows)
        if sys.platform == 'win32':
            try:
                self.explorer = WindowsExplorerDetector()
                print("✓ Windows Explorer detector initialized")
            except Exception as e:
                print(f"✗ Windows Explorer detector failed: {e}")
                self.explorer = None
        else:
            print("⚠ Not on Windows - Explorer detection disabled")
            self.explorer = None

        # File processor
        self.file_processor = FileProcessor(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
        print("✓ File processor initialized")

        # Embedding generator
        try:
            self.embedding_generator = EmbeddingGenerator(truncate_dim=embedding_dim)
            print("✓ Embedding generator initialized")
        except Exception as e:
            print(f"✗ Embedding generator failed: {e}")
            raise

        # Vector store
        self.vector_store = VectorStore(embedding_dim)
        print("✓ Vector store initialized")

        # Document retriever
        self.document_retriever = DocumentRetriever(self.vector_store, self.embedding_generator)
        print("✓ Document retriever initialized")

        # Chat interface
        try:
            self.chat = ChatInterface(
                self.document_retriever,
                llm_provider=llm_provider,
                model_name=model_name
            )
            print("✓ Chat interface initialized")
        except Exception as e:
            print(f"✗ Chat interface failed: {e}")
            print("  Falling back to simple mode...")
            self.chat = ChatInterface(
                self.document_retriever,
                llm_provider="simple"
            )

        self.current_path = None
        print("\n" + "=" * 70 + "\n")

    def load_files_from_explorer(self, recursive: bool = False):
        """
        Load files from the active Windows Explorer window.

        Args:
            recursive: Whether to load files recursively
        """
        if self.explorer is None:
            print("Explorer detection not available on this platform.")
            return False

        print("Detecting active Windows Explorer window...")
        path = self.explorer.get_active_explorer_path()

        if not path:
            print("No active Windows Explorer window detected.")
            print("Please open a Windows Explorer window and try again.")
            return False

        return self.load_files_from_path(path, recursive)

    def load_files_from_path(self, path: str, recursive: bool = False):
        """
        Load files from a specific path.

        Args:
            path: Directory path
            recursive: Whether to load files recursively

        Returns:
            bool: True if successful
        """
        print(f"\nLoading files from: {path}")
        print(f"Recursive: {recursive}\n")

        if self.explorer:
            file_paths = self.explorer.get_files_in_path(path, recursive)
        else:
            # Fallback for non-Windows systems
            from pathlib import Path
            path_obj = Path(path)
            if recursive:
                file_paths = [str(p) for p in path_obj.rglob('*') if p.is_file()]
            else:
                file_paths = [str(p) for p in path_obj.iterdir() if p.is_file()]

        if not file_paths:
            print("No files found in the specified path.")
            return False

        print(f"Found {len(file_paths)} files")

        # Process files
        print("\nProcessing files...")
        documents = self.file_processor.process_files(file_paths)

        if not documents:
            print("No documents could be processed.")
            return False

        print(f"Generated {len(documents)} document chunks")

        # Clear previous documents
        self.document_retriever.clear()

        # Add to retriever (this will generate embeddings)
        self.document_retriever.add_documents(documents)

        self.current_path = path
        print(f"\n✓ Successfully loaded {len(file_paths)} files!")
        return True

    def interactive_chat(self):
        """Start an interactive chat session."""
        if self.vector_store.get_stats()['num_documents'] == 0:
            print("No documents loaded. Please load files first.")
            return

        print("\n" + "=" * 70)
        print(" Interactive Chat Mode".center(70))
        print("=" * 70)
        print("\nType your questions below. Commands:")
        print("  - 'quit' or 'exit': Exit chat mode")
        print("  - 'clear': Clear conversation history")
        print("  - 'stats': Show vector store statistics")
        print("=" * 70 + "\n")

        while True:
            try:
                # Get user input
                query = input("\nYou: ").strip()

                if not query:
                    continue

                # Handle commands
                if query.lower() in ['quit', 'exit', 'q']:
                    print("\nExiting chat mode...")
                    break

                if query.lower() == 'clear':
                    self.chat.clear_history()
                    print("\nConversation history cleared.")
                    continue

                if query.lower() == 'stats':
                    stats = self.vector_store.get_stats()
                    print(f"\nVector Store Statistics:")
                    print(f"  Documents: {stats['num_documents']}")
                    print(f"  Embedding dimension: {stats['embedding_dimension']}")
                    continue

                # Process query
                print("\nThinking...")
                response, sources = self.chat.chat(query, top_k=5, show_sources=True)

                # Display response
                format_chat_response(response, sources, show_sources=True)

            except KeyboardInterrupt:
                print("\n\nExiting chat mode...")
                break
            except Exception as e:
                print(f"\nError: {e}")
                import traceback
                traceback.print_exc()

    def run_cli(self):
        """Run the command-line interface."""
        print("Windows File Chat CLI")
        print("=" * 70)
        print("\nOptions:")
        print("  1. Load files from active Explorer window")
        print("  2. Load files from specific path")
        print("  3. Start chat (if files are loaded)")
        print("  4. Show statistics")
        print("  5. Exit")
        print("=" * 70)

        while True:
            try:
                choice = input("\nSelect option (1-5): ").strip()

                if choice == '1':
                    recursive = input("Load recursively? (y/n): ").strip().lower() == 'y'
                    self.load_files_from_explorer(recursive)

                elif choice == '2':
                    path = input("Enter directory path: ").strip()
                    if path:
                        recursive = input("Load recursively? (y/n): ").strip().lower() == 'y'
                        self.load_files_from_path(path, recursive)

                elif choice == '3':
                    self.interactive_chat()

                elif choice == '4':
                    stats = self.vector_store.get_stats()
                    print(f"\nVector Store Statistics:")
                    print(f"  Documents: {stats['num_documents']}")
                    print(f"  Embedding dimension: {stats['embedding_dimension']}")
                    if self.current_path:
                        print(f"  Current path: {self.current_path}")

                elif choice == '5' or choice.lower() in ['quit', 'exit', 'q']:
                    print("\nGoodbye!")
                    break

                else:
                    print("Invalid option. Please select 1-5.")

            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break
            except Exception as e:
                print(f"\nError: {e}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Windows File Chat - Chat with files using EmbeddingGemma"
    )
    parser.add_argument(
        '--path',
        type=str,
        help='Directory path to load files from'
    )
    parser.add_argument(
        '--recursive',
        action='store_true',
        help='Load files recursively'
    )
    parser.add_argument(
        '--embedding-dim',
        type=int,
        choices=[128, 256, 512, 768],
        default=256,
        help='Embedding dimension (default: 256)'
    )
    parser.add_argument(
        '--llm-provider',
        type=str,
        choices=['ollama', 'openai', 'huggingface', 'simple'],
        default='simple',
        help='LLM provider (default: simple)'
    )
    parser.add_argument(
        '--model-name',
        type=str,
        help='LLM model name (provider-specific)'
    )
    parser.add_argument(
        '--chunk-size',
        type=int,
        default=1000,
        help='Text chunk size (default: 1000)'
    )
    parser.add_argument(
        '--chunk-overlap',
        type=int,
        default=200,
        help='Chunk overlap (default: 200)'
    )

    args = parser.parse_args()

    try:
        # Initialize app
        app = WindowsFileChatApp(
            embedding_dim=args.embedding_dim,
            llm_provider=args.llm_provider,
            model_name=args.model_name,
            chunk_size=args.chunk_size,
            chunk_overlap=args.chunk_overlap
        )

        # Load files if path provided
        if args.path:
            app.load_files_from_path(args.path, args.recursive)
            app.interactive_chat()
        else:
            # Run CLI
            app.run_cli()

    except KeyboardInterrupt:
        print("\n\nInterrupted by user. Goodbye!")
    except Exception as e:
        print(f"\nFatal error: {e}")
        import traceback
        traceback.print_exc()
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
