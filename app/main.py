from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import Base, engine, get_db
from app.models import Cliente, WebhookProcessedEvent

app = FastAPI(title="Mundo Invest - Interno & Pipefy Integration")

# SIMULAÇÃO GRAPHQL - CONSTANTES COM AS MUTATIONS REAIS DA API DO PIPEFY
MUTATION_CREATE_CARD = """
mutation createCard($input: CreateCardInput!) {
  createCard(input: $input) {
    card {
      id
      title
    }
  }
}
"""

MUTATION_UPDATE_CARD_FIELD = """
mutation updateCardField($input: UpdateCardFieldInput!) {
  updateCardField(input: $input) {
    clientMutationId
  }
}
"""

@app.post("/clientes", status_code=status.HTTP_201_CREATED)
def create_cliente(payload: dict, db: Session = Depends(get_db)):
    # Validação simples de campos obrigatórios e e-mail
    nome = payload.get("cliente_nome")
    email = payload.get("cliente_email")
    tipo_solicitacao = payload.get("tipo_solicitacao")
    valor_patrimonio = payload.get("valor_patrimonio")
    
    if not all([nome, email, tipo_solicitacao, valor_patrimonio is not None]):
        raise HTTPException(status_code=400, detail="Campos obrigatórios ausentes")
    if "@" not in str(email):
        raise HTTPException(status_code=400, detail="E-mail inválido")

    # Persistência Local com status inicial exigido: "Aguardando Análise"
    novo_cliente = Cliente(
        nome=nome,
        email=email,
        tipo_solicitacao=tipo_solicitacao,
        valor_patrimonio=float(valor_patrimonio),
        status="Aguardando Análise",
        prioridade="Não definida"
    )
    db.add(novo_cliente)
    db.commit()
    db.refresh(novo_cliente)
    
    # Simulação do payload GraphQL que seria enviado ao Pipefy
    graphql_variables = {
        "input": {
            "pipe_id": 30123456,  # ID fictício do Pipe no Pipefy
            "title": f"Solicitação - {novo_cliente.nome}",
            "fields_attributes": [
                {"field_id": "email_do_cliente", "field_value": novo_cliente.email},
                {"field_id": "tipo_de_solicitacao", "field_value": novo_cliente.tipo_solicitacao},
                {"field_id": "patrimonio", "field_value": str(novo_cliente.valor_patrimonio)}
            ]
        }
    }
    
    return {
        "status": "Sucesso", 
        "cliente_id": novo_cliente.id,
        "pipefy_mutation_simulated": MUTATION_CREATE_CARD,
        "pipefy_variables_simulated": graphql_variables
    }

@app.post("/webhooks/pipefy/card-updated")
def webhook_pipefy(payload: dict, db: Session = Depends(get_db)):
    event_id = payload.get("event_id")
    email = payload.get("cliente_email")
    card_id = payload.get("card_id")
    
    # 1. Idempotência
    ja_processado = db.query(WebhookProcessedEvent).filter(WebhookProcessedEvent.event_id == event_id).first()
    if ja_processado:
        raise HTTPException(status_code=409, detail="Evento já processado")
        
    # 2. Busca Cliente
    cliente = db.query(Cliente).filter(Cliente.email == email).first()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente não encontrado")
        
    # 3. Regra de Negócio estrita do Enunciado (Limite de 200.000)
    if cliente.valor_patrimonio >= 200000:
        prioridade = "prioridade_alta"
    else:
        prioridade = "prioridade_normal"
        
    # Atualiza banco local
    cliente.status = "Processado"
    cliente.prioridade = prioridade
    
    novo_evento = WebhookProcessedEvent(
        event_id=event_id,
        card_id=card_id,
        cliente_email=email,
        status_local="Processado",
        prioridade_definida=prioridade
    )
    db.add(novo_evento)
    db.commit()
    
    # Simulação do payload GraphQL de atualização exigido pelo teste
    graphql_variables_update = {
        "input": {
            "card_id": card_id,
            "field_id": "prioridade_do_cliente",
            "field_value": prioridade
        }
    }
    
    return {
        "status": "Sucesso",
        "prioridade_definida": prioridade,
        "status_local": "Processado",
        "pipefy_mutation_simulated": MUTATION_UPDATE_CARD_FIELD,
        "pipefy_variables_simulated": graphql_variables_update
    }