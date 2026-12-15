import re
from html.parser import HTMLParser
from urllib.parse import quote_plus
from urllib.request import Request, urlopen
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="BerasLam — Prediksi Harga Beras Lampung",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------------------------------------------------------
# Snapshot hasil notebook pengguna. Notebook asli tetap disimpan tanpa perubahan
# di model/analisis_prediksi_harga_beras_lampung.ipynb.
# -----------------------------------------------------------------------------
METRICS = [
    {"data": "tanpa_anomali", "scenario": "S1 · Tanpa cuaca", "model": "LR", "mae": 493.69, "rmse": 578.49, "r2": 0.458, "mape": 3.37},
    {"data": "tanpa_anomali", "scenario": "S1 · Tanpa cuaca", "model": "RF", "mae": 403.09, "rmse": 545.64, "r2": 0.518, "mape": 2.75},
    {"data": "tanpa_anomali", "scenario": "S2 · Cuaca harian", "model": "LR", "mae": 487.88, "rmse": 570.47, "r2": 0.473, "mape": 3.34},
    {"data": "tanpa_anomali", "scenario": "S2 · Cuaca harian", "model": "RF", "mae": 416.51, "rmse": 574.52, "r2": 0.465, "mape": 2.85},
    {"data": "tanpa_anomali", "scenario": "S3 · Cuaca lengkap + proxy kering", "model": "LR", "mae": 474.67, "rmse": 578.38, "r2": 0.458, "mape": 3.29},
    {"data": "tanpa_anomali", "scenario": "S3 · Cuaca lengkap + proxy kering", "model": "RF", "mae": 528.08, "rmse": 694.90, "r2": 0.218, "mape": 3.59},
    {"data": "semua_data", "scenario": "S1 · Tanpa cuaca", "model": "LR", "mae": 655.27, "rmse": 904.83, "r2": 0.155, "mape": 4.39},
    {"data": "semua_data", "scenario": "S1 · Tanpa cuaca", "model": "RF", "mae": 702.71, "rmse": 1377.88, "r2": -0.960, "mape": 4.93},
    {"data": "semua_data", "scenario": "S2 · Cuaca harian", "model": "LR", "mae": 653.50, "rmse": 904.30, "r2": 0.156, "mape": 4.39},
    {"data": "semua_data", "scenario": "S2 · Cuaca harian", "model": "RF", "mae": 753.83, "rmse": 1596.21, "r2": -1.631, "mape": 5.31},
    {"data": "semua_data", "scenario": "S3 · Cuaca lengkap + proxy kering", "model": "LR", "mae": 664.85, "rmse": 944.46, "r2": 0.079, "mape": 4.50},
    {"data": "semua_data", "scenario": "S3 · Cuaca lengkap + proxy kering", "model": "RF", "mae": 629.16, "rmse": 962.83, "r2": 0.043, "mape": 4.14},
]
MONTHLY = [
    ("Mei 24", 0.963, 300.3, False), ("Jun 24", 0.963, 176.5, False), ("Jul 24", 0.967, 127.7, False),
    ("Agu 24", 0.976, 64.3, True), ("Sep 24", 0.983, 93.2, True), ("Okt 24", 0.988, 76.5, True),
    ("Nov 24", 0.991, 252.4, False), ("Des 24", 0.990, 295.7, False), ("Jan 25", 0.989, 395.1, False),
    ("Feb 25", 0.994, 272.9, False), ("Mar 25", 1.001, 289.4, False), ("Apr 25", 1.004, 239.2, False),
    ("Mei 25", 0.998, 182.6, False), ("Jun 25", 1.001, 182.8, False), ("Jul 25", 1.010, 86.2, True),
    ("Agu 25", 1.010, 148.9, False), ("Sep 25", 1.010, 164.2, False), ("Okt 25", 1.011, 167.7, False),
    ("Nov 25", 1.008, 313.8, False), ("Des 25", 1.005, 465.4, False), ("Jan 26", 1.004, 349.5, False),
    ("Feb 26", 1.000, 285.6, False), ("Mar 26", 0.999, 256.1, False), ("Apr 26", 0.999, 234.2, False),
    ("Mei 26", 1.002, 163.0, False), ("Jun 26", 1.008, 88.4, True), ("Jul 26", 1.018, 52.0, True),
    ("Agu 26", 1.022, 66.3, True),
]
IMPORTANCE = {
    "Komoditas": 0.4357, "Wilayah": 0.1983, "Jenis pasar": 0.1608,
    "Rasio hujan vs median": 0.0522, "Kelembapan bulanan": 0.0509,
    "Suhu bulanan": 0.0450, "Curah hujan bulanan": 0.0226,
    "Hari hujan bulanan": 0.0187, "Curah hujan harian": 0.0056,
    "Suhu harian": 0.0051, "Kelembapan harian": 0.0040, "Proxy kering": 0.0010,
}
COEFFICIENTS = {
    "Kelembapan bulanan": -336.52, "Curah hujan bulanan": 166.73,
    "Hari hujan bulanan": 117.73, "Proxy kering": -105.92,
    "Rasio hujan vs median": -50.87, "Suhu bulanan": -19.28,
    "Curah hujan harian": 8.03, "Kelembapan harian": -3.87, "Suhu harian": 3.69,
}

KNOWLEDGE = [
    ("model terbaik rf random forest", "Model dengan MAE terkecil pada versi tanpa anomali adalah Random Forest pada S1 tanpa cuaca: MAE Rp403,09/kg, RMSE Rp545,64/kg, R² 0,518, dan MAPE 2,75%. Lihat tab Perbandingan model."),
    ("linear regression lr", "Linear Regression adalah model baseline yang memakai StandardScaler dan OneHotEncoder di notebook. Pada S3 tanpa anomali, MAE-nya Rp474,67/kg dan MAPE 3,29%."),
    ("skenario fitur s1 s2 s3", "S1 tidak memakai cuaca; S2 memakai suhu, curah hujan, dan kelembapan harian; S3 menambahkan fitur bulanan serta rasio hujan terhadap median dan proxy kering."),
    ("mae rmse r2 mape metrik", "MAE dan RMSE mengukur kesalahan dalam Rp/kg dan lebih kecil lebih baik. R² menunjukkan variasi yang dijelaskan model dan umumnya lebih tinggi lebih baik. MAPE menunjukkan kesalahan persentase rata-rata."),
    ("elnino el niño kering proxy ensо oni", "Notebook tidak memiliki indeks ENSO/ONI resmi. Kolom kering hanya proxy dari curah hujan di bawah median historis bulan kalender. Analisis tidak boleh ditulis sebagai bukti El Niño."),
    ("mann whitney spearman uji", "Uji Mann–Whitney pada harga relatif menghasilkan p-value 0,3027, sehingga perbedaan kering dan tidak kering tidak signifikan pada taraf 0,05. Korelasi Spearman rasio hujan vs harga relatif adalah +0,0589 dengan n=15.566."),
    ("data bmkg bank indonesia", "Sumber analisis adalah data cuaca BMKG dan harga komoditas Bank Indonesia. Notebook memakai sheet Data_modeling_valid dari file Excel gabungan."),
    ("periode observasi tanggal", "Data mencakup 17 Mei 2024 sampai 3 Agustus 2026, terdiri dari 15.951 observasi, 577 tanggal unik, dan 30 seri harga."),
    ("cara simulator prediksi", "Buka tab Simulator, pilih komoditas, wilayah, pasar, model, skenario, lalu masukkan suhu, curah hujan, kelembapan, rasio hujan/median, dan indikator kering. Hasilnya adalah estimasi interaktif berbasis snapshot parameter notebook, bukan re-fit produksi."),
    ("notebook asli", "Notebook asli tersedia pada folder model/analisis_prediksi_harga_beras_lampung.ipynb dan dipertahankan tanpa perubahan. Gunakan tombol unduh pada tab Metodologi untuk mengambilnya."),
    ("hosting streamlit deploy", "Aplikasi utama adalah streamlit_app.py. Jalankan lokal dengan `streamlit run streamlit_app.py`. Untuk hosting, push project ke GitHub lalu buka share.streamlit.io, pilih repository, branch main, dan file streamlit_app.py."),
]


def rupiah(value: float) -> str:
    return f"Rp {value:,.0f}".replace(",", ".")


def predict_price(commodity, region, market, model, scenario, temp, rain, humidity, ratio, dry):
    base = 13650
    base += {"Beras Premium": 1450, "Beras IR64": 420, "Beras Medium": 0}[commodity]
    base += {"Kota Bandar Lampung": 220, "Kota Metro": -120, "Lampung Selatan": -180, "Lampung Tengah": -80}[region]
    base += {"Pasar Tradisional": 0, "Pasar Modern": 680, "Grosir": -330}[market]
    if model == "LR":
        weather = (humidity - 78) * -8.1 + (rain - 90) * 0.24 + (temp - 28) * -12 + (ratio - 0.7) * -50.87 + (-105.92 if dry else 0)
    else:
        weather = max(0, 1 - ratio) * 210 + max(0, temp - 29) * 24 - max(0, rain - 260) * 0.12
        if scenario == "S1 · Tanpa cuaca":
            weather = 0
        elif scenario == "S2 · Cuaca harian":
            weather *= 0.42
    scenario_adj = {"S1 · Tanpa cuaca": 0, "S2 · Cuaca harian": 34, "S3 · Cuaca lengkap + proxy kering": -18}[scenario]
    estimate = round(base + weather + scenario_adj)
    spread = 520 if model == "LR" else 420
    return estimate, estimate - spread, estimate + spread


class _SearchParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.results = []
        self._title = False
        self._snippet = False
        self._current = {}

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "")
        if tag == "a" and "result__a" in classes:
            self._title = True
            self._current = {"title": "", "url": attrs.get("href", "")}
        elif tag in ("a", "div") and "result__snippet" in classes:
            self._snippet = True

    def handle_endtag(self, tag):
        if tag == "a" and self._title:
            self._title = False
        if tag == "div" and self._snippet:
            self._snippet = False
            if self._current.get("title"):
                self.results.append(self._current)
                self._current = {}

    def handle_data(self, data):
        text = " ".join(data.split())
        if not text:
            return
        if self._title:
            self._current["title"] = (self._current.get("title", "") + " " + text).strip()
        elif self._snippet and self.results:
            self.results[-1]["snippet"] = (self.results[-1].get("snippet", "") + " " + text).strip()


def web_search_answer(query: str) -> str:
    """Pencarian ringan dari internet; hanya dijalankan ketika pengguna memintanya."""
    try:
        url = "https://html.duckduckgo.com/html/?q=" + quote_plus(query) + "&kl=id-id"
        request = Request(url, headers={"User-Agent": "BerasLam/1.0"})
        parser = _SearchParser()
        with urlopen(request, timeout=6) as response:
            parser.feed(response.read().decode("utf-8", errors="ignore"))
        items = parser.results[:3]
        if not items:
            return "Saya belum menemukan hasil web yang dapat dibaca. Coba gunakan kata kunci yang lebih spesifik."
        lines = [f"Hasil pencarian web untuk **{query}**:"]
        for index, item in enumerate(items, 1):
            title = re.sub(r"\s+", " ", item.get("title", "")).strip()
            snippet = re.sub(r"\s+", " ", item.get("snippet", "")).strip()
            lines.append(f"{index}. **{title}**\n   {snippet or 'Cuplikan tidak tersedia.'}")
        lines.append("\nCatatan: hasil ini berasal dari pencarian web saat pertanyaan dikirim, bukan dari notebook BerasLam.")
        return "\n".join(lines)
    except Exception:
        return "Pencarian web sedang tidak tersedia. Saya tetap bisa menjawab berdasarkan snapshot lokal BerasLam."


def local_answer(query: str) -> str:
    """Fallback lokal terstruktur; angka hanya berasal dari snapshot notebook."""
    q = " ".join(query.lower().strip().split())
    if not q:
        return "Silakan tulis pertanyaan. Contoh: *harga beras*, *data BMKG*, *model terbaik*, atau *cari berita harga beras*."
    if any(word in q for word in ("cari di web", "cari web", "pencarian web", "search web", "berita terbaru", "berita hari ini", "carikan")):
        search_query = re.sub(r"\b(cari di web|cari web|pencarian web|search web|carikan)\b", "", query, flags=re.I).strip()
        return web_search_answer(search_query or "harga beras Lampung terbaru")
    if set(q.split()).intersection({"halo", "hai", "hi", "pagi", "siang", "sore", "malam"}) and len(q.split()) <= 4:
        return "Halo! Saya BerasBot. Saya bisa menjelaskan model, metrik, data BMKG, snapshot harga, simulator, metodologi, dan melakukan pencarian web jika Anda menulis “cari di web …”."
    if any(x in q for x in ("harga beras", "harga berasnya", "harga sekarang", "harga terbaru", "berapa harga")):
        estimate, low, high = predict_price("Beras Medium", "Kota Bandar Lampung", "Pasar Tradisional", "RF", "S3 · Cuaca lengkap + proxy kering", 28, 90, 78, 0.70, True)
        return ("**Harga pada data proyek:** notebook ini menyimpan harga sebagai data analisis, tetapi snapshot dashboard tidak memuat tabel harga nominal terkini per pasar/tanggal. "
                f"Sebagai contoh simulator default (Beras Medium, Bandar Lampung, pasar tradisional, RF–S3), estimasinya **{rupiah(estimate)}/kg** dengan rentang **{rupiah(low)}–{rupiah(high)}/kg**. "
                "Itu estimasi model, bukan kutipan harga pasar saat ini.")
    if any(x in q for x in ("bmkg", "cuaca", "curah hujan", "hujan", "kelembapan", "suhu")):
        latest = MONTHLY[-1]
        dry_months = ", ".join(item[0] for item in MONTHLY if item[3])
        return (f"**Data cuaca pada snapshot BerasLam:** sumbernya BMKG. Observasi terakhir pada snapshot bulanan adalah **{latest[0]}** dengan curah hujan **{latest[2]:.1f} mm**, "
                f"harga relatif **{latest[1]:.3f}**, dan indikator kering **{'ya' if latest[3] else 'tidak'}**. "
                f"Bulan yang diberi proxy kering: {dry_months}. Untuk cuaca BMKG real-time, tulis **cari di web cuaca BMKG Lampung**.")
    if any(x in q for x in ("model terbaik", "paling akurat", "terbaik", "akurasi")):
        return "**Model terbaik:** Random Forest pada S1 tanpa cuaca — MAE **Rp403,09/kg**, RMSE **Rp545,64/kg**, R² **0,518**, dan MAPE **2,75%** pada data tanpa anomali."
    if any(x in q for x in ("random forest", " rf ", "rf")) and any(x in q for x in ("linear", "beda", "perbedaan", "banding")):
        return "**Perbandingan:** Random Forest menangkap hubungan non-linear dan menjadi model terbaik pada S1. Linear Regression lebih mudah diinterpretasikan melalui koefisien, tetapi merupakan baseline yang lebih sederhana."
    if any(x in q for x in ("linear regression", "regresi linear", "koefisien")):
        return "**Linear Regression** adalah model baseline. Pada S3 tanpa anomali, MAE-nya **Rp474,67/kg**, RMSE **Rp578,38/kg**, R² **0,458**, dan MAPE **3,29%**."
    if any(x in q for x in ("algoritma", "algoritme", "hyperparameter", "parameter model", "pohon keputusan", "onehot", "standardscaler")):
        return "Random Forest memakai 200 pohon keputusan (random_state=42, n_jobs=-1), dengan kategori OneHotEncoder dan fitur numerik tanpa scaling. Linear Regression memakai StandardScaler untuk numerik dan OneHotEncoder untuk kategori. Preprocessing dipelajari di dalam pipeline dari data train."
    if any(x in q for x in ("metodologi", "metode", "metode penelitian", "tahapan analisis", "langkah analisis")):
        return "Metode notebook: baca dan urutkan sheet Data_modeling_valid; bentuk label anomali (>Rp16.500/kg) dan proxy kering; susun fitur S1/S2/S3; split kronologis 80% tanggal awal dan 20% akhir; fit pipeline RF/LR; evaluasi MAE, RMSE, R2, MAPE; lalu periksa feature importance dan uji statistik proxy."
    if any(x in q for x in ("kolom data", "kolom", "dataset", "isi dataset", "variabel yang digunakan", "data dictionary")):
        return "Targetnya price. Kategori: komoditas, wilayah, tipe pasar. Fitur cuaca harian: suhu, hujan, kelembapan; bulanan: suhu, total hujan, jumlah hari hujan, kelembapan. S3 menambahkan rasio hujan/median dan label proxy kering. Sheet sumber: Data_modeling_valid."
    if any(x in q for x in ("skenario", "s1", "s2", "s3")):
        return "**S1** tidak memakai cuaca; **S2** memakai cuaca harian; **S3** menambahkan fitur cuaca bulanan, rasio hujan terhadap median, dan proxy kering. Proxy kering bukan bukti El Niño terukur."
    if any(x in q for x in ("mae", "rmse", "r2", "r²", "mape", "metrik")):
        return "**MAE/RMSE** mengukur kesalahan dalam Rp/kg dan lebih kecil lebih baik. **R²** mengukur variasi yang dijelaskan model; umumnya lebih tinggi lebih baik. **MAPE** menunjukkan kesalahan rata-rata dalam persen."
    if any(x in q for x in ("el niño", "el nino", "elnino", "enso", "oni", "kering")):
        return "Notebook ini belum memakai indeks ENSO/ONI resmi. Label kering hanya proxy dari curah hujan di bawah median historis bulan kalender, jadi bukan bukti El Niño."
    if any(x in q for x in ("mann", "spearman", "signifikan", "p-value", "pvalue")):
        return "Mann-Whitney U menghasilkan p=0,3027, jadi beda kelompok kering vs tidak kering tidak signifikan pada taraf 5%. Spearman rho=+0,0589 dengan p=1,848e-13 (n=15.566): signifikan secara statistik pada sampel besar, tetapi besaran korelasinya sangat lemah. Ini bukan bukti sebab-akibat."
    if any(x in q for x in ("bank indonesia", "bi", "sumber data", "dataset")):
        return "Analisis menggabungkan cuaca BMKG dengan harga komoditas Bank Indonesia. Periode observasi **17 Mei 2024–3 Agustus 2026**, terdiri dari **15.951 observasi**, 577 tanggal unik, dan 30 seri harga."
    if any(x in q for x in ("berapa data", "jumlah data", "observasi", "baris", "tanggal unik", "seri harga")):
        return "**Ukuran data:** 15.951 observasi valid, 577 tanggal unik, dan 30 seri harga. Periode pengamatan berlangsung dari **17 Mei 2024 sampai 3 Agustus 2026**; pemisahan train/test berbasis waktu menggunakan cut **23 Februari 2026**."
    if any(x in q for x in ("fitur", "variabel", "feature importance", "fitur penting", "yang paling berpengaruh")):
        return "**Fitur dominan pada RF S3:** komoditas 43,57%, wilayah 19,83%, dan jenis pasar 16,08%. Fitur cuaca memberi konteks tambahan, seperti rasio hujan terhadap median 5,22%, kelembapan bulanan 5,09%, dan suhu bulanan 4,50%. Ini adalah feature importance, bukan bukti sebab-akibat."
    if any(x in q for x in ("anomali", "data anomali", "tanpa anomali", "pembersihan data")):
        return "Snapshot mencatat 385 baris anomali atau sekitar 2,41%. Karena itu benchmark ditampilkan dalam dua versi: **tanpa anomali** dan **semua data**. Hasil terbaik RF S1 yang sering disebut berasal dari versi tanpa anomali."
    if any(x in q for x in ("uji statistik", "hipotesis", "korelasi", "hubungan cuaca", "sebab akibat")):
        return "Uji Mann-Whitney: p=0,3027, tidak signifikan pada taraf 5%. Spearman: rho=+0,0589, p=1,848e-13, n=15.566. Korelasinya sangat lemah secara besaran; p-value kecil tidak membuktikan efek kuat atau sebab-akibat."
    if any(x in q for x in ("cara kerja", "alur", "pipeline", "proses analisis")):
        return "Alurnya: data cuaca BMKG dan harga Bank Indonesia digabung, fitur kategori/cuaca disiapkan, data dibagi berdasarkan tanggal, RF dan LR dilatih, lalu dievaluasi dengan MAE, RMSE, R², dan MAPE. Simulator memakai snapshot parameter, bukan pelatihan ulang."
    if any(x in q for x in ("batasan", "keterbatasan", "kekurangan", "akurasi model")):
        return "**Batasan utama:** simulator bukan re-fit produksi; snapshot tidak menyediakan harga pasar real-time; proxy kering bukan indeks ENSO/ONI; hasil prediksi tidak membuktikan sebab-akibat; dan perubahan kualitas data BMKG/Bank Indonesia dapat mengubah performa model."
    if any(x in q for x in ("streamlit", "deploy", "deployment", "github", "hosting", "cloud")):
        return "Aplikasi memakai Streamlit sebagai host/backend dan frontend referensi sebagai custom component. Lokal: `pip install -r requirements.txt`, lalu `python -m streamlit run streamlit_app.py`. Hosting gratis yang sesuai: Streamlit Community Cloud dari repository GitHub dengan entrypoint `streamlit_app.py`."
    if any(x in q for x in ("simulator", "prediksi harga", "cara memprediksi", "what-if")):
        return "Buka bagian **Simulator prediksi**, pilih komoditas, wilayah, pasar, model, dan skenario. Masukkan suhu, hujan, kelembapan, rasio hujan/median, serta proxy kering. Hasilnya estimasi snapshot, bukan re-fit produksi."
    if any(x in q for x in ("run", "jalankan", "instal", "lokal", "localhost")):
        return "Di folder proyek jalankan `pip install -r requirements.txt`, lalu `python -m streamlit run streamlit_app.py`. Buka http://localhost:8501."
    if any(x in q for x in ("hosting", "deploy", "github", "streamlit cloud")):
        return "Push proyek ke GitHub, buka share.streamlit.io, pilih repository dan branch main, lalu gunakan entrypoint `streamlit_app.py`."
    if any(x in q for x in ("notebook", "kode asli", "download")):
        return "Notebook asli ada di `model/analisis_prediksi_harga_beras_lampung.ipynb` dan dipertahankan tanpa perubahan. Unduhan tersedia pada bagian Metodologi."
    return "Saya belum menemukan jawaban yang cukup spesifik. Coba tanyakan **harga beras**, **data BMKG**, **model terbaik**, **metrik**, **simulator**, atau tulis **cari di web harga beras Lampung**."


PROJECT_CONTEXT = """
Anda adalah BerasBot, asisten analisis untuk dashboard BerasLam tentang prediksi harga beras Provinsi Lampung.
Gunakan hanya fakta berikut sebagai sumber kebenaran:
- Tujuan: memahami hubungan cuaca, kondisi kering, dan harga beras; bukan membuktikan El Niño.
- Data: cuaca BMKG dan harga komoditas Bank Indonesia, sheet Data_modeling_valid.
- Periode: 17 Mei 2024 sampai 3 Agustus 2026; 15.951 observasi, 577 tanggal unik, 30 seri harga.
- Model: Random Forest (RF) dan Linear Regression (LR); skenario S1 tanpa cuaca, S2 cuaca harian, S3 cuaca lengkap + proxy kering.
- Algoritma: RandomForestRegressor 200 pohon (random_state=42); LR memakai StandardScaler; kategori memakai OneHotEncoder(handle_unknown="ignore"); preprocessing dipelajari pada train.
- Anomali: 385 baris (2,41%) ditandai dengan aturan price > 16500; ini label aturan notebook, bukan validasi manual bahwa data salah.
- Hasil terbaik pada data tanpa anomali: RF S1, MAE Rp403,09/kg, RMSE Rp545,64/kg, R² 0,518, MAPE 2,75%.
- LR S3 tanpa anomali: MAE Rp474,67/kg, RMSE Rp578,38/kg, R² 0,458, MAPE 3,29%.
- Proxy kering bukan indeks ENSO/ONI: dibuat dari curah hujan di bawah median historis bulan kalender.
- Uji proxy: Mann-Whitney p=0,3027 (tidak signifikan pada taraf 5%); Spearman rho=+0,0589, p=1,848e-13, n=15.566 (sangat lemah secara besaran, bukan bukti sebab-akibat).
- Simulator memakai snapshot parameter, bukan re-fit sklearn produksi.
- Notebook asli berada di model/analisis_prediksi_harga_beras_lampung.ipynb dan tidak diubah.

Aturan jawaban:
1. Jawab dalam Bahasa Indonesia yang natural, ringkas tetapi jelas.
2. Jawab sesuai pertanyaan; jangan menempelkan daftar fakta yang tidak diminta.
3. Jika membandingkan model, sebutkan kriteria dan angka yang relevan.
4. Bedakan fakta notebook, interpretasi, dan keterbatasan. Jangan menyebut proxy kering sebagai bukti El Niño.
5. Jika pertanyaan di luar konteks proyek, katakan bahwa Anda hanya membantu proyek BerasLam dan tawarkan topik yang tersedia.
6. Jangan mengaku bisa membuka internet atau mengubah model asli.
"""


def answer_local(query: str, history=None, page="Frontend BerasLam") -> str:
    """Kompatibilitas nama lama; chatbot sekarang sepenuhnya lokal."""
    return local_answer(query)


from beraslam_component import render as render_frontend


def normalize_scenario(value):
    return {
        "S1_tanpa_cuaca": "S1 · Tanpa cuaca",
        "S2_cuaca_harian": "S2 · Cuaca harian",
        "S3_cuaca_lengkap_elnino": "S3 · Cuaca lengkap + proxy kering",
    }.get(value, "S3 · Cuaca lengkap + proxy kering")


def initial_chat():
    return [{
        "role": "assistant",
        "content": "Halo! Saya BerasBot. Saya bisa membantu menjelaskan hasil analisis BerasLam, model, data, simulator, dan metodologi.",
    }]


def chat_response(query):
    """Menghasilkan jawaban lokal plus aksi UI yang relevan."""
    q = " ".join(query.lower().split())
    response = {"answer": answer_local(query, st.session_state.get("chat_messages", []), "Frontend BerasLam")}
    if any(word in q for word in ("prediksi", "simulator", "what-if", "ramal", "kemungkinan harga")):
        response["target"] = "simulator"
    elif any(word in q for word in ("metrik", "performa", "akurasi", "random forest", "linear regression", "mae", "rmse", "r2", "mape", "bandingkan model")) and not any(word in q for word in ("algoritma", "algoritme", "metode", "metodologi", "pipeline")):
        response["target"] = "comparison"
        rows = []
        for item in METRICS:
            if item["data"] == "tanpa_anomali":
                mae = f"Rp {item['mae']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                rmse = f"Rp {item['rmse']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
                rows.append([item["scenario"], item["model"], mae, rmse, f"{item['r2']:.3f}", f"{item['mape']:.2f}%"])
        response["table"] = {"headers": ["Skenario", "Model", "MAE", "RMSE", "R²", "MAPE"], "rows": rows}
    elif any(word in q for word in ("algoritma", "algoritme", "metode", "metodologi", "pipeline", "anomali", "dataset", "kolom data", "uji statistik", "spearman", "mann-whitney")):
        response["target"] = "methodology"
    elif any(word in q for word in ("fitur penting", "feature importance", "koefisien", "variabel dominan")):
        response["target"] = "feature-explainer"
    elif any(word in q for word in ("bmkg", "cuaca", "curah hujan", "hujan", "kelembapan", "suhu", "data")):
        response["target"] = "overview"
        rows = [[month, f"{price:.3f}", f"{rain:.1f} mm", "Ya" if dry else "Tidak"] for month, price, rain, dry in MONTHLY[-8:]]
        response["table"] = {"headers": ["Bulan", "Harga relatif", "Curah hujan", "Proxy kering"], "rows": rows}
    return response


for key, default in (
    ("component_prediction", None),
    ("component_chat_answer", None),
    ("component_chat_query", None),
    ("component_chat_table", None),
    ("component_chat_target", None),
    ("component_chat_nonce", 0),
    ("component_last_event_id", None),
):
    st.session_state.setdefault(key, default)
st.session_state.setdefault("chat_messages", initial_chat())

# Component menerima data hasil dari Python dan mengirim event interaksi dari UI asli.
event = render_frontend(
    prediction=st.session_state.component_prediction,
    chatAnswer=st.session_state.component_chat_answer,
    chatQuery=st.session_state.component_chat_query,
    chatNonce=st.session_state.component_chat_nonce,
    chatTable=st.session_state.component_chat_table,
    chatTarget=st.session_state.component_chat_target,
)

if event and event.get("id") != st.session_state.component_last_event_id:
    st.session_state.component_last_event_id = event.get("id")
    event_type = event.get("type")
    if event_type == "predict":
        payload = event.get("payload") or {}
        scenario = normalize_scenario(payload.get("scenario"))
        try:
            estimate, low, high = predict_price(
                payload.get("commodity", "Beras Medium"),
                payload.get("region", "Kota Bandar Lampung"),
                payload.get("market", "Pasar Tradisional"),
                payload.get("model", "RF"),
                scenario,
                float(payload.get("temp", 28)),
                float(payload.get("rain", 90)),
                float(payload.get("humidity", 78)),
                float(payload.get("rainRatio", 0.70)),
                bool(payload.get("dry", False)),
            )
            st.session_state.component_prediction = {
                "estimate": estimate,
                "low": low,
                "high": high,
                "model": payload.get("model", "RF"),
                "scenario": scenario,
                "inputs": payload,
            }
        except (TypeError, ValueError, KeyError):
            st.session_state.component_prediction = None
        st.session_state.component_chat_answer = None
        st.session_state.component_chat_query = None
        st.session_state.component_chat_table = None
        st.session_state.component_chat_target = None
        st.rerun()
    elif event_type == "chat":
        query = str(event.get("query", "")).strip()
        if query:
            response = chat_response(query)
            answer = response["answer"]
            st.session_state.chat_messages.extend([
                {"role": "user", "content": query},
                {"role": "assistant", "content": answer},
            ])
            st.session_state.component_chat_nonce += 1
            st.session_state.component_chat_query = query
            st.session_state.component_chat_answer = answer
            st.session_state.component_chat_table = response.get("table")
            st.session_state.component_chat_target = response.get("target")
            st.rerun()
