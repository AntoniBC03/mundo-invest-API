from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from app.database import Base

class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    tipo_solicitacao = Column(String)
    valor_patrimonio = Column(Float)
    status = Column(String, default="Pendente")
    prioridade = Column(String, default="Não definida")

class WebhookProcessedEvent(Base):
    __tablename__ = "webhook_processed_events"

    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(String, unique=True, index=True)
    card_id = Column(String, index=True)
    cliente_email = Column(String, index=True)
    processed_at = Column(DateTime, default=datetime.utcnow)
    status_local = Column(String, default="Processado")
    prioridade_definida = Column(String)