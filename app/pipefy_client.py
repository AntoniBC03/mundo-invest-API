import logging

logger = logging.getLogger("uvicorn")

class PipefyClient:

    @staticmethod
    def generate_create_card_mutation(nome: str, email: str, patrimonio: float) -> dict:
        mutation = """
        mutation createCard($input: CreateCardInput!) {
          createCard(input: $input) {
            card {
              id
              title
            }
          }
        }
        """
        variables = {
            "input": {
                "pipe_id": 301234567,
                "title": f"Nova Análise Patrimonial - {nome}",
                "fields_attributes": [
                    {"field_id": "email_do_cliente", "field_value": email},
                    {"field_id": "patrimonio_investido", "field_value": str(patrimonio)}
                ]
            }
        }
        return {"query": mutation, "variables": variables}

    @staticmethod
    def generate_update_card_field_mutation(card_id: str, field_id: str, value: str) -> dict:
        mutation = """
        mutation updateCardField($input: UpdateCardFieldInput!) {
          updateCardField(input: $input) {
            card_field {
              value
            }
          }
        }
        """
        variables = {
            "input": {
                "card_id": card_id,
                "field_id": field_id,
                "new_value": value
            }
        }
        return {"query": mutation, "variables": variables}

    def send_to_pipefy_mock(self, payload: dict):
        logger.info(f"\n================ [PIPEFY GRAPHQL MOCK] ================\n"
                    f"Enviando para o Pipefy:\n{payload}\n"
                    f"=======================================================")
        return {"status": "success", "mocked": True}