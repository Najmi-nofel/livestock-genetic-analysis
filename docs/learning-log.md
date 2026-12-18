<!-- jawaban alur /health -->

jadi main akan memanggil route yang di registrasikan taitu route /heath dengan fungsi health() dengan method get. jadi saat dipanggil oleh client maka fnugsi aka teranggil dan mengirim response return dari fungsi health tersebut.

<!-- jawaban uv.lock -->

uv.lock diisi saat uv add package dan lock versi presisinya supaya cl saat sync bisa cocok dengan pyproject.toml package akan terpasang sesuai versi yang tercatat.

---

## Review dan penjelasan tambahan (M0)

Jawaban di atas sudah menangkap intinya. Bagian di bawah ini melengkapi yang kurang dan meluruskan satu istilah.

### 1. Alur `/health`

**Yang sudah benar:** route didaftarkan, request ber-method GET ke `/health` memanggil `health()`, dan nilai return menjadi response.

**Yang perlu diluruskan:** `main.py` tidak "memanggil" route. Kerjanya hanya mendaftarkan. Yang menjalankan fungsi adalah FastAPI, saat ada request masuk.

**Alur lengkapnya:**

1. **Saat server dinyalakan** (`uvicorn app.main:app`), Uvicorn mengimpor objek `app` dari `app/main.py`.
2. `@router.get("/health")` di `health.py` mencatat pasangan _method GET + path /health → fungsi `health`_ ke objek `router`. Pada tahap ini belum ada yang bisa mengakses route itu, karena `router` hanya papan catatan terpisah.
3. `app.include_router(health.router)` menyalin catatan dari `router` ke daftar route milik `app`. Tanpa baris ini `/health` memberi 404, walaupun fungsinya ada.
4. **Saat request datang:** Uvicorn menerima request HTTP dari browser dan menyerahkannya ke `app`.
5. `app` mencocokkan method dan path dengan daftar routenya, lalu memanggil `health()`.
6. Fungsi mengembalikan dict Python `{"status": "ok"}`. FastAPI mengubahnya menjadi JSON dan mengirimnya sebagai response dengan status 200.

**Kenapa memakai router, bukan semuanya di `main.py`?** Nanti ada route `health`, `datasets`, dan `analysis`. Setiap file mengurus satu topik, dan `main.py` tinggal merangkainya.

**Kaitan dengan test:** `TestClient` melakukan langkah 4–6 langsung di memori tanpa menyalakan Uvicorn. Karena itu test berjalan cepat.

### 2. Kenapa CI memakai `uv.lock`

**Yang sudah benar:** lock file mencatat versi persis, sehingga yang terpasang sesuai catatan.

**Yang perlu dilengkapi:**

- `pyproject.toml` berisi **rentang** versi yang diizinkan, misalnya `fastapi>=0.168.1`. Rentang itu bisa dipenuhi banyak versi.
- `uv.lock` berisi **versi persis** semua paket, termasuk paket turunan yang tidak pernah kita tulis sendiri (misalnya `starlette`, yang dibawa FastAPI), lengkap dengan hash untuk verifikasi.
- `uv.lock` diperbarui oleh uv setiap kali dependensi berubah (`uv add`, `uv remove`, `uv lock`, `uv sync`), bukan hanya oleh `uv add`.
- Flag `--locked` membuat `uv sync` **gagal** jika `pyproject.toml` tidak cocok dengan `uv.lock`. Tanpa flag itu, uv diam-diam menghitung ulang versi. Jadi CI akan memberi tahu kalau kita lupa meng-commit `uv.lock` yang sudah diperbarui.

**Alasan utamanya adalah reproduksibilitas.** Tanpa lock, CI bisa memasang pandas versi baru yang berbeda dari laptop, sehingga test lolos di laptop tetapi gagal di CI. Untuk proyek ini ada alasan tambahan: angka heritabilitas harus bisa dibandingkan dengan golden test sampai selisih ≤ 1e-6, jadi versi pandas dan NumPy di laptop, CI, dan server Render harus sama.

### Catatan penulisan

Ada beberapa salah ketik di jawaban asli (`taitu`, `/heath`, `fnugsi`, `aka teranggil`, `cl` yang maksudnya CI). Perbaiki kalau mau, karena log ini akan dibaca ulang saat Anda menjelaskan proyek ke dosen atau recruiter.
