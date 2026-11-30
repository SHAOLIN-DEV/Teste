import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Stark Eats · Delivery",
    page_icon="🍔",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════════
# CSS · TEMA STARK
# ══════════════════════════════════════════════════════════════
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@400;600;700&display=swap');

.stApp {
    background: radial-gradient(circle at 20% 20%, #1a1f2e 0%, #0a0e1a 50%, #000000 100%);
    font-family: 'Rajdhani', sans-serif;
    color: #c9d1d9;
}
header[data-testid="stHeader"] { background: transparent; }

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0a0e1a 0%, #1a0f0f 100%);
    border-right: 2px solid #e62429;
    box-shadow: 2px 0 20px rgba(230, 36, 41, 0.3);
}

h1, h2, h3 {
    font-family: 'Orbitron', sans-serif !important;
    color: #00d4ff !important;
    text-shadow: 0 0 10px rgba(0, 212, 255, 0.5);
    letter-spacing: 2px;
}
h1 { text-transform: uppercase; }
h3 { font-size: 1.1rem !important; }

[data-testid="stMetricValue"] {
    color: #ffb800 !important;
    font-family: 'Orbitron', sans-serif;
    text-shadow: 0 0 15px rgba(255, 184, 0, 0.6);
}
[data-testid="stMetricLabel"] {
    color: #00d4ff !important; text-transform: uppercase; letter-spacing: 1px;
}
[data-testid="stMetricDelta"] { color: #00ff88 !important; }

.stButton > button {
    background: linear-gradient(135deg, #e62429 0%, #8b0000 100%);
    color: white; border: 1px solid #ffb800; border-radius: 4px;
    font-family: 'Orbitron', sans-serif; letter-spacing: 1px;
    text-transform: uppercase; transition: all 0.3s ease;
    box-shadow: 0 0 10px rgba(230, 36, 41, 0.4);
}
.stButton > button:hover {
    background: linear-gradient(135deg, #ffb800 0%, #e62429 100%);
    box-shadow: 0 0 20px rgba(255, 184, 0, 0.8); transform: translateY(-2px);
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(135deg, rgba(10,14,26,0.9) 0%, rgba(26,15,15,0.8) 100%);
    border: 1px solid #00d4ff; border-radius: 8px;
    box-shadow: 0 0 15px rgba(0, 212, 255, 0.2), inset 0 0 20px rgba(0, 212, 255, 0.05);
}

[data-testid="stDataFrame"] { background: #0a0e1a; border: 1px solid #00d4ff; }

input, select, textarea {
    background: #0a0e1a !important; color: #00d4ff !important;
    border: 1px solid #00d4ff !important;
}

hr { border-color: #e62429; }
</style>""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# DADOS FICTÍCIOS
# ══════════════════════════════════════════════════════════════
@st.cache_data
def gerar_cardapio():
    itens = {
        "Burgers": [
            ("Stark Burger", 42.90, "Blend 180g, cheddar, bacon e molho arc reator"),
            ("Iron Cheese", 38.50, "Triple cheddar, carne 160g e cebola crispy"),
            ("Arc Reactor BBQ", 46.90, "Costela desfiada, molho BBQ e onion rings"),
            ("War Machine Bacon", 49.90, "Blend 200g, bacon duplo, cheddar e molho especial"),
            ("Pepper Potts Classic", 35.90, "Blend 150g, queijo, alface, tomate e picles"),
        ],
        "Pizzas": [
            ("Mark I Margherita", 52.90, "Molho artesanal, muçarela e manjericão fresco"),
            ("Mark II Pepperoni", 58.90, "Muçarela, pepperoni fatiado e orégano"),
            ("Mark III Quattro", 62.90, "Quatro queijos premium selecionados"),
            ("Mark IV Supreme", 68.90, "Calabresa, cebola, azeitona e pimentão"),
            ("Mark V Veggie", 55.90, "Abobrinha, berinjela, tomate e rúcula"),
        ],
        "Japonesa": [
            ("Sushi Stark", 78.90, "Combinado com 20 peças variadas"),
            ("Temaki Repulsor", 42.90, "Temaki de salmão com cream cheese"),
            ("Hot Roll Arc", 48.90, "Hot roll empanado — 10 peças"),
            ("Sashimi Premium", 89.90, "Sashimi de salmão — 15 fatias"),
            ("Yakisoba HUD", 39.90, "Yakisoba de frango e legumes frescos"),
        ],
        "Bebidas": [
            ("Smoothie Reactor", 18.90, "Frutas vermelhas, iogurte e mel"),
            ("Suco Vibranium", 14.90, "Laranja, acerola e gengibre"),
            ("Refri Stark", 8.90, "Lata 350ml gelada"),
            ("Café Hulk", 12.90, "Expresso duplo encorpado"),
            ("Milkshake Friday", 24.90, "Chocolate belga com chantilly"),
        ],
        "Sobremesas": [
            ("Bolo Stark Tower", 22.90, "Bolo de chocolate em camadas"),
            ("Donut Arc", 12.90, "Donut recheado com nutella"),
            ("Brownie Mark VII", 18.90, "Brownie quente com sorvete"),
            ("Sorvete JARVIS", 16.90, "Sorvete artesanal — 2 bolas"),
            ("Cheesecake Pepper", 24.90, "Cheesecake com frutas vermelhas"),
        ],
    }
    linhas, i = [], 1
    for cat, lst in itens.items():
        for nome, preco, desc in lst:
            linhas.append({"id": f"ITM-{i:03d}", "categoria": cat,
                           "nome": nome, "preco": preco, "descricao": desc})
            i += 1
    return pd.DataFrame(linhas)


@st.cache_data
def gerar_pedidos(_cardapio, n=250):
    np.random.seed(42)
    hoje = datetime.now()
    clientes = ["Tony S.", "Pepper P.", "Rhodey J.", "Happy H.", "Peter P.",
                "Natasha R.", "Clint B.", "Bruce B.", "Thor O.", "Wanda M.",
                "Vision", "Sam W.", "Bucky B.", "Carol D.", "Stephen S."]
    entregadores = ["JARVIS", "FRIDAY", "KAREN", "EDITH", "ULTRON"]
    status = ["Entregue", "Em rota", "Preparando", "Cancelado"]
    pesos = [0.72, 0.12, 0.10, 0.06]
    pagamentos = ["Pix", "Cartão", "Dinheiro"]

    pedidos = []
    for i in range(n):
        data = hoje - timedelta(
            days=int(np.random.randint(0, 30)),
            hours=int(np.random.randint(0, 24)),
            minutes=int(np.random.randint(0, 60)),
        )
        n_itens = int(np.random.randint(1, 5))
        itens = _cardapio.sample(n_itens)
        total = itens["preco"].sum()
        st_ = np.random.choice(status, p=pesos)
        tempo = int(np.random.randint(20, 65)) if st_ == "Entregue" else np.nan
        pedidos.append({
            "id": f"#STK-{2000+i:04d}",
            "data": data,
            "cliente": np.random.choice(clientes),
            "entregador": np.random.choice(entregadores),
            "itens": n_itens,
            "total": round(total, 2),
            "status": st_,
            "pagamento": np.random.choice(pagamentos),
            "tempo_entrega_min": tempo,
            "avaliacao": round(np.random.uniform(3.5, 5.0), 1) if st_ == "Entregue" else np.nan,
        })
    return pd.DataFrame(pedidos)


cardapio = gerar_cardapio()
pedidos = gerar_pedidos(cardapio)

# ══════════════════════════════════════════════════════════════
# HELPERS
# ══════════════════════════════════════════════════════════════
def apply_theme(fig):
    fig.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#c9d1d9", family="Rajdhani"),
        title_font=dict(color="#00d4ff", family="Orbitron", size=16),
        xaxis=dict(gridcolor="rgba(0,212,255,0.15)", zerolinecolor="rgba(230,36,41,0.3)"),
        yaxis=dict(gridcolor="rgba(0,212,255,0.15)", zerolinecolor="rgba(230,36,41,0.3)"),
        margin=dict(l=20, r=20, t=50, b=20),
    )
    return fig


if "cart" not in st.session_state:
    st.session_state.cart = {}


def add_to_cart(item):
    cid = item["id"]
    if cid in st.session_state.cart:
        st.session_state.cart[cid]["qty"] += 1
    else:
        st.session_state.cart[cid] = {
            "nome": item["nome"], "preco": item["preco"], "qty": 1
        }


def cart_total():
    return sum(v["preco"] * v["qty"] for v in st.session_state.cart.values())


def cart_count():
    return sum(v["qty"] for v in st.session_state.cart.values())


# ══════════════════════════════════════════════════════════════
# PÁGINAS
# ══════════════════════════════════════════════════════════════
def pagina_cardapio():
    st.markdown("""
    <div style="background: linear-gradient(90deg, #e62429 0%, #ffb800 50%, #00d4ff 100%);
                padding: 2px; border-radius: 10px; margin-bottom: 1.5rem;">
        <div style="background: #0a0e1a; padding: 1.5rem; border-radius: 8px; text-align: center;">
            <h1 style="color: #ffb800; font-family: Orbitron; margin: 0; letter-spacing: 6px; font-size: 2.5rem;">
                STARK EATS
            </h1>
            <p style="color: #00d4ff; margin: 0.5rem 0 0 0; letter-spacing: 3px; font-size: 0.85rem;">
                TECNOLOGIA DE PONTA · DELIVERY DE OUTRO NÍVEL
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([2, 1, 1])
    busca = col1.text_input("🔍 Buscar item", placeholder="Ex: Stark Burger, Pizza...")
    cat_sel = col2.selectbox("Categoria", ["Todas"] + sorted(cardapio["categoria"].unique()))
    ordem = col3.selectbox("Ordenar por", ["Nome", "Preço ↓", "Preço ↑"])

    base = cardapio.copy()
    if busca:
        base = base[base["nome"].str.contains(busca, case=False) |
                    base["descricao"].str.contains(busca, case=False)]
    if cat_sel != "Todas":
        base = base[base["categoria"] == cat_sel]
    if ordem == "Preço ↓":
        base = base.sort_values("preco", ascending=False)
    elif ordem == "Preço ↑":
        base = base.sort_values("preco")
    else:
        base = base.sort_values("nome")

    st.markdown(f"**{len(base)} item(ns) disponível(is)**")

    for i in range(0, len(base), 3):
        cols = st.columns(3, gap="medium")
        for j in range(3):
            if i + j >= len(base):
                break
            item = base.iloc[i + j]
            with cols[j]:
                with st.container(border=True):
                    st.markdown(f"### {item['nome']}")
                    st.caption(f"⚡ {item['categoria']}")
                    st.write(item["descricao"])
                    st.markdown(f"#### 💰 R$ {item['preco']:.2f}")
                    if st.button("➕ Adicionar", key=f"add_{item['id']}",
                                 use_container_width=True):
                        add_to_cart(item)
                        st.toast(f"✅ {item['nome']} adicionado!", icon="🛒")


def pagina_dashboard():
    st.title("📊 Command Center")
    st.caption("Métricas operacionais em tempo real · Stark Eats")

    hoje = pd.Timestamp.now().normalize()
    ontem = hoje - pd.Timedelta(days=1)
    pedidos_hoje = pedidos[pedidos["data"] >= hoje]
    pedidos_ontem = pedidos[(pedidos["data"] >= ontem) & (pedidos["data"] < hoje)]
    entregues = pedidos[pedidos["status"] == "Entregue"]

    receita = entregues["total"].sum()
    ticket = entregues["total"].mean()
    tempo_medio = entregues["tempo_entrega_min"].mean()
    taxa = len(entregues) / len(pedidos) * 100
    cancelados = (pedidos["status"] == "Cancelado").sum()

    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("📦 Pedidos hoje", len(pedidos_hoje),
              delta=len(pedidos_hoje) - len(pedidos_ontem))
    k2.metric("💰 Receita total", f"R$ {receita/1000:.1f}k")
    k3.metric("🎯 Ticket médio", f"R$ {ticket:.2f}")
    k4.metric("⏱️ Tempo médio", f"{tempo_medio:.0f} min")
    k5.metric("🚫 Cancelados", cancelados,
              delta=f"{(1-taxa)*100:.1f}% risco", delta_color="inverse")

    st.divider()

    col1, col2 = st.columns(2)
    with col1:
        hj = entregues.copy()
        hj["hora"] = hj["data"].dt.hour
        por_hora = hj.groupby("hora").size().reset_index(name="Pedidos")
        fig = px.area(por_hora, x="hora", y="Pedidos",
                      title="Fluxo de pedidos por hora",
                      color_discrete_sequence=["#00d4ff"])
        fig.update_traces(line=dict(width=3), fill="tozeroy",
                          fillcolor="rgba(0, 212, 255, 0.15)")
        st.plotly_chart(apply_theme(fig), use_container_width=True)

    with col2:
        ult7 = entregues[entregues["data"] >= pd.Timestamp.now() - pd.Timedelta(days=7)].copy()
        ult7["dia"] = ult7["data"].dt.strftime("%d/%m")
        por_dia = (ult7.groupby("dia")
                   .agg(Pedidos=("id", "count"), Receita=("total", "sum"))
                   .reset_index())
        fig = px.bar(por_dia, x="dia", y="Receita",
                     title="Receita · últimos 7 dias",
                     color_discrete_sequence=["#ffb800"])
        st.plotly_chart(apply_theme(fig), use_container_width=True)

    col1, col2 = st.columns(2)
    with col1:
        sc = pedidos["status"].value_counts().reset_index()
        sc.columns = ["Status", "Qtd"]
        colors = {"Entregue": "#00ff88", "Em rota": "#00d4ff",
                  "Preparando": "#ffb800", "Cancelado": "#e62429"}
        fig = px.pie(sc, names="Status", values="Qtd", hole=0.6,
                     title="Status dos pedidos", color="Status",
                     color_discrete_map=colors)
        st.plotly_chart(apply_theme(fig), use_container_width=True)

    with col2:
        top = (entregues.groupby("entregador")
               .agg(Entregas=("id", "count"))
               .reset_index().sort_values("Entregas"))
        fig = px.bar(top, x="Entregas", y="entregador", orientation="h",
                     title="Top entregadores",
                     color_discrete_sequence=["#e62429"])
        st.plotly_chart(apply_theme(fig), use_container_width=True)

    st.divider()
    st.subheader("💳 Formas de pagamento")
    pg = entregues.groupby("pagamento").agg(
        Qtd=("id", "count"), Valor=("total", "sum")).reset_index()
    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(pg, x="pagamento", y="Qtd", color="pagamento",
                     title="Volume por método",
                     color_discrete_sequence=["#00d4ff", "#ffb800", "#e62429"])
        fig.update_layout(showlegend=False)
        st.plotly_chart(apply_theme(fig), use_container_width=True)
    with c2:
        fig = px.pie(pg, names="pagamento", values="Valor",
                     title="Receita por método",
                     color_discrete_sequence=["#00d4ff", "#ffb800", "#e62429"])
        st.plotly_chart(apply_theme(fig), use_container_width=True)


def pagina_pedidos():
    st.title("📋 Gestão de Pedidos")
    st.caption("Todos os pedidos registrados · exportação em CSV disponível")

    c1, c2, c3 = st.columns(3)
    st_sel = c1.multiselect("Status", pedidos["status"].unique().tolist(),
                            default=pedidos["status"].unique().tolist())
    ent_sel = c2.multiselect("Entregador", pedidos["entregador"].unique().tolist())
    busca = c3.text_input("Buscar (cliente ou ID)")

    base = pedidos[pedidos["status"].isin(st_sel)]
    if ent_sel:
        base = base[base["entregador"].isin(ent_sel)]
    if busca:
        base = base[base["cliente"].str.contains(busca, case=False) |
                    base["id"].str.contains(busca, case=False)]

    base = base.sort_values("data", ascending=False)
    st.markdown(f"**{len(base)} pedido(s) encontrado(s)**")

    visao = base.copy()
    visao["data"] = visao["data"].dt.strftime("%d/%m/%Y %H:%M")
    visao["total"] = visao["total"].map(lambda x: f"R$ {x:.2f}")
    visao["tempo_entrega_min"] = visao["tempo_entrega_min"].fillna(0).astype(int).astype(str) + " min"
    visao["avaliacao"] = visao["avaliacao"].fillna(0)
    st.dataframe(visao, use_container_width=True, hide_index=True, height=500)

    st.download_button(
        "⬇️ Baixar CSV",
        base.to_csv(index=False).encode("utf-8"),
        "pedidos.csv", "text/csv", use_container_width=True,
    )


def pagina_entregadores():
    st.title("🛵 Frota de Entregadores")
    st.caption("Performance e status em tempo real")

    stats = (pedidos[pedidos["status"] == "Entregue"]
             .groupby("entregador")
             .agg(Entregas=("id", "count"),
                  Tempo=("tempo_entrega_min", "mean"),
                  Avaliacao=("avaliacao", "mean"),
                  Receita=("total", "sum"))
             .reset_index())

    np.random.seed(1)
    stats["Status"] = np.random.choice(
        ["Disponível", "Em rota", "Offline"], len(stats), p=[0.5, 0.35, 0.15])

    cols = st.columns(len(stats), gap="medium")
    for i, (_, row) in enumerate(stats.iterrows()):
        with cols[i]:
            with st.container(border=True):
                st.markdown(f"### {row['entregador']}")
                icone = {"Disponível": "🟢", "Em rota": "🟡", "Offline": "⚫"}
                st.write(f"{icone[row['Status']]} **{row['Status']}**")
                st.metric("Entregas", int(row["Entregas"]))
                st.metric("Tempo médio", f"{row['Tempo']:.0f} min")
                st.metric("Avaliação", f"⭐ {row['Avaliacao']:.1f}")

    st.divider()
    st.subheader("📊 Comparativo · Tempo × Avaliação × Volume")
    fig = px.scatter(stats, x="Tempo", y="Avaliacao", size="Entregas",
                     color="entregador", hover_name="entregador",
                     color_discrete_sequence=["#00d4ff", "#ffb800",
                                              "#e62429", "#00ff88", "#a855f7"])
    st.plotly_chart(apply_theme(fig), use_container_width=True)

    st.subheader("📈 Ranking")
    rank = stats.sort_values("Entregas", ascending=False).copy()
    rank["Receita"] = rank["Receita"].map(lambda x: f"R$ {x:.2f}")
    rank["Avaliacao"] = rank["Avaliacao"].map(lambda x: f"⭐ {x:.1f}")
    rank["Tempo"] = rank["Tempo"].map(lambda x: f"{x:.0f} min")
    st.dataframe(rank[["entregador", "Status", "Entregas", "Tempo", "Avaliacao", "Receita"]],
                 use_container_width=True, hide_index=True)


def pagina_clientes():
    st.title("👥 Base de Clientes")
    st.caption("Ranking de consumo · LTV e frequência")

    cli = (pedidos.groupby("cliente")
           .agg(Pedidos=("id", "count"),
                Gasto=("total", "sum"),
                Ticket=("total", "mean"),
                Ultimo=("data", "max"))
           .reset_index().sort_values("Gasto", ascending=False))

    c1, c2, c3 = st.columns(3)
    c1.metric("👥 Total clientes", len(cli))
    c2.metric("💎 Top cliente", cli.iloc[0]["cliente"])
    c3.metric("💰 Maior LTV", f"R$ {cli.iloc[0]['Gasto']:.2f}")

    st.divider()

    visao = cli.copy()
    visao["Gasto"] = visao["Gasto"].map(lambda x: f"R$ {x:.2f}")
    visao["Ticket"] = visao["Ticket"].map(lambda x: f"R$ {x:.2f}")
    visao["Ultimo"] = visao["Ultimo"].dt.strftime("%d/%m/%Y")
    st.dataframe(visao, use_container_width=True, hide_index=True)

    st.subheader("🏆 Top 10 clientes por gasto")
    fig = px.bar(cli.head(10), x="Gasto", y="cliente", orientation="h",
                 color_discrete_sequence=["#ffb800"])
    st.plotly_chart(apply_theme(fig), use_container_width=True)


# ══════════════════════════════════════════════════════════════
# SIDEBAR · CARRINHO
# ══════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; margin-bottom: 1rem;">
        <div style="font-family: Orbitron; font-size: 1.4rem;
                    background: linear-gradient(90deg, #e62429, #ffb800);
                    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                    font-weight: 900; letter-spacing: 3px;">
            STARK EATS
        </div>
        <div style="color: #00d4ff; font-size: 0.72rem; letter-spacing: 2px;">
            DELIVERY SYSTEM v2.0
        </div>
    </div>
    """, unsafe_allow_html=True)

    pagina = st.radio(
        "Navegação",
        ["🍔 Cardápio", "📊 Dashboard", "📋 Pedidos",
         "🛵 Entregadores", "👥 Clientes"],
        label_visibility="collapsed",
    )

    st.divider()

    if st.session_state.cart:
        st.markdown(f"### 🛒 Carrinho ({cart_count()})")
        for cid, item in list(st.session_state.cart.items()):
            c1, c2, c3 = st.columns([4, 2, 1])
            c1.caption(f"**{item['nome']}** x{item['qty']}")
            c2.caption(f"R$ {item['preco']*item['qty']:.2f}")
            if c3.button("✖", key=f"del_{cid}"):
                del st.session_state.cart[cid]
                st.rerun()
        st.markdown(f"**💰 Total: R$ {cart_total():.2f}**")
        if st.button("🚀 Finalizar Pedido", use_container_width=True):
            total, qtd = cart_total(), cart_count()
            st.session_state.cart = {}
            st.toast(f"✅ Pedido confirmado! {qtd} item(ns) · R$ {total:.2f}", icon="🚀")
            st.rerun()
    else:
        st.caption("🛒 Carrinho vazio")

    st.divider()
    st.caption("⚡ Powered by Stark Industries")
    st.caption("🧪 Ambiente de demonstração")

# ══════════════════════════════════════════════════════════════
# ROTEAMENTO
# ══════════════════════════════════════════════════════════════
if pagina == "🍔 Cardápio":
    pagina_cardapio()
elif pagina == "📊 Dashboard":
    pagina_dashboard()
elif pagina == "📋 Pedidos":
    pagina_pedidos()
elif pagina == "🛵 Entregadores":
    pagina_entregadores()
else:
    pagina_clientes()
