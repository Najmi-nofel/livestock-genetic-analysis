# Livestock Genetic Analysis

[![backend-test](https://github.com/Najmi-nofel/livestock-genetic-analysis/actions/workflows/backend-test.yml/badge.svg)](https://github.com/Najmi-nofel/livestock-genetic-analysis/actions/workflows/backend-test.yml)
[![frontend-test](https://github.com/Najmi-nofel/livestock-genetic-analysis/actions/workflows/frontend-test.yml/badge.svg)](https://github.com/Najmi-nofel/livestock-genetic-analysis/actions/workflows/frontend-test.yml)

Aplikasi web untuk analisis genetika kuantitatif ternak dari file CSV/XLSX: statistik deskriptif, heritabilitas (h² ± SE), korelasi genetik, dan breeding value pejantan.

Ini adalah penulisan ulang dari [versi lama](https://github.com/Najmi-nofel/heritability) yang menghitung semuanya di browser. Di versi ini komputasi dipindahkan ke backend agar sanggup memproses ratusan ribu baris.

> **Status: tahap awal (M0, setup repo).** Fitur analisis belum tersedia.

## Teknologi

| Bagian   | Pilihan                                           |
| -------- | ------------------------------------------------- |
| Frontend | Next.js, TypeScript, Tailwind CSS                 |
| Backend  | FastAPI, pandas, NumPy                            |
| Kualitas | Ruff, pytest, ESLint, GitHub Actions              |

## Struktur

```
├── backend/    # API FastAPI
├── frontend/   # aplikasi Next.js
├── docs/       # catatan belajar
└── brief-heritability-fullstack.md   # scope, metode, dan milestone
```

## Menjalankan secara lokal

Kebutuhan: Python 3.12, [uv](https://docs.astral.sh/uv/), dan Node.js 24.

**Backend** (http://127.0.0.1:8000/docs):

```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

**Frontend** (http://localhost:3000):

```bash
cd frontend
npm ci
npm run dev
```

## Pemeriksaan sebelum commit

```bash
# di folder backend
uv run ruff check .
uv run pytest

# di folder frontend
npm run lint
```

## Roadmap

- [ ] M0: setup repo, lint, CI
- [ ] M1: golden data dari versi lama
- [ ] M2: porting rumus ke Python
- [ ] M3: API backend
- [ ] M4: kerangka frontend
- [ ] M5: tampilan hasil
- [ ] M6: rilis v1
- [ ] M7: eksperimen infinite scroll

Detail tiap tahap ada di [brief proyek](brief-heritability-fullstack.md).
