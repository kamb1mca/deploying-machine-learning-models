"""
Windows Explorer Integration Module

This module provides functionality to detect and interact with
the currently active Windows Explorer window.
"""

import os
import sys
from pathlib import Path
from typing import Optional, List

# Windows-specific imports (only available on Windows)
try:
    import win32gui
    import win32con
    import win32com.client
    import pythoncom
    WINDOWS_AVAILABLE = True
except ImportError:
    WINDOWS_AVAILABLE = False
    print("Warning: pywin32 not available. Windows Explorer detection will not work.")


class WindowsExplorerDetector:
    """Detects and retrieves information from active Windows Explorer windows."""

    def __init__(self):
        """Initialize the Windows Explorer detector."""
        if not WINDOWS_AVAILABLE:
            raise RuntimeError(
                "This application requires pywin32 to be installed on Windows. "
                "Please install it using: pip install pywin32"
            )

        if sys.platform != 'win32':
            raise RuntimeError(
                "This application is designed for Windows only. "
                f"Current platform: {sys.platform}"
            )

    def get_active_explorer_path(self) -> Optional[str]:
        """
        Get the path of the currently active (foreground) Windows Explorer window.

        Returns:
            str: The path of the active Explorer window, or None if not found
        """
        try:
            # Get the foreground window
            foreground_window = win32gui.GetForegroundWindow()
            window_title = win32gui.GetWindowText(foreground_window)
            class_name = win32gui.GetClassName(foreground_window)

            # Check if it's an Explorer window
            if class_name == "CabinetWClass" or class_name == "ExploreWClass":
                # Try to get the path from all Explorer windows
                shell = win32com.client.Dispatch("Shell.Application")
                windows = shell.Windows()

                for window in windows:
                    try:
                        # Check if this is the active window by comparing handles
                        if window.HWND == foreground_window:
                            location = window.LocationURL
                            if location:
                                # Convert file:/// URL to normal path
                                path = self._url_to_path(location)
                                return path
                    except Exception as e:
                        continue

            return None

        except Exception as e:
            print(f"Error detecting active Explorer window: {e}")
            return None

    def get_all_explorer_paths(self) -> List[str]:
        """
        Get paths of all open Windows Explorer windows.

        Returns:
            List[str]: List of paths for all open Explorer windows
        """
        paths = []
        try:
            shell = win32com.client.Dispatch("Shell.Application")
            windows = shell.Windows()

            for window in windows:
                try:
                    location = window.LocationURL
                    if location:
                        path = self._url_to_path(location)
                        if path:
                            paths.append(path)
                except Exception:
                    continue

        except Exception as e:
            print(f"Error getting Explorer windows: {e}")

        return paths

    def _url_to_path(self, url: str) -> Optional[str]:
        """
        Convert a Windows file URL to a normal file path.

        Args:
            url: URL in format file:///C:/path/to/folder

        Returns:
            str: Normal file path or None if conversion fails
        """
        try:
            import urllib.parse

            if url.startswith('file:///'):
                # Remove 'file:///' prefix
                path = url[8:]
                # URL decode
                path = urllib.parse.unquote(path)
                # Replace forward slashes with backslashes
                path = path.replace('/', '\\')

                return path

            return None

        except Exception as e:
            print(f"Error converting URL to path: {e}")
            return None

    def get_files_in_path(self, path: str, recursive: bool = False) -> List[str]:
        """
        Get all files in the specified path.

        Args:
            path: Directory path
            recursive: If True, search recursively in subdirectories

        Returns:
            List[str]: List of file paths
        """
        files = []
        path_obj = Path(path)

        if not path_obj.exists():
            print(f"Path does not exist: {path}")
            return files

        if not path_obj.is_dir():
            print(f"Path is not a directory: {path}")
            return files

        try:
            if recursive:
                # Get all files recursively
                for file_path in path_obj.rglob('*'):
                    if file_path.is_file():
                        files.append(str(file_path))
            else:
                # Get files in current directory only
                for file_path in path_obj.iterdir():
                    if file_path.is_file():
                        files.append(str(file_path))

        except Exception as e:
            print(f"Error reading files from path: {e}")

        return files


def main():
    """Test the Windows Explorer detector."""
    try:
        detector = WindowsExplorerDetector()

        print("Windows Explorer Detector Test")
        print("=" * 50)

        # Get active Explorer window
        active_path = detector.get_active_explorer_path()
        if active_path:
            print(f"\nActive Explorer Path: {active_path}")

            # Get files in that path
            files = detector.get_files_in_path(active_path)
            print(f"\nFound {len(files)} files:")
            for i, file in enumerate(files[:10], 1):
                print(f"  {i}. {Path(file).name}")
            if len(files) > 10:
                print(f"  ... and {len(files) - 10} more files")
        else:
            print("\nNo active Explorer window detected.")
            print("Please open a Windows Explorer window and try again.")

        # Get all Explorer windows
        all_paths = detector.get_all_explorer_paths()
        print(f"\n\nAll open Explorer windows ({len(all_paths)}):")
        for i, path in enumerate(all_paths, 1):
            print(f"  {i}. {path}")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
