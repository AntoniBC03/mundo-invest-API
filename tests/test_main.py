import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.models import Cliente, WebhookProcessedEvent
from app.main import app as fastapi_app

# Banco em memória compartilhada
SQLALCHEMY_DATABASE_URL = "sqlite:///file:testmemdb?mode=memory&cache=shared"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function", autouse=True)
def setup_database():
    Base.metadata.create_all(bind=engine)
    Cliente.metadata.create_all(bind=engine)
    WebhookProcessedEvent.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    Cliente.metadata.drop_all(bind=engine)
    WebhookProcessedEvent.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def db_session():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()

@pytest.fixture(scope="function")
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    fastapi_app.dependency_overrides[get_db] = override_get_db
    yield TestClient(fastapi_app)
    fastapi_app.dependency_overrides.clear()

def test_create_cliente_valido(client):
    payload = {
        "cliente_nome": "João Silva",
        "cliente_email": "joao.silva@example.com",
        "tipo_solicitacao": "Atualização cadastral",
        "valor_patrimonio": 250000
    }
    response = client.post("/clientes", json=payload)
    assert response.status_code == 201
    assert "cliente_id" in response.json()
    assert "pipefy_mutation_simulated" in response.json()

def test_webhook_prioridade_alta(client):
    client.post("/clientes", json={
        "cliente_nome": "João Silva",
        "cliente_email": "joao.silva@example.com",
        "tipo_solicitacao": "Atualização cadastral",
        "valor_patrimonio": 200000  # Limite exato
    })
    
    webhook_payload = {
        "event_id": "evt_123",
        "card_id": "card_456",
        "cliente_email": "joao.silva@example.com",
        "timestamp": "2026-05-18T12:00:00Z"
    }
    response = client.post("/webhooks/pipefy/card-updated", json=webhook_payload)
    assert response.status_code == 200
    assert response.json()["prioridade_definida"] == "prioridade_alta"

def test_webhook_idempotencia_duplicada(client):
    client.post("/clientes", json={
        "cliente_nome": "Marcos Normal",
        "cliente_email": "marcos@example.com",
        "tipo_solicitacao": "Atualização cadastral",
        "valor_patrimonio": 50000
    })
    
    webhook_payload = {
        "event_id": "evt_duplicate",
        "card_id": "card_789",
        "cliente_email": "marcos@example.com",
        "timestamp": "2026-05-18T12:00:00Z"
    }
    
    resp1 = client.post("/webhooks/pipefy/card-updated", json=webhook_payload)
    assert resp1.status_code == 200
    
    resp2 = client.post("/webhooks/pipefy/card-updated", json=webhook_payload)
    assert resp2.status_code == 409