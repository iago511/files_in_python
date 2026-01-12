import PyPDF2
import json
from google import genai
from google.genai import types
from dotenv import load_dotenv

#definir caminho pdf
caminho_arquivo= "curriculo_joao_pedro.pdf"

#abrir arquivo pdf
with open(caminho_arquivo, "rb") as arquivo_pdf:
    leitor_pdf = PyPDF2.PdfReader(arquivo_pdf)

    texto = ""
    for pagina in leitor_pdf.pages:
        texto += pagina.extract_text() + "\n"



load_dotenv()
try:
    client = genai.Client()
except Exception as e:
    print(f"Erro ao inicializar o cliente Gemini: {e}")
    exit()


json_schema = {
    "type": "object",
    "properties": {
        "nomeCompleto": {"type": "string"},
        "contatos": {
            "type": "object",
            "properties": {
                "email": {"type": "string"},
                "telefone": {"type": "string"},
                "linkedin": {"type": "string"},
                "github": {"type": "string"},
            }
        },
        "experiencias": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "empresa": {"type": "string"},
                    "cargo": {"type": "string"},
                    "local": {"type": "string"},
                    "inicio": {"type": "string", "description": "Formato MM/AAAA ou AAAA"},
                    "fim": {"type": "string", "description": "Formato MM/AAAA, AAAA, ou 'Atual'"},
                    "descricao": {"type": "string", "description": "Resumo das responsabilidades e conquistas"},
                }
            }
        },
        "habilidades": {
            "type": "object",
            "properties": {
                "linguagens": {"type": "array", "items": {"type": "string"}},
                "frontEnd": {"type": "array", "items": {"type": "string"}},
                "backEnd": {"type": "array", "items": {"type": "string"}},
                "cloudDevops": {"type": "array", "items": {"type": "string"}},
                "bancosDados": {"type": "array", "items": {"type": "string"}},
                "metodologias": {"type": "array", "items": {"type": "string"}},
            }
        },
        "formacao": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "instituicao": {"type": "string"},
                    "curso": {"type": "string"},
                    "inicio": {"type": "string", "description": "Formato MM/AAAA ou AAAA"},
                    "fim": {"type": "string", "description": "Formato MM/AAAA, AAAA, ou 'Atual'"},
                }
            }
        },
        "idiomas": {"type": "array", "items": {"type": "string"}},
        "certificacoes": {"type": "array", "items": {"type": "string"}}
    },
    "required": ["nomeCompleto", "contatos", "experiencias", "habilidades"]
}


prompt= f"""
Você é um extrator preciso de informações de currículos. 
Receba o texto de um currículo e **extraia EXATAMENTE** um JSON seguindo este schema (sem comentários, sem texto adicional):

- nome (string)
- email (string)
- telefone (string|null)
- linkedin (string|null)
- github (string|null)
- resumo_profissional (string|null)
- areas_atuacao (array of strings)
- experiencias (array of objetos com campos: empresa, cargo, inicio, fim, descricao, tecnologias)
- formacao (array de objetos com curso, instituicao, conclusao)
- habilidades_tecnicas (objeto com arrays: linguagens, frontend, backend, banco_dados, cloud)
- certificacoes (array)
- idiomas (objeto com chaves de idioma e nível)

Regras:
1. Se uma informação não existir, retorne null ou array vazio conforme o schema.
2. Datas podem ficar em formato livre (ex: "Jan/2020", "2020-01").
3. Não invente nada — se não estiver no texto, deixe vazio/null.
4. Saída: **APENAS** o JSON (nada antes nem depois).

Texto do currículo:
{texto}
"""



config = types.GenerateContentConfig(
    response_mime_type="application/json",
    response_schema=json_schema,
)

try:
    print("Analisando currículo com Gemini...")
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

prompt_resumo = f"""
Você é um(a) redator(a) sênior de Recursos Humanos. Sua tarefa é criar um resumo profissional
de alto impacto para ser usado no topo de um currículo, baseado nos dados JSON fornecidos abaixo.

Diretrizes para o Resumo:
1.  **Formato:** Um único parágrafo conciso (máximo 4-5 frases).
2.  **Foco em RH:** Destaque o número total de anos de experiência (se puder ser inferido ou mencionado), as habilidades técnicas mais relevantes (linguagens de programação, frameworks principais) e a principal área de especialização (ex: Backend, Full-Stack, Cloud).
3.  **Tom:** Profissional, assertivo e focado em resultados.
4.  **Ignore:** Não mencione a palavra "currículo" ou "resumo". Apenas forneça o parágrafo.

Aqui estão os dados estruturados do candidato:
{json_para_resumo}
"""

print("\n\nGerando resumo conciso para RH...")

try:
    response_resumo = client.models.generate_content(
        model='gemini-2.5-flash',
        contents=prompt_resumo,
    )

    resumo_final = response_resumo.text.strip()

    print("\nResumo Profissional")
    print(resumo_final)
    print("-------------------------------------------------")

except Exception as e:
    print(f"\nErro ao gerar o resumo")
    print(f"Ocorreu um erro: {e}")



#DEVOLVER: resumo_final | json_para_resumo