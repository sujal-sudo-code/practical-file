"""File management utilities for handling images and temporary files."""

import os
import shutil
from pathlib import Path
from typing import List, Optional
from datetime import datetime


class FileManagerError(Exception):
    """Raised when file operations fail."""
    pass


class FileManager:
    """Manages file operations including image storage and cleanup."""
    
    TEMP_DIR = Path(__file__).parent.parent.parent / "temp"
    OUTPUT_DIR = Path(__file__).parent.parent.parent / "output"
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
    
    @classmethod
    def ensure_directories(cls) -> None:
        """Ensure required directories exist."""
        cls.TEMP_DIR.mkdir(parents=True, exist_ok=True)
        cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_user_temp_dir(cls, user_id: int) -> Path:
        """Get temporary directory for a user."""
        user_dir = cls.TEMP_DIR / str(user_id)
        user_dir.mkdir(parents=True, exist_ok=True)
        return user_dir
    
    @classmethod
    def save_image(cls, user_id: int, file_path: str) -> Optional[str]:
        """
        Save an image file to user's temp directory.
        
        Args:
            user_id: The user's ID
            file_path: Path to the image file
        
        Returns:
            Path to saved file or None if failed
        """
        try:
            if not os.path.exists(file_path):
                raise FileManagerError(f"Source file not found: {file_path}")
            
            # Check file size
            file_size = os.path.getsize(file_path)
            from ..utils.constants import MAX_IMAGE_SIZE
            if file_size > MAX_IMAGE_SIZE:
                raise FileManagerError(
                    f"Image too large: {file_size / 1024 / 1024:.1f}MB "
                    f"(max {MAX_IMAGE_SIZE / 1024 / 1024:.0f}MB)"
                )
            
            # Rely on filetype for strict binary verification rather than trusting user extension
            import filetype
            kind = filetype.guess(file_path)
            if kind is None:
                raise FileManagerError("Cannot determine file type. File may be corrupted or not an image.")
            
            allowed_pure_exts = [ext.replace('.', '') for ext in cls.ALLOWED_EXTENSIONS]
            if kind.extension not in allowed_pure_exts:
                raise FileManagerError(
                    f"Unsupported binary file format: {kind.extension}. "
                    f"Supported types: {', '.join(allowed_pure_exts)}"
                )
            
            file_ext = "." + kind.extension
            
            # Create destination directory
            user_dir = cls.get_user_temp_dir(user_id)
            
            # Generate unique filename with timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            dest_filename = f"{timestamp}{file_ext}"
            dest_path = user_dir / dest_filename
            
            # Copy file
            shutil.copy2(file_path, dest_path)
            return str(dest_path)
        
        except FileManagerError:
            raise
        except Exception as e:
            raise FileManagerError(f"Failed to save image: {str(e)}")
    
    @classmethod
    def get_user_images(cls, user_id: int) -> List[str]:
        """Get all saved images for a user."""
        user_dir = cls.get_user_temp_dir(user_id)
        
        images = []
        try:
            for file_path in sorted(user_dir.glob("*")):
                if file_path.suffix.lower() in cls.ALLOWED_EXTENSIONS:
                    images.append(str(file_path))
        except Exception as e:
            raise FileManagerError(f"Failed to list images: {str(e)}")
        
        return images
    
    @classmethod
    def cleanup_user_files(cls, user_id: int) -> bool:
        """
        Clean up all temporary files for a user.
        
        Args:
            user_id: The user's ID
        
        Returns:
            True if successful, False otherwise
        """
        try:
            user_dir = cls.get_user_temp_dir(user_id)
            if user_dir.exists():
                shutil.rmtree(user_dir)
            return True
        except Exception as e:
            print(f"Warning: Failed to cleanup user files for {user_id}: {e}")
            return False
    
    @classmethod
    def save_document(cls, user_id: int, doc_bytes: bytes, filename: str) -> str:
        """
        Save a generated document.
        
        Args:
            user_id: The user's ID
            doc_bytes: Document content as bytes
            filename: Name of the document file
        
        Returns:
            Path to saved document
        """
        try:
            # Ensure output directory exists
            cls.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
            
            # Create unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            name_without_ext = filename.rsplit('.', 1)[0]
            final_filename = f"{name_without_ext}_{timestamp}_{user_id}.docx"
            
            file_path = cls.OUTPUT_DIR / final_filename
            
            with open(file_path, 'wb') as f:
                f.write(doc_bytes)
            
            return str(file_path)
        
        except Exception as e:
            raise FileManagerError(f"Failed to save document: {str(e)}")
            
    @classmethod
    def cleanup_all(cls) -> None:
        """Cleanup handler on app exit to sweep remaining temp/output files."""
        try:
            if cls.TEMP_DIR.exists():
                shutil.rmtree(cls.TEMP_DIR)
            if cls.OUTPUT_DIR.exists():
                for f in cls.OUTPUT_DIR.glob('*'):
                    try:
                        f.unlink()
                    except Exception:
                        pass
        except Exception as e:
            print(f"Failed to cleanup on exit: {e}")

import atexit
atexit.register(FileManager.cleanup_all)
