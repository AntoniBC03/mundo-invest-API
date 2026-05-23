# Mundo Invest API - Integração Pipefy

Esta API em **FastAPI** gerencia o fluxo de clientes de uma assessoria de investimentos e mapeia as ações simuladas via Mutations GraphQL para o **Pipefy**, aplicando regras de idempotência e de negócio.

---

## 🛠️ Como Executar a API Localmente

1. **Ativar o Ambiente Virtual e Instalar Dependências:**
   ```bash
   .\venv\Scripts\activate
   pip install -r requirements.txt

Iniciar o Servidor:
    uvicorn app.main:app --reload

Executar a Suite de Testes Automatizados:
    python -m pytest

📬 Exemplos de Requisição (curl)
1. Criar Cliente
    curl -X POST "[http://127.0.0.1:8000/clientes](http://127.0.0.1:8000/clientes)" \
     -H "Content-Type: application/json" \
     -d "{\"cliente_nome\": \"João Silva\", \"cliente_email\": \"joao.silva@example.com\", \"tipo_solicitacao\": \"Atualização cadastral\", \"valor_patrimonio\": 250000}"

2. Simulação de Webhook (Atualização de Card)
    curl -X POST "[http://127.0.0.1:8000/webhooks/pipefy/card-updated](http://127.0.0.1:8000/webhooks/pipefy/card-updated)" \
     -H "Content-Type: application/json" \
     -d "{\"event_id\": \"evt_123\", \"card_id\": \"card_456\", \"cliente_email\": \"joao.silva@example.com\", \"timestamp\": \"2026-05-18T12:00:00Z\"}"


☁️ Visão de Produção (Arquitetura na AWS)
Para escalar esta aplicação na nuvem suportando milhões de eventos de webhooks com alta resiliência, a arquitetura recomendada substitui o servidor tradicional por uma estrutura Serverless:

Porta de Entrada (API Gateway): Gerencia as rotas HTTP expostas para receber os webhooks do Pipefy e as requisições de clientes, controlando limites de requisições e segurança.

Processamento (AWS Lambda): As rotas do FastAPI são executadas como funções Serverless AWS Lambda (usando adaptadores como o Mangum). O Lambda escala horizontalmente de forma automática para cada webhook recebido.

Banco de Dados Relacional Escalável (Amazon RDS PostgreSQL): Para manter o suporte ao ACID e relacionamentos complexos de clientes, é utilizado o RDS com Multi-AZ para alta disponibilidade. A tabela de Idempotência (webhook_processed_events) pode ser movida para o Amazon DynamoDB devido à sua velocidade de leitura e escrita por chave primária.