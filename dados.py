import csv
from pathlib import Path

# Define o caminho do arquivo de dados relativo ao script atual
PASTA = Path(__file__).parent
LAMENS = PASTA / "lamens.csv"


def ler_lamen():
    """Lê as linhas brutas do arquivo CSV no modo 'r' (Aula 4)."""
    lamens = []
    try:
        with open(LAMENS, "r", encoding="utf-8", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)
            lamens = [linha for linha in leitor]
    except FileNotFoundError:
        print("O arquivo lamens.csv não foi encontrado.")
    except Exception as erro:
        print("Erro ao ler o arquivo:", erro)

    return lamens


def preparar_lamen(dados_brutos):
    """Limpa os textos e converte a nota para float sem alterar o original (Aula 4)."""
    pratos = []
    for item in dados_brutos:
        copia = item.copy()
        try:
            estrelas = float(copia.get("estrelas", 0))
        except (ValueError, TypeError):
            estrelas = 0.0

        copia.update({
            "variedade": copia.get("variedade", "").strip(),
            "marca": copia.get("marca", "").strip(),
            "estilo": copia.get("estilo", "").strip() ,
            "pais": copia.get("pais", "").strip(),
            "estrelas": estrelas,
        })
        pratos.append(copia)

    return pratos


def carregar_lamens():
    """Interface principal para carregamento dos dados."""
    brutos = ler_lamen()
    return preparar_lamen(brutos)


def calcular_nota_media(lamens):
    """Calcula a nota média ignorando registros sem avaliação (0.0)."""
    notas_validas = [item["estrelas"] for item in lamens if item["estrelas"] > 0]
    if not notas_validas:
        return 0.0
    return sum(notas_validas) / len(notas_validas)


def contar_cinco_estrelas(lamens):
    """Conta a quantidade de lámens com nota 5.0 ou superior."""
    return sum(1 for item in lamens if item["estrelas"] >= 5.0)


def encontrar_polos(lamens):
    """Retorna uma tupla (maior, menor) com os polos de avaliação (Aula 5 - Tuplas e Lambda)."""
    validos = [lamen for lamen in lamens if lamen.get("estrelas", 0) > 0]
    if not validos:
        return None

    maior = max(validos, key=lambda lamen: lamen["estrelas"])
    menor = min(validos, key=lambda lamen: lamen["estrelas"])

    return (maior, menor)


if __name__ == "__main__":
    # Teste de execução individual
    dados_carregados = carregar_lamens()
    if dados_carregados:
        print(f"Sucesso ao carregar. Total de registros: {len(dados_carregados)}")
        print(f"Primeiro item: {dados_carregados[0]}")
    else:
        print("Nenhum dado pôde ser carregado.")