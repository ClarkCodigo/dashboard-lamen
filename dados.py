import csv
from pathlib import Path

# Define o caminho dos arquivos de dados relativo ao script atual
PASTA       = Path(__file__).parent
LAMENS      = PASTA / "lamens.csv"
FAVORITOS   = PASTA / "favoritos.csv"
COLUNAS     = ("variedade", "marca", "estilo", "pais", "estrelas")

"""
Lista de metodos, resumo de cada uso:
"""

#Aula 6 - construção de class para lamem e favoritos

class Lamen:
    """Um lámen do catálogo: dados (atributos) + comportamento (métodos)."""

    def __init__(self, variedade, marca, estilo, pais, estrelas):
        self.variedade = variedade
        self.marca = marca
        self.estilo = estilo
        self.pais = pais
        self.estrelas = estrelas

    def faixa(self):
        """Classifica a avaliação em uma faixa de texto."""
        if self.estrelas >= 4.5:
            return "Excelente"
        elif self.estrelas >= 4.0:
            return "Bom"
        elif self.estrelas >= 3.5:
            return "Passável"
        elif self.estrelas >= 3.0:
            return "Ruim"
        elif self.estrelas == 0.0:
            return "NA"
        return "Péssimo"

    def formatar_estrelas(self):
        """Formata a nota numérica acompanhada de ícones."""
        if self.estrelas > 0:
            qtd_estrelas = max(1, int(round(self.estrelas)))
            return f"{self.estrelas:.2f} " + ("🍜" * qtd_estrelas)
        return "NA"

    def para_dicionario(self):
        """Retorna os atributos do lámen em um dicionário."""
        return {
            "variedade": self.variedade,
            "marca": self.marca,
            "estilo": self.estilo,
            "pais": self.pais,
            "estrelas": self.estrelas,
        }

    def __str__(self):
        return f"{self.variedade} ({self.marca} - {self.pais}) - {self.estrelas:.2f}"


class Favoritos:
    """Os favoritos guardados em um dicionário {chave: Lamen} e em um arquivo CSV."""

    def __init__(self, caminho=FAVORITOS):
        self.caminho = caminho
        self.itens = {}
        self.carregar()

    def carregar(self):
        """Lê os favoritos do arquivo CSV no modo 'r'."""
        self.itens = {}
        brutos = []
        try:
            with open(self.caminho, "r", encoding="utf-8", newline="") as arquivo:
                leitor = csv.DictReader(arquivo)
                brutos = [linha for linha in leitor]
        except FileNotFoundError:
            return
        except Exception as erro:
            print("Erro ao ler favoritos:", erro)
            return

        for lamen in preparar_lamen(brutos):
            chave = f"{lamen.variedade} ({lamen.marca})"
            self.itens[chave] = lamen

    def salvar(self):
        """Reescreve todo o arquivo de favoritos no modo 'w' com DictWriter."""
        try:
            with open(self.caminho, "w", encoding="utf-8", newline="") as arquivo:
                escritor = csv.DictWriter(arquivo, fieldnames=list(COLUNAS))
                escritor.writeheader()
                for lamen in self.itens.values():
                    escritor.writerow(lamen.para_dicionario())
            return True
        except Exception as erro:
            print("Erro ao salvar favoritos:", erro)
            return False

    def adicionar(self, lamen):
        """Acrescenta um lámen aos favoritos se ainda não existir."""
        chave = f"{lamen.variedade} ({lamen.marca})"
        if chave in self.itens:
            return False
        self.itens[chave] = lamen
        return self.salvar()

    def remover(self, chave):
        """Remove um lámen dos favoritos e atualiza o CSV no modo 'w'."""
        if chave not in self.itens:
            return False
        del self.itens[chave]
        return self.salvar()

    def total(self):
        """Retorna a quantidade total de favoritos."""
        return len(self.itens)

    def paises(self):
        """Retorna os países únicos presentes nos favoritos."""
        return sorted(set([item.pais for item in self.itens.values() if item.pais]))

    def lista(self):
        """Retorna os favoritos como uma lista de objetos Lamen."""
        return list(self.itens.values())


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
    """Limpa os textos, converte a nota para float e cria objetos Lamen."""
    pratos = []
    for item in dados_brutos:
        try:
            estrelas = float(item.get("estrelas", 0))
        except (ValueError, TypeError):
            estrelas = 0.0

        lamen = Lamen(
            variedade=item.get("variedade", "").strip(),
            marca=item.get("marca", "").strip(),
            estilo=item.get("estilo", "").strip(),
            pais=item.get("pais", "").strip(),
            estrelas=estrelas,
        )
        pratos.append(lamen)

    return pratos


def carregar_lamens():
    """Interface principal para carregamento dos dados em objetos Lamen."""
    brutos = ler_lamen()
    return preparar_lamen(brutos)


def calcular_nota_media(lamens):
    """Calcula a nota média ignorando registros sem avaliação (0.0)."""
    notas_validas = [item.estrelas for item in lamens if item.estrelas > 0]
    if not notas_validas:
        return 0.0
    return sum(notas_validas) / len(notas_validas)


def contar_cinco_estrelas(lamens):
    """Conta lámens com nota 5.0 ou superior usando List Comprehension."""
    return len([item for item in lamens if item.estrelas >= 5.0])


def encontrar_polos(lamens):
    """Retorna uma tupla (maior, menor) com os polos de avaliação."""
    maior = None
    menor = None

    for lamen in lamens:
        if lamen.estrelas > 0:
            if maior is None or lamen.estrelas > maior.estrelas:
                maior = lamen

            if menor is None or lamen.estrelas < menor.estrelas:
                menor = lamen

    if maior is None:
        return None

    return (maior, menor)


def buscar_por_nome(lamens, termo):
    """Busca por variedade usando List Comprehension."""
    if not termo.strip():
        return lamens
    termo = termo.strip().lower()
    return [item for item in lamens if termo in item.variedade.lower()]


def filtrar_por_pais(lamens, pais):
    """Filtra por país usando List Comprehension."""
    if pais == "Todos":
        return lamens
    return [item for item in lamens if item.pais == pais]


def filtrar_por_estilo(lamens, estilo):
    if estilo == "Todos":
        return lamens
    return [item for item in lamens if item.estilo == estilo]


def filtrar_por_faixa_estrelas(lamens, faixa):
    min_estrelas, max_estrelas = faixa
    return [item for item in lamens if min_estrelas <= item.estrelas <= max_estrelas]


def extrair_unicos(lamens, chave):
    return sorted(set([item.para_dicionario()[chave] for item in lamens if item.para_dicionario().get(chave)]))


def ordenar_lamens(lamens, chave="estrelas", decrescente=True):
    return sorted(lamens, key=lambda item: item.para_dicionario()[chave], reverse=decrescente)


def paises_nao_favoritados(catalogo, favoritos):
    """Usa diferença de conjuntos (-) para listar países ainda não salvos (Aula 5 - Sets)."""
    paises_catalogo = set([item.pais for item in catalogo if item.pais])
    paises_favoritos = set(favoritos.paises())
    return sorted(paises_catalogo - paises_favoritos)


if __name__ == "__main__":
    # Teste de execução individual
    dados_carregados = carregar_lamens()
    if dados_carregados:
        print(f"Sucesso ao carregar. Total de registros: {len(dados_carregados)}")
        print(f"Primeiro item: {dados_carregados[0]}")
        favoritos_teste = Favoritos(FAVORITOS)
        print(f"Total de favoritos: {favoritos_teste.total()}")
    else:
        print("Nenhum dado pôde ser carregado.")