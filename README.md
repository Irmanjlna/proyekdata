# E-Commerce Public Dataset Analysis 📊

Proyek ini merupakan tugas akhir dari kelas Analisis Data yang bertujuan untuk melakukan eksplorasi dan visualisasi data pada dataset publik e-commerce. Hasil analisis disajikan dalam bentuk dashboard interaktif menggunakan Streamlit.

## Struktur Folder
submission
├───dashboard
│   ├───main_data.csv        # Dataset yang telah dibersihkan untuk dashboard
│   └───dashboard.py         # File utama aplikasi Streamlit
├───data
│   ├───customers_dataset.csv
│   ├───orders_dataset.csv
│   ├───order_items_dataset.csv
│   ├───products_dataset.csv
│   └───(file csv lainnya)   # Dataset asli
├───notebook.ipynb           # Proses analisis data lengkap
├───README.md                # Dokumentasi proyek
├───requirements.txt         # Daftar library python yang dibutuhkan
└───url.txt                  # Tautan dashboard (jika sudah dideploy)

## Pertanyaan Bisnis
1. Kategori produk apa yang paling banyak terjual dan memberikan pendapatan terbesar?
2. Bagaimana tren penjualan perusahaan dalam beberapa bulan terakhir?
3. Bagaimana profil loyalitas pelanggan berdasarkan analisis RFM?
4. Di negara bagian mana pelanggan paling banyak terkonsentrasi?

## Persiapan Environment
Pastikan Anda telah menginstal Python di perangkat Anda. Kemudian, instal library yang dibutuhkan dengan menjalankan perintah berikut:
   pip install -r requirements.txt

## Cara Menjalankan Dashboard
Untuk menjalankan dashboard secara lokal, masuk ke folder proyek melalui terminal/command prompt, lalu jalankan perintah:
   streamlit run dashboard.py