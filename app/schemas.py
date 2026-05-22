from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

class ClienteCreate(BaseModel):
    cliente_nome: str = Field(..., min_length=2)
    cliente_email: EmailStr
    tipo_solicitacao: str
    valor_patrimonio: float = Field(..., ge=0)

class WebhookInput(BaseModel):
    event_id: str
    card_id: str
    cliente_email: EmailStr
    timestamp: datetime