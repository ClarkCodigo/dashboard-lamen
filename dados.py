import csv
from pathlib import Path

# Define o caminho dos arquivos de dados relativo ao script atual
PASTA       = Path(__file__).parent
LAMENS      = PASTA / "lamens.csv"
FAVORITOS   = PASTA / "favoritos.csv"
COLUNAS     = ("variedade", "marca", "estilo", "pais", "estrelas")


def ler_lamen():
    """Lê as linhas brutas do arquivo CSV no modo 'r'."""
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
    """Limpa os textos e converte a nota para float sem alterar o original."""
    pratos = []
    for item in dados_brutos:
        try:
            estrelas = float(item.get("estrelas", 0))
        except (ValueError, TypeError):
            estrelas = 0.0

        item.update({
            "variedade":    item.get("variedade", "").strip(),
            "marca":        item.get("marca", "").strip(),
            "estilo":       item.get("estilo", "").strip() ,
            "pais":         item.get("pais", "").strip(),
            "estrelas":     estrelas,
        })
        pratos.append(item)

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
    """Conta lámens com nota 5.0 ou superior usando List Comprehension."""
    return len([item for item in lamens if item["estrelas"] >= 5.0])


def encontrar_polos(lamens):
    """Retorna uma tupla (maior, menor) com os polos de avaliação."""
    maior = None
    menor = None

    for lamen in lamens:
        estrelas = lamen.get("estrelas", 0)
        
        if estrelas > 0:
            if maior is None or estrelas > maior["estrelas"]:
                maior = lamen
            
            if menor is None or estrelas < menor["estrelas"]:
                menor = lamen

    if maior is None:
        return None

    return (maior, menor)


def buscar_por_nome(lamens, termo):
    """Busca por variedade usando List Comprehension."""
    if not termo.strip():
        return lamens
    termo = termo.strip().lower()
    return [item for item in lamens if termo in item["variedade"].lower()]


def filtrar_por_pais(lamens, pais):
    """Filtra por país usando List Comprehension."""
    if pais == "Todos":
        return lamens
    return [item for item in lamens if item["pais"] == pais]


def filtrar_por_estilo(lamens, estilo):
    if estilo == "Todos":
        return lamens
    return [item for item in lamens if item["estilo"] == estilo]


def filtrar_por_faixa_estrelas(lamens, faixa):
    min_estrelas, max_estrelas = faixa
    return [item for item in lamens if min_estrelas <= item["estrelas"] <= max_estrelas]


def extrair_unicos(lamens, chave):
    return sorted(set([item[chave] for item in lamens if item.get(chave)]))


def ordenar_lamens(lamens, chave="estrelas", decrescente=True):
    return sorted(lamens, key=lambda item: item[chave], reverse=decrescente)


def carregar_favoritos():
    """Lê os favoritos do arquivo favoritos.csv no modo 'r'."""
    brutos = []
    try:
        with open(FAVORITOS, "r", encoding="utf-8", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)
            brutos = [linha for linha in leitor]
    except FileNotFoundError:
        return []
    except Exception as erro:
        print("Erro ao ler favoritos:", erro)

    return preparar_lamen(brutos)


def adicionar_favorito(lamen):
    """Acrescenta um lámen ao favoritos.csv se ainda não existir."""
    if not any(lamen.values()):
        return False

    favoritos = carregar_favoritos()
    for fav in favoritos:
        if fav["variedade"] == lamen["variedade"] and fav["marca"] == lamen["marca"]:
            return False

    precisa_cabecalho = not FAVORITOS.exists() or FAVORITOS.stat().st_size == 0

    try:
        with open(FAVORITOS, "a", encoding="utf-8", newline="") as arquivo:
            escritor = csv.DictWriter(
                arquivo,
                fieldnames=COLUNAS,
                extrasaction="ignore",
            )
            if precisa_cabecalho:
                escritor.writeheader()
            escritor.writerow(lamen)
        return True
    except OSError as erro:
        print("Erro ao salvar favorito:", erro)
        return False


def reescrever_favoritos(favoritos):
    """Reescreve todo o favoritos.csv no modo 'w' com DictWriter."""
    try:
        with open(FAVORITOS, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=list(COLUNAS))
            escritor.writeheader()
            for item in favoritos:
                copia = item.copy()
                if "avaliacao" in copia:
                    del copia["avaliacao"]
                escritor.writerow(copia)
        return True
    except Exception as erro:
        print("Erro ao reescrever favoritos:", erro)
        return False


def remover_favorito(favoritos, variedade, marca):
    """Remove um lámen dos favoritos e atualiza o CSV no modo 'w' (Aula 4 e 5)."""
    atualizados = [
        item for item in favoritos
        if not (item["variedade"] == variedade and item["marca"] == marca)
    ]
    return reescrever_favoritos(atualizados)


def paises_nao_favoritados(catalogo, favoritos):
    """Usa diferença de conjuntos (-) para listar países ainda não salvos (Aula 5 - Sets)."""
    paises_catalogo = set([item["pais"] for item in catalogo if item.get("pais")])
    paises_favoritos = set([item["pais"] for item in favoritos if item.get("pais")])
    return sorted(paises_catalogo - paises_favoritos)


if __name__ == "__main__":
    # Teste de execução individual
    dados_carregados = carregar_lamens()
    if dados_carregados:
        print(f"Sucesso ao carregar. Total de registros: {len(dados_carregados)}")
        print(f"Primeiro item: {dados_carregados[0]}")
    else:
        print("Nenhum dado pôde ser carregado.")