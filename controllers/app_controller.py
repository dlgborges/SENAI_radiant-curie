import json
from datetime import date
from typing import List, Dict, Any, Optional
from database.connection import SessionLocal
from models.analise import Analise
from repositories.analise_repository import AnaliseRepository
from services.storage import StorageService
from services.image_analysis import ImageAnalysisService
from services.transcription import TranscriptionService
from utils.logger import logger

class AppController:
    def __init__(self):
        self.storage_service = StorageService()
        self.image_analysis_service = ImageAnalysisService()
        self.transcription_service = TranscriptionService()

    def _get_db_session(self):
        """Creates and returns a new database session."""
        return SessionLocal()

    def process_new_capture(
        self, 
        image_bytes: bytes, 
        audio_bytes: Optional[bytes] = None,
        audio_content_type: str = "audio/wav"
    ) -> Optional[Dict[str, Any]]:
        """
        Orchestrates the entire capture pipeline:
        1. Save image to disk.
        2. Run OpenCV image analysis.
        3. Run audio transcription (if audio is provided).
        4. Save everything to the database.
        """
        db = self._get_db_session()
        repository = AnaliseRepository(db)
        saved_image_path = None
        
        try:
            # 1. Save captured image to file storage
            saved_image_path = self.storage_service.save_image(image_bytes, "webcam_capture.jpg")
            
            # 2. Run Computer Vision analysis
            cv_results = self.image_analysis_service.analyze_image(image_bytes)
            
            # 3. Transcribe audio if provided
            transcription = ""
            if audio_bytes and len(audio_bytes) > 0:
                transcription = self.transcription_service.transcribe(audio_bytes, audio_content_type)
            
            # 4. Assemble database model
            analise = Analise(
                image_path=saved_image_path,
                descricao=cv_results["descricao"],
                objetos=json.dumps(cv_results["objetos"]),
                quantidade_pessoas=cv_results["qty_people"],
                rostos=cv_results["faces"],
                idade=cv_results["idade"],
                emocao=cv_results["emocao"],
                cores=json.dumps(cv_results["colors"]),
                luminosidade=cv_results["luminosidade"]["value"],
                nitidez=cv_results["sharpness"]["value"],
                transcricao=transcription,
                json_resultado=json.dumps(cv_results)
            )
            
            # 5. Persist to DB using repository
            saved_record = repository.create(analise)
            
            if saved_record:
                return saved_record.to_dict()
            else:
                # If DB save failed, clean up the written file
                logger.error("DB persistence failed. Deleting written image file to prevent leakage.")
                self.storage_service.delete_image(saved_image_path)
                return None
                
        except Exception as e:
            logger.error(f"Error processing new capture: {e}")
            if saved_image_path:
                self.storage_service.delete_image(saved_image_path)
            return None
        finally:
            db.close()

    def get_history(
        self, 
        search_query: Optional[str] = None, 
        start_date: Optional[date] = None, 
        end_date: Optional[date] = None
    ) -> List[Dict[str, Any]]:
        """Fetches and returns filtered analysis history as a list of dictionaries."""
        db = self._get_db_session()
        repository = AnaliseRepository(db)
        try:
            records = repository.get_all(search_query, start_date, end_date)
            return [rec.to_dict() for rec in records]
        except Exception as e:
            logger.error(f"Failed to fetch history: {e}")
            return []
        finally:
            db.close()

    def delete_analysis(self, analysis_id: int) -> bool:
        """Deletes both database record and corresponding image file."""
        db = self._get_db_session()
        repository = AnaliseRepository(db)
        try:
            # Get the record first to read the file path
            record = repository.get_by_id(analysis_id)
            if not record:
                logger.warning(f"No record found with ID {analysis_id} for deletion.")
                return False
                
            image_path = record.image_path
            
            # Delete from DB
            db_success = repository.delete(analysis_id)
            
            if db_success:
                # Delete corresponding image file from disk
                self.storage_service.delete_image(image_path)
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete analysis ID {analysis_id}: {e}")
            return False
        finally:
            db.close()

    def add_audio_to_analysis(
        self, 
        analysis_id: int, 
        audio_bytes: bytes, 
        content_type: str = "audio/wav"
    ) -> bool:
        """Transcribes new audio and appends/updates it on an existing record."""
        db = self._get_db_session()
        repository = AnaliseRepository(db)
        try:
            transcription = self.transcription_service.transcribe(audio_bytes, content_type)
            if transcription:
                return repository.update_transcription(analysis_id, transcription)
            return False
        except Exception as e:
            logger.error(f"Failed to add audio to analysis ID {analysis_id}: {e}")
            return False
        finally:
            db.close()

    def delete_audio_from_analysis(self, analysis_id: int) -> bool:
        """Removes the transcription content from an existing record."""
        db = self._get_db_session()
        repository = AnaliseRepository(db)
        try:
            return repository.delete_transcription(analysis_id)
        except Exception as e:
            logger.error(f"Failed to delete audio from analysis ID {analysis_id}: {e}")
            return False
        finally:
            db.close()
