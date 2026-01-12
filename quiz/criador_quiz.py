import json
from google import genai
from dotenv import load_dotenv

load_dotenv()

#configurando IA
client = genai.Client()



json_usuario = {
  "user_id": "u_39481",
  "basic_info": {
    "username": "iago_dev",
    "experience_level": "intermediate",
    "primary_goal": "backend_developer"
  },

  "languages": [
    {
      "name": "Python",
      "proficiency": 78,
      "last_used_days_ago": 2
    },
    {
      "name": "Java",
      "proficiency": 65,
      "last_used_days_ago": 14
    }
  ],

  "technologies": {
    "data_structures": {
      "arrays": 82,
      "hash_maps": 75,
      "stacks": 68,
      "queues": 60
    },
    "data_handling": {
      "dataframes": 70,
      "json": 85,
      "csv": 72
    },
    "programming_concepts": {
      "loops": 90,
      "conditionals": 88,
      "functions": 80,
      "oop": 65,
      "recursion": 40
    }
  },

  "performance_metrics": {
    "total_challenges_completed": 47,
    "success_rate": 0.74,
    "average_time_minutes": 38,
    "consistency_score": 0.81
  },

  "recent_difficulties": [
    {
      "area": "recursion",
      "severity": "high",
      "last_detected_days_ago": 5
    },
    {
      "area": "time_complexity",
      "severity": "medium",
      "last_detected_days_ago": 12
    }
  ],

  "preferred_challenge_types": [
    "implementation",
    "debugging",
    "refactoring"
  ],

  "anti_cheat_signals": {
    "suspicious_patterns": False,
    "manual_review_required": False
  },

  "learning_constraints": {
    "avoid_topics": ["concurrency", "distributed_systems"],
    "allowed_libraries": ["standard_library_only"]
  },

  "last_updated": "2026-01-08"
}



prompt= """Você é um gerador de desafios técnicos de programação para um sistema de avaliação adaptativa.

Sua missão é criar UM desafio técnico personalizado com base EXCLUSIVAMENTE
no perfil do usuário fornecido abaixo.

==============================
PERFIL DO USUÁRIO (JSON)
==============================
{json.dumps(json_usuario, indent=2, ensure_ascii=False)}

==============================
INSTRUÇÕES OBRIGATÓRIAS
==============================

- O desafio DEVE respeitar rigorosamente:
  • Linguagens listadas no perfil
  • Tecnologias e conceitos dominados
  • Pontuação atual e nível estimado
  • Histórico resumido de desempenho

- Ajuste a dificuldade para desafiar o usuário sem extrapolar o nível.
- Evite conceitos não listados no perfil.
- Não repita desafios comuns ou padrões triviais.
- O desafio deve ser resolvível em até 30–60 minutos.
- Não utilize bibliotecas externas não padrão.
- Não exija internet, arquivos externos ou input interativo.
- O enunciado deve ser claro, técnico e não ambíguo.

==============================
TAREFAS
==============================

1️⃣ Gere o ENUNCIADO do desafio, contendo:
- Contexto técnico breve
- Objetivo exato da função ou lógica
- Assinatura esperada da função
- Restrições e regras
- Exemplo simples de entrada e saída

2️⃣ Gere CASOS DE TESTE estruturados:
- Casos básicos
- Casos de borda
- Casos extremos

Cada teste deve conter:
- Inputs explícitos
- Output esperado
- Descrição do que o teste valida

Os outputs devem ser determinísticos e comparáveis programaticamente.

3️⃣ Defina CRITÉRIOS DE AVALIAÇÃO:
- Correção funcional
- Clareza e organização do código
- Uso adequado das estruturas esperadas
- Complexidade compatível com o nível do usuário

4️⃣ Defina a PONTUAÇÃO BASE:
- Pontuação máxima do desafio
- Percentual para correção funcional
- Percentual para qualidade estrutural

==============================
FORMATO DE SAÍDA (OBRIGATÓRIO)
==============================

Retorne APENAS um JSON válido no formato abaixo.
Não inclua explicações, comentários ou solução do desafio.

{
  "challenge": {
    "title": "",
    "description": "",
    "function_signature": "",
    "constraints": [],
    "example": {
      "input": "",
      "output": ""
    }
  },
  "tests": [
    {
      "description": "",
      "input": {},
      "expected_output": ""
    }
  ],
  "evaluation_criteria": {
    "functional_correctness": "",
    "code_quality": "",
    "complexity_expectation": ""
  },
  "scoring": {
    "max_points": 0,
    "functional_weight": 0,
    "quality_weight": 0
  }
}
"""

json_schema = {
  "type": "object",
  "properties": {
    "challenge": {
      "type": "object",
      "properties": {
        "title": {
          "type": "string",
          "description": "Título curto e objetivo do desafio"
        },
        "description": {
          "type": "string",
          "description": "Enunciado completo do desafio"
        },
        "function_signature": {
          "type": "string",
          "description": "Assinatura esperada da função a ser implementada"
        },
        "constraints": {
          "type": "array",
          "items": {
            "type": "string"
          },
          "description": "Lista de restrições do desafio"
        },
        "example": {
          "type": "object",
          "properties": {
            "input": {
              "type": "string",
              "description": "Exemplo de entrada"
            },
            "output": {
              "type": "string",
              "description": "Exemplo de saída correspondente"
            }
          },
          "required": ["input", "output"]
        }
      },
      "required": ["title", "description", "function_signature", "constraints", "example"]
    },

    "tests": {
      "type": "array",
      "description": "Lista de casos de teste automatizados",
      "items": {
        "type": "object",
        "properties": {
          "description": {
            "type": "string",
            "description": "O que este teste valida"
          },
          "input": {
            "type": "object",
            "description": "Parâmetros de entrada do teste"
          },
          "expected_output": {
            "type": ["string", "number", "array", "object", "boolean", "null"],
            "description": "Saída esperada para o teste"
          }
        },
        "required": ["description", "input", "expected_output"]
      }
    },

    "evaluation_criteria": {
      "type": "object",
      "properties": {
        "functional_correctness": {
          "type": "string",
          "description": "Critérios para avaliar se a solução funciona corretamente"
        },
        "code_quality": {
          "type": "string",
          "description": "Critérios de clareza, organização e boas práticas"
        },
        "complexity_expectation": {
          "type": "string",
          "description": "Expectativa de complexidade lógica/algorítmica"
        }
      },
      "required": ["functional_correctness", "code_quality", "complexity_expectation"]
    },

    "scoring": {
      "type": "object",
      "properties": {
        "max_points": {
          "type": "number",
          "description": "Pontuação máxima do desafio"
        },
        "functional_weight": {
          "type": "number",
          "description": "Peso da correção funcional (0 a 1)"
        },
        "quality_weight": {
          "type": "number",
          "description": "Peso da qualidade do código (0 a 1)"
        }
      },
      "required": ["max_points", "functional_weight", "quality_weight"]
    }
  },
  "required": ["challenge", "tests", "evaluation_criteria", "scoring"]
}


#pessoa a resposta a partir do prompt
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt
)

# A resposta de texto deve ser uma string JSON válida

raw_text = response.text.strip()

#extrai o JSON da resposta
def extract_json(text):
    #descubro o fim e o começo do JSON
    start = text.find("{")
    end = text.rfind("}") + 1
    #se não encontrar, erro
    if start == -1 or end == -1:
        raise ValueError("JSON não encontrado na resposta")
    #retorno o JSON extraído
    return json.loads(text[start:end])

quiz_data = extract_json(raw_text)
REQUIRED_FIELDS = ["challenge", "tests", "evaluation_criteria", "scoring"]

for field in REQUIRED_FIELDS:
    if field not in quiz_data:
        raise ValueError(f"Campo obrigatório ausente: {field}")
with open("quiz_gerado.json", "w", encoding="utf-8") as f:
    json.dump(quiz_data, f, indent=2, ensure_ascii=False)