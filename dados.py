import csv
from pathlib import Path

# Define o caminho dos arquivos de dados relativo ao script atual
PASTA           = Path(__file__).parent
LAMENS          = PASTA / "lamens.csv"
FAVORITOS       = PASTA / "favoritos.csv"

INGREDIENTES    = PASTA / "ingredientes_lamen.csv"
COLUNAS         = ("variedade", "marca", "estilo", "pais", "estrelas")
COLUNAS2        = COLUNAS + ("minha_nota", "comentario", "ingredientes_extras")


"""
Lista de metodos, resumo de cada uso:
"""

#Estrutura de Lamen

class Lamen:
    """Construção limpa do lamem com todos os dados ja filtrados"""

    def __init__(self, variedade, marca, estilo, pais, estrelas):
        self.variedade  = variedade
        self.marca      = marca
        self.estilo     = estilo
        self.pais       = pais
        self.estrelas   = estrelas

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
            "variedade":    self.variedade,
            "marca":        self.marca,
            "estilo":       self.estilo,
            "pais":         self.pais,
            "estrelas":     self.estrelas,
        }

    def __str__(self):
        return f"{self.variedade} ({self.marca} - {self.pais}) - {self.estrelas:.2f}"

#Estrutura de Favoitos

class Favoritos:
    """Unifica todos os metodos necessarios em favoritos, le o arquivo, salva, remove e da as estatiticas."""

    def __init__(self, caminho=FAVORITOS):
        self.caminho    = caminho
        self.itens      = {}
        self.extras     = {}
        self.carregar()

    def carregar(self):
        """Lê os favoritos do arquivo CSV no modo 'r'."""
        self.itens = {}
        self.extras = {}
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

        for linha in brutos:
            lamen = preparar_lamen([linha])[0]
            chave = f"{lamen.variedade} ({lamen.marca})"
            self.itens[chave] = lamen
            try:
                minha_nota = float(linha.get("minha_nota", 0))
            except (ValueError, TypeError):
                minha_nota = 0.0
            self.extras[chave] = {
                "minha_nota":          minha_nota,
                "comentario":          linha.get("comentario", "").strip(),
                "ingredientes_extras": linha.get("ingredientes_extras", "").strip(),
            }

    def salvar(self):
        """Reescreve todo o arquivo de favoritos no modo 'w' com DictWriter."""
        try:
            with open(self.caminho, "w", encoding="utf-8", newline="") as arquivo:
                escritor = csv.DictWriter(arquivo, fieldnames=list(COLUNAS2))
                escritor.writeheader()
                for chave, lamen in self.itens.items():
                    extras = self.extras.get(chave, {
                        "minha_nota":          0.0,
                        "comentario":          "",
                        "ingredientes_extras": "",
                    })
                    linha = {
                        "variedade":           lamen.variedade,
                        "marca":               lamen.marca,
                        "estilo":              lamen.estilo,
                        "pais":                lamen.pais,
                        "estrelas":            lamen.estrelas,
                        "minha_nota":          extras["minha_nota"],
                        "comentario":          extras["comentario"],
                        "ingredientes_extras": extras["ingredientes_extras"],
                    }
                    escritor.writerow(linha)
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
        self.extras[chave] = {
            "minha_nota":          0.0,
            "comentario":          "",
            "ingredientes_extras": "",
        }
        return self.salvar()

    def remover(self, chave):
        """Remove um lámen dos favoritos e atualiza o CSV no modo 'w'."""
        if chave not in self.itens:
            return False
        del self.itens[chave]
        if chave in self.extras:
            del self.extras[chave]
        return self.salvar()

    def atualizar_pedido(self, chave, minha_nota, comentario, ingredientes_extras):
        """Atualiza os campos do pedido e salva no CSV."""
        if chave not in self.itens:
            return False
        self.extras[chave] = {
            "minha_nota":          minha_nota,
            "comentario":          comentario,
            "ingredientes_extras": ingredientes_extras,
        }
        return self.salvar()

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
            variedade=  item.get("variedade", "").strip(),
            marca=      item.get("marca", "").strip(),
            estilo=     item.get("estilo", "").strip(),
            pais=       item.get("pais", "").strip(),
            estrelas=   estrelas,
        )
        pratos.append(lamen)

    return pratos


def carregar_lamens():
    """Interface principal para carregamento dos dados em objetos Lamen."""
    brutos = ler_lamen()
    return preparar_lamen(brutos)


#Metodos de estatiticas

def calcular_nota_media(lamens):
    """Calcula a nota média ignorando registros sem avaliação (0.0)."""
    notas_validas = [item.estrelas for item in lamens if item.estrelas > 0]
    if not notas_validas:
        return 0.0
    return sum(notas_validas) / len(notas_validas)


def contar_cinco_estrelas(lamens):
    """Conta lámens com nota 5.0 ou superior usando List Comprehension."""
    return len([item for item in lamens if item.estrelas >= 5.0])


#Metodos de filtragem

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
    valores = []
    for item in lamens:
        valor = item.para_dicionario().get(chave)
        if valor:
            valores.append(valor)
    return sorted(set(valores))


def ordenar_lamens(lamens, chave="estrelas", decrescente=True):
    return sorted(lamens, key=lambda item: item.para_dicionario()[chave], reverse=decrescente)


def carregar_ingredientes():
    """Lê os ingredientes extras de ingredientes_lamen.csv no modo 'r'."""
    lista = []
    try:
        with open(INGREDIENTES, "r", encoding="utf-8", newline="") as arquivo:
            leitor = csv.DictReader(arquivo)
            for linha in leitor:
                try:
                    preco = float(linha.get("preco", 0))
                except (ValueError, TypeError):
                    preco = 0.0
                lista.append({
                    "nome":  linha.get("nome", "").strip(),
                    "preco": preco,
                })
    except FileNotFoundError:
        return []
    except Exception as erro:
        print("Erro ao ler ingredientes:", erro)
    return lista


def adicionar_ingrediente(nome, preco_texto):
    """Adiciona um novo ingrediente ao ingredientes_lamen.csv (preço padrão 0.0)."""
    nome = nome.strip()
    if not nome:
        return None

    try:
        preco = float(preco_texto)
    except (ValueError, TypeError):
        preco = 0.0

    existentes = carregar_ingredientes()
    for item in existentes:
        if item["nome"].lower() == nome.lower():
            return item

    existentes.append({"nome": nome, "preco": preco})
    try:
        with open(INGREDIENTES, "w", encoding="utf-8", newline="") as arquivo:
            escritor = csv.DictWriter(arquivo, fieldnames=["nome", "preco"])
            escritor.writeheader()
            for item in existentes:
                escritor.writerow(item)
    except Exception as erro:
        print("Erro ao salvar ingrediente:", erro)

    return {"nome": nome, "preco": preco}