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

    # AULA 4: Remoção com reescrita CSV (modo "w") e exibição de detalhes com .items()
    st.subheader("Gerenciar Meus Pedidos")
    col_select, col_busca_fav = st.columns([2, 1])

    busca_fav = col_busca_fav.text_input("Buscar por nome", placeholder="Ex: Momosan...")
    chaves_filtradas = [
        chave for chave in favoritos.itens.keys()
        if not busca_fav.strip() or busca_fav.strip().lower() in favoritos.itens[chave].variedade.lower()
    ]
    if not chaves_filtradas:
        st.warning("Nenhum pedido encontrado com esse nome.")
        return

    selecionado = col_select.selectbox("Selecione um pedido", chaves_filtradas)
    item_alvo   = favoritos.itens[selecionado]
    extras_alvo = favoritos.obter_extras(selecionado)

    st.divider()
    col_nome, col_marca, col_nota_view = st.columns([2, 1, 1])
    col_nome.write("**Nome**")
    col_nome.write(item_alvo.variedade)
    col_marca.write("**Marca**")
    col_marca.write(item_alvo.marca)
    col_nota_view.write("**Nota (Minha nota)**")
    col_nota_view.write(f"{extras_alvo['minha_nota']:.2f} 🍜")

    col_lista_ing, col_comentario = st.columns([1, 2])
    col_lista_ing.write("**Ingredientes e Preço**")
    atuais = [i.strip() for i in extras_alvo["ingredientes_extras"].split(";") if i.strip()]
    if atuais:
        tabela_ing = []
        for ing_texto in atuais:
            if "(R$ " in ing_texto:
                partes = ing_texto.split("(R$ ")
                nome_ing = "(R$ ".join(partes[:-1]).strip()
                preco_ing = "R$ " + partes[-1][:-1]
            else:
                nome_ing = ing_texto
                preco_ing = "R$ 0.00"
            tabela_ing.append({"Ingrediente": nome_ing, "Preço": preco_ing})
        col_lista_ing.dataframe(tabela_ing, use_container_width=True)
    else:
        col_lista_ing.info("Nenhum ingrediente extra.")

    col_comentario.write("**Comentário**")
    col_comentario.text_area(
        "Comentário salvo",
        value=extras_alvo["comentario"],
        height=180,
        disabled=True,
        label_visibility="collapsed",
        key=f"view_comentario_{selecionado}",
    )

    st.divider()
    ingredientes_csv = dados.carregar_ingredientes()
    opcoes_ing = [f"{ing['nome']} (R$ {ing['preco']:.2f})" for ing in ingredientes_csv]

    col_nota, col_ing_lista, _, col_ing_nome, col_ing_preco = st.columns([1, 2, 0.2, 2, 1])

    nova_nota           = col_nota.number_input("Minha nota", min_value=0.0, max_value=5.0, value=float(extras_alvo["minha_nota"]), step=0.25, key=f"nota_{selecionado}")
    ings_selecionados   = col_ing_lista.multiselect("Ingredientes extras", opcoes_ing, placeholder="Escolha um ou mais...")
    novo_ing_nome       = col_ing_nome.text_input("Novo ingrediente (nome)", placeholder="Ex: Ovo cozido")
    novo_ing_preco      = col_ing_preco.text_input("Preço (padrão 0.0)", placeholder="Ex: 5.0")

    novo_comentario = st.text_input("Comentário", value=extras_alvo["comentario"], placeholder="Escreva seu comentário...", key=f"comentario_{selecionado}")

    if st.button("💾 Salvar alterações do pedido"):
        lista_novos = [item for item in ings_selecionados]
        if novo_ing_nome.strip():
            ing = dados.adicionar_ingrediente(novo_ing_nome, novo_ing_preco)
            if ing:
                lista_novos.append(f"{ing['nome']} (R$ {ing['preco']:.2f})")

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
