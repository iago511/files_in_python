import PyPDF2
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv



caminho_arquivo= "pedido.txt"

#abrir arquivo pdf
with open('pedido.txt') as arquivo_lido2:        
    String_com_dados_do_arquivo2 = arquivo_lido2.read()       
    texto = String_com_dados_do_arquivo2

load_dotenv()
try:
    client = genai.Client()
except Exception as e:
    print(f"Erro ao inicializar o cliente Gemini: {e}")
    exit()


json_schema = {
    "type": "object",
    "properties": {
        "titulo": {
            "type": "string",
            "description": "Título da vaga ou projeto"
        },

        "descricao": {
            "type": "string",
            "description": "Descrição geral da necessidade"
        },

        "senioridade_desejada": {
            "type": "string",
            "enum": ["junior", "pleno", "senior", "indefinido"]
        },

        "modalidade": {
            "type": "string",
            "enum": ["remoto", "presencial", "hibrido", "indefinido"]
        },

        "valor": {
            "type": "number",
            "description": "Valor em reais (BRL). Use null se não estiver definido."
        },

        "prazo": {
            "type": "number",
            "description": "Prazo em dias. Use null se não estiver definido."
        },

        "contrato": {
            "type": "string",
            "enum": ["clt", "pj", "freelancer", "indefinido"]
        },

        "escopo": {
            "type": "string",
            "description": "Escopo do projeto ou atividades esperadas"
        },

        "tecnologias": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Tecnologias citadas no texto"
        },

        "areas_atuacao": {
            "type": "array",
            "items": {"type": "string"},
            "description": "Áreas de atuação do projeto ou da empresa"
        }
    },

    "required": [
        "titulo",
        "descricao",
        "modalidade",
        "contrato",
        "tecnologias"
    ]
}



prompt= f"""
Você é um sistema de extração e normalização de dados.

Receberá um texto informal escrito por um dono de empresa descrevendo uma vaga ou projeto.

Regras:
- NÃO invente informações
- Se valor ou prazo não estiverem explicitamente definidos com números, retorne null
- NÃO use 0 ou valores negativos para representar ausência
- Normalize valores, prazos e listas
- Retorne APENAS um JSON válido
- Siga exatamente o schema abaixo

{json_schema}

Texto de entrada:
{texto}
"""



config = types.GenerateContentConfig(
    response_mime_type="application/json",
    response_schema=json_schema,
)

try:
    print("Analisando a quest...")
    response = client.models.generate_content(
        model='gemini-2.5-flash', # Modelo rápido e ideal para tarefas de extração
        contents=prompt,
        config=config,
    )

    # A resposta de texto deve ser uma string JSON válida
    json_resultado = response.text
    dados_curriculo = json.loads(json_resultado)

    # --- 6. Exibir o Resultado ---
    print("\n\nResultado JSON Preenchido ---")
    print(json.dumps(dados_curriculo, indent=2, ensure_ascii=False))
    json_para_resumo= json.dumps(dados_curriculo)

except Exception as e:
    print(f"\n\nErro ao chamar a API do Gemini")
    print(f"Ocorreu um erro: {e}")