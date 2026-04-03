import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st
from babel.numbers import format_currency

# Set tema visualisasi
sns.set(style='dark')

# ==========================================
# FUNGSI UNTUK MENYIAPKAN DATA (HELPER)
# ==========================================

def create_daily_orders_df(df):
    daily_orders_df = df.resample(rule='D', on='order_purchase_timestamp').agg({
        "order_id": "nunique",
        "total_price": "sum"
    }).reset_index()
    daily_orders_df.rename(columns={
        "order_id": "order_count",
        "total_price": "revenue"
    }, inplace=True)
    return daily_orders_df

def create_sum_order_items_df(df):
    sum_order_items_df = df.groupby("product_category_name_english").agg({
        "order_id": "count",
        "price": "sum"
    }).rename(columns={"order_id": "product_count", "price": "revenue"}).sort_values(by="product_count", ascending=False).reset_index()
    return sum_order_items_df

def create_bystate_df(df):
    bystate_df = df.groupby(by="customer_state").customer_id.nunique().reset_index()
    bystate_df.rename(columns={"customer_id": "customer_count"}, inplace=True)
    return bystate_df

def create_rfm_df(df):
    rfm_df = df.groupby(by="customer_unique_id", as_index=False).agg({
        "order_purchase_timestamp": "max",
        "order_id": "nunique",
        "total_price": "sum"
    })
    rfm_df.columns = ["customer_id", "max_order_timestamp", "frequency", "monetary"]
    
    recent_date = df["order_purchase_timestamp"].max()
    rfm_df["recency"] = rfm_df["max_order_timestamp"].apply(lambda x: (recent_date - x).days)
    rfm_df.drop("max_order_timestamp", axis=1, inplace=True)
    
    return rfm_df

# ==========================================
# LOAD DATASET UTAMA
# ==========================================

# Membaca file csv hasil dari notebook
all_df = pd.read_csv("main_data.csv")

# Memastikan format tanggal sudah benar
all_df["order_purchase_timestamp"] = pd.to_datetime(all_df["order_purchase_timestamp"])
all_df.sort_values(by="order_purchase_timestamp", inplace=True)
all_df.reset_index(inplace=True)

# Menghitung total harga (harga barang + ongkir)
all_df["total_price"] = all_df["price"] + all_df["freight_value"]

# ==========================================
# MEMBUAT KOMPONEN SIDEBAR (FILTER)
# ==========================================

min_date = all_df["order_purchase_timestamp"].min()
max_date = all_df["order_purchase_timestamp"].max()

with st.sidebar:
    # Menampilkan logo dicoding (pastikan link aktif atau pakai gambar lokal)
    st.image("https://github.com/dicodingacademy/assets/raw/main/logo.png")
    
    # Input rentang waktu untuk filter data
    start_date, end_date = st.date_input(
        label='Pilih Rentang Waktu',
        min_value=min_date,
        max_value=max_date,
        value=[min_date, max_date]
    )

# Filter dataframe berdasarkan input dari sidebar
main_df = all_df[(all_df["order_purchase_timestamp"] >= str(start_date)) & 
                (all_df["order_purchase_timestamp"] <= str(end_date))]

# Memanggil fungsi-fungsi helper yang sudah dibuat
daily_orders_df = create_daily_orders_df(main_df)
sum_order_items_df = create_sum_order_items_df(main_df)
state_df = create_bystate_df(main_df)
rfm_df = create_rfm_df(main_df)

# ==========================================
# HALAMAN UTAMA DASHBOARD
# ==========================================

st.header('E-Commerce Public Dashboard :sparkles:')

# --- Bagian 1: Pesanan Harian ---
st.subheader('Daily Orders')
col1, col2 = st.columns(2)

with col1:
    st.metric("Total orders", value=daily_orders_df.order_count.sum())

with col2:
    total_revenue = format_currency(daily_orders_df.revenue.sum(), "BRL", locale='pt_BR') 
    st.metric("Total Revenue", value=total_revenue)

fig, ax = plt.subplots(figsize=(16, 8))
ax.plot(daily_orders_df["order_purchase_timestamp"], daily_orders_df["order_count"], marker='o', linewidth=2, color="#90CAF9")
ax.tick_params(axis='y', labelsize=20)
ax.tick_params(axis='x', labelsize=15)
st.pyplot(fig)

# --- Bagian 2: Produk Terbaik & Terburuk ---
st.subheader("Best & Worst Performing Product")
fig, ax = plt.subplots(nrows=1, ncols=2, figsize=(35, 15))

# Plot Produk Terlaris
sns.barplot(x="product_count", y="product_category_name_english", data=sum_order_items_df.head(5), palette="viridis", hue="product_category_name_english", legend=False, ax=ax[0])
ax[0].set_ylabel(None)
ax[0].set_xlabel("Number of Sales", fontsize=30)
ax[0].set_title("Best Performing Product", loc="center", fontsize=50)
ax[0].tick_params(axis='y', labelsize=35)
ax[0].tick_params(axis='x', labelsize=30)

# Plot Produk berdasarkan Revenue
sns.barplot(x="revenue", y="product_category_name_english", data=sum_order_items_df.sort_values(by="revenue", ascending=False).head(5), palette="magma", hue="product_category_name_english", legend=False, ax=ax[1])
ax[1].set_ylabel(None)
ax[1].set_xlabel("Revenue", fontsize=30)
ax[1].invert_xaxis()
ax[1].yaxis.set_label_position("right")
ax[1].yaxis.tick_right()
ax[1].set_title("Best Product by Revenue", loc="center", fontsize=50)
ax[1].tick_params(axis='y', labelsize=35)
ax[1].tick_params(axis='x', labelsize=30)
st.pyplot(fig)

# --- Bagian 3: Demografi Pelanggan ---
st.subheader("Customer Demographics")
fig, ax = plt.subplots(figsize=(16, 8))
sns.barplot(
    x="customer_count", 
    y="customer_state", 
    data=state_df.sort_values(by="customer_count", ascending=False).head(10),
    palette="viridis",
    hue="customer_state",
    legend=False
)
ax.set_title("Number of Customer by States", fontsize=25)
ax.set_xlabel(None)
ax.set_ylabel(None)
ax.tick_params(axis='y', labelsize=20)
ax.tick_params(axis='x', labelsize=15)
st.pyplot(fig)

# --- Bagian 4: Analisis RFM ---
st.subheader("Best Customer Based on RFM Parameters")
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Avg Recency (days)", value=round(rfm_df.recency.mean(), 1))

with col2:
    st.metric("Avg Frequency", value=round(rfm_df.frequency.mean(), 2))

with col3:
    st.metric("Avg Monetary", value=format_currency(rfm_df.monetary.mean(), "BRL", locale='pt_BR'))

fig, ax = plt.subplots(nrows=1, ncols=3, figsize=(35, 15))
colors = ["#90CAF9", "#90CAF9", "#90CAF9", "#90CAF9", "#90CAF9"]

# Recency Plot
sns.barplot(y="recency", x="customer_id", data=rfm_df.sort_values(by="recency", ascending=True).head(5), palette=colors, ax=ax[0])
ax[0].set_ylabel(None)
ax[0].set_xlabel("customer_id", fontsize=30)
ax[0].set_title("By Recency (days)", loc="center", fontsize=50)
ax[0].tick_params(axis='y', labelsize=30)
ax[0].set_xticks([])

# Frequency Plot
sns.barplot(y="frequency", x="customer_id", data=rfm_df.sort_values(by="frequency", ascending=False).head(5), palette=colors, ax=ax[1])
ax[1].set_ylabel(None)
ax[1].set_xlabel("customer_id", fontsize=30)
ax[1].set_title("By Frequency", loc="center", fontsize=50)
ax[1].tick_params(axis='y', labelsize=30)
ax[1].set_xticks([])

# Monetary Plot
sns.barplot(y="monetary", x="customer_id", data=rfm_df.sort_values(by="monetary", ascending=False).head(5), palette=colors, ax=ax[2])
ax[2].set_ylabel(None)
ax[2].set_xlabel("customer_id", fontsize=30)
ax[2].set_title("By Monetary", loc="center", fontsize=50)
ax[2].tick_params(axis='y', labelsize=30)
ax[2].set_xticks([])

st.pyplot(fig)

st.caption('Copyright © Dicoding 2026')