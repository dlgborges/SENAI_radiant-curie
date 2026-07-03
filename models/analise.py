from datetime import datetime
import json
from sqlalchemy import Column, Integer, String, Float, Text, DateTime
from database.connection import Base

class Analise(Base):
    __tablename__ = "analises"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    image_path = Column(String(500), nullable=False)
    descricao = Column(Text, nullable=True)
    objetos = Column(Text, nullable=True)  # JSON-string list of objects
    quantidade_pessoas = Column(Integer, default=0, nullable=False)
    rostos = Column(Integer, default=0, nullable=False)
    idade = Column(String(100), nullable=True)
    emocao = Column(String(100), nullable=True)
    cores = Column(Text, nullable=True)      # JSON-string of color hex codes
    luminosidade = Column(Float, default=0.0, nullable=False)
    nitidez = Column(Float, default=0.0, nullable=False)
    transcricao = Column(Text, nullable=True)
    json_resultado = Column(Text, nullable=True) # Full structured payload in JSON

    def to_dict(self):
        """Converts model instance to a dictionary, parsing JSON fields."""
        def safe_json_loads(val, default_val):
            if not val:
                return default_val
            try:
                return json.loads(val)
            except Exception:
                return default_val

        return {
            "id": self.id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "image_path": self.image_path,
            "descricao": self.descricao or "Sem descrição",
            "objetos": safe_json_loads(self.objetos, []),
            "quantidade_pessoas": self.quantidade_pessoas,
            "rostos": self.rostos,
            "idade": self.idade or "Não identificada",
            "emocao": self.emocao or "Não identificada",
            "cores": safe_json_loads(self.cores, []),
            "luminosidade": round(self.luminosidade, 2),
            "nitidez": round(self.nitidez, 2),
            "transcricao": self.transcricao or "",
            "json_resultado": safe_json_loads(self.json_resultado, {})
        }
