from datetime import datetime
from typing import List, Optional
from sqlalchemy import or_, and_, desc
from sqlalchemy.orm import Session
from models.analise import Analise
from utils.logger import logger

class AnaliseRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, analise: Analise) -> Optional[Analise]:
        """Insert a new analysis record into the database."""
        try:
            self.db.add(analise)
            self.db.commit()
            self.db.refresh(analise)
            logger.info(f"Analysis saved successfully with ID {analise.id}")
            return analise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating analysis record: {e}")
            return None

    def get_all(
        self, 
        search: Optional[str] = None, 
        start_date: Optional[datetime.date] = None, 
        end_date: Optional[datetime.date] = None
    ) -> List[Analise]:
        """Retrieve analyses with optional keyword searching and date-range filtering."""
        try:
            query = self.db.query(Analise)
            filters = []

            # Keyword search filters (covers description and objects list text)
            if search:
                search_term = f"%{search}%"
                filters.append(
                    or_(
                        Analise.descricao.ilike(search_term),
                        Analise.objetos.ilike(search_term),
                        Analise.transcricao.ilike(search_term)
                    )
                )

            # Date filtering
            if start_date:
                # Convert date to start of day
                start_dt = datetime.combine(start_date, datetime.min.time())
                filters.append(Analise.created_at >= start_dt)
            
            if end_date:
                # Convert date to end of day
                end_dt = datetime.combine(end_date, datetime.max.time())
                filters.append(Analise.created_at <= end_dt)

            if filters:
                query = query.filter(and_(*filters))

            # Order by most recent capture first
            return query.order_by(desc(Analise.created_at)).all()
        except Exception as e:
            logger.error(f"Error retrieving analysis records: {e}")
            return []

    def get_by_id(self, analise_id: int) -> Optional[Analise]:
        """Fetch a single analysis by its primary key ID."""
        try:
            return self.db.query(Analise).filter(Analise.id == analise_id).first()
        except Exception as e:
            logger.error(f"Error fetching analysis with ID {analise_id}: {e}")
            return None

    def delete(self, analise_id: int) -> bool:
        """Delete an analysis record from the database."""
        try:
            analise = self.get_by_id(analise_id)
            if analise:
                self.db.delete(analise)
                self.db.commit()
                logger.info(f"Deleted analysis record with ID {analise_id}")
                return True
            logger.warning(f"Analysis record with ID {analise_id} not found for deletion")
            return False
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting analysis record with ID {analise_id}: {e}")
            return False

    def update_transcription(self, analise_id: int, text: str) -> bool:
        """Update the audio transcription field for a specific analysis."""
        try:
            analise = self.get_by_id(analise_id)
            if analise:
                analise.transcricao = text
                self.db.commit()
                logger.info(f"Updated transcription for analysis ID {analise_id}")
                return True
            return False
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating transcription for analysis ID {analise_id}: {e}")
            return False

    def delete_transcription(self, analise_id: int) -> bool:
        """Clear (delete) the transcription content for a specific analysis."""
        try:
            analise = self.get_by_id(analise_id)
            if analise:
                analise.transcricao = ""
                self.db.commit()
                logger.info(f"Deleted transcription for analysis ID {analise_id}")
                return True
            return False
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting transcription for analysis ID {analise_id}: {e}")
            return False
