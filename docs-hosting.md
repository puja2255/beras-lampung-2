# Tutorial menjalankan, upload GitHub, dan hosting Streamlit BerasLam

Aplikasi utama BerasLam sekarang adalah `streamlit_app.py`. Dashboard, simulator, chatbot lokal, dan metodologi berjalan di Streamlit. Notebook asli tetap berada di `model/analisis_prediksi_harga_beras_lampung.ipynb` tanpa perubahan.

## 1. Struktur file penting

```text
beraslam/
├── streamlit_app.py                         # entry point utama Streamlit
├── requirements.txt                         # dependency Python
├── runtime.txt                              # Python 3.11 untuk deployment
├── .streamlit/config.toml                   # tema Streamlit
├── model/analisis_prediksi_harga_beras_lampung.ipynb
├── README.md
└── docs-hosting.md
```

`server.js` masih disimpan sebagai server legacy Node.js untuk kompatibilitas, tetapi **bukan jalur hosting utama**. Untuk tugas Anda, gunakan `streamlit_app.py`.

## 2. Menjalankan di laptop

### Instal Python

Instal Python 3.10 atau 3.11 dari <https://www.python.org/downloads/>. Python 3.11 direkomendasikan.

Periksa instalasi:

```bash
python --version
```

Pada sebagian macOS/Linux, gunakan:

```bash
python3 --version
```

### Windows PowerShell

Masuk ke folder proyek, yaitu folder yang berisi `streamlit_app.py`:

```powershell
cd C:\Users\NamaAnda\Projects\beraslam
```

Buat virtual environment, aktifkan, instal dependency, lalu jalankan aplikasi:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Jika aktivasi PowerShell ditolak, jalankan sekali pada sesi tersebut:

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.venv\Scripts\Activate.ps1
```

### macOS/Linux

```bash
cd /path/ke/beraslam
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Streamlit biasanya membuka browser otomatis. Jika tidak, buka:

```text
http://localhost:8501
```

Untuk menghentikan aplikasi tekan `Ctrl+C` di Terminal. Perintah resmi Streamlit untuk menjalankan aplikasi adalah `streamlit run nama_file.py`. [1]

### Mengakses dari HP pada Wi-Fi yang sama

Jalankan Streamlit dengan alamat jaringan:

```bash
streamlit run streamlit_app.py --server.address 0.0.0.0
```

Cari alamat IP laptop:

- Windows: `ipconfig`, lalu cari **IPv4 Address**.
- Linux: `hostname -I`.
- macOS: lihat alamat IP pada **System Settings → Network**.

Jika IP laptop adalah `192.168.1.24`, buka dari HP:

```text
http://192.168.1.24:8501
```

HP dan laptop harus berada di jaringan Wi-Fi yang sama. Jika gagal, izinkan Python pada firewall laptop.

## 3. Tes fitur aplikasi

Setelah halaman terbuka, periksa menu sidebar berikut:

1. **Ringkasan** — indikator utama, tren harga relatif, curah hujan, dan bulan proxy kering.
2. **Perbandingan model** — metrik MAE, RMSE, R², dan MAPE untuk RF serta LR.
3. **Simulator prediksi** — input komoditas, wilayah, pasar, model, skenario, cuaca, dan proxy kering.
4. **BerasBot** — chatbot lokal pada tombol percakapan di topbar. Bot menjawab topik proyek dan dapat mencoba pencarian web ketika pengguna menulis “cari di web …”.
5. **Metodologi** — catatan proxy kering, uji statistik, dan tombol unduh notebook asli.

## 4. Membuat repository GitHub

1. Login ke <https://github.com/>.
2. Pilih **New repository**.
3. Masukkan nama, misalnya `beraslam`.
4. Pilih **Public** agar dosen dapat melihat source code, atau **Private** jika ingin membatasi akses.
5. Untuk repository kosong, jangan membuat README, license, atau `.gitignore` tambahan dari halaman GitHub.
6. Klik **Create repository**.
7. Salin URL repository, misalnya:

```text
https://github.com/USERNAME/beraslam.git
```

Panduan resmi GitHub juga menggunakan alur repository kosong, `git remote add origin`, dan `git push`. [2]

### Push dari folder proyek

Jika folder belum memiliki Git:

```bash
git init -b main
git add .
git commit -m "Initial BerasLam Streamlit app"
git remote add origin https://github.com/USERNAME/beraslam.git
git push -u origin main
```

Jika folder sudah memiliki Git tetapi `origin` menunjuk ke remote lama:

```bash
git remote set-url origin https://github.com/USERNAME/beraslam.git
git branch -M main
git add .
git commit -m "Add Streamlit dashboard and chatbot"
git push -u origin main
```

Jangan upload `.venv`, `node_modules`, `dist`, `.env`, token, password, atau API key. `.gitignore` proyek sudah mengecualikan file-file tersebut.

## 5. Hosting gratis di Streamlit Community Cloud

Streamlit Community Cloud adalah pilihan utama untuk proyek ini. Alurnya adalah login dengan GitHub, memilih repository, branch, dan file aplikasi, lalu deploy. Streamlit menyatakan perubahan berikutnya dapat dipublikasikan melalui `git push`. [3]

### Langkah deployment

1. Pastikan commit terbaru sudah di-push ke GitHub.
2. Buka <https://share.streamlit.io/> atau <https://streamlit.io/cloud>.
3. Login menggunakan GitHub.
4. Berikan izin akses ke repository `beraslam` jika diminta.
5. Klik **Create app** atau **New app**.
6. Pilih **Deploy from existing repo**.
7. Isi:

```text
Repository: USERNAME/beraslam
Branch: main
Main file path: streamlit_app.py
```

8. Pilih Python 3.11 jika tersedia.
9. Klik **Deploy**.
10. Tunggu instalasi `requirements.txt` dan startup selesai.

URL publik akan berbentuk kurang lebih:

```text
https://USERNAME-beraslam.streamlit.app
```

Nama URL dapat berbeda sesuai nama akun dan aplikasi. Simpan URL tersebut untuk dikumpulkan kepada dosen.

Streamlit Community Cloud membaca dependency dari `requirements.txt`. File tersebut harus berada di root repository atau lokasi yang sesuai dengan file aplikasi. [4]

### Chatbot lokal

BerasBot tidak memerlukan secret atau API key. Jawaban berasal dari knowledge base lokal, snapshot data proyek, dan pencarian web yang hanya dijalankan ketika pengguna menulis “cari di web …”.

### Memperbarui aplikasi setelah deploy

Setelah mengubah kode:

```bash
git add .
git commit -m "Update Streamlit app"
git push origin main
```

Community Cloud akan mengambil perubahan dari repository yang terhubung dan menjalankan ulang aplikasi.

## 6. Jika deployment gagal

### Error `ModuleNotFoundError`

Pastikan package yang di-import ada di `requirements.txt`. Versi proyek ini memerlukan:

```text
streamlit
pandas
```

Setelah memperbaiki file, commit dan push ulang.

### Error `pyarrow requires NumPy 2.0 or newer`

Error ini terjadi jika environment lama masih memakai NumPy 1.26.4, sementara `pyarrow` yang terpasang membutuhkan NumPy 2.x. Solusi paling bersih di Windows adalah membuat ulang virtual environment:

```powershell
deactivate
Remove-Item -Recurse -Force .venv
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

Jika tidak ingin menghapus environment, lakukan upgrade paksa:

```powershell
python -m pip install --upgrade --force-reinstall "numpy>=2.0,<3" "pandas>=2.2,<3" "pyarrow>=17,<22" "streamlit>=1.40,<2"
python -m streamlit run streamlit_app.py
```

Setelah perbaikan, `requirements.txt` proyek sudah menetapkan NumPy 2.x dan versi pyarrow yang kompatibel.

### Error file tidak ditemukan

Pastikan **Main file path** di Streamlit diisi tepat:

```text
streamlit_app.py
```

Jangan memilih `server.js` atau `index.html`.

Pastikan repository memiliki file berikut pada branch yang dipilih:

```text
streamlit_app.py
requirements.txt
runtime.txt
.streamlit/config.toml
model/analisis_prediksi_harga_beras_lampung.ipynb
```

### Aplikasi berhenti setelah dibuka

Buka menu **Manage app → Logs** pada Streamlit Community Cloud. Biasanya penyebabnya adalah dependency belum tercantum, nama file salah, atau ada error Python.

### Notebook tidak ditemukan

Notebook harus berada tepat pada:

```text
model/analisis_prediksi_harga_beras_lampung.ipynb
```

Notebook asli pada proyek ini tidak diubah. Jika ingin menjalankan ulang analisis dengan dataset Excel, lakukan pada salinan notebook dan siapkan file Excel yang memiliki sheet `Data_modeling_valid`.

## 7. Arsitektur frontend custom dan chatbot

Aplikasi tetap dijalankan oleh Streamlit, tetapi tampilan utama menggunakan frontend referensi sebagai custom component. `streamlit_app.py` menjadi host/backend dan memproses event simulator serta chatbot lokal.

Chatbot BerasBot berjalan tanpa API key. Jawabannya berasal dari knowledge base lokal proyek dan snapshot data. Untuk pencarian web, tulis “cari di web …” pada chatbot.

Frontend memakai tinggi konten sampai footer, sehingga halaman dapat di-scroll secara normal. Sidebar dan header mengikuti layout dashboard referensi.

## 8. Kenapa tidak GitHub Pages, Vercel, atau Render?

**GitHub Pages** hanya menjalankan file statis dan tidak menjalankan Python Streamlit. **Vercel** lebih cocok untuk frontend dan serverless functions, sehingga perlu perubahan arsitektur. **Render** dapat menjalankan aplikasi server, tetapi pada akun tertentu dapat meminta verifikasi kartu. Untuk aplikasi yang memang dibangun dengan Streamlit, Community Cloud adalah jalur paling sederhana.

## 9. Checklist pengumpulan tugas

Sebelum membagikan aplikasi:

- Repository GitHub sudah berisi `streamlit_app.py`.
- `requirements.txt` berada di repository.
- Main file path Streamlit adalah `streamlit_app.py`.
- Halaman Ringkasan dapat dibuka.
- Simulator dapat menghasilkan estimasi.
- Chatbot dapat menjawab `model terbaik` dan `proxy El Niño`.
- Notebook asli dapat diunduh dari tab Metodologi.
- README menjelaskan bahwa snapshot simulator bukan re-fit produksi.
- Link GitHub dan link `.streamlit.app` sudah diuji dalam mode incognito.

## Referensi resmi

[1]: https://docs.streamlit.io/develop/concepts/architecture/run-your-app "Streamlit — Run your app"
[2]: https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github "GitHub — Adding locally hosted code to GitHub"
[3]: https://streamlit.io/cloud "Streamlit Community Cloud"
[4]: https://docs.streamlit.io/deploy/concepts/dependencies "Streamlit — Managing dependencies when deploying your app"
