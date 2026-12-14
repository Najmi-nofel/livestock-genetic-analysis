# Brief — Heritability Calculator Fullstack (v2)

> Status: **scope dikunci** · Dibuat: 14 Desember 2026
> Repo baru (fresh). Repo lama `Najmi-nofel/heritability` diarsipkan sebagai v1.

---

## 1. Ringkasan

Aplikasi web untuk analisis genetika kuantitatif ternak: **statistik deskriptif, heritabilitas (h² ± SE), korelasi genetik, dan breeding value pejantan**. Analisis dijalankan dari file CSV/XLSX yang di-upload user.

Versi lama menghitung semuanya di browser (JavaScript). Versi itu sudah lag di ±4.000 baris. Versi baru memindahkan komputasi ke **backend FastAPI (pandas/NumPy)**, sehingga sanggup memproses **≥ 410.000 baris** (data riset sperma sapi Pasundan) tanpa membuat browser membeku.

**Tujuan:**

1. Alat yang benar-benar bisa dipakai mahasiswa/peneliti untuk proyek nyata.
2. Proyek portofolio fullstack (Next.js + FastAPI) yang bisa dicoba langsung oleh siapa pun, **tanpa biaya hosting**.

---

## 2. Latar belakang: masalah di v1

| Masalah           | Penyebab                                                                                                                  |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Lag saat analisis | Heritabilitas dihitung 3× (langsung, di korelasi genetik, di breeding value). `filterValidData` dijalankan ±4× per trait. |
| UI membeku        | Parsing XLSX dan semua perhitungan berjalan di main thread (`useEffect`).                                                 |
| Boros memori      | `raw: false` membuat semua angka menjadi string, lalu di-`parseFloat` berulang.                                           |
| Potensi crash     | `Math.max(...array)` dengan ratusan ribu elemen bisa memicu `RangeError`.                                                 |
| Struktur          | `page.js` 564 baris, tanpa state management, Next.js dipakai murni sebagai SPA client.                                    |

Bagian yang dipertahankan: pemisahan `lib/` (rumus) dari komponen, dan metode statistiknya (lihat §8).

---

## 3. Pengguna target

- **Mahasiswa/peneliti peternakan** yang punya data progeni per pejantan dan butuh h², rG, dan EBV tanpa harus menguasai R/SAS.
- **Dosen/pembimbing** yang memeriksa hasil (butuh transparansi rumus).
- **Recruiter/reviewer portofolio** yang mencoba lewat dataset demo.

Karena dipakai untuk proyek nyata, aplikasi harus: **akurat dan teruji, transparan metodenya, aman untuk data user, dan jelas pesan error-nya.**

---

## 4. Scope

### 4.1 Masuk v1 (wajib selesai)

1. **Upload file** CSV dan XLSX (sheet pertama), maksimal 50 MB.
2. **Dataset demo** bawaan (data sintetis), bisa dimuat dengan satu klik.
3. **Profil kolom** setelah upload: nama kolom, tipe (angka/teks), jumlah data kosong.
4. **Pemilihan faktor** (kolom pejantan/sire) dan **trait** (≥ 1 kolom angka).
5. **Tabel data mentah** dengan shadcn Data Table (TanStack Table), **server-side pagination + sort**.
6. **Hasil analisis:**
   - Deskriptif per trait: n valid, jumlah kelompok, rata-rata, SD, min, maks.
   - Heritabilitas: h² ± SE, tabel ANOVA (db, JK, KT), k, beserta peringatan (misalnya ragam negatif).
   - Korelasi genetik: matriks + heatmap.
   - Breeding value per pejantan: tabel + bisa diurutkan (ranking).
7. **Unduh hasil** sebagai CSV (dibuat di frontend dari hasil JSON).
8. **Halaman Metode**: rumus lengkap (KaTeX) dan referensi pustaka.
9. **Halaman Privasi & Batasan** (lihat §9).
10. **UX cold start**: indikator "Menyalakan server (±1 menit)" saat backend tidur.
11. **Hapus data sekarang**: tombol untuk menghapus dataset dari server.
12. Tema terang/gelap.

### 4.2 v1.1 (sudah direncanakan, dikerjakan setelah v1 rilis)

- **Eksperimen infinite scroll** pada tabel data mentah (TanStack Virtual + `useInfiniteQuery`), sebagai opsi tampilan di samping pagination. Bandingkan kelancaran di HP dan desktop, lalu putuskan mana yang menjadi default.

### 4.3 Tidak masuk v1 (non-goals)

- Login/akun, database permanen, riwayat analisis.
- Export PDF/laporan.
- Model statistik lain (REML/BLUP/animal model, repeatability, faktor tetap/koreksi lingkungan).
- Edit data di tabel.
- Multi-sheet XLSX.
- Bahasa selain Indonesia/Inggris (pilih satu untuk UI v1: **Indonesia**, dengan istilah teknis dalam Inggris).

### 4.4 Aturan anti-melebar

- Ide baru di tengah jalan **dicatat ke §14 Backlog v2**, tidak langsung dikerjakan.
- Scope v1 hanya berubah jika ada **bug metode** atau **kebutuhan wajib dari dosen** untuk data riset. Perubahan itu dicatat di §16 Changelog brief.
- Pembagian kerja manusia vs AI agent mengikuti §15.
- Milestone dianggap selesai hanya jika _Definition of Done_-nya terpenuhi.

---

## 5. Keputusan teknis (dikunci)

| Bagian             | Pilihan                                                                                | Alasan                                                |
| ------------------ | -------------------------------------------------------------------------------------- | ----------------------------------------------------- |
| Repo               | Monorepo baru: `frontend/` + `backend/`                                                | Satu tempat, mudah dibaca recruiter                   |
| Bahasa frontend    | **TypeScript**                                                                         | Default shadcn, tipe aman untuk kontrak API           |
| Framework frontend | Next.js (App Router, `output: "export"`)                                               | Bisa di-host statis di GitHub Pages                   |
| UI                 | **shadcn/ui** + Tailwind CSS                                                           | Desain modern, komponen dimiliki sendiri              |
| Tabel              | shadcn Data Table (**TanStack Table**), `manualPagination` + `manualSorting`           | Browser hanya memegang 1 halaman data                 |
| Data fetching      | **TanStack Query**                                                                     | Cache, loading/error state, retry saat cold start     |
| State UI           | **Zustand**                                                                            | Faktor/trait terpilih, `dataset_id`, tab aktif        |
| Chart              | shadcn Charts (Recharts)                                                               | Konsisten dengan shadcn                               |
| Rumus              | KaTeX                                                                                  | Halaman Metode                                        |
| Tipe API           | `openapi-typescript` (generate dari `/openapi.json` FastAPI)                           | Kontrak frontend–backend sinkron otomatis             |
| Backend            | **FastAPI** + Pydantic v2                                                              | Validasi dan Swagger otomatis                         |
| Komputasi          | **pandas + NumPy** (operasi vektor, tanpa loop baris)                                  | Cepat untuk ratusan ribu baris                        |
| Baca file          | CSV: `pandas.read_csv(engine="pyarrow")`; XLSX: `pandas.read_excel(engine="calamine")` | openpyxl terlalu lambat untuk 400k baris di CPU kecil |
| Penyimpanan data   | **Cache in-memory** per `dataset_id`, TTL 30 menit, maksimal 3 dataset (LRU)           | Stateless, cocok dengan hosting gratis 512 MB         |
| Testing            | pytest (backend), Vitest (util frontend)                                               |                                                       |
| Hosting            | GitHub Pages (frontend) + **Render Free** (backend)                                    | Rp0                                                   |
| CI/CD              | GitHub Actions: test + deploy frontend; Render auto-deploy dari `main`                 |                                                       |

---

## 6. Arsitektur & alur data

```
[Browser: Next.js statis @ GitHub Pages]
   │  1. GET /health (saat halaman dibuka → membangunkan server)
   │  2. POST /datasets (upload file)      → dataset_id + profil kolom
   │  3. GET /datasets/{id}/rows?page=…    → 50 baris per halaman
   │  4. POST /datasets/{id}/analysis      → semua hasil (JSON ringkas)
   ▼
[FastAPI @ Render Free (512 MB, tidur setelah 15 menit idle)]
   ├─ io.py      : baca CSV/XLSX → DataFrame (kolom angka → float64)
   ├─ store.py   : cache {dataset_id: DataFrame, expires_at}
   └─ services/  : descriptive, heritability, correlation, breeding_value
                   (heritabilitas dihitung SEKALI, hasilnya dipakai ulang)
```

### 6.1 Endpoint API

| Method | Path                      | Fungsi                                                                                                                    |
| ------ | ------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| GET    | `/health`                 | Cek server hidup (dipakai untuk UX cold start)                                                                            |
| POST   | `/datasets`               | Upload file (multipart). Respons: `dataset_id`, `n_rows`, `columns[]` (nama, tipe, n_missing), `expires_at`               |
| POST   | `/datasets/demo`          | Muat dataset demo ke cache, respons sama seperti di atas                                                                  |
| GET    | `/datasets/{id}/rows`     | Query: `page`, `page_size` (maks 200), `sort_by`, `sort_dir`. Respons: `rows[]`, `total`                                  |
| POST   | `/datasets/{id}/analysis` | Body: `factor`, `traits[]`. Respons: `descriptive`, `heritability`, `genetic_correlation`, `breeding_value`, `warnings[]` |
| DELETE | `/datasets/{id}`          | Hapus dataset dari memori                                                                                                 |

**Error standar** (JSON `{code, message}` dalam Bahasa Indonesia): `DATASET_EXPIRED` (minta upload ulang), `FILE_TOO_LARGE`, `UNSUPPORTED_FORMAT`, `COLUMN_NOT_FOUND`, `NOT_NUMERIC`, `TOO_FEW_GROUPS`.

---

## 7. Struktur folder

```
livestock-genetic-analysis/
├── README.md                  # demo link, screenshot, arsitektur, cara jalan lokal
├── brief-heritability-fullstack.md
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx               # landing
│   │   │   ├── analisis/page.tsx      # upload → tabel → hasil
│   │   │   ├── metode/page.tsx
│   │   │   └── privasi/page.tsx
│   │   ├── components/ui/             # komponen shadcn
│   │   ├── features/
│   │   │   ├── upload/
│   │   │   ├── dataset-table/
│   │   │   ├── column-picker/
│   │   │   └── analysis/
│   │   │       ├── descriptive/
│   │   │       ├── heritability/
│   │   │       ├── genetic-correlation/
│   │   │       └── breeding-value/
│   │   ├── lib/api/                   # client fetch + tipe hasil generate
│   │   ├── store/                     # zustand
│   │   └── hooks/
│   └── next.config.ts                 # output: "export", basePath
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI, CORS, router
│   │   ├── core/config.py             # batas file, TTL, origin CORS
│   │   ├── api/routes/                # health, datasets, analysis
│   │   ├── schemas/                   # Pydantic
│   │   └── services/
│   │       ├── io.py
│   │       ├── store.py
│   │       ├── descriptive.py
│   │       ├── heritability.py
│   │       ├── correlation.py
│   │       └── breeding_value.py
│   ├── data/demo.csv                  # sintetis
│   ├── scripts/
│   │   ├── make_golden.mjs            # jalankan lib JS v1 → golden JSON
│   │   └── gen_synthetic.py           # buat data uji 410k baris
│   ├── tests/
│   │   ├── golden/
│   │   └── test_*.py
│   └── pyproject.toml
└── .github/workflows/
    ├── backend-test.yml
    └── frontend-deploy.yml
```

---

## 8. Metode statistik

Model: **paternal half-sib, one-way ANOVA** dengan faktor = pejantan (sire).

- **ANOVA**: JK pejantan, JK dalam pejantan, db_s = s − 1, db_w = N − s, KT_s, KT_w.
- **Koefisien k** (data tidak seimbang): k = [N − Σnᵢ²/N] / (s − 1)
- **Komponen ragam**: σ²_s = (KT_s − KT_w)/k; σ²_w = KT_w. Jika σ²_s < 0 → h² = 0 dengan peringatan.
- **Heritabilitas**: h² = 4σ²_s / (σ²_s + σ²_w)
- **SE h²**: dengan t = σ²_s/(σ²_s + σ²_w), SE = 4·√{ 2(1 − t)²[1 + (k − 1)t]² / [k(k − 1)(s − 1)] }
- **Korelasi genetik**: rG = Cov_s(x,y) / √(σ²_s(x)·σ²_s(y)), dengan Cov_s dari ANOVA hasil kali silang (KHK).
- **Breeding value pejantan**: b = 2nᵢh² / [4 + (nᵢ − 1)h²]; EBVᵢ = b(x̄ᵢ − μ) (+ μ jika ditampilkan sebagai nilai absolut).

### 8.1 Hal yang WAJIB diverifikasi dengan dosen sebelum M2 selesai

1. **Rumus SE**: kode v1 memakai `(1 − t)` **tanpa kuadrat**, sedangkan rumus Swiger et al. (1964) memakai `(1 − t)²`. Tentukan rumus yang benar dan referensinya.
2. **Korelasi genetik di-clamp ke [−1, 1]** di v1. Estimasi > 1 (yang mungkin terjadi pada data kecil) jadi tersembunyi. Usulan v2: tampilkan nilai asli + peringatan.
3. **rG saat σ²_s ≤ 0**: v1 menghasilkan NaN → 0 diam-diam. Usulan v2: tampilkan "tidak dapat diestimasi" + alasannya.
4. **EBV**: ditampilkan sebagai deviasi dari rata-rata populasi, atau nilai absolut (deviasi + μ) seperti di v1?
5. **Data sperma sapi Pasundan**: data semen biasanya berupa **catatan berulang per pejantan** (beberapa kali penampungan). Model half-sib di atas mengestimasi h² dari _anak_ per pejantan. Perlu dipastikan dengan dosen: faktornya apa (ayah dari pejantan? pejantan itu sendiri?), dan apakah yang dibutuhkan sebenarnya **repeatability**. Kalau metodenya berbeda, catat di Changelog; jangan dipaksakan masuk v1 tanpa keputusan.

Golden test (M1) mereproduksi hasil v1 apa adanya. Setiap perbedaan yang **disengaja** (perbaikan rumus) harus dicatat di test dan Changelog.

---

## 9. Privasi & batasan (untuk pengguna nyata)

- Data hanya disimpan **di memori server**, tidak ditulis ke disk atau database, dan **terhapus otomatis setelah 30 menit** atau saat server restart/tidur. Tombol "Hapus data sekarang" tersedia.
- Isi data **tidak dicatat di log** (yang boleh dicatat hanya ukuran file dan durasi proses).
- **Data riset dosen tidak pernah masuk repo publik.** Demo memakai data sintetis. Data asli diuji secara lokal.
- Batasan yang ditampilkan di UI:
  - Server gratis bisa butuh ±1 menit untuk bangun.
  - Maksimal 50 MB per file; kolom faktor dan trait harus sudah bersih/berlabel.
  - Hasil adalah estimasi statistik dan sebaiknya diverifikasi untuk publikasi ilmiah.
- Server hanya menerima origin frontend resmi (CORS) dan file `.csv`/`.xlsx`.

---

## 10. Target performa

Diukur di Render Free dengan data sintetis 410.000 baris × ±10 kolom:

| Proses                     | Target                                       |
| -------------------------- | -------------------------------------------- |
| Upload + parsing CSV       | ≤ 15 detik                                   |
| Upload + parsing XLSX      | ≤ 60 detik (dengan progress indicator)       |
| Analisis lengkap (5 trait) | ≤ 10 detik                                   |
| Ambil 1 halaman tabel      | ≤ 1 detik                                    |
| Memori puncak              | ≤ 350 MB                                     |
| UI frontend                | Tidak pernah freeze; tabel tetap mulus di HP |

Jika XLSX gagal memenuhi target, fallback yang diizinkan: anjurkan CSV di UI (bukan menambah infrastruktur).

---

## 11. Tahapan (milestone)

| #   | Milestone               | Definition of Done                                                                     |
| --- | ----------------------- | -------------------------------------------------------------------------------------- |
| M0  | Setup repo              | Monorepo, lint/format (ESLint, Ruff), CI jalan, README kerangka                        |
| M1  | Golden data             | `make_golden.mjs` menjalankan lib JS v1 pada data demo → `tests/golden/*.json`         |
| M2  | Porting rumus ke Python | Semua service lolos golden test (selisih ≤ 1e-6), poin §8.1 diputuskan dan tercatat    |
| M3  | API backend             | Semua endpoint §6.1 jalan, Swagger rapi, uji 410k baris memenuhi §10                   |
| M4  | Kerangka frontend       | shadcn terpasang, halaman upload → profil kolom → tabel paginasi server, UX cold start |
| M5  | Tampilan hasil          | 4 tab hasil + heatmap + chart + unduh CSV + halaman Metode & Privasi                   |
| M6  | Rilis v1                | Deploy GitHub Pages + Render, README lengkap (GIF demo, diagram, cara jalan lokal)     |
| M7  | v1.1 infinite scroll    | Eksperimen §4.2 selesai, keputusan default tercatat                                    |

Urutan wajib: M1 → M2 sebelum frontend menyentuh hasil analisis, agar angka terbukti benar dulu.

---

## 12. Testing

- **Backend**: golden test vs v1, kasus tepi (1 kelompok, ragam negatif, kolom kosong semua, teks di kolom angka, nᵢ = 1), dan uji performa 410k baris (ditandai `slow`, tidak wajib di CI).
- **Frontend**: Vitest untuk util (format angka, pembuat CSV), plus uji manual alur utama di desktop dan HP.
- **Validasi ilmiah**: bandingkan satu dataset dengan perhitungan manual/Excel atau software yang dipakai dosen.

---

## 13. Deployment

- **Frontend**: GitHub Actions → `next build` (static export) → GitHub Pages. `NEXT_PUBLIC_API_URL` diarahkan ke URL Render, dan `basePath` disesuaikan dengan nama repo.
- **Backend**: Render Web Service (Free), Python, start `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, env `ALLOWED_ORIGINS`.
- Paket gratis bisa berubah sewaktu-waktu. Alternatif jika Render berubah: Koyeb free (perlu kartu), atau VPS murah (~$5/bulan) sebagai opsi terakhir.

---

## 14. Backlog v2 (JANGAN dikerjakan di v1)

- Login + simpan riwayat analisis (Postgres).
- Export laporan PDF.
- Repeatability, animal model/BLUP, koreksi faktor tetap.
- Multi-sheet XLSX, edit data di tabel.
- Mode Bahasa Inggris.
- Transfer data mentah via Apache Arrow.

---

## 15. Aturan belajar: Zona Manusia vs Zona AI

Proyek ini juga sarana belajar. Prinsipnya: **saya harus bisa menjelaskan setiap alur penting tanpa melihat kode.** AI agent boleh membantu, tapi tidak boleh mengetik bagian yang menjadi inti pemahaman.

### 15.1 Zona Manusia: WAJIB saya ketik sendiri

| Area                 | File / bagian                                                                                   | Yang harus saya pahami                                                                         |
| -------------------- | ----------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| Rumus statistik      | `backend/app/services/heritability.py`, `correlation.py`, `breeding_value.py`, `descriptive.py` | ANOVA dengan `groupby`, k, komponen ragam, h², SE, KHK, EBV. Operasi vektor pandas, bukan loop |
| Kontrak API analisis | `backend/app/schemas/analysis.py` + `api/routes/analysis.py`                                    | Request → validasi Pydantic → panggil service → response. Kode error                           |
| Cache dataset        | `backend/app/services/store.py`                                                                 | `dataset_id`, TTL, LRU, kenapa server harus stateless                                          |
| Pembacaan file       | `backend/app/services/io.py` (bagian konversi tipe & validasi kolom)                            | Kenapa angka harus `float64`, cara menangani sel kosong/teks                                   |
| Alur data frontend   | `frontend/src/lib/api/` (client), hook TanStack Query, `frontend/src/store/` (Zustand)          | Siapa memanggil API, di mana state disimpan, kapan data di-refetch                             |
| Tabel server-side    | Wiring `manualPagination` / `manualSorting` di `features/dataset-table/`                        | Bagaimana page/sort di UI menjadi query ke `/rows`                                             |
| Infinite scroll (M7) | Seluruh eksperimen v1.1                                                                         | Virtualisasi dan `useInfiniteQuery`                                                            |
| Kasus uji rumus      | Isi kasus di `backend/tests/test_heritability.py` dkk.                                          | Menentukan sendiri apa yang dianggap benar                                                     |

Penanda di kode: setiap file Zona Manusia diawali komentar
`# HUMAN-ZONE: ditulis manual, AI hanya boleh menjelaskan/me-review` (atau `// HUMAN-ZONE …` di TypeScript).

### 15.2 Zona AI: boleh dikerjakan agent (tetap saya review)

- Konfigurasi & boilerplate: `pyproject.toml`, `next.config.ts`, ESLint/Ruff, Tailwind, `tsconfig`.
- Instalasi dan styling komponen shadcn, layout, tema gelap/terang, landing page, halaman Privasi.
- GitHub Actions, konfigurasi Render, CORS di `main.py`.
- Script pendukung: `make_golden.mjs`, `gen_synthetic.py`.
- Kerangka file test (fixture, setup), **bukan** isi kasus uji rumus.
- Generate tipe dari OpenAPI.
- README, diagram, dokumentasi.

Syarat untuk Zona AI: sebelum di-commit saya baca, dan saya bisa menjawab "file ini fungsinya apa dan kenapa ada".

### 15.3 Yang boleh dilakukan AI di Zona Manusia

AI **tidak boleh** menulis atau mengedit kode di file HUMAN-ZONE. AI **boleh**:

- Menjelaskan konsep (pandas `groupby`, Pydantic, TanStack Query, dll.).
- Memberi petunjuk bertahap. Saya yang meminta naik level:
  1. **Arah**: konsep/fungsi apa yang perlu dipakai.
  2. **Langkah**: urutan langkah dalam bahasa biasa atau pseudocode.
  3. **Potongan kecil**: maksimal ±5 baris contoh **pada data mainan**, bukan kode final untuk file saya.
- Me-review kode saya: menunjuk baris yang salah dan menjelaskan kenapa salah, tanpa menulis ulang versi benarnya kecuali saya minta level 3.
- Menjalankan test dan membaca error bersama saya.

### 15.4 Checkpoint pemahaman per milestone

Milestone baru dianggap selesai jika, selain DoD di §11, saya bisa menjelaskan **dengan kata-kata sendiri** (tulis di `docs/learning-log.md`):

| Milestone | Pertanyaan yang harus bisa saya jawab                                                                       |
| --------- | ----------------------------------------------------------------------------------------------------------- |
| M2        | Bagaimana `groupby` menggantikan loop per pejantan? Kenapa k dipakai pada data tidak seimbang? Apa arti SE? |
| M3        | Apa yang terjadi dari file di-upload sampai hasil JSON kembali? Kenapa dataset bisa `EXPIRED`?              |
| M4        | Saat user klik halaman 3 di tabel, request apa yang terkirim dan state mana yang berubah?                   |
| M5        | Kenapa hasil analisis di-cache TanStack Query, sedangkan faktor/trait ada di Zustand?                       |
| M7        | Kenapa virtualisasi tetap mulus walau datanya ratusan ribu baris?                                           |

### 15.5 Instruksi untuk AI agent (salin ke `CLAUDE.md` / `AGENTS.md` di root repo)

```markdown
# Aturan untuk AI agent di repo ini

Repo ini adalah proyek belajar. Pemilik repo harus memahami alur inti.

1. JANGAN menulis, mengedit, atau men-generate kode di file yang diawali
   komentar `HUMAN-ZONE`, atau di path berikut:
   - backend/app/services/{heritability,correlation,breeding_value,descriptive,store,io}.py
   - backend/app/schemas/analysis.py, backend/app/api/routes/analysis.py
   - backend/tests/test\_\*.py (isi kasus uji)
   - frontend/src/lib/api/**, frontend/src/store/**, frontend/src/hooks/\*\*
   - frontend/src/features/dataset-table/\*\* (logika pagination/sort)
2. Untuk area di atas, kamu hanya boleh: menjelaskan, memberi petunjuk
   bertahap (arah → langkah/pseudocode → contoh ≤5 baris di data mainan,
   hanya jika diminta level 3), me-review dengan menunjuk baris, dan
   menjalankan test.
3. Jika sebuah tugas menyentuh area di atas, BERHENTI dan beri tahu
   bagian mana yang harus ditulis pemilik repo.
4. Di luar area tersebut (config, CI, styling, shadcn, script, docs)
   kamu boleh menulis kode, lalu jelaskan singkat apa yang diubah dan kenapa.
5. Ikuti scope di brief-heritability-fullstack.md. Ide di luar scope
   dicatat ke Backlog v2, jangan dikerjakan.
```

---

## 16. Changelog brief

| Tanggal    | Perubahan                                          |
| ---------- | -------------------------------------------------- |
| 2026-12-14 | Versi awal, scope v1 dikunci                       |
| 2026-12-14 | Tambah §15 aturan belajar: Zona Manusia vs Zona AI |
