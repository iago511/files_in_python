import json
from shutil import copy
import copy
from time import time
from google import genai
from dotenv import load_dotenv
import time


load_dotenv()

#configurando IA
client = genai.Client()

#get the code from the json resposta
try:
     # Open the file in read mode ('r')
        with open("quiz/resposta.json", 'r') as file:
            # Use json.load() to deserialize the file content
            data = json.load(file)
except FileNotFoundError:
        print(f"Error: The file 'resposta.json' was not found.")
except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from the file 'resposta.json'.")
try:
     # Open the file in read mode ('r')
        with open("quiz_gerado.json", 'r') as file:
            # Use json.load() to deserialize the file content
            teste = json.load(file)
except FileNotFoundError:
        print(f"Error: The file 'resposta.json' was not found.")
except json.JSONDecodeError:
        print(f"Error: Could not decode JSON from the file 'resposta.json'.")






#roda o codigo do usuario em um sandbox
def run_user_code(code: str, entry_function: str):
    # Criar um ambiente seguro para executar o código do usuário
    sandbox_globals = {
        "__builtins__": {
            "len": len, 
            "range": range, 
            "dict": dict,
            "list": list,
            "str": str,
            "int": int,
            "print": print
        }
    }

    # Espaço local para o código do usuário
    sandbox_locals = {}

    exec(code, sandbox_globals, sandbox_locals)
    # Verificar se a função esperada foi definida
    if entry_function not in sandbox_locals:
        raise ValueError("Função esperada não foi definida")
    # Retornar a função definida pelo usuário
    return sandbox_locals[entry_function]



def run_tests(user_func, tests, timeout=1.0):
    results = []
    passed = 0

    for test in tests:
        test_input = copy.deepcopy(test["input"])
        expected = test["expected_output"]

        start = time.perf_counter()

        try:
            output = user_func(**test_input)
            elapsed = time.perf_counter() - start

            success = output == expected

        except Exception as e:
            elapsed = time.perf_counter() - start
            output = str(e)
            success = False

        results.append({
            "description": test["description"],
            "passed": success,
            "output": output,
            "expected": expected,
            "time_ms": round(elapsed * 1000, 2)
        })

        if success:
            passed += 1

    return {
        "total": len(tests),
        "passed": passed,
        "pass_rate": passed / len(tests),
        "details": results
    }


#definindo os testes
user_func = run_user_code(
    data["code"],
    data["entry_function"]
)

report = run_tests(
    user_func,
    teste["tests"]
)
print(report)


with open("quiz/correcao.json", 'w', encoding='utf-8') as arquivo_json:
    # 4. Usa json.dump() para serializar o dicionário e escrever no arquivo
    # indent=4 para formatar o JSON de forma legível
    json.dump(report, arquivo_json, ensure_ascii=False, indent=4)