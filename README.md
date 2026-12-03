# NeuraScan — Sistem Klasifikasi Jenis Kejang pada Anak

Aplikasi web untuk mengklasifikasikan kondisi kejang pada anak (Kejang Demam
Sederhana, Kejang Demam Kompleks, Kejang Tanpa Demam) berdasarkan gejala klinis,
menggunakan metode Machine Learning (Voting Ensemble: Random Forest + Gradient
Boosting). Dilengkapi rekomendasi tindakan awal dan unduh laporan PDF.

Proyek ini terdiri dari dua bagian:

- **backend/**  — Python Flask (REST API + model ML + generator PDF)
- **frontend/** — React JS (antarmuka pengguna)

---

## 1. Persyaratan (Install Dulu)

Pastikan sudah terpasang di komputer:

1. **Python** versi 3.10 atau lebih baru — https://www.python.org/downloads/
   (saat install, centang **"Add Python to PATH"**)
2. **Node.js** versi 18 atau lebih baru — https://nodejs.org/
   (pilih versi **LTS**)

Cek apakah sudah terpasang, buka CMD lalu ketik:

```
python --version
node --version
npm --version
```

Jika ketiganya menampilkan nomor versi, berarti siap.

---

## 2. Menjalankan BACKEND (Python Flask)

Buka **CMD pertama**, lalu jalankan perintah berikut satu per satu:

```
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Penjelasan:

- `python -m venv venv` — membuat virtual environment (cukup sekali saja).
- `venv\Scripts\activate` — mengaktifkan virtual environment (tanda berhasil:
  muncul tulisan `(venv)` di depan baris CMD).
- `pip install -r requirements.txt` — memasang semua library yang dibutuhkan
  (Flask, scikit-learn, numpy, pandas, scipy, reportlab). Cukup sekali saja.
- `python app.py` — menjalankan server backend.

Jika berhasil, akan muncul tulisan seperti:

```
Running on http://0.0.0.0:5000
```

**Biarkan CMD ini tetap terbuka** selama aplikasi dipakai.

> Catatan: model (`model/seizure_model.pkl`) sudah disertakan, jadi tidak perlu
> melatih ulang. Backend langsung siap dipakai.

---

## 3. Menjalankan FRONTEND (React)

Buka **CMD kedua** (jangan tutup CMD backend), lalu jalankan:

```
cd frontend
npm install
npm start
```

Penjelasan:

- `npm install` — memasang semua dependensi React. Cukup sekali saja
  (akan membuat folder `node_modules`, prosesnya agak lama saat pertama kali).
- `npm start` — menjalankan aplikasi.

Browser akan otomatis terbuka di:

```
http://localhost:3000
```

Jika tidak terbuka otomatis, buka browser dan ketik alamat di atas.

---

## 4. Cara Menggunakan

1. Halaman **Beranda** menampilkan ringkasan sistem dan tiga kategori kejang.
2. Klik **Mulai Diagnosis**, lalu isi data gejala anak pada formulir.
   Field bertanda **★ (Wajib)** harus diisi sebelum melakukan diagnosis.
3. Klik **Diagnosa Sekarang** untuk melihat hasil klasifikasi dan rekomendasi.
4. Klik **Unduh PDF** untuk menyimpan laporan hasil dalam format PDF.
5. Halaman **Tentang Model** menampilkan performa model (akurasi, dsb).

---

## 5. Urutan Menjalankan (Ringkas)

| Langkah | CMD 1 (Backend)                        | CMD 2 (Frontend)        |
|---------|----------------------------------------|-------------------------|
| 1       | `cd backend`                           | `cd frontend`           |
| 2       | `python -m venv venv`                  | `npm install`           |
| 3       | `venv\Scripts\activate`                | `npm start`             |
| 4       | `pip install -r requirements.txt`      |                         |
| 5       | `python app.py`                        |                         |

Backend harus jalan **lebih dulu** sebelum melakukan diagnosis di frontend.

---

## 6. Menjalankan Lagi di Lain Waktu

Setelah instalasi pertama selesai, untuk menjalankan kembali cukup:

**Backend (CMD 1):**
```
cd backend
venv\Scripts\activate
python app.py
```

**Frontend (CMD 2):**
```
cd frontend
npm start
```

(Tidak perlu mengulang `venv`, `pip install`, atau `npm install` lagi.)

---

## 7. Masalah Umum

- **`python` tidak dikenali** → Python belum masuk PATH. Install ulang Python
  dan centang "Add Python to PATH".
- **`npm` tidak dikenali** → Node.js belum terpasang. Install dari nodejs.org.
- **Frontend muncul tapi diagnosis gagal / error koneksi** → pastikan CMD
  backend masih berjalan dan tidak ditutup. Backend harus aktif di port 5000.
- **Port 5000 / 3000 sudah dipakai** → tutup aplikasi lain yang memakai port
  tersebut, atau restart komputer.

---

## 8. Struktur Folder

```
NeuraScan/
├── README.md
├── backend/
│   ├── app.py                 # Server Flask + REST API + PDF
│   ├── train_model.py         # Skrip melatih model (opsional)
│   ├── generate_dataset.py    # Skrip membuat dataset (opsional)
│   ├── requirements.txt       # Daftar library Python
│   ├── data/
│   │   └── seizure_dataset.csv
│   └── model/
│       ├── seizure_model.pkl  # Model siap pakai
│       └── metadata.json
└── frontend/
    ├── package.json
    ├── .env                   # Alamat backend (http://localhost:5000)
    ├── public/
    └── src/
        ├── App.js
        ├── components/        # Header
        └── pages/             # Home, Diagnosis, Result, About
```
