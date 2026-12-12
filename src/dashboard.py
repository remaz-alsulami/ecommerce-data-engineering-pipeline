import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sqlalchemy import create_engine

st.set_page_config(page_title="E-Commerce Analytics Dashboard", layout="wide")

DB_URL = 'postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/postgres'
engine = create_engine(DB_URL)

# ============ Neon color palette ============
CYAN = "#00E5FF"
PURPLE = "#B14EFF"
TEAL = "#00C9A7"
BLUE = "#2D9CDB"
PINK = "#FF3EA5"
PALETTE = [CYAN, PURPLE, TEAL, BLUE, PINK]

BG = "#0B0F1A"
CARD_BG = "#131A2A"

# ============ Custom CSS: glow effect on cards + charts ============
st.markdown(f"""
<style>
    .stApp {{
        background: radial-gradient(circle at 20% 0%, #12203a 0%, {BG} 55%);
    }}
    div[data-testid="stMetric"] {{
        background: {CARD_BG};
        border: 1px solid rgba(0, 229, 255, 0.35);
        border-radius: 12px;
        padding: 16px 18px;
        box-shadow: 0 0 18px rgba(0, 229, 255, 0.15);
    }}
    div[data-testid="stMetricValue"] {{
        color: {CYAN};
        text-shadow: 0 0 10px rgba(0, 229, 255, 0.55);
    }}
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background: {CARD_BG};
        border: 1px solid rgba(177, 78, 255, 0.25);
        border-radius: 12px;
        box-shadow: 0 0 16px rgba(177, 78, 255, 0.10);
    }}
    h1, h2, h3 {{
        text-shadow: 0 0 12px rgba(0, 229, 255, 0.25);
    }}
</style>
""", unsafe_allow_html=True)

def style_fig(fig):
    fig.update_layout(
        plot_bgcolor=CARD_BG,
        paper_bgcolor=CARD_BG,
        font_color="#E8ECF4",
        title_font_color=CYAN,
        margin=dict(t=50, b=20),
        legend=dict(bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(gridcolor="rgba(255,255,255,0.08)")
    fig.update_yaxes(gridcolor="rgba(255,255,255,0.08)")
    return fig

st.title("E-Commerce Analytics Dashboard")
st.caption("Brazilian E-Commerce (Olist), built on a PostgreSQL Fact Constellation Data Warehouse. Amounts are in Brazilian reais (R$).")

# ============ Load base data once ============
@st.cache_data
def load_data():
    query = """
        SELECT
            f.order_id, f.price, f.freight_value, f.order_status,
            d.full_date, d.year, d.month, d.month_name,
            p.product_category_name_english AS category,
            c.customer_state, c.customer_city
        FROM fact_order_items f
        JOIN dim_date d ON f.date_id = d.date_id
        JOIN dim_product p ON f.product_id = p.product_id
        JOIN dim_customer c ON f.customer_id = c.customer_id
    """
    return pd.read_sql(query, engine)

df = load_data()

# ============ Sidebar filters ============
st.sidebar.header("Filters")

years = sorted(df['year'].unique())
selected_years = st.sidebar.multiselect("Year", years, default=years)

categories = sorted(df['category'].dropna().unique())
selected_categories = st.sidebar.multiselect("Product Category", categories, default=[])

states = sorted(df['customer_state'].dropna().unique())
selected_states = st.sidebar.multiselect("Customer State", states, default=[])

# Revenue should count real sales, so delivered is the default.
# Add other statuses here to see how much they would change the numbers.
statuses = sorted(df['order_status'].unique())
selected_statuses = st.sidebar.multiselect(
    "Order Status", statuses,
    default=['delivered'] if 'delivered' in statuses else statuses
)

filtered = df[df['year'].isin(selected_years)]
filtered = filtered[filtered['order_status'].isin(selected_statuses)]
if selected_categories:
    filtered = filtered[filtered['category'].isin(selected_categories)]
if selected_states:
    filtered = filtered[filtered['customer_state'].isin(selected_states)]

if filtered.empty:
    st.warning("No data matches the current filters.")
    st.stop()

st.caption("Showing orders with status: " + ", ".join(selected_statuses))

# ============ KPIs ============
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Orders", f"{filtered['order_id'].nunique():,}")
col2.metric("Total Items", f"{len(filtered):,}")
col3.metric("Total Revenue", f"R${filtered['price'].sum():,.2f}")
col4.metric("Avg. Order Value", f"R${(filtered['price'].sum() / filtered['order_id'].nunique()):,.2f}")

st.divider()

# ============ Monthly revenue trend ============
monthly = (
    filtered.groupby(['year', 'month', 'month_name'])['price']
    .sum()
    .reset_index()
    .sort_values(['year', 'month'])
)
monthly['label'] = monthly['year'].astype(str) + '-' + monthly['month'].astype(str).str.zfill(2)

fig_trend = go.Figure()
fig_trend.add_trace(go.Scatter(
    x=monthly['label'], y=monthly['price'],
    mode='lines+markers',
    line=dict(color=CYAN, width=3),
    marker=dict(size=6, color=CYAN, line=dict(color="white", width=1)),
    fill='tozeroy',
    fillcolor="rgba(0, 229, 255, 0.08)",
))
fig_trend.update_layout(title="Monthly Revenue Trend")
st.plotly_chart(style_fig(fig_trend), width='stretch')

# ============ Two-column charts ============
c1, c2 = st.columns(2)

with c1:
    top_categories = (
        filtered.groupby('category')['price']
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    fig_cat = px.bar(
        top_categories, x='price', y='category', orientation='h',
        title="Top 10 Categories by Revenue",
        labels={'price': 'Revenue (R$)', 'category': ''},
        color='price', color_continuous_scale=[PURPLE, CYAN],
    )
    fig_cat.update_layout(yaxis=dict(autorange="reversed"), coloraxis_showscale=False)
    st.plotly_chart(style_fig(fig_cat), width='stretch')

with c2:
    by_state = (
        filtered.groupby('customer_state')['price']
        .sum()
        .sort_values(ascending=False)
        .head(10)
        .reset_index()
    )
    fig_state = px.bar(
        by_state, x='customer_state', y='price',
        title="Top 10 States by Revenue",
        labels={'customer_state': 'State', 'price': 'Revenue (R$)'},
        color='price', color_continuous_scale=[BLUE, TEAL],
    )
    fig_state.update_layout(coloraxis_showscale=False)
    st.plotly_chart(style_fig(fig_state), width='stretch')

# ============ Order status breakdown ============
status_counts = filtered['order_status'].value_counts().reset_index()
status_counts.columns = ['order_status', 'count']

fig_status = px.pie(
    status_counts, names='order_status', values='count',
    title="Order Status Breakdown",
    hole=0.55,
    color_discrete_sequence=PALETTE,
)
fig_status.update_traces(marker=dict(line=dict(color=BG, width=2)))
st.plotly_chart(style_fig(fig_status), width='stretch')

st.divider()

# ============ Raw sample ============
with st.expander("View filtered raw data"):
    st.dataframe(filtered.head(200))
