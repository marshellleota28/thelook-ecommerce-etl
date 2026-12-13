"""
TheLook Ecommerce - Streamlit Analytics Dashboard
Connected to Google Cloud BigQuery (Medallion Architecture: Bronze -> Silver -> Gold)
"""

import os
import logging
from datetime import datetime

import pandas as pd
# pyrefly: ignore[missing-import]
import plotly.express as px
# pyrefly: ignore[missing-import]
import plotly.graph_objects as go
# pyrefly: ignore[missing-import]
import streamlit as st
# pyrefly: ignore[missing-import]
from google.cloud import bigquery
# pyrefly: ignore[missing-import]
from google.api_core.exceptions import GoogleAPIError, NotFound

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="TheLook Ecommerce Analytics",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ==========================================
# CUSTOM CSS - MODERN DARK BLUE THEME
# ==========================================
st.markdown("""
<style>
    .stApp {
        background-color: #0B1120;
        color: #F1F5F9;
    }

    section[data-testid="stSidebar"] {
        background-color: #111C30;
        border-right: 1px solid #1E293B;
    }

    .main-title {
        font-size: 30px;
        font-weight: 700;
        color: #F1F5F9;
        letter-spacing: -0.5px;
    }

    .subtitle {
        color: #94A3B8;
        font-size: 14px;
        margin-bottom: 12px;
    }

    div[data-testid="stMetric"] {
        background-color: #17243A;
        border: 1px solid #263750;
        padding: 16px 20px;
        border-radius: 12px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.2);
    }

    div[data-testid="stMetricLabel"] {
        color: #94A3B8;
        font-weight: 500;
        font-size: 13px;
    }

    div[data-testid="stMetricValue"] {
        color: #60A5FA;
        font-weight: 700;
        font-size: 26px;
    }

    .status-badge {
        display: inline-block;
        padding: 4px 10px;
        border-radius: 9999px;
        font-size: 12px;
        font-weight: 600;
    }

    .badge-success {
        background-color: rgba(16, 185, 129, 0.2);
        color: #34D399;
        border: 1px solid #059669;
    }

    .badge-error {
        background-color: rgba(239, 68, 68, 0.2);
        color: #F87171;
        border: 1px solid #DC2626;
    }

    .pipeline-card {
        background-color: #17243A;
        border: 1px solid #263750;
        border-radius: 10px;
        padding: 16px;
        margin-bottom: 12px;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# CONFIGURATION & CONSTANTS
# ==========================================
PROJECT_ID = os.getenv("GCP_PROJECT_ID", "agile-extension-510003-j0")
DATASET_BRONZE = os.getenv("DATASET_BRONZE", "thelook_bronze")
DATASET_SILVER = os.getenv("DATASET_SILVER", "thelook_silver")
DATASET_GOLD = os.getenv("DATASET_GOLD", "thelook_gold")

logger = logging.getLogger(__name__)

# ==========================================
# HELPER FORMATTING FUNCTIONS
# ==========================================
def format_currency(val) -> str:
    """Format safe currency string."""
    if val is None or pd.isna(val):
        return "$0.00"
    try:
        return f"${float(val):,.2f}"
    except (ValueError, TypeError):
        return "$0.00"


def format_number(val) -> str:
    """Format safe integer string."""
    if val is None or pd.isna(val):
        return "0"
    try:
        return f"{int(val):,}"
    except (ValueError, TypeError):
        return "0"


def apply_dark_chart_theme(fig):
    """Terapkan tema modern dark blue pada Plotly figure."""
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#111C30",
        plot_bgcolor="#111C30",
        font=dict(color="#CBD5E1", family="sans-serif"),
        margin=dict(l=20, r=20, t=40, b=20),
        xaxis=dict(gridcolor="#1E293B", zerolinecolor="#1E293B"),
        yaxis=dict(gridcolor="#1E293B", zerolinecolor="#1E293B"),
    )
    return fig


# ==========================================
# BIGQUERY CLIENT & CACHED DATA FETCHERS
# ==========================================
@st.cache_resource
def get_bigquery_client():
    """Inisialisasi BigQuery Client."""
    return bigquery.Client(project=PROJECT_ID)


@st.cache_data(ttl=300)
def check_bigquery_connection():
    """Tes koneksi sederhana ke BigQuery."""
    try:
        client = get_bigquery_client()
        query = "SELECT CURRENT_DATE() AS curr_date, CURRENT_TIMESTAMP() AS last_checked"
        df = client.query(query).to_dataframe()
        return True, df.iloc[0]["last_checked"], None
    except Exception as e:
        return False, None, str(e)


@st.cache_data(ttl=600)
def fetch_business_kpis():
    """
    Mengambil metrik ringkasan bisnis (KPI).
    Dirancang toleran: jika salah satu tabel belum siap, tidak merusak KPI lainnya.
    """
    client = get_bigquery_client()
    kpis = {
        "total_revenue": 0.0,
        "total_orders": 0,
        "total_products": 0,
        "total_customers": 0,
        "revenue_source": "None",
        "orders_source": "None",
        "products_source": "None",
        "customers_source": "None",
        "errors": []
    }

    # 1. Total Revenue dari Gold (atau fallback Silver)
    try:
        query_rev = f"""
            SELECT 
                COALESCE(SUM(total_revenue), SUM(total_sales), 0.0) AS revenue 
            FROM `{PROJECT_ID}.{DATASET_GOLD}.gold_monthly_sales`
        """
        df_rev = client.query(query_rev).to_dataframe()
        if not df_rev.empty and pd.notnull(df_rev.iloc[0]["revenue"]):
            kpis["total_revenue"] = float(df_rev.iloc[0]["revenue"])
            kpis["revenue_source"] = f"{DATASET_GOLD}.gold_monthly_sales"
    except Exception as e:
        # Fallback ke silver.order_items jika gold belum siap
        try:
            query_rev_fallback = f"""
                SELECT SUM(sale_price) AS revenue 
                FROM `{PROJECT_ID}.{DATASET_SILVER}.order_items`
                WHERE status NOT IN ('Cancelled', 'Returned')
            """
            df_rev = client.query(query_rev_fallback).to_dataframe()
            if not df_rev.empty and pd.notnull(df_rev.iloc[0]["revenue"]):
                kpis["total_revenue"] = float(df_rev.iloc[0]["revenue"])
                kpis["revenue_source"] = f"{DATASET_SILVER}.order_items (Fallback)"
        except Exception as e2:
            kpis["errors"].append(f"Revenue Table: {str(e)}")

    # 2. Total Orders dari Silver
    try:
        query_ord = f"""
            SELECT COUNT(DISTINCT order_id) AS total_orders 
            FROM `{PROJECT_ID}.{DATASET_SILVER}.orders`
        """
        df_ord = client.query(query_ord).to_dataframe()
        if not df_ord.empty:
            kpis["total_orders"] = int(df_ord.iloc[0]["total_orders"])
            kpis["orders_source"] = f"{DATASET_SILVER}.orders"
    except Exception as e:
        kpis["errors"].append(f"Orders Table: {str(e)}")

    # 3. Total Products dari Silver
    try:
        query_prod = f"""
            SELECT COUNT(DISTINCT id) AS total_products 
            FROM `{PROJECT_ID}.{DATASET_SILVER}.products`
        """
        df_prod = client.query(query_prod).to_dataframe()
        if not df_prod.empty:
            kpis["total_products"] = int(df_prod.iloc[0]["total_products"])
            kpis["products_source"] = f"{DATASET_SILVER}.products"
    except Exception as e:
        # Coba nama kolom product_id jika id tidak ada
        try:
            query_prod_alt = f"""
                SELECT COUNT(DISTINCT product_id) AS total_products 
                FROM `{PROJECT_ID}.{DATASET_SILVER}.products`
            """
            df_prod = client.query(query_prod_alt).to_dataframe()
            if not df_prod.empty:
                kpis["total_products"] = int(df_prod.iloc[0]["total_products"])
                kpis["products_source"] = f"{DATASET_SILVER}.products"
        except Exception:
            kpis["errors"].append(f"Products Table: {str(e)}")

    # 4. Total Customers dari Silver
    try:
        query_cust = f"""
            SELECT COUNT(DISTINCT id) AS total_customers 
            FROM `{PROJECT_ID}.{DATASET_SILVER}.users`
        """
        df_cust = client.query(query_cust).to_dataframe()
        if not df_cust.empty:
            kpis["total_customers"] = int(df_cust.iloc[0]["total_customers"])
            kpis["customers_source"] = f"{DATASET_SILVER}.users"
    except Exception as e:
        try:
            query_cust_alt = f"""
                SELECT COUNT(DISTINCT user_id) AS total_customers 
                FROM `{PROJECT_ID}.{DATASET_SILVER}.users`
            """
            df_cust = client.query(query_cust_alt).to_dataframe()
            if not df_cust.empty:
                kpis["total_customers"] = int(df_cust.iloc[0]["total_customers"])
                kpis["customers_source"] = f"{DATASET_SILVER}.users"
        except Exception:
            kpis["errors"].append(f"Users Table: {str(e)}")

    return kpis


@st.cache_data(ttl=600)
def fetch_monthly_sales_trend():
    """Mengambil riwayat penjualan bulanan dari Gold Table."""
    client = get_bigquery_client()
    try:
        query = f"""
            SELECT
                order_month,
                ROUND(SUM(COALESCE(total_revenue, total_sales, 0)), 2) AS monthly_revenue,
                SUM(COALESCE(total_items_sold, 1)) AS items_sold
            FROM `{PROJECT_ID}.{DATASET_GOLD}.gold_monthly_sales`
            GROUP BY order_month
            ORDER BY order_month ASC
        """
        df = client.query(query).to_dataframe()
        return df, None
    except Exception as e:
        return pd.DataFrame(), str(e)


@st.cache_data(ttl=600)
def fetch_top_products(limit=10):
    """Mengambil produk terlaris berdasarkan revenue."""
    client = get_bigquery_client()
    try:
        query = f"""
            SELECT
                product_name,
                product_category,
                ROUND(SUM(COALESCE(total_revenue, total_sales, 0)), 2) AS total_revenue,
                SUM(COALESCE(total_items_sold, 1)) AS total_units_sold
            FROM `{PROJECT_ID}.{DATASET_GOLD}.gold_monthly_sales`
            WHERE product_name IS NOT NULL
            GROUP BY product_name, product_category
            ORDER BY total_revenue DESC
            LIMIT {limit}
        """
        df = client.query(query).to_dataframe()
        return df, None
    except Exception as e:
        return pd.DataFrame(), str(e)


@st.cache_data(ttl=600)
def fetch_category_distribution():
    """Distribusi penjualan per kategori produk."""
    client = get_bigquery_client()
    try:
        query = f"""
            SELECT
                product_category,
                ROUND(SUM(COALESCE(total_revenue, total_sales, 0)), 2) AS total_revenue,
                SUM(COALESCE(total_items_sold, 1)) AS total_items
            FROM `{PROJECT_ID}.{DATASET_GOLD}.gold_monthly_sales`
            WHERE product_category IS NOT NULL
            GROUP BY product_category
            ORDER BY total_revenue DESC
            LIMIT 15
        """
        df = client.query(query).to_dataframe()
        return df, None
    except Exception as e:
        return pd.DataFrame(), str(e)


@st.cache_data(ttl=600)
def fetch_customer_demographics():
    """Mengambil demografi pelanggan dari Silver Users."""
    client = get_bigquery_client()
    try:
        query = f"""
            SELECT
                country,
                COUNT(1) AS customer_count
            FROM `{PROJECT_ID}.{DATASET_SILVER}.users`
            WHERE country IS NOT NULL
            GROUP BY country
            ORDER BY customer_count DESC
            LIMIT 10
        """
        df = client.query(query).to_dataframe()
        return df, None
    except Exception as e:
        return pd.DataFrame(), str(e)


@st.cache_data(ttl=300)
def inspect_dataset_tables(dataset_name: str):
    """Daftar tabel yang tersedia di dalam sebuah dataset BigQuery."""
    try:
        client = get_bigquery_client()
        dataset_ref = f"{PROJECT_ID}.{dataset_name}"
        tables = list(client.list_tables(dataset_ref))
        return [t.table_id for t in tables], None
    except Exception as e:
        return [], str(e)


# ==========================================
# SIDEBAR NAVIGATION & STATUS
# ==========================================
with st.sidebar:
    st.title("🛒 TheLook")
    st.caption("Ecommerce Analytics Platform")

    st.divider()

    # Navigasi Interaktif
    st.subheader("Menu Navigasi")
    menu = st.radio(
        label="Pilih Halaman:",
        options=[
            "📊 Overview",
            "📈 Sales Analytics",
            "📦 Product Analytics",
            "👥 Customer Analytics",
            "⚙️ Data Pipeline",
        ],
        index=0,
        label_visibility="collapsed",
    )

    st.divider()

    # Status Koneksi BigQuery
    is_connected, last_ping, conn_err = check_bigquery_connection()
    st.subheader("BigQuery Status")

    if is_connected:
        st.markdown(
            '<span class="status-badge badge-success">● Connected</span>',
            unsafe_allow_html=True
        )
        st.caption(f"Project: `{PROJECT_ID}`")
        if last_ping:
            st.caption(f"Checked: {str(last_ping)[:19]}")
    else:
        st.markdown(
            '<span class="status-badge badge-error">● Disconnected</span>',
            unsafe_allow_html=True
        )
        st.caption(f"Project: `{PROJECT_ID}`")

    st.divider()

    # Tombol Refresh Cache
    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.caption("Architecture: Medallion (Bronze → Silver → Gold)")


# ==========================================
# HEADER UTAMA
# ==========================================
st.markdown(
    '<div class="main-title">TheLook Ecommerce Dashboard</div>',
    unsafe_allow_html=True
)
st.markdown(
    f'<div class="subtitle">'
    f'Enterprise Data Warehouse & Analytics on Google Cloud BigQuery | Project: <code>{PROJECT_ID}</code>'
    f'</div>',
    unsafe_allow_html=True
)

# Peringatan jika koneksi BigQuery gagal
if not is_connected:
    st.error("⚠️ Gagal terhubung ke Google Cloud BigQuery!")
    st.warning(
        "Pastikan Application Default Credentials (ADC) sudah aktif. "
        "Jalankan `gcloud auth application-default login` di terminal."
    )
    with st.expander("Lihat Detail Error Koneksi"):
        st.code(conn_err)
    st.stop()


# ==========================================
# PAGE 1: 📊 OVERVIEW
# ==========================================
if menu == "📊 Overview":
    st.subheader("Ringkasan Eksekutif Bisnis")

    with st.spinner("Memuat KPI bisnis..."):
        kpi = fetch_business_kpis()

    # 4 Kartu KPI Utama
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            label="Total Revenue (Gross)",
            value=format_currency(kpi["total_revenue"]),
            help=f"Sumber data: {kpi['revenue_source']}"
        )

    with col2:
        st.metric(
            label="Total Orders",
            value=format_number(kpi["total_orders"]),
            help=f"Sumber data: {kpi['orders_source']}"
        )

    with col3:
        st.metric(
            label="Total Products",
            value=format_number(kpi["total_products"]),
            help=f"Sumber data: {kpi['products_source']}"
        )

    with col4:
        st.metric(
            label="Total Customers",
            value=format_number(kpi["total_customers"]),
            help=f"Sumber data: {kpi['customers_source']}"
        )

    # Indikator Jika Ada Tabel yang Belum Siap
    if kpi["errors"]:
        with st.expander("ℹ️ Info Tabel Data Warehouse"):
            st.info(
                "Sebagian data mart sedang diproses atau belum di-load ke BigQuery. "
                "Detail respons query:"
            )
            for err in kpi["errors"]:
                st.caption(f"• {err}")

    st.divider()

    # Tren Penjualan Bulanan (Overview Chart)
    col_chart, col_side = st.columns([2, 1])

    with col_chart:
        st.markdown("##### 📈 Tren Penjualan Bulanan")
        df_monthly, err_monthly = fetch_monthly_sales_trend()

        if not df_monthly.empty:
            fig = px.line(
                df_monthly,
                x="order_month",
                y="monthly_revenue",
                markers=True,
                labels={"order_month": "Bulan", "monthly_revenue": "Revenue ($)"},
                title="Monthly Revenue Trend"
            )
            fig.update_traces(line_color="#38BDF8", marker=dict(size=6, color="#60A5FA"))
            apply_dark_chart_theme(fig)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info(
                "Grafik tren bulanan akan muncul setelah tabel "
                f"`{DATASET_GOLD}.gold_monthly_sales` selesai dibuat."
            )
            if err_monthly:
                st.caption(f"Query note: {err_monthly}")

    with col_side:
        st.markdown("##### 💡 Quick Stats")
        aov = 0.0
        if kpi["total_orders"] > 0 and kpi["total_revenue"] > 0:
            aov = kpi["total_revenue"] / kpi["total_orders"]

        st.metric(label="Average Order Value (AOV)", value=format_currency(aov))
        
        st.markdown("""
        **Pipeline Medallion:**
        - **Bronze:** Data CSV Mentah
        - **Silver:** Data Bersih & Terstandarisasi
        - **Gold:** Data Mart Siap Analisis
        """)


# ==========================================
# PAGE 2: 📈 SALES ANALYTICS
# ==========================================
elif menu == "📈 Sales Analytics":
    st.subheader("Analisis Penjualan & Revenue")

    df_monthly, err_monthly = fetch_monthly_sales_trend()

    if not df_monthly.empty:
        # Grafik Bar & Garis Gabungan
        tab1, tab2 = st.tabs(["📊 Visualisasi Tren", "📋 Data Tabel"])

        with tab1:
            fig = px.bar(
                df_monthly,
                x="order_month",
                y="monthly_revenue",
                labels={"order_month": "Bulan", "monthly_revenue": "Revenue ($)"},
                title="Monthly Revenue Performance",
                color_discrete_sequence=["#3B82F6"]
            )
            apply_dark_chart_theme(fig)
            st.plotly_chart(fig, use_container_width=True)

            fig_items = px.line(
                df_monthly,
                x="order_month",
                y="items_sold",
                markers=True,
                labels={"order_month": "Bulan", "items_sold": "Unit Terjual"},
                title="Monthly Items Sold Trend",
            )
            fig_items.update_traces(line_color="#10B981")
            apply_dark_chart_theme(fig_items)
            st.plotly_chart(fig_items, use_container_width=True)

        with tab2:
            st.dataframe(
                df_monthly.sort_values(by="order_month", ascending=False),
                use_container_width=True,
                hide_index=True
            )
            # Tombol Download CSV
            csv = df_monthly.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Unduh Data Sales (CSV)",
                data=csv,
                file_name="monthly_sales_trend.csv",
                mime="text/csv",
            )
    else:
        st.warning(
            f"Tabel `{DATASET_GOLD}.gold_monthly_sales` belum tersedia di BigQuery. "
            "Jalankan pipeline ETL untuk mengisi data mart ini."
        )
        if err_monthly:
            with st.expander("Detail pesan error"):
                st.code(err_monthly)


# ==========================================
# PAGE 3: 📦 PRODUCT ANALYTICS
# ==========================================
elif menu == "📦 Product Analytics":
    st.subheader("Analisis Performa Produk & Kategori")

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown("##### 🏆 Top 10 Produk Berdasarkan Revenue")
        df_top_prod, err_prod = fetch_top_products(limit=10)

        if not df_top_prod.empty:
            fig = px.bar(
                df_top_prod,
                x="total_revenue",
                y="product_name",
                orientation="h",
                labels={"total_revenue": "Revenue ($)", "product_name": "Produk"},
                color="total_revenue",
                color_continuous_scale="Blues",
            )
            fig.update_layout(yaxis=dict(autorange="reversed"))
            apply_dark_chart_theme(fig)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Data produk terlaris belum tersedia.")

    with col2:
        st.markdown("##### 🏷️ Distribusi Penjualan per Kategori")
        df_cat, err_cat = fetch_category_distribution()

        if not df_cat.empty:
            fig_pie = px.pie(
                df_cat,
                names="product_category",
                values="total_revenue",
                hole=0.45,
                color_discrete_sequence=px.colors.sequential.Teal,
            )
            apply_dark_chart_theme(fig_pie)
            st.plotly_chart(fig_pie, use_container_width=True)
        else:
            st.info("Data kategori produk belum tersedia.")

    if not df_top_prod.empty:
        st.divider()
        st.markdown("##### 📋 Daftar Detail Produk Unggulan")
        st.dataframe(df_top_prod, use_container_width=True, hide_index=True)


# ==========================================
# PAGE 4: 👥 CUSTOMER ANALYTICS
# ==========================================
elif menu == "👥 Customer Analytics":
    st.subheader("Demografi & Analisis Pelanggan")

    df_demo, err_demo = fetch_customer_demographics()

    if not df_demo.empty:
        col1, col2 = st.columns([2, 1])

        with col1:
            st.markdown("##### 🌍 10 Negara dengan Pelanggan Terbanyak")
            fig_geo = px.bar(
                df_demo,
                x="country",
                y="customer_count",
                labels={"country": "Negara", "customer_count": "Jumlah Pelanggan"},
                color="customer_count",
                color_continuous_scale="Viridis",
            )
            apply_dark_chart_theme(fig_geo)
            st.plotly_chart(fig_geo, use_container_width=True)

        with col2:
            st.markdown("##### 📋 Ringkasan Data")
            st.dataframe(df_demo, use_container_width=True, hide_index=True)
    else:
        st.warning(
            f"Tabel pelanggan `{DATASET_SILVER}.users` belum ditemukan di BigQuery."
        )
        if err_demo:
            with st.expander("Detail pesan"):
                st.code(err_demo)


# ==========================================
# PAGE 5: ⚙️ DATA PIPELINE & ARSITEKTUR
# ==========================================
elif menu == "⚙️ Data Pipeline":
    st.subheader("Status Pipeline & Arsitektur Data Warehouse")

    st.markdown("""
    Dashboard ini dibangun di atas **Medallion Architecture (Bronze → Silver → Gold)** 
    menggunakan **Google Cloud BigQuery**:
    """)

    col_b, col_s, col_g = st.columns(3)

    # 1. Bronze Layer
    with col_b:
        st.markdown("#### 🥉 Bronze Layer")
        st.caption("Raw Data Ingestion dari CSV")
        tables_b, err_b = inspect_dataset_tables(DATASET_BRONZE)
        if tables_b:
            st.success(f"Ditemukan {len(tables_b)} tabel")
            for t in tables_b:
                st.code(t, language=None)
        else:
            st.warning("Belum ada tabel / dataset belum dibuat.")
            if err_b:
                st.caption(f"Error: {err_b}")

    # 2. Silver Layer
    with col_s:
        st.markdown("#### 🥈 Silver Layer")
        st.caption("Cleaned & Validated Data")
        tables_s, err_s = inspect_dataset_tables(DATASET_SILVER)
        if tables_s:
            st.success(f"Ditemukan {len(tables_s)} tabel")
            for t in tables_s:
                st.code(t, language=None)
        else:
            st.warning("Belum ada tabel / dataset belum dibuat.")
            if err_s:
                st.caption(f"Error: {err_s}")

    # 3. Gold Layer
    with col_g:
        st.markdown("#### 🥇 Gold Layer")
        st.caption("Business Aggregated Data Mart")
        tables_g, err_g = inspect_dataset_tables(DATASET_GOLD)
        if tables_g:
            st.success(f"Ditemukan {len(tables_g)} tabel")
            for t in tables_g:
                st.code(t, language=None)
        else:
            st.warning("Belum ada tabel / dataset belum dibuat.")
            if err_g:
                st.caption(f"Error: {err_g}")

    st.divider()

    # Interaktif Query Tester (Untuk Debugging Cepat)
    st.subheader("🔍 BigQuery Ad-Hoc SQL Runner")
    st.caption("Jalankan query ad-hoc langsung dari dashboard untuk pengecekan data:")

    default_query = f"SELECT * FROM `{PROJECT_ID}.{DATASET_GOLD}.gold_monthly_sales` LIMIT 10"
    custom_sql = st.text_area("SQL Query:", value=default_query, height=100)

    if st.button("🚀 Run Query"):
        try:
            client = get_bigquery_client()
            with st.spinner("Menjalankan query di BigQuery..."):
                query_job = client.query(custom_sql)
                df_result = query_job.to_dataframe()
            st.success(f"Query berhasil! Menampilkan {len(df_result)} baris.")
            st.dataframe(df_result, use_container_width=True)
        except Exception as e:
            st.error("Query gagal dijalankan:")
            st.code(str(e))
