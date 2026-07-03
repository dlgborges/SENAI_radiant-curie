import os
import uuid
from datetime import datetime
from pathlib import Path
from PIL import Image
from config.settings import UPLOAD_DIR
from utils.logger import logger

class StorageService:
    def __init__(self, upload_dir: Path = UPLOAD_DIR):
        self.upload_dir = upload_dir
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def save_image(self, img_bytes: bytes, original_filename: str = "capture.jpg") -> str:
        """Saves image bytes to the uploads folder and returns the relative file path."""
        try:
            # Generate unique filename using timestamp and short UUID
            ext = os.path.splitext(original_filename)[1] or ".jpg"
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = str(uuid.uuid4())[:8]
            filename = f"img_{timestamp}_{unique_id}{ext}"
            
            file_path = self.upload_dir / filename
            
            # Write bytes to file
            with open(file_path, "wb") as f:
                f.write(img_bytes)
                
            logger.info(f"Image stored locally at {file_path}")
            
            # Return relative path for database storage compatibility (OS-agnostic with forward slashes)
            return f"data/uploads/{filename}"
        except Exception as e:
            logger.error(f"Error saving image: {e}")
            raise e

    def save_pil_image(self, pil_img: Image.Image, original_filename: str = "capture.jpg") -> str:
        """Saves a PIL Image to the uploads folder and returns the relative path."""
        try:
            ext = os.path.splitext(original_filename)[1] or ".jpg"
            if ext.lower() not in [".jpg", ".jpeg", ".png"]:
                ext = ".jpg"
                
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_id = str(uuid.uuid4())[:8]
            filename = f"img_{timestamp}_{unique_id}{ext}"
            
            file_path = self.upload_dir / filename
            
            # Save PIL Image
            pil_img.save(file_path)
            logger.info(f"PIL Image stored locally at {file_path}")
            
            return f"data/uploads/{filename}"
        except Exception as e:
            logger.error(f"Error saving PIL image: {e}")
            raise e

    def delete_image(self, relative_path: str) -> bool:
        """Deletes an image file given its stored relative path."""
        try:
            if not relative_path:
                return False
                
            # Get the path relative to the root project folder
            base_dir = self.upload_dir.parent.parent
            full_path = base_dir / relative_path
            
            if full_path.exists() and full_path.is_file():
                os.remove(full_path)
                logger.info(f"Deleted image file {full_path}")
                return True
                
            logger.warning(f"File {full_path} not found for deletion")
            return False
        except Exception as e:
            logger.error(f"Error deleting image file: {e}")
            return False
