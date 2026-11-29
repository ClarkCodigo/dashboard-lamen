import streamlit as st
import dados


def classificar_nota(nota):
    """Classifica a avaliação em uma faixa de texto."""
    if nota >= 4.5:
        return "Excelente"
    elif nota >= 4.0:
        return "Bom"
    elif nota >= 3.5:
        return "Passável"
    elif nota >= 3.0:
        return "Ruim"
    elif nota == 0.0:
        return "NA"
    return "Péssimo"


def arredondar_estrelas(estrelas):
    """Formata a nota numérica acompanhada de ícones."""
    if estrelas > 0:
        qtd_estrelas = max(1, int(round(estrelas)))
        return f"{estrelas:.2f} " + ("🍜" * qtd_estrelas)
    return "NA"


def montar_tabela(lamens):
    """Prepara as linhas para a tabela exibida no Streamlit"""
    return [
        {
            "Variedade / Nome": item["variedade"],
            "Marca": item["marca"],
            "Estilo": item["estilo"],
            "País": item["pais"],
            "Nota": arredondar_estrelas(item["estrelas"]),
            "Avaliação": classificar_nota(item["estrelas"]),
        }
        for item in lamens
    ]


def exibir_metricas(lamens):
    """Exibe os indicadores principais em colunas usando st.metric"""
    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total de Lámens", len(lamens))

    nota_media = dados.calcular_nota_media(lamens)
    col2.metric("Nota Média", f"{nota_media:.2f} 🍜")

    qtd_top = dados.contar_cinco_estrelas(lamens)
    col3.metric("Lámens Nota 5", qtd_top)

    # Desempacotamento de tupla retornada por encontrar_polos (Aula 5 - Tuplas)
    polos = dados.encontrar_polos(lamens)
    if polos:
        maior, menor = polos
        col4.metric("Maior Avaliação", f"{maior['estrelas']:.2f} 🍜")
        col4.caption(f"{maior['marca']} - {maior['variedade']}")

        col5.metric("Menor Avaliação", f"{menor['estrelas']:.2f} 🍜")
        col5.caption(f"{menor['marca']} - {menor['variedade']}")


def main():
    st.set_page_config(page_title="Lámens pelo mundo", page_icon="🍜", layout="wide")
    st.title("🍜 Lámens do Mundo")

    lamens = dados.carregar_lamens()
    if not lamens:
        st.error("Nenhum dado encontrado no arquivo CSV.")
        return

    col_busca, col_pais, col_estilo = st.columns([2, 1, 1])

    termo = col_busca.text_input("Buscar por Variedade / Nome", placeholder="Ex: Tonkotsu, Shio...")
    apos_busca = dados.buscar_por_nome(lamens, termo)

    paises = ["Todos"] + dados.extrair_unicos(apos_busca, "pais")
    pais_selecionado = col_pais.selectbox("Filtrar por País", paises)
    apos_pais = dados.filtrar_por_pais(apos_busca, pais_selecionado)

    estilos = ["Todos"] + dados.extrair_unicos(apos_pais, "estilo")
    estilo_selecionado = col_estilo.selectbox("Filtrar por Estilo", estilos)
    apos_estilo = dados.filtrar_por_estilo(apos_pais, estilo_selecionado)

    col_slider, col_ordem, col_direcao = st.columns([2, 1, 1])

    faixa_estrelas = col_slider.slider("Faixa de Estrelas", 0.0, 5.0, (0.0, 5.0), step=0.25)
    filtrados = dados.filtrar_por_faixa_estrelas(apos_estilo, faixa_estrelas)

    opcoes_ordem = {
        "Nota (Estrelas)": "estrelas",
        "Variedade / Nome": "variedade",
        "Marca": "marca",
        "País": "pais",
    }
    criterio = col_ordem.selectbox("Ordenar por", list(opcoes_ordem.keys()))
    direcao = col_direcao.selectbox("Ordem", ["Decrescente", "Crescente"])

    ordenados = dados.ordenar_lamens(
        filtrados,
        chave=opcoes_ordem[criterio],
        decrescente=(direcao == "Decrescente"),
    )

    st.divider()
    exibir_metricas(ordenados)
    st.divider()

    if not ordenados:
        st.warning("Nenhum lámen encontrado com os filtros aplicados.")
    else:
        st.write(f"Lámens encontrados: **{len(ordenados)}**")
        st.dataframe(montar_tabela(ordenados), use_container_width=True)


if __name__ == "__main__":
    main()
