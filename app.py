import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px

# ------------------------------------------------------------------
# Configuração
# ------------------------------------------------------------------
st.set_page_config(
    page_title="AutoPrime · Vendas de Carros",
    page_icon="🚗",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------
# Dados fictícios
# ------------------------------------------------------------------
@st.cache_data
def gerar_dados():
    np.random.seed(42)
    marcas = {
        "Toyota": ["Corolla", "Hilux", "Yaris", "RAV4", "SW4"],
        "Honda": ["Civic", "HR-V", "City", "CR-V", "Fit"],
        "Volkswagen": ["Golf", "Polo", "T-Cross", "Nivus", "Amarok"],
        "Chevrolet": ["Onix", "Tracker", "S10", "Cruze", "Spin"],
        "Hyundai": ["HB20", "Creta", "Tucson", "i30"],
        "Fiat": ["Argo", "Pulse", "Toro", "Strada", "Mobi"],
        "Jeep": ["Renegade", "Compass", "Commander"],
        "Ford": ["Ka", "EcoSport", "Ranger", "Bronco"],
    }
    cores = ["Prata", "Preto", "Branco", "Cinza", "Vermelho", "Azul"]
    vendedores = ["Ana Souza", "Bruno Lima", "Carla Dias", "Diego Reis"]

    hoje = datetime.today()
    registros = []
    for i in range(80):
        marca = np.random.choice(list(marcas))
        modelo = np.random.choice(marcas[marca])
        ano = int(np.random.randint(2018, 2025))
        preco = int(np.random.randint(45_000, 280_000))
        status = np.random.choice(["Disponível", "Vendido", "Reservado"], p=[0.55, 0.35, 0.10])
        entrada = hoje - timedelta(days=int(np.random.randint(0, 200)))
        venda = entrada + timedelta(days=int(np.random.randint(5, 70))) if status == "Vendido" else pd.NaT
        registros.append({
            "id": f"CAR-{i+1:03d}",
            "marca": marca,
            "modelo": modelo,
            "ano": ano,
            "preco": preco,
            "km": int(np.random.randint(0, 90_000)),
            "cor": np.random.choice(cores),
            "status": status,
            "vendedor": np.random.choice(vendedores),
            "data_entrada": entrada,
            "data_venda": venda,
        })
    return pd.DataFrame(registros)


@st.cache_data
def gerar_leads():
    np.random.seed(7)
    nomes = ["João P.", "Maria S.", "Pedro A.", "Luiza M.", "Rafael T.",
             "Beatriz C.", "Gustavo N.", "Fernanda L.", "Thiago R.", "Camila B."]
    origens = ["Instagram", "Site", "Google Ads", "Indicação", "WhatsApp"]
    etapas = ["Novo", "Em contato", "Test Drive", "Negociação", "Fechado"]
    pesos = [0.30, 0.25, 0.20, 0.15, 0.10]
    linhas = []
    for i in range(40):
        linhas.append({
            "lead": f"#{1000+i}",
            "nome": np.random.choice(nomes),
            "origem": np.random.choice(origens),
            "etapa": np.random.choice(etapas, p=pesos),
            "interesse": np.random.choice(["SUV", "Sedã", "Hatch", "Picape"]),
            "orcamento": int(np.random.randint(60_000, 250_000)),
        })
    return pd.DataFrame(linhas)


df = gerar_dados()
leads = gerar_leads()

# ------------------------------------------------------------------
# Modal de detalhes do veículo
# ------------------------------------------------------------------
if hasattr(st, "dialog"):
    @st.dialog("Detalhes do veículo")
    def modal_carro(carro):
        st.markdown(f"## {carro['marca']} {carro['modelo']} {carro['ano']}")
        c1, c2 = st.columns(2)
        c1.metric("Preço", f"R$ {carro['preco']:,.0f}".replace(",", "."))
        c2.metric("Quilometragem", f"{carro['km']:,} km".replace(",", "."))
        st.write(
            f"**Cor:** {carro['cor']}  ·  **Status:** {carro['status']}  ·  "
            f"**Vendedor:** {carro['vendedor']}"
        )
        st.write(f"**Entrada no estoque:** {carro['data_entrada']:%d/%m/%Y}")
        if pd.notna(carro["data_venda"]):
            st.write(f"**Data da venda:** {carro['data_venda']:%d/%m/%Y}")
        st.divider()
        st.text_input("Seu nome")
        st.text_input("Telefone / WhatsApp")
        a, b = st.columns(2)
        if a.button("📅 Agendar test drive", use_container_width=True):
            st.success("Test drive agendado! (demo)")
        if b.button("✖ Fechar", use_container_width=True):
            st.session_state.pop("carro_sel", None)
            st.rerun()

# ------------------------------------------------------------------
# Páginas
# ------------------------------------------------------------------
def pagina_loja():
    st.title("🏪 Vitrine")
    st.caption("Filtre os veículos disponíveis e clique em um para ver os detalhes.")

    c1, c2, c3, c4 = st.columns([2, 1.2, 1.2, 0.8])
    busca = c1.text_input("🔍 Buscar marca ou modelo")
    marcas_sel = c2.multiselect("Marca", sorted(df["marca"].unique()))
    faixa = c3.slider("Faixa de preço (R$)", 0, 300_000, (0, 300_000), step=5_000)
    ano_min = c4.number_input("Ano mín.", 2018, 2025, 2018)

    v = df[df["status"] == "Disponível"].copy()
    if busca:
        v = v[v["marca"].str.contains(busca, case=False) |
              v["modelo"].str.contains(busca, case=False)]
    if marcas_sel:
        v = v[v["marca"].isin(marcas_sel)]
    v = v[(v["preco"] >= faixa[0]) & (v["preco"] <= faixa[1]) & (v["ano"] >= ano_min)]
    v = v.sort_values("data_entrada", ascending=False)

    st.markdown(f"**{len(v)} veículo(s) encontrado(s)**")
    if v.empty:
        st.warning("Nenhum veículo atende aos filtros.")
        return

    cols = st.columns(3, gap="medium")
    for i, (_, car) in enumerate(v.iterrows()):
        with cols[i % 3]:
            with st.container(border=True):
                st.markdown(f"#### {car['marca']} {car['modelo']}")
                st.caption(f"{car['ano']} · {car['cor']} · {car['km']:,} km".replace(",", "."))
                st.markdown(f"### R$ {car['preco']:,.0f}".replace(",", "."))
                if st.button("Ver detalhes", key=f"b_{car['id']}", use_container_width=True):
                    st.session_state["carro_sel"] = car["id"]

    if st.session_state.get("carro_sel"):
        carro = df[df["id"] == st.session_state["carro_sel"]].iloc[0]
        if hasattr(st, "dialog"):
            modal_carro(carro)
        else:
            st.info(f"{carro['marca']} {carro['modelo']} — R$ {carro['preco']:,.0f}")
            st.session_state.pop("carro_sel", None)


def pagina_dashboard():
    st.title("📊 Dashboard de Vendas")
    st.caption("Visão geral do desempenho da concessionária.")

    vendidos = df[df["status"] == "Vendido"]
    disponiveis = df[df["status"] == "Disponível"]
    reservados = df[df["status"] == "Reservado"]

    receita = vendidos["preco"].sum()
    ticket = vendidos["preco"].mean() if len(vendidos) else 0
    tempo = (vendidos["data_venda"] - vendidos["data_entrada"]).dt.days.mean()

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("🚗 Estoque disponível", len(disponiveis), f"{len(reservados)} reservados")
    k2.metric("✅ Veículos vendidos", len(vendidos))
    k3.metric("💰 Receita total", f"R$ {receita/1e6:.2f} M".replace(".", ","))
    k4.metric("🎯 Ticket médio", f"R$ {ticket/1000:.0f} mil")
    k5.metric("⏱️ Tempo médio de venda",
              f"{tempo:.0f} dias" if pd.notna(tempo) else "—")

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        vm = vendidos.dropna(subset=["data_venda"]).copy()
        vm["mes"] = vm["data_venda"].dt.to_period("M").astype(str)
        serie = vm.groupby("mes").size().reset_index(name="Vendas")
        fig = px.bar(serie, x="mes", y="Vendas", title="Vendas por mês", text="Vendas")
        fig.update_traces(textposition="outside")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        rm = vendidos.groupby("marca")["preco"].sum().sort_values().reset_index()
        fig = px.bar(rm, x="preco", y="marca", orientation="h", title="Receita por marca")
        fig.update_layout(xaxis_title="Receita (R$)", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        sc = df["status"].value_counts().reset_index()
        sc.columns = ["Status", "Qtd"]
        fig = px.pie(sc, names="Status", values="Qtd", hole=0.55,
                     title="Composição do estoque")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        top = (vendidos.groupby(["marca", "modelo"]).size()
               .reset_index(name="Qtd").sort_values("Qtd", ascending=False).head(8))
        top["Veículo"] = top["marca"] + " " + top["modelo"]
        fig = px.bar(top, x="Qtd", y="Veículo", orientation="h",
                     title="Top 8 modelos vendidos")
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("🏆 Ranking de vendedores")
    rank = (vendidos.groupby("vendedor")
            .agg(Vendas=("id", "count"), Receita=("preco", "sum"), Ticket=("preco", "mean"))
            .sort_values("Receita", ascending=False).reset_index())
    rank["Receita"] = rank["Receita"].map(lambda x: f"R$ {x:,.0f}".replace(",", "."))
    rank["Ticket"] = rank["Ticket"].map(lambda x: f"R$ {x:,.0f}".replace(",", "."))
    st.dataframe(rank, use_container_width=True, hide_index=True)


def pagina_estoque():
    st.title("📦 Gestão de Estoque")
    st.caption("Todos os veículos cadastrados. Filtre e exporte se quiser.")

    c1, c2, c3 = st.columns(3)
    st_sel = c1.multiselect("Status", df["status"].unique().tolist(),
                            default=df["status"].unique().tolist())
    v_sel = c2.multiselect("Vendedor", df["vendedor"].unique().tolist())
    busca = c3.text_input("Buscar (marca, modelo ou ID)")

    base = df[df["status"].isin(st_sel)]
    if v_sel:
        base = base[base["vendedor"].isin(v_sel)]
    if busca:
        base = base[
            base["marca"].str.contains(busca, case=False) |
            base["modelo"].str.contains(busca, case=False) |
            base["id"].str.contains(busca, case=False)
        ]

    st.markdown(f"**{len(base)} registro(s)**")

    visao = base.copy()
    visao["data_entrada"] = visao["data_entrada"].dt.strftime("%d/%m/%Y")
    visao["data_venda"] = visao["data_venda"].dt.strftime("%d/%m/%Y").fillna("—")
    visao["preco"] = visao["preco"].map(lambda x: f"R$ {x:,.0f}".replace(",", "."))
    st.dataframe(visao, use_container_width=True, hide_index=True, height=500)

    st.download_button(
        "⬇️ Baixar CSV",
        base.to_csv(index=False).encode("utf-8"),
        "estoque.csv",
        "text/csv",
        use_container_width=True,
    )


def pagina_leads():
    st.title("👥 Leads & CRM")
    st.caption("Pipeline de oportunidades e canais de aquisição.")

    col1, col2 = st.columns(2)
    with col1:
        funil = (leads["etapa"].value_counts()
                 .reindex(["Novo", "Em contato", "Test Drive", "Negociação", "Fechado"])
                 .reset_index())
        funil.columns = ["Etapa", "Qtd"]
        fig = px.funnel(funil, x="Qtd", y="Etapa", title="Funil de vendas")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        origem = leads["origem"].value_counts().reset_index()
        origem.columns = ["Origem", "Qtd"]
        fig = px.pie(origem, names="Origem", values="Qtd", hole=0.5,
                     title="Origem dos leads")
        st.plotly_chart(fig, use_container_width=True)

    k1, k2, k3 = st.columns(3)
    fechados = int((leads["etapa"] == "Fechado").sum())
    k1.metric("Total de leads", len(leads))
    k2.metric("Convertidos", fechados, f"{fechados/len(leads)*100:.0f}% de conversão")
    k3.metric("Orçamento médio", f"R$ {leads['orcamento'].mean()/1000:.0f} mil")

    st.subheader("📋 Lista de leads")
    st.dataframe(leads, use_container_width=True, hide_index=True, height=400)


# ------------------------------------------------------------------
# Sidebar + roteamento
# ------------------------------------------------------------------
with st.sidebar:
    st.title("🚗 AutoPrime")
    st.caption("Concessionária multimarcas")
    st.divider()
    pagina = st.radio(
        "Navegação",
        ["🏪 Loja", "📊 Dashboard", "📦 Estoque", "👥 Leads & CRM"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("🧪 Ambiente de demonstração — dados fictícios.")

if pagina == "🏪 Loja":
    pagina_loja()
elif pagina == "📊 Dashboard":
    pagina_dashboard()
elif pagina == "📦 Estoque":
    pagina_estoque()
else:
    pagina_leads()