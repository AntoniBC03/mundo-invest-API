# Mundo Invest API - Integração Pipefy

Esta API em **FastAPI** gerencia o fluxo de clientes de uma assessoria de investimentos e mapeia as ações simuladas via Mutations GraphQL para o **Pipefy**, aplicando regras de idempotência e de negócio.

---

## 🛠️ Como Executar a API Localmente

1. **Ativar o Ambiente Virtual e Instalar Dependências:**
   ```bash
   .\venv\Scripts\activate
   pip install -r requirements.txt