# BerasLam — Dashboard Prediksi Harga Beras Lampung

BerasLam adalah dashboard Streamlit responsif untuk membaca pergerakan harga beras di Provinsi Lampung dengan mempertimbangkan data cuaca dan indikator kondisi kering. Dashboard ini menggunakan snapshot hasil analisis notebook pengguna untuk menampilkan perbandingan **Random Forest (RF)** dan **Linear Regression (LR)** berdasarkan MAE, RMSE, R², dan MAPE. Entry point utama aplikasi sekarang adalah `streamlit_app.py`.

> **Catatan penting tentang model:** notebook asli disimpan di `model/analisis_prediksi_harga_beras_lampung.ipynb` tanpa perubahan. Dataset Excel BMKG + Bank Indonesia tidak ikut terlampir pada proyek ini. Karena itu, simulator web menggunakan parameter ringkasan notebook, bukan melakukan re-fit sklearn dari awal. Untuk prediksi produksi, dataset asli perlu disambungkan kembali ke pipeline notebook.

Untuk panduan khusus menjalankan Streamlit, upload ke GitHub, dan deployment gratis di Streamlit Community Cloud, baca [docs-hosting.md](docs-hosting.md).

## 1. Kebutuhan sistem

Versi Streamlit membutuhkan Python dan dependency pada `requirements.txt`. Yang dibutuhkan:

- Laptop atau komputer dengan Windows, macOS, atau Linux.
- Python 3.10 atau 3.11. Python 3.11 direkomendasikan.
- Browser modern seperti Chrome, Edge, Firefox, atau Safari.
- Git, hanya jika proyek diambil dari repository.

Node.js hanya diperlukan jika ingin menjalankan server legacy `server.js`. Untuk aplikasi utama, gunakan Streamlit.

### Menjalankan versi Streamlit secara lokal

Buat dan aktifkan virtual environment dari root proyek:

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Browser biasanya terbuka otomatis pada `http://localhost:8501`. Jika tidak terbuka, salin alamat tersebut ke browser.

### Memeriksa Node.js

Buka Terminal, PowerShell, atau Command Prompt, lalu jalankan:

```bash
node --version
npm --version
```

Jika perintah `node` belum ditemukan, instal Node.js LTS dari <https://nodejs.org/>. Setelah instalasi selesai, tutup dan buka kembali Terminal.

## 2. Mendapatkan source code

### Pilihan A — Dari folder lokal

Jika folder proyek sudah ada di laptop, masuk ke folder tersebut:

```bash
cd /path/ke/beraslam
```

Contoh macOS/Linux:

```bash
cd ~/Projects/beraslam
```

Contoh Windows PowerShell:

```powershell
cd C:\Users\NamaAnda\Projects\beraslam
```

### Pilihan B — Dari Git

Jika repository sudah memiliki URL Git, jalankan:

```bash
git clone <URL_REPOSITORY> beraslam
cd beraslam
```

Jika menggunakan file ZIP, ekstrak ZIP terlebih dahulu, kemudian buka Terminal pada folder yang berisi `server.js`.

## 3. Menjalankan aplikasi di laptop

Jalankan server dari root proyek, yaitu folder yang berisi `server.js`:

```bash
node server.js
```

Jika berhasil, Terminal akan menampilkan pesan serupa:

```text
BerasLam listening on http://0.0.0.0:3000
```

Biarkan Terminal tetap terbuka. Buka browser dan akses:

```text
http://localhost:3000
```

Alternatif alamat:

```text
http://127.0.0.1:3000
```

Untuk menghentikan server, kembali ke Terminal lalu tekan `Ctrl+C`.

### Menjalankan melalui script npm

Perintah berikut juga dapat digunakan:

```bash
npm run dev
```

atau:

```bash
npm start
```

Keduanya menjalankan `node server.js`.

## 4. Menggunakan port lain

Port default adalah `3000`. Jika port tersebut sedang digunakan aplikasi lain, pilih port berbeda.

### macOS/Linux

```bash
PORT=3001 node server.js
```

### Windows PowerShell

```powershell
$env:PORT=3001
node server.js
```

### Windows Command Prompt

```cmd
set PORT=3001 && node server.js
```

Kemudian buka:

```text
http://localhost:3001
```

Jika muncul error `EADDRINUSE`, berarti port yang dipilih sedang digunakan. Gunakan port lain atau hentikan aplikasi yang sedang memakai port tersebut.

## 5. Mengakses dari HP atau komputer lain dalam satu Wi-Fi

Server sudah mendengarkan pada `0.0.0.0`, sehingga dapat diakses dari perangkat lain dalam jaringan lokal.

1. Jalankan `node server.js` di laptop.
2. Cari alamat IP lokal laptop.
3. Pastikan HP dan laptop terhubung ke Wi-Fi yang sama.
4. Buka alamat `http://IP_LAPTOP:3000` dari browser HP.

Perintah untuk mencari IP lokal:

### Windows PowerShell atau Command Prompt

```powershell
ipconfig
```

Cari bagian **IPv4 Address**, misalnya `192.168.1.24`.

### macOS

```bash
ipconfig getifaddr en0
```

Jika menggunakan adapter lain, periksa alamat jaringan melalui **System Settings → Network**.

### Linux

```bash
hostname -I
```

Contoh URL dari HP:

```text
http://192.168.1.24:3000
```

Jika tidak dapat dibuka, izinkan Node.js pada firewall laptop dan pastikan jaringan tidak mengaktifkan client isolation/AP isolation.

## 6. Fitur dashboard

### Ringkasan analisis

Menampilkan model terbaik, jumlah observasi, rentang tanggal, jumlah seri harga, anomali, dan baris dengan indikasi kering. Hasil utama notebook menunjukkan Random Forest pada skenario S1 tanpa cuaca memiliki MAE terkecil, yaitu sekitar **Rp403,09/kg** pada versi data tanpa anomali.

### Tren harga dan cuaca

Grafik menampilkan harga relatif bulanan, curah hujan bulanan, dan latar penanda bulan dengan indikasi lebih kering. Harga relatif dihitung sebagai harga dibagi median pada seri harga yang sama.

### Perbandingan model

Gunakan tombol **Tanpa anomali** dan **Semua data** untuk melihat hasil evaluasi pada dua versi data. Metrik yang ditampilkan adalah:

- **MAE:** rata-rata kesalahan absolut dalam Rp/kg. Lebih kecil lebih baik.
- **RMSE:** lebih sensitif terhadap kesalahan besar. Lebih kecil lebih baik.
- **R²:** proporsi variasi target yang dijelaskan model. Lebih tinggi umumnya lebih baik.
- **MAPE:** rata-rata kesalahan persentase absolut. Lebih kecil lebih baik.

### Model explainer

Bagian ini menampilkan feature importance Random Forest serta koefisien numerik Linear Regression pada skenario S3.

### Simulator prediksi

Isi komoditas, wilayah, jenis pasar, model, skenario fitur, suhu, curah hujan, kelembapan, rasio hujan terhadap median, dan indikator lebih kering. Klik **Jalankan prediksi** untuk menerima estimasi harga dan rentang indikatif.

Hasil simulator adalah estimasi interaktif dari parameter ringkasan notebook. Hasil tersebut tidak boleh dianggap sebagai hasil re-training model produksi sebelum dataset Excel asli disambungkan.

### Catatan proxy El Niño

Kolom `kering` pada notebook dibuat dari curah hujan yang berada di bawah median historis bulan kalender. Dataset tidak memiliki indeks ENSO/ONI resmi. Oleh karena itu, dashboard tidak menyimpulkan bahwa El Niño terbukti menyebabkan perubahan harga.

## 7. Endpoint aplikasi

Server menyediakan endpoint berikut:

### Health check

```bash
curl http://localhost:3000/api/health
```

Respons contoh:

```json
{"ok":true,"service":"beraslam"}
```

### Simulasi prediksi

Contoh request macOS/Linux:

```bash
curl -X POST http://localhost:3000/api/predict \\
  -H "Content-Type: application/json" \\
  -d '{
    "model":"RF",
    "scenario":"S3_cuaca_lengkap_elnino",
    "commodity":"Beras Medium",
    "region":"Kota Bandar Lampung",
    "market":"Pasar Tradisional",
    "temp":28,
    "rain":90,
    "humidity":78,
    "rainRatio":0.7,
    "dry":true
  }'
```

Contoh request Windows PowerShell:

```powershell
$body = @{
  model = "RF"
  scenario = "S3_cuaca_lengkap_elnino"
  commodity = "Beras Medium"
  region = "Kota Bandar Lampung"
  market = "Pasar Tradisional"
  temp = 28
  rain = 90
  humidity = 78
  rainRatio = 0.7
  dry = $true
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri http://localhost:3000/api/predict -ContentType "application/json" -Body $body
```

Respons berisi `estimate`, `low`, `high`, model, skenario, input yang diterima, dan catatan keterbatasan.

## 8. Menjalankan notebook asli

Notebook asli membutuhkan Python dan dataset Excel gabungan. Notebook mengharapkan sheet:

```text
Data_modeling_valid
```

Kolom penting yang digunakan antara lain `price_date`, `price`, `commodity_name`, `region_name`, `market_type_name`, fitur suhu, curah hujan, kelembapan, `rasio_hujan_vs_median_bulan`, dan label kondisi kering.

### Menjalankan secara lokal dengan Jupyter

Buat virtual environment:

```bash
python3 -m venv .venv
```

Aktifkan environment:

macOS/Linux:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Instal dependency notebook:

```bash
python -m pip install --upgrade pip
pip install jupyter pandas numpy matplotlib scipy scikit-learn openpyxl
```

Jalankan Jupyter:

```bash
jupyter notebook
```

Buka file:

```text
model/analisis_prediksi_harga_beras_lampung.ipynb
```

Kemudian sediakan file Excel sumber sesuai nama/path yang digunakan notebook. Jika file belum ada pada path tersebut, notebook akan meminta upload seperti pada Google Colab.

> Jangan mengedit notebook asli jika ingin mempertahankan kode model persis seperti unggahan awal. Jika perlu eksperimen, buat salinan baru di luar file asli.

## 9. Struktur folder

```text
beraslam/
├── index.html                         # Halaman dashboard utama
├── styles.css                         # Gaya responsif dan sistem visual
├── app.js                             # Interaksi UI, grafik, tabel, simulator
├── server.js                          # Static server + API simulator
├── package.json                       # Script npm tanpa dependency eksternal
├── app.config.ts                      # Metadata logo proyek
├── logo.svg                           # Favicon/ikon lokal
├── data/
│   └── model-snapshot.js              # Snapshot hasil notebook untuk UI
├── model/
│   └── analisis_prediksi_...ipynb     # Notebook asli tanpa perubahan
├── public/
│   └── manus-routes.json              # Manifest route platform
├── TODO.md                            # Daftar outcome implementasi
└── README.md                          # Dokumentasi ini
```

## 10. Troubleshooting

### Browser menampilkan `Cannot GET /` atau halaman kosong

Pastikan perintah dijalankan dari root proyek, bukan dari folder `model` atau `data`:

```bash
pwd
ls
node server.js
```

Root yang benar harus memiliki `server.js` dan `index.html`.

### `node` tidak ditemukan

Instal Node.js LTS, lalu tutup dan buka kembali Terminal. Ulangi `node --version`.

### Port sudah digunakan

Gunakan port berbeda seperti dijelaskan pada bagian **Menggunakan port lain**.

### HP tidak dapat mengakses dashboard

Periksa apakah HP dan laptop berada di jaringan Wi-Fi yang sama, gunakan IPv4 laptop yang benar, izinkan Node.js pada firewall, dan coba nonaktifkan sementara VPN.

### Grafik atau simulator tidak bekerja

Pastikan JavaScript aktif di browser dan halaman dibuka dari `http://localhost:3000`, bukan dengan double-click file `index.html`. Simulator membutuhkan endpoint `/api/predict`, sehingga tidak berjalan jika file hanya dibuka sebagai `file://` atau disajikan menggunakan server statis yang tidak menjalankan `server.js`.

### Hasil simulator berbeda dari hasil notebook

Pastikan perbedaan ini tidak disalahartikan sebagai error: simulator dashboard saat ini memakai parameter ringkasan notebook karena dataset Excel asli tidak tersedia di proyek. Untuk hasil produksi, implementasikan endpoint Python yang memuat pipeline notebook dan dataset aktual.

## 11. Pengembangan lanjutan yang disarankan

Untuk deployment produksi, tambahkan service Python yang memuat pipeline `ColumnTransformer`, `StandardScaler`, `OneHotEncoder`, `LinearRegression`, dan `RandomForestRegressor` persis seperti notebook. Service tersebut dapat menerima JSON dari `/api/predict`, memvalidasi fitur, memuat model tersimpan, lalu mengembalikan prediksi aktual.

Simpan model terlatih menggunakan `joblib` atau format yang sesuai, versioning dataset dan model, validasi input kategori yang belum dikenal, serta catat tanggal train/test split. Jangan menyebut hasil sebagai bukti El Niño sebelum indeks ENSO/ONI resmi ikut dianalisis.

## 12. Pemeriksaan cepat sebelum demo

Dari root proyek, jalankan:

```bash
node --check server.js
node --check app.js
curl http://localhost:3000/api/health
```

Kemudian buka `http://localhost:3000`, scroll ke **Simulator prediksi**, dan jalankan satu prediksi dengan nilai default. Jika health check menghasilkan `ok: true` dan simulator menampilkan rentang harga, aplikasi siap didemonstrasikan.
