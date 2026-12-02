import streamlit as st
import dados


def montar_tabela(lamens):
    """Prepara as linhas para a tabela exibida no Streamlit."""
    return [{
            "Variedade / Nome": item.variedade,
            "Marca": item.marca,
            "Estilo": item.estilo,
            "País": item.pais,
            "Nota": item.formatar_estrelas(),
        }for item in lamens
    ]


def montar_tabela_pedidos(favoritos):
    """Prepara as linhas da tabela de Meus pedidos com os campos exclusivos de favoritos."""
    linhas = []
    for chave, item in favoritos.itens.items():
        extras = favoritos.obter_extras(chave)
        linhas.append({
            "Nome": item.variedade,
            "Marca": item.marca,
            "País": item.pais,
            "Nota": item.formatar_estrelas(),
            "Minha Nota": extras["minha_nota"],
            "Comentário": extras["comentario"],
            "Ingredientes Extras": extras["ingredientes_extras"],
        })
    return linhas


def exibir_metricas(lamens):
    """Exibe os indicadores principais em colunas usando st.metric."""
    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Total de Lámens", len(lamens))

    nota_media = dados.calcular_nota_media(lamens)
    col2.metric("Nota Média", f"{nota_media:.2f} 🍜")

    qtd_top = dados.contar_cinco_estrelas(lamens)
    col3.metric("Lámens Nota 5", qtd_top)

    # Desempacotamento de tupla retornada por encontrar_polos
    polos = dados.encontrar_polos(lamens)
    if polos:
        maior, menor = polos
        col4.metric("Maior Avaliação", f"{maior.estrelas:.2f} 🍜")
        col4.caption(f"{maior.marca} - {maior.variedade}")

        col5.metric("Menor Avaliação", f"{menor.estrelas:.2f} 🍜")
        col5.caption(f"{menor.marca} - {menor.variedade}")

#Renderização da tabela visual de lamens
def renderizar_catalogo(lamens):
    #Primeiro campo de filtragem: busca, paises, estilo de lamem
    col_busca, col_pais, col_estilo = st.columns([2, 1, 1])

    termo               = col_busca.text_input("Buscar por Variedade / Nome", placeholder="Ex: Tonkotsu, Shio...")
    apos_busca          = dados.buscar_por_nome(lamens, termo)

    paises              = ["Todos"] + dados.extrair_unicos(apos_busca, "pais")
    pais_selecionado    = col_pais.selectbox("Filtrar por País", paises)
    apos_pais           = dados.filtrar_por_pais(apos_busca, pais_selecionado)

    estilos             = ["Todos"] + dados.extrair_unicos(apos_pais, "estilo")
    estilo_selecionado  = col_estilo.selectbox("Filtrar por Estilo", estilos)
    apos_estilo         = dados.filtrar_por_estilo(apos_pais, estilo_selecionado)


    # segundo campo de filtragem: faixa de estrelas, categoria de ordenção, ordem de ordenação
    col_slider, col_ordem, col_direcao = st.columns([2, 1, 1])

    faixa_estrelas  = col_slider.slider("Faixa de Estrelas", 0.0, 5.0, (0.0, 5.0), step=0.25)
    filtrados       = dados.filtrar_por_faixa_estrelas(apos_estilo, faixa_estrelas)

    opcoes_ordem = {
        "Nota (Estrelas)":  "estrelas",
        "Variedade / Nome": "variedade",
        "Marca":            "marca",
        "País":             "pais",
    }
    criterio        = col_ordem.selectbox("Ordenar por", list(opcoes_ordem.keys()))
    direcao         = col_direcao.selectbox("Ordem", ["Decrescente", "Crescente"])
    ordenados       = dados.ordenar_lamens(
        filtrados,
        chave=opcoes_ordem[criterio],
        decrescente=(direcao == "Decrescente"),
    )

    st.divider() #linha de separação
    exibir_metricas(ordenados) 
    st.divider()

    if not ordenados:
        st.warning("Nenhum lámen encontrado com os filtros aplicados.")
        return

    st.write(f"Lámens encontrados: **{len(ordenados)}**")
    st.dataframe(montar_tabela(ordenados), use_container_width=True)

    st.subheader("Salvar nos Favoritos")
    opcoes_salvar = {
        f"{item.variedade} ({item.marca} - {item.pais})": item
        for item in ordenados
    }
    escolha = st.selectbox("Escolha um lámen para favoritar", list(opcoes_salvar.keys()))

    if st.button("⭐ Salvar nos Favoritos"):
        favoritos = dados.Favoritos(dados.FAVORITOS)
        if favoritos.adicionar(opcoes_salvar[escolha]):
            st.success("Seu Lámem favorito foi salvo!")
        else:
            st.info("Este lámen já está nos seus favoritos.")
 
#redenrização da tabela de favoritos
def renderizar_favoritos():
    """Renderiza a aba de favoritos com detalhes (.items) e remoção CSV."""
    favoritos       = dados.Favoritos(dados.FAVORITOS)
    lista_favoritos = favoritos.lista()

    if not lista_favoritos:
        st.warning("Nenhum lámen salvo nos favoritos ainda. Adicione algum na aba Catálogo!")
        return

    exibir_metricas(lista_favoritos)
    st.divider()
    st.dataframe(montar_tabela_pedidos(favoritos), use_container_width=True)

    # AULA 4: Remoção com reescrita CSV (modo "w") e exibição de detalhes com .items()
    st.subheader("Gerenciar Meus Pedidos")
    selecionado = st.selectbox("Selecione um pedido", list(favoritos.itens.keys()))
    item_alvo   = favoritos.itens[selecionado]
    extras_alvo = favoritos.obter_extras(selecionado)

    with st.expander("Ver detalhes do registro"):
        for chave, valor in item_alvo.para_dicionario().items():  # .items() percorre chave e valor
            st.write(f"**{chave.capitalize()}:** {valor}")
        for chave, valor in extras_alvo.items():
            st.write(f"**{chave.capitalize()}:** {valor}")

    ingredientes_csv = dados.carregar_ingredientes()
    opcoes_ing = [f"{ing['nome']} (R$ {ing['preco']:.2f})" for ing in ingredientes_csv]

    col_nota, col_ing_lista, _, col_ing_nome, col_ing_preco = st.columns([1, 2, 0.2, 2, 1])
    nova_nota = col_nota.number_input("Minha nota", min_value=0.0, max_value=5.0, value=float(extras_alvo["minha_nota"]), step=0.25)
    ings_selecionados = col_ing_lista.multiselect("Ingredientes extras", opcoes_ing, placeholder="Escolha um ou mais...")
    novo_ing_nome = col_ing_nome.text_input("Novo ingrediente (nome)", placeholder="Ex: Ovo cozido")
    novo_ing_preco = col_ing_preco.text_input("Preço (padrão 0.0)", placeholder="Ex: 5.0")

    novo_comentario = st.text_input("Comentário", value=extras_alvo["comentario"], placeholder="Escreva seu comentário...")

    if st.button("💾 Salvar alterações do pedido"):
        lista_novos = [item for item in ings_selecionados]
        if novo_ing_nome.strip():
            ing = dados.adicionar_ingrediente(novo_ing_nome, novo_ing_preco)
            if ing:
                lista_novos.append(f"{ing['nome']} (R$ {ing['preco']:.2f})")

        atuais = [i.strip() for i in extras_alvo["ingredientes_extras"].split(";") if i.strip()]
        for item in lista_novos:
            if item not in atuais:
                atuais.append(item)
        novos_ingredientes = "; ".join(atuais)

        if favoritos.atualizar_pedido(selecionado, nova_nota, novo_comentario, novos_ingredientes):
            st.success("Pedido atualizado!")
            st.rerun()

    if st.button("Remover dos Pedidos"):
        if favoritos.remover(selecionado):
            st.success("Favorito removido!")
            st.rerun()

#construçãodo site
def main():
    st.set_page_config(page_title="Lámens pelo mundo", page_icon="🍜", layout="wide")
    st.title("🍜 Lámens do Mundo")

    lamens = dados.carregar_lamens()
    if not lamens:
        st.error("Nenhum dado encontrado no arquivo CSV.")
        return

    # Metodo de abas: 1 visual, 2 meus pedidos
    aba_catalogo, aba_favoritos = st.tabs(["📊 Catálogo", "🍜 Meus pedidos"])

    with aba_catalogo:
        renderizar_catalogo(lamens)

    with aba_favoritos:
        renderizar_favoritos()


#chamada principal para o site
if __name__ == "__main__":
    main()
